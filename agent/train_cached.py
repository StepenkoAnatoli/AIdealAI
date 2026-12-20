#!/usr/bin/env python3
"""Train an exact last-layer LoRA adapter using cached frozen-layer activations.

Why this exists: on a 2-core CPU, a full Qwen3-0.6B forward+backward over one
2.2k-token row takes ~522 s, so the full 28-layer recipe in train.py is
impractical here. This script makes a smaller but exact recipe feasible:

  * layers 0..26 stay frozen; for each preset the prefix (compiled system
    prompt) hidden states at the input of the last decoder layer are cached
    once, and for each row the suffix hidden states at that same point are
    cached once (using the prefix KV cache);
  * the last decoder layer gets rank-r LoRA on all seven projections. Every
    training step recomputes the prefix keys/values of the last layer through
    its LoRA-wrapped k_proj/v_proj (so both prefix and suffix LoRA gradients
    are exact), then runs the last layer over the cached suffix hidden states
    and attends to prefix + suffix;
  * the final norm and lm_head (tied, frozen) score only the positions whose
    next token has a label.

This is NOT the full 28-layer LoRA recipe in train.py. It is exact LoRA for the
last decoder layer only; layers 0..26 never change. No test row is read while
training; dev loss drives early stopping.

Run:
  # 1. cache frozen-layer activations for train/dev/test (resumable; long on CPU)
  HF_HOME=E:/Claude/hf-cache HF_HUB_OFFLINE=1 python agent/train_cached.py --stage cache
  # 2. train last-layer LoRA and evaluate dev/test NLL
  python agent/train_cached.py --stage train
  # 3. cheap tiny-model proof that cached loss and gradients equal a full forward
  python agent/train_cached.py --stage self-test
  # or cache then train in one process:
  python agent/train_cached.py --stage all
"""
import argparse
import copy
import hashlib
import json
import math
import os
import random
import re
import sys
import time
from pathlib import Path

import train as T

TARGET_MODULES = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
CACHE_META = "meta.json"


def split_row(tokenizer, row):
    """Return prefix ids, suffix ids and suffix labels for one compiled row.

    The prefix is the templated system-only prompt; the suffix is everything
    after it. The dataset compiler has already replaced the system text with
    the preset's compiled prompt, so prefix ids are identical for every row of
    a preset.
    """
    assert row.get("system"), f"{row.get('id')}: missing compiled system prompt"
    system_msg = {"role": "system", "content": row["system"]}
    prefix_text = T.apply_template(tokenizer, [system_msg], add_generation_prompt=False)
    prefix_ids = tokenizer(prefix_text, add_special_tokens=False)["input_ids"]
    encoded = T.encode_example(tokenizer, row, max_len=100000)
    if encoded is None:
        raise RuntimeError(f"{row['id']}: no assistant labels")
    ids, labels = encoded["input_ids"], encoded["labels"]
    if ids[:len(prefix_ids)] != prefix_ids:
        raise RuntimeError(f"{row['id']}: suffix is not a token continuation of the system prefix")
    suffix_ids = ids[len(prefix_ids):]
    suffix_labels = labels[len(prefix_ids):]
    if not suffix_ids:
        raise RuntimeError(f"{row['id']}: empty suffix")
    if suffix_labels[0] != -100:
        raise RuntimeError(f"{row['id']}: first suffix token is labelled; cached last-layer loss assumes it is not")
    if not any(label != -100 for label in suffix_labels):
        raise RuntimeError(f"{row['id']}: no suffix labels")
    return prefix_ids, suffix_ids, suffix_labels


def read_rows(build_dir, split):
    path = Path(build_dir) / f"{split}.jsonl"
    if not path.exists():
        raise SystemExit(f"Missing {path}. Run: node agent/training/build.cjs --write")
    return T.read_jsonl(path)


def assign_device(device_arg):
    import torch
    if device_arg == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return torch.device(device_arg)


def safe_name(text):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", text)


def atomic_save(obj, path):
    import torch
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp.{os.getpid()}")
    torch.save(obj, tmp)
    os.replace(tmp, path)


def cache_layout(cache_dir):
    cache_dir = Path(cache_dir)
    return {
        "root": cache_dir,
        "meta": cache_dir / CACHE_META,
        "prefix": cache_dir / "prefix",
        "splits": {s: cache_dir / "suffix" / s for s in ("train", "dev", "test")},
    }


def read_meta(cache_dir):
    path = Path(cache_dir) / CACHE_META
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_hashes(build_dir, splits):
    """Fingerprint the compiled split files so a stale activation cache is refused."""
    out = {}
    for split in splits:
        path = Path(build_dir) / f"{split}.jsonl"
        if not path.exists():
            raise SystemExit(f"Missing compiled split {path}. Run node agent/training/build.cjs --write.")
        out[split] = file_sha256(path)
    return out


def check_meta(meta, model_name, layer_index, hidden_size, hashes=None):
    expected = {
        "format": "aideal-cached-last-layer-v1",
        "model": model_name,
        "layer_index": layer_index,
        "hidden_size": hidden_size,
    }
    for key, value in expected.items():
        if meta.get(key) != value:
            raise SystemExit(
                f"Cache mismatch for {key}: cache has {meta.get(key)!r}, run needs {value!r}. "
                "Use a new --cache-dir or delete the old cache."
            )
    if hashes is not None:
        cached = meta.get("build_sha256")
        if not isinstance(cached, dict):
            raise SystemExit("Cache has no build fingerprint (compiled split hashes); "
                             "use a new --cache-dir or delete the old cache.")
        for split, digest in hashes.items():
            if split in cached and cached[split] != digest:
                raise SystemExit(
                    f"Cache is stale for {split}.jsonl: cache was built from {cached[split][:12]}, "
                    f"current build is {digest[:12]}. Rebuild the cache with a new --cache-dir "
                    "or delete the old cache."
                )


def prefix_file(cache_dir, preset):
    return Path(cache_dir) / "prefix" / f"{safe_name(preset)}.pt"


def suffix_file(cache_dir, split, row_id):
    return Path(cache_dir) / "suffix" / split / f"{safe_name(row_id)}.pt"


def truncate_before_last(base_model, num_layers):
    """Frozen base model whose output is the hidden state entering layer num_layers-1."""
    import torch
    model = base_model.model
    model.layers = type(model.layers)(list(model.layers)[:num_layers - 1])
    model.norm = torch.nn.Identity()
    model.eval()
    for p in base_model.parameters():
        p.requires_grad_(False)
    return base_model


def capture_mini_cache(base_model, tokenizer, rows, num_layers, device):
    """Tiny-model helper: return {row id: (prefix_hidden, suffix_hidden)} via cache."""
    import torch
    model = truncate_before_last(base_model, num_layers)
    out = {}
    by_preset = {}
    for row in rows:
        by_preset.setdefault(row["preset"], []).append(row)
    with torch.no_grad():
        for preset, preset_rows in by_preset.items():
            prefix_ids, _, _ = split_row(tokenizer, preset_rows[0])
            prefix_t = torch.tensor([prefix_ids], device=device)
            o = model.model(input_ids=prefix_t, use_cache=True)
            cache = o.cache
            prefix_hidden = o.last_hidden_state.detach().clone()
            for row in preset_rows:
                pids, sids, _ = split_row(tokenizer, row)
                assert pids == prefix_ids
                o2 = model.model(
                    input_ids=torch.tensor([sids], device=device), cache=cache, use_cache=True)
                out[row["id"]] = (prefix_hidden, o2.last_hidden_state[0].detach().clone())
                cache.crop(-len(sids))
                if cache.get_seq_length() != len(prefix_ids):
                    raise RuntimeError("cache length did not return to prefix length after crop")
    return out


def repeat_kv(x, n_rep):
    if n_rep == 1:
        return x
    b, h, s, d = x.shape
    return x[:, :, None, :, :].expand(b, h, n_rep, s, d).reshape(b, h * n_rep, s, d)


def rotate(x, cos, sin):
    import torch
    x1 = x[..., : x.shape[-1] // 2]
    x2 = x[..., x.shape[-1] // 2:]
    rotated = torch.cat((-x2, x1), dim=-1)
    return (x * cos.unsqueeze(1)) + (rotated * sin.unsqueeze(1))


def unwrap_base(model):
    return model.base_model.model if hasattr(model, "base_model") and hasattr(model.base_model, "model") else model


def cached_layer_logits(model, prefix_hidden, suffix_hidden, suffix_labels, layer_index, device):
    """Run the last decoder layer over cached layer-input hidden states.

    Returns (logits, targets) for the labelled suffix positions only: a label
    at suffix index k>=1 is predicted by hidden state k-1. Works with a plain
    Qwen3ForCausalLM or a PEFT-wrapped one (LoRA weights on layer_index are
    used whenever present). prefix_hidden: (1, Lp, D); suffix_hidden: (1, Ls, D);
    suffix_labels: (Ls,) with -100 ignored; suffix_labels[0] must be -100.
    """
    import torch
    import torch.nn.functional as F

    base = unwrap_base(model)
    outer = base.model
    layer = outer.layers[layer_index]
    attn = layer.self_attn
    head_dim = attn.head_dim
    num_kv_heads = outer.config.num_key_value_heads
    prefix_hidden = prefix_hidden.to(device)
    suffix_hidden = suffix_hidden.to(device)
    labels = suffix_labels.to(device)
    if labels.ndim != 1:
        labels = labels.reshape(-1)
    if int(labels[0].item()) != -100:
        raise RuntimeError("cached_layer_nll expects suffix_labels[0] == -100")
    lp, ls = prefix_hidden.shape[1], suffix_hidden.shape[1]

    # Prefix keys/values for the last layer, recomputed through the current
    # (LoRA-wrapped) projections so gradients reach LoRA for prefix tokens too.
    pn = layer.input_layernorm(prefix_hidden)
    k_p = attn.k_norm(attn.k_proj(pn).view(1, lp, num_kv_heads, head_dim)).transpose(1, 2)
    v_p = attn.v_proj(pn).view(1, lp, num_kv_heads, head_dim).transpose(1, 2)
    pos_p = torch.arange(lp, device=device).unsqueeze(0)
    cos_p, sin_p = outer.rotary_emb(prefix_hidden, pos_p)
    k_p = rotate(k_p, cos_p, sin_p)

    residual = suffix_hidden
    sn = layer.input_layernorm(suffix_hidden)
    q_s = attn.q_norm(attn.q_proj(sn).view(1, ls, outer.config.num_attention_heads, head_dim)).transpose(1, 2)
    k_s = attn.k_norm(attn.k_proj(sn).view(1, ls, num_kv_heads, head_dim)).transpose(1, 2)
    v_s = attn.v_proj(sn).view(1, ls, num_kv_heads, head_dim).transpose(1, 2)
    pos_s = torch.arange(lp, lp + ls, device=device).unsqueeze(0)
    cos_s, sin_s = outer.rotary_emb(suffix_hidden, pos_s)
    q_s = rotate(q_s, cos_s, sin_s)
    k_s = rotate(k_s, cos_s, sin_s)

    keys = torch.cat([k_p, k_s], dim=2)
    values = torch.cat([v_p, v_s], dim=2)
    keys = repeat_kv(keys, attn.num_key_value_groups)
    values = repeat_kv(values, attn.num_key_value_groups)

    weights = torch.matmul(q_s, keys.transpose(2, 3)) * attn.scaling
    allowed = torch.ones(ls, lp + ls, dtype=torch.bool, device=device)
    allowed[:, lp:] = torch.tril(torch.ones(ls, ls, dtype=torch.bool, device=device))
    weights = weights.masked_fill(~allowed, torch.finfo(weights.dtype).min)
    weights = F.softmax(weights, dim=-1, dtype=torch.float32).to(q_s.dtype)
    dropout = getattr(attn, "attention_dropout", 0.0)
    if dropout and layer.training:
        weights = F.dropout(weights, p=dropout, training=True)
    attn_out = torch.matmul(weights, values).transpose(1, 2).contiguous().reshape(1, ls, -1)
    attn_out = attn.o_proj(attn_out)
    hidden = residual + attn_out

    residual = hidden
    hidden = layer.post_attention_layernorm(hidden)
    hidden = layer.mlp(hidden)
    hidden = residual + hidden

    # A label at suffix index k>=1 is predicted by hidden state k-1. Compute
    # logits only for hidden positions needed by at least one label.
    needed = labels[1:] != -100
    positions = torch.nonzero(needed, as_tuple=False).squeeze(1)
    targets = labels[1:][needed]
    if positions.numel() == 0:
        raise RuntimeError("row has no labels after suffix position 0")
    selected = hidden[:, positions, :]
    selected = outer.norm(selected)
    logits = base.lm_head(selected)
    return logits, targets


def cached_layer_nll(model, prefix_hidden, suffix_hidden, suffix_labels, layer_index, device):
    """Exact last-layer NLL from cached layer-input hidden states."""
    import torch
    import torch.nn.functional as F

    logits, targets = cached_layer_logits(
        model, prefix_hidden, suffix_hidden, suffix_labels, layer_index, device)
    return F.cross_entropy(logits.reshape(-1, logits.size(-1)), targets.reshape(-1))


def cached_layer_logprob(model, prefix_hidden, suffix_hidden, suffix_labels, layer_index, device):
    """Sum of target-token log-probabilities under the current (LoRA) last layer."""
    import torch
    import torch.nn.functional as F

    logits, targets = cached_layer_logits(
        model, prefix_hidden, suffix_hidden, suffix_labels, layer_index, device)
    logp = F.log_softmax(logits.reshape(-1, logits.size(-1)), dim=-1)
    return logp.gather(-1, targets.reshape(-1, 1)).sum()


def evaluate_nll(model, rows, prefix_cache, suffix_cache, layer_index, device, disable_adapter=False):
    import torch
    model.eval()
    total_nll, total_tokens = 0.0, 0
    ctx = model.disable_adapter() if disable_adapter and hasattr(model, "disable_adapter") else _null()
    with torch.no_grad(), ctx:
        for row in rows:
            labels = suffix_cache[row["id"]]["labels"]
            n_tokens = int((labels != -100).sum().item())
            loss = cached_layer_nll(
                model, prefix_cache[row["preset"]], suffix_cache[row["id"]]["hidden"],
                labels, layer_index, device)
            total_nll += float(loss.item()) * n_tokens
            total_tokens += n_tokens
    return total_nll / max(total_tokens, 1), total_tokens


class _null:
    def __enter__(self):
        return None

    def __exit__(self, *args):
        return False


# ---------------------------------------------------------------------------
# Precompute
# ---------------------------------------------------------------------------

def precompute(args):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    device = assign_device(args.device)
    if args.threads > 0:
        torch.set_num_threads(args.threads)
    build = Path(args.build_dir)
    cache_dir = Path(args.cache_dir)
    splits = [s.strip() for s in args.splits.split(",") if s.strip()]
    hashes = build_hashes(build, splits)
    meta = read_meta(cache_dir)
    if meta is not None:
        # Read config without loading weights to validate cache compatibility.
        from transformers import AutoConfig
        config = AutoConfig.from_pretrained(args.model)
        check_meta(meta, args.model, config.num_hidden_layers - 1, config.hidden_size, hashes)
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(args.model, dtype=torch.float32).to(device)
    num_layers = model.config.num_hidden_layers
    layer_index = num_layers - 1
    hidden_size = model.config.hidden_size
    if meta is None:
        meta = {
            "format": "aideal-cached-last-layer-v1",
            "model": args.model,
            "layer_index": layer_index,
            "hidden_size": hidden_size,
            "num_hidden_layers": num_layers,
            "dtype": "float32",
            "created_unix": int(time.time()),
            "build_sha256": dict(hashes),
        }
        cache_dir.mkdir(parents=True, exist_ok=True)
        (cache_dir / CACHE_META).write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    else:
        meta.setdefault("build_sha256", {}).update(hashes)

    truncate_before_last(model, num_layers)
    rows_by_split = {split: read_rows(build, split) for split in splits}
    # preset -> [(split, row)] still needing a suffix cache; one prefix forward per preset serves all splits
    pending = {}
    all_presets = []
    for split in splits:
        for row in rows_by_split[split]:
            preset = row["preset"]
            if preset not in all_presets:
                all_presets.append(preset)
            if not suffix_file(cache_dir, split, row["id"]).exists():
                pending.setdefault(preset, []).append((split, row))
    started = time.time()
    totals = {"prefix_tokens": 0, "suffix_tokens": 0, "row_files": 0, "prefix_runs": 0}
    for preset in all_presets:
        todo = pending.get(preset, [])
        if not todo:
            print(f"cache {preset}: all requested rows already cached", flush=True)
            continue
        first_split, first_row = todo[0]
        prefix_ids = split_row(tokenizer, first_row)[0]
        t_prefix = time.time()
        with torch.no_grad():
            out = model.model(input_ids=torch.tensor([prefix_ids], device=device), use_cache=True)
            prefix_hidden = out.last_hidden_state.detach().to("cpu", torch.float32).clone()
            prefix_cache = out.cache
        pfile = prefix_file(cache_dir, preset)
        if not pfile.exists():
            atomic_save(prefix_hidden, pfile)
            print(f"prefix {preset}: len={len(prefix_ids)} {time.time() - t_prefix:.1f}s", flush=True)
            totals["prefix_runs"] += 1
        per_split = {}
        t0 = time.time()
        for split, row in todo:
            pids, sids, labels = split_row(tokenizer, row)
            if pids != prefix_ids:
                raise RuntimeError(f"{row['id']}: prefix differs inside preset {preset}")
            with torch.no_grad():
                out = model.model(
                    input_ids=torch.tensor([sids], device=device), cache=prefix_cache, use_cache=True)
                suffix_hidden = out.last_hidden_state[0].detach().to("cpu", torch.float32).clone()
                prefix_cache.crop(-len(sids))
            if prefix_cache.get_seq_length() != len(prefix_ids):
                raise RuntimeError(f"{row['id']}: prefix cache length changed after crop")
            atomic_save({"hidden": suffix_hidden, "labels": torch.tensor(labels, dtype=torch.long)},
                        suffix_file(cache_dir, split, row["id"]))
            st = per_split.setdefault(split, [0, 0])
            st[0] += 1
            st[1] += len(sids)
            totals["suffix_tokens"] += len(sids)
            totals["row_files"] += 1
            totals["prefix_tokens"] += len(prefix_ids)
        dt = time.time() - t0
        desc = " ".join(f"{split}:rows={n},tokens={tok}" for split, (n, tok) in per_split.items())
        print(f"suffix {preset}: {desc} {dt:.1f}s ({sum(v[1] for v in per_split.values()) / max(dt, 1e-9):.2f} tok/s)",
              flush=True)
        del prefix_cache
    meta["last_cache_seconds"] = round(time.time() - started, 1)
    meta.setdefault("counts", {})
    for split in splits:
        meta["counts"][split] = len(rows_by_split[split])
    (cache_dir / CACHE_META).write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print("cache done:", json.dumps(totals), "elapsed_s", round(time.time() - started, 1), flush=True)


def ensure_cache(cache_dir, build_dir, splits=("train", "dev", "test")):
    cache_dir = Path(cache_dir)
    for split in splits:
        for row in read_rows(build_dir, split):
            if not suffix_file(cache_dir, split, row["id"]).exists():
                raise SystemExit(
                    f"Missing cached suffix {suffix_file(cache_dir, split, row['id'])}. "
                    "Run --stage cache first.")
    for preset in ("overall", "general", "coding-assistant", "customer-support", "analyst", "business"):
        if not prefix_file(cache_dir, preset).exists() and any(
                r["preset"] == preset for s in splits for r in read_rows(build_dir, s)):
            raise SystemExit(f"Missing cached prefix {prefix_file(cache_dir, preset)}. Run --stage cache first.")


def load_prefix_cache(cache_dir, presets):
    import torch
    return {p: torch.load(prefix_file(cache_dir, p), map_location="cpu", weights_only=True) for p in presets}


def load_suffix_cache(cache_dir, split, rows):
    import torch
    out = {}
    for row in rows:
        item = torch.load(suffix_file(cache_dir, split, row["id"]), map_location="cpu", weights_only=True)
        out[row["id"]] = {"hidden": item["hidden"].unsqueeze(0), "labels": item["labels"]}
    return out


# ---------------------------------------------------------------------------
# Preference pairs (DPO on the same cached last-layer representation)
# ---------------------------------------------------------------------------

def preference_system(build_dir, preset):
    """Return the compiled system prompt for a preset from the built dataset."""
    for split in ("train", "dev", "test"):
        path = Path(build_dir) / f"{split}.jsonl"
        if not path.exists():
            continue
        for row in T.read_jsonl(path):
            if row["preset"] == preset:
                if not row.get("system"):
                    raise RuntimeError(f"{row['id']}: empty compiled system prompt")
                return row["system"]
    raise SystemExit(f"No compiled build row with preset {preset!r} in {build_dir}")


def split_preference(tokenizer, system, pair, side):
    """Prefix/suffix ids and labels for one side (chosen or rejected) of a pair."""
    if side not in ("chosen", "rejected"):
        raise ValueError(side)
    text = pair.get(side)
    if not isinstance(text, str) or not text:
        raise SystemExit(f"{pair.get('id')}: empty {side} response")
    row = {
        "id": f"{pair['id']}/{side}",
        "preset": pair["preset"],
        "system": system,
        "messages": list(pair["messages"]) + [{"role": "assistant", "content": text}],
    }
    return split_row(tokenizer, row)


def pref_side_file(pref_cache, pair_id, side):
    return Path(pref_cache) / "pairs" / safe_name(pair_id) / f"{side}.pt"


def ensure_preference_cache(args, tokenizer, base, pairs, build, cache_dir, pref_cache,
                            layer_index, device):
    """Cache layer-input hidden states for chosen and rejected suffixes.

    Uses frozen layers 0..26 of the base model with a prefix KV cache; the
    prefix hidden state must match the prefix file written by --stage cache.
    """
    import torch
    pref_cache = Path(pref_cache)
    pairs_sha = file_sha256(args.pairs)
    hashes = build_hashes(build, ("train", "dev", "test"))
    meta_path = pref_cache / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else None
    expected = {
        "format": "aideal-pref-pairs-v1",
        "model": args.model,
        "layer_index": layer_index,
        "hidden_size": base.config.hidden_size,
        "pairs_sha256": pairs_sha,
    }
    if meta is not None:
        for key, value in expected.items():
            if meta.get(key) != value:
                raise SystemExit(
                    f"Preference cache mismatch for {key}: cache has {meta.get(key)!r}, "
                    f"need {value!r}. Use a new --pref-cache or delete the old one.")
        cached_build = meta.get("build_sha256") or {}
        for split, digest in hashes.items():
            if cached_build.get(split) != digest:
                raise SystemExit(
                    f"Preference cache is stale for {split}.jsonl (compiled system prompt changed); "
                    "use a new --pref-cache or delete the old one.")
    pending = [(pair, side) for pair in pairs for side in ("chosen", "rejected")
               if not pref_side_file(pref_cache, pair["id"], side).exists()]
    if not pending and meta is not None:
        print(f"preference cache: {2 * len(pairs)} sides already cached", flush=True)
        return
    systems = {}
    for pair in pairs:
        preset = pair["preset"]
        if preset not in systems:
            systems[preset] = preference_system(build, preset)
    outer = base.model
    full_layers, full_norm = outer.layers, outer.norm
    outer.layers = type(full_layers)(list(full_layers)[:layer_index])
    outer.norm = torch.nn.Identity()
    base.eval()
    started = time.time()
    totals = {"pair_sides": 0, "suffix_tokens": 0, "prefix_runs": 0}
    try:
        with torch.no_grad():
            by_preset = {}
            for pair, side in pending:
                by_preset.setdefault(pair["preset"], []).append((pair, side))
            for preset in sorted(by_preset):
                first_pair, first_side = by_preset[preset][0]
                pids, _, _ = split_preference(tokenizer, systems[preset], first_pair, first_side)
                out = outer(input_ids=torch.tensor([pids], device=device), use_cache=True)
                prefix_hidden = out.last_hidden_state.detach().to("cpu", torch.float32).clone()
                prefix_state = out.cache
                saved = torch.load(prefix_file(cache_dir, preset), map_location="cpu", weights_only=True)
                if tuple(saved.shape) != tuple(prefix_hidden.shape):
                    raise RuntimeError(f"prefix {preset}: cached shape does not match recomputed shape")
                diff = float((saved - prefix_hidden).abs().max().item())
                if diff > 1e-4:
                    raise RuntimeError(
                        f"prefix {preset}: recomputed hidden state differs from cache by {diff:.3g}; "
                        "the compiled system prompt changed or the model/cache do not match")
                totals["prefix_runs"] += 1
                for pair, side in by_preset[preset]:
                    spids, sids, labels = split_preference(tokenizer, systems[preset], pair, side)
                    if spids != pids:
                        raise RuntimeError(f"{pair['id']}/{side}: prefix differs inside preset {preset}")
                    out = outer(input_ids=torch.tensor([sids], device=device),
                                cache=prefix_state, use_cache=True)
                    suffix_hidden = out.last_hidden_state[0].detach().to("cpu", torch.float32).clone()
                    prefix_state.crop(-len(sids))
                    if prefix_state.get_seq_length() != len(pids):
                        raise RuntimeError(f"{pair['id']}/{side}: prefix cache length changed after crop")
                    atomic_save(
                        {"hidden": suffix_hidden, "labels": torch.tensor(labels, dtype=torch.long)},
                        pref_side_file(pref_cache, pair["id"], side))
                    totals["pair_sides"] += 1
                    totals["suffix_tokens"] += len(sids)
                del prefix_state
    finally:
        outer.layers, outer.norm = full_layers, full_norm
    if meta is None:
        meta = dict(expected)
        meta["created_unix"] = int(time.time())
    meta["build_sha256"] = hashes
    meta["pairs_file"] = str(args.pairs)
    meta["counts"] = {"pairs": len(pairs), "pair_sides": 2 * len(pairs)}
    meta["last_new_pair_sides"] = totals["pair_sides"]
    meta["last_new_suffix_tokens"] = totals["suffix_tokens"]
    meta["last_seconds"] = round(time.time() - started, 1)
    pref_cache.mkdir(parents=True, exist_ok=True)
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print("preference cache done:", json.dumps(totals), "elapsed_s", meta["last_seconds"], flush=True)


def load_preference_cache(pref_cache, pairs):
    import torch
    out = {}
    for pair in pairs:
        for side in ("chosen", "rejected"):
            item = torch.load(pref_side_file(pref_cache, pair["id"], side),
                              map_location="cpu", weights_only=True)
            out[(pair["id"], side)] = {"hidden": item["hidden"].unsqueeze(0), "labels": item["labels"]}
    return out


def policy_pair_logprobs(model, pair, prefix_cache, pref_suffix, layer_index, device):
    chosen = pref_suffix[(pair["id"], "chosen")]
    rejected = pref_suffix[(pair["id"], "rejected")]
    prefix = prefix_cache[pair["preset"]]
    logp_chosen = cached_layer_logprob(
        model, prefix, chosen["hidden"], chosen["labels"], layer_index, device)
    logp_rejected = cached_layer_logprob(
        model, prefix, rejected["hidden"], rejected["labels"], layer_index, device)
    return logp_chosen, logp_rejected


def evaluate_dpo(model, pairs, prefix_cache, pref_suffix, ref_logp, beta, layer_index, device):
    """Dev/train diagnostics for DPO: loss, accuracy and mean margins (no grad)."""
    import torch
    was_training = model.training
    model.eval()
    with torch.no_grad():
        losses, margins, raw_margins, chosen_logps, rejected_logps = [], [], [], [], []
        for pair in pairs:
            logp_c, logp_r = policy_pair_logprobs(
                model, pair, prefix_cache, pref_suffix, layer_index, device)
            lc, lr = float(logp_c.item()), float(logp_r.item())
            rc, rr = ref_logp[pair["id"]]
            margin = (lc - rc) - (lr - rr)
            losses.append(float(-torch.nn.functional.logsigmoid(torch.tensor(beta * margin)).item()))
            margins.append(margin)
            raw_margins.append(lc - lr)
            chosen_logps.append(lc)
            rejected_logps.append(lr)
    if was_training:
        model.train()
    n = max(len(pairs), 1)
    return {
        "pairs": len(pairs),
        "dpo_loss": round(sum(losses) / n, 6),
        "reward_accuracy": round(sum(1 for m in margins if m > 0) / n, 4),
        "plain_accuracy": round(sum(1 for m in raw_margins if m > 0) / n, 4),
        "mean_margin": round(sum(margins) / n, 6),
        "mean_raw_margin": round(sum(raw_margins) / n, 6),
        "mean_chosen_logp": round(sum(chosen_logps) / n, 6),
        "mean_rejected_logp": round(sum(rejected_logps) / n, 6),
    }


# ---------------------------------------------------------------------------
# Training
# ---------------------------------------------------------------------------

def build_peft_model(model_name, args, device):
    import torch
    from transformers import AutoModelForCausalLM
    from peft import LoraConfig, get_peft_model
    base = AutoModelForCausalLM.from_pretrained(model_name, dtype=torch.float32).to(device)
    base.config.use_cache = False
    num_layers = base.config.num_hidden_layers
    layer_index = num_layers - 1
    lora = LoraConfig(
        r=args.rank, lora_alpha=args.alpha, lora_dropout=args.dropout, bias="none",
        task_type="CAUSAL_LM", target_modules=TARGET_MODULES,
        layers_to_transform=[layer_index],
    )
    model = get_peft_model(base, lora)
    return model, layer_index


def train(args):
    import torch
    from transformers import AutoTokenizer

    device = assign_device(args.device)
    if args.threads > 0:
        torch.set_num_threads(args.threads)
    random.seed(args.seed)
    torch.manual_seed(args.seed)
    build = Path(args.build_dir)
    cache_dir = Path(args.cache_dir)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    train_rows = read_rows(build, "train")
    dev_rows = read_rows(build, "dev")
    test_rows = read_rows(build, "test")
    hashes = build_hashes(build, ("train", "dev", "test"))
    meta = read_meta(cache_dir)
    if meta is None:
        raise SystemExit(f"Missing cache metadata in {cache_dir}. Run --stage cache first.")
    ensure_cache(cache_dir, build, ("train", "dev", "test"))

    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    model, layer_index = build_peft_model(args.model, args, device)
    check_meta(meta, args.model, layer_index, model.config.hidden_size, hashes)
    trainable_params = [p for p in model.parameters() if p.requires_grad]
    trainable = sum(p.numel() for p in trainable_params)
    presets = sorted({r["preset"] for r in train_rows + dev_rows + test_rows})
    prefix_cache = load_prefix_cache(cache_dir, presets)
    suffix_train = load_suffix_cache(cache_dir, "train", train_rows)
    suffix_dev = load_suffix_cache(cache_dir, "dev", dev_rows)
    suffix_test = load_suffix_cache(cache_dir, "test", test_rows)
    print(f"device={device.type} layer_index={layer_index} train={len(train_rows)} dev={len(dev_rows)} "
          f"test={len(test_rows)} trainable_params={trainable}", flush=True)

    started = time.time()
    base_dev_nll, dev_tokens = evaluate_nll(
        model, dev_rows, prefix_cache, suffix_dev, layer_index, device, disable_adapter=True)
    print(f"base_dev_nll={base_dev_nll:.6f} tokens={dev_tokens}", flush=True)

    optimizer = torch.optim.AdamW(trainable_params, lr=args.lr)
    steps_per_epoch = math.ceil(len(train_rows) / args.accum)
    total_steps = max(1, args.epochs * steps_per_epoch)
    warmup = max(1, int(0.06 * total_steps))

    def lr_at(step):
        if step < warmup:
            return args.lr * (step + 1) / warmup
        progress = (step - warmup) / max(1, total_steps - warmup)
        return args.lr * max(0.1, 0.5 * (1 + math.cos(math.pi * progress)))

    best_dev, best_step, best_state, stale, step = float("inf"), 0, None, 0, 0
    history, stop = [], False
    for epoch in range(1, args.epochs + 1):
        model.train()
        order = list(range(len(train_rows)))
        random.shuffle(order)
        optimizer.zero_grad()
        window_losses = []
        for pos, idx in enumerate(order):
            row = train_rows[idx]
            labels = suffix_train[row["id"]]["labels"]
            loss = cached_layer_nll(
                model, prefix_cache[row["preset"]], suffix_train[row["id"]]["hidden"],
                labels, layer_index, device)
            (loss / args.accum).backward()
            window_losses.append(float(loss.item()))
            if (pos + 1) % args.accum == 0 or pos == len(order) - 1:
                grad_norm = float(torch.nn.utils.clip_grad_norm_(trainable_params, 1.0).item())
                for group in optimizer.param_groups:
                    group["lr"] = lr_at(step)
                optimizer.step()
                optimizer.zero_grad()
                step += 1
                if step % args.eval_every == 0 or step == total_steps:
                    dev, _ = evaluate_nll(model, dev_rows, prefix_cache, suffix_dev, layer_index, device)
                    entry = {
                        "step": step, "epoch": epoch,
                        "train_loss": round(sum(window_losses) / len(window_losses), 5),
                        "dev_nll": round(dev, 6), "lr": round(lr_at(step), 8),
                        "grad_norm": round(grad_norm, 4), "elapsed_seconds": round(time.time() - started, 1),
                    }
                    history.append(entry)
                    print(json.dumps(entry), flush=True)
                    improved = dev < best_dev - 1e-4
                    if improved:
                        best_dev, best_step, stale = dev, step, 0
                        best_state = {name: p.detach().cpu().clone() for name, p in model.named_parameters()
                                      if p.requires_grad}
                        model.save_pretrained(out)
                        tokenizer.save_pretrained(out)
                        print(f"  saved best step={step} dev_nll={dev:.6f}", flush=True)
                    else:
                        stale += 1
                    window_losses = []
                    if stale >= args.patience:
                        stop = True
                        break
                    model.train()
            if stop:
                break
        if stop:
            break

    if best_state is not None:
        with torch.no_grad():
            for name, p in model.named_parameters():
                if name in best_state:
                    p.copy_(best_state[name].to(p.device))
    tokenizer.save_pretrained(out)
    model.eval()

    # Final evaluation: base vs best adapter on dev and test. Test was not used for selection.
    adapted_dev_nll, _ = evaluate_nll(model, dev_rows, prefix_cache, suffix_dev, layer_index, device)
    base_test_nll, test_tokens = evaluate_nll(
        model, test_rows, prefix_cache, suffix_test, layer_index, device, disable_adapter=True)
    adapted_test_nll, _ = evaluate_nll(model, test_rows, prefix_cache, suffix_test, layer_index, device)
    all_rows = train_rows + dev_rows + test_rows
    drafted_rows = sum(1 for r in all_rows if (r.get("meta") or {}).get("source") == "drafted")
    report = {
        "method": "cached-last-layer-lora",
        "description": "Exact LoRA on the last decoder layer only; layers 0..26 frozen with precomputed activations.",
        "base_model": args.model,
        "adapter": str(out),
        "system_context": "compiled preset prompt + world-context.cjs simulation facts + JSON.stringify(evals/world.json)",
        "build_sha256": hashes,
        "layer_index": layer_index,
        "num_hidden_layers": layer_index + 1,
        "lora": {
            "r": args.rank, "alpha": args.alpha, "dropout": args.dropout,
            "target_modules": TARGET_MODULES, "layers_to_transform": [layer_index],
        },
        "seed": args.seed,
        "epochs_planned": args.epochs,
        "optimizer_steps": step,
        "optimizer_steps_planned": total_steps,
        "accum": args.accum,
        "lr": args.lr,
        "train_rows": len(train_rows),
        "dev_rows": len(dev_rows),
        "test_rows": len(test_rows),
        "drafted_rows": drafted_rows,
        "drafted_fraction": f"{drafted_rows}/{len(all_rows)}",
        "trainable_params": trainable,
        "base_dev_nll": round(base_dev_nll, 6),
        "best_dev_nll": round(best_dev, 6),
        "adapted_dev_nll": round(adapted_dev_nll, 6),
        "base_test_nll": round(base_test_nll, 6),
        "adapted_test_nll": round(adapted_test_nll, 6),
        "dev_delta": round(best_dev - base_dev_nll, 6),
        "test_delta": round(adapted_test_nll - base_test_nll, 6),
        "dev_tokens": dev_tokens,
        "test_tokens": test_tokens,
        "best_step": best_step,
        "test_used_for_selection": False,
        "elapsed_seconds": round(time.time() - started, 1),
        "history": history,
        "note": ("Last-layer-only LoRA, not the full 28-layer recipe in train.py. "
                 "NLL is mean negative log-likelihood per labelled assistant token on the compiled rows. "
                 f"Data provenance: {drafted_rows}/{len(all_rows)} rows are AI-drafted and not human-reviewed."),
    }
    (out / "training_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("training done:", json.dumps({k: report[k] for k in (
        "best_step", "base_dev_nll", "best_dev_nll", "base_test_nll", "adapted_test_nll",
        "trainable_params", "optimizer_steps", "elapsed_seconds")}), flush=True)


# ---------------------------------------------------------------------------
# DPO on cached last-layer hidden states
# ---------------------------------------------------------------------------

def dpo(args):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from peft import PeftModel

    device = assign_device(args.device)
    if args.threads > 0:
        torch.set_num_threads(args.threads)
    random.seed(args.seed)
    torch.manual_seed(args.seed)
    build = Path(args.build_dir)
    cache_dir = Path(args.cache_dir)
    pref_cache = Path(args.pref_cache)
    out = Path(args.out)
    adapter_dir = Path(args.adapter)
    if out.resolve() == adapter_dir.resolve():
        raise SystemExit("--out must differ from --adapter; keep the SFT adapter unchanged")
    if not (adapter_dir / "adapter_config.json").exists():
        raise SystemExit(f"Missing SFT adapter at {adapter_dir}")
    pairs_path = Path(args.pairs)
    if not pairs_path.exists():
        raise SystemExit(f"Missing preference pairs file {pairs_path}")
    pairs = T.read_jsonl(pairs_path)
    if not pairs:
        raise SystemExit(f"No preference pairs in {pairs_path}")
    seen = set()
    for pair in pairs:
        pid = pair.get("id")
        if not pid or pid in seen:
            raise SystemExit(f"Preference pair id missing or duplicated: {pid!r}")
        seen.add(pid)
        if (pair.get("meta") or {}).get("split") not in ("train", "dev"):
            raise SystemExit(f"{pid}: meta.split must be train or dev")
        if not isinstance(pair.get("messages"), list) or not pair["messages"]:
            raise SystemExit(f"{pid}: messages missing")
        if not isinstance(pair.get("chosen"), str) or not isinstance(pair.get("rejected"), str):
            raise SystemExit(f"{pid}: chosen and rejected must be strings")
    train_pairs = [p for p in pairs if p["meta"]["split"] == "train"]
    dev_pairs = [p for p in pairs if p["meta"]["split"] == "dev"]
    if not train_pairs or not dev_pairs:
        raise SystemExit("Preference pairs need both train and dev rows")
    hashes = build_hashes(build, ("train", "dev", "test"))
    meta = read_meta(cache_dir)
    if meta is None:
        raise SystemExit(f"Missing cache metadata in {cache_dir}. Run --stage cache first.")

    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    base = AutoModelForCausalLM.from_pretrained(args.model, dtype=torch.float32).to(device)
    base.config.use_cache = False
    layer_index = base.config.num_hidden_layers - 1
    check_meta(meta, args.model, layer_index, base.config.hidden_size, hashes)

    ensure_preference_cache(args, tokenizer, base, pairs, build, cache_dir, pref_cache,
                            layer_index, device)

    model = PeftModel.from_pretrained(base, str(adapter_dir), is_trainable=True)
    peft_cfg = model.peft_config["default"]
    l2t = getattr(peft_cfg, "layers_to_transform", None)
    if l2t is not None and list(l2t) != [layer_index]:
        raise SystemExit(f"Adapter {adapter_dir} transforms layers {l2t}, expected only [{layer_index}]")
    trainable_params = [p for p in model.parameters() if p.requires_grad]
    trainable = sum(p.numel() for p in trainable_params)
    if trainable == 0:
        raise SystemExit(f"Adapter {adapter_dir} has no trainable parameters")
    presets = sorted({p["preset"] for p in pairs})
    for preset in presets:
        if not prefix_file(cache_dir, preset).exists():
            raise SystemExit(f"Missing cached prefix {prefix_file(cache_dir, preset)}. Run --stage cache first.")
    prefix_cache = load_prefix_cache(cache_dir, presets)
    pref_suffix = load_preference_cache(pref_cache, pairs)
    pairs_sha = file_sha256(pairs_path)
    print(f"device={device.type} layer_index={layer_index} train_pairs={len(train_pairs)} "
          f"dev_pairs={len(dev_pairs)} trainable_params={trainable} beta={args.beta}", flush=True)

    started = time.time()
    ref_logp = {}
    model.eval()
    with torch.no_grad():
        for pair in pairs:
            logp_c, logp_r = policy_pair_logprobs(
                model, pair, prefix_cache, pref_suffix, layer_index, device)
            ref_logp[pair["id"]] = (float(logp_c.item()), float(logp_r.item()))
    baseline_train = evaluate_dpo(
        model, train_pairs, prefix_cache, pref_suffix, ref_logp, args.beta, layer_index, device)
    baseline_dev = evaluate_dpo(
        model, dev_pairs, prefix_cache, pref_suffix, ref_logp, args.beta, layer_index, device)
    print("baseline train:", json.dumps(baseline_train), flush=True)
    print("baseline dev:", json.dumps(baseline_dev), flush=True)

    optimizer = torch.optim.AdamW(trainable_params, lr=args.dpo_lr, weight_decay=0.0)
    steps_per_epoch = math.ceil(len(train_pairs) / args.dpo_accum)
    total_steps = max(1, args.dpo_epochs * steps_per_epoch)
    warmup = max(1, total_steps // 5)

    def lr_at(step):
        if step < warmup:
            return args.dpo_lr * (step + 1) / warmup
        progress = (step - warmup) / max(1, total_steps - warmup)
        return args.dpo_lr * max(0.1, 0.5 * (1 + math.cos(math.pi * progress)))

    out.mkdir(parents=True, exist_ok=True)
    # Seed the selection with the untouched SFT policy (step 0) so the output is
    # always a valid adapter and "no step improved on the baseline" is reported
    # honestly instead of leaving an empty directory.
    best_dev_loss, best_step, stale, step = baseline_dev["dpo_loss"], 0, 0, 0
    best_state = {name: p.detach().cpu().clone() for name, p in model.named_parameters()
                  if p.requires_grad}
    model.save_pretrained(out)
    tokenizer.save_pretrained(out)
    print(f"  saved baseline DPO step=0 dev_dpo_loss={best_dev_loss:.6f}", flush=True)
    history, stop = [], False
    for epoch in range(1, args.dpo_epochs + 1):
        model.train()
        order = list(range(len(train_pairs)))
        random.shuffle(order)
        optimizer.zero_grad()
        window_losses = []
        for pos, idx in enumerate(order):
            pair = train_pairs[idx]
            logp_c, logp_r = policy_pair_logprobs(
                model, pair, prefix_cache, pref_suffix, layer_index, device)
            rc, rr = ref_logp[pair["id"]]
            margin = (logp_c - rc) - (logp_r - rr)
            loss = -torch.nn.functional.logsigmoid(args.beta * margin)
            (loss / args.dpo_accum).backward()
            window_losses.append(float(loss.item()))
            if (pos + 1) % args.dpo_accum == 0 or pos == len(order) - 1:
                grad_norm = float(torch.nn.utils.clip_grad_norm_(trainable_params, 1.0).item())
                for group in optimizer.param_groups:
                    group["lr"] = lr_at(step)
                optimizer.step()
                optimizer.zero_grad()
                step += 1
                if step % args.dpo_eval_every == 0 or step == total_steps:
                    dev = evaluate_dpo(
                        model, dev_pairs, prefix_cache, pref_suffix, ref_logp,
                        args.beta, layer_index, device)
                    train_eval = evaluate_dpo(
                        model, train_pairs, prefix_cache, pref_suffix, ref_logp,
                        args.beta, layer_index, device)
                    entry = {
                        "step": step, "epoch": epoch,
                        "train_loss": round(sum(window_losses) / len(window_losses), 6),
                        "train_dpo_loss": train_eval["dpo_loss"],
                        "train_reward_accuracy": train_eval["reward_accuracy"],
                        "dev_dpo_loss": dev["dpo_loss"],
                        "dev_reward_accuracy": dev["reward_accuracy"],
                        "dev_plain_accuracy": dev["plain_accuracy"],
                        "dev_mean_margin": dev["mean_margin"],
                        "lr": round(lr_at(step), 8),
                        "grad_norm": round(grad_norm, 4),
                        "elapsed_seconds": round(time.time() - started, 1),
                    }
                    history.append(entry)
                    print(json.dumps(entry), flush=True)
                    improved = dev["dpo_loss"] < best_dev_loss - 1e-4
                    if improved:
                        best_dev_loss, best_step, stale = dev["dpo_loss"], step, 0
                        best_state = {name: p.detach().cpu().clone() for name, p in model.named_parameters()
                                      if p.requires_grad}
                        model.save_pretrained(out)
                        tokenizer.save_pretrained(out)
                        print(f"  saved best DPO step={step} dev_dpo_loss={dev['dpo_loss']:.6f} "
                              f"dev_reward_accuracy={dev['reward_accuracy']:.3f}", flush=True)
                    else:
                        stale += 1
                    window_losses = []
                    if stale >= args.dpo_patience:
                        stop = True
                        break
                    model.train()
            if stop:
                break
        if stop:
            break

    if best_state is not None:
        with torch.no_grad():
            for name, p in model.named_parameters():
                if name in best_state:
                    p.copy_(best_state[name].to(p.device))
    tokenizer.save_pretrained(out)
    model.eval()
    final_train = evaluate_dpo(
        model, train_pairs, prefix_cache, pref_suffix, ref_logp, args.beta, layer_index, device)
    final_dev = evaluate_dpo(
        model, dev_pairs, prefix_cache, pref_suffix, ref_logp, args.beta, layer_index, device)
    dev_details = []
    with torch.no_grad():
        for pair in dev_pairs:
            logp_c, logp_r = policy_pair_logprobs(
                model, pair, prefix_cache, pref_suffix, layer_index, device)
            lc, lr = float(logp_c.item()), float(logp_r.item())
            rc, rr = ref_logp[pair["id"]]
            margin = (lc - rc) - (lr - rr)
            dev_details.append({
                "id": pair["id"], "note": (pair.get("meta") or {}).get("note", ""),
                "chosen_logp": round(lc, 4), "rejected_logp": round(lr, 4),
                "ref_chosen_logp": round(rc, 4), "ref_rejected_logp": round(rr, 4),
                "margin": round(margin, 4), "margin_positive": margin > 0,
                "plain_chosen_preferred": lc > lr,
            })
    drafted_pairs = sum(1 for p in pairs if (p.get("meta") or {}).get("source") == "drafted")
    report = {
        "method": "cached-last-layer-lora-dpo",
        "description": "DPO on cached last-layer hidden states; exact LoRA on the last decoder layer only, layers 0..26 frozen.",
        "base_model": args.model,
        "sft_adapter": str(adapter_dir),
        "adapter": str(out),
        "pairs_file": str(pairs_path),
        "pairs_sha256": pairs_sha,
        "build_sha256": hashes,
        "layer_index": layer_index,
        "num_hidden_layers": layer_index + 1,
        "beta": args.beta,
        "dpo_lr": args.dpo_lr,
        "dpo_epochs": args.dpo_epochs,
        "optimizer_steps": step,
        "optimizer_steps_planned": total_steps,
        "accum": args.dpo_accum,
        "seed": args.seed,
        "train_pairs": len(train_pairs),
        "dev_pairs": len(dev_pairs),
        "trainable_params": trainable,
        "reference": "SFT adapter frozen at the start of DPO; reference log-probabilities precomputed before any update",
        "prompt_context": "compiled preset system prompt from the build, pair user message, chosen/rejected assistant response",
        "baseline_train": baseline_train,
        "baseline_dev": baseline_dev,
        "best_step": best_step,
        "best_dev_dpo_loss": round(best_dev_loss, 6) if best_state is not None else None,
        "improved_over_baseline": best_step > 0,
        "final_train": final_train,
        "final_dev": final_dev,
        "dev_details": dev_details,
        "history": history,
        "drafted_pairs": drafted_pairs,
        "drafted_fraction": f"{drafted_pairs}/{len(pairs)}",
        "elapsed_seconds": round(time.time() - started, 1),
        "note": ("DPO experiment on the same last-layer-only cached representation; not the full 28-layer recipe and not "
                 "KTO/GRPO/RLHF. Preference pairs and reference are AI-drafted and not human-reviewed; some pair prompts "
                 "repeat the visible fixed-check questions, so fixed-check results after DPO are in-sample for those "
                 "prompts and are not held-out evidence."),
    }
    (out / "dpo_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("dpo done:", json.dumps({k: report[k] for k in (
        "best_step", "baseline_dev", "final_dev", "final_train", "optimizer_steps", "elapsed_seconds")}), flush=True)


# ---------------------------------------------------------------------------
# Cheap exactness self-test on a tiny random model
# ---------------------------------------------------------------------------

def self_test(args):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, Qwen3Config
    from peft import LoraConfig, get_peft_model

    random.seed(0)
    torch.manual_seed(0)
    torch.set_num_threads(max(1, args.threads))
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    rows = read_rows(args.build_dir, "train")
    # Pick a short row from two presets to exercise different prefix lengths.
    rows = [next(r for r in rows if r["preset"] == "overall"),
            next(r for r in rows if r["preset"] == "coding-assistant")]
    num_layers = 4
    config = Qwen3Config(
        vocab_size=len(tokenizer), hidden_size=64, intermediate_size=128,
        num_hidden_layers=num_layers, num_attention_heads=4, num_key_value_heads=2,
        head_dim=16, max_position_embeddings=4096, tie_word_embeddings=True,
        bos_token_id=tokenizer.bos_token_id, eos_token_id=tokenizer.eos_token_id,
        pad_token_id=tokenizer.pad_token_id or tokenizer.eos_token_id,
        attention_dropout=0.0,
    )
    base = AutoModelForCausalLM.from_config(config)
    base.config.use_cache = False
    cache_base = copy.deepcopy(base)
    mini = capture_mini_cache(cache_base, tokenizer, rows, num_layers, torch.device("cpu"))
    # A tiny preference pair to verify cached log-probabilities and DPO gradients.
    pref_system = "You are a concise assistant."
    pref_pair = {
        "id": "self-test-pair",
        "preset": "self-test",
        "messages": [{"role": "user", "content": "Which policy should the village use?"}],
        "chosen": "Use the shared buffer and check the numbers first.",
        "rejected": "Ignore the drought and do nothing at all.",
    }
    pref_prefix_ids, pref_suffix_ids, pref_labels = {}, {}, {}
    for side in ("chosen", "rejected"):
        pids, sids, labels = split_preference(tokenizer, pref_system, pref_pair, side)
        pref_prefix_ids[side], pref_suffix_ids[side], pref_labels[side] = pids, sids, labels
    if pref_prefix_ids["chosen"] != pref_prefix_ids["rejected"]:
        raise RuntimeError("self-test preference sides disagree on prefix")
    pref_cache_base = truncate_before_last(copy.deepcopy(base), num_layers)
    pref_mini = {}
    with torch.no_grad():
        pids = pref_prefix_ids["chosen"]
        o = pref_cache_base.model(input_ids=torch.tensor([pids]), use_cache=True)
        pref_prefix_hidden = o.last_hidden_state.detach().clone()
        state = o.cache
        for side in ("chosen", "rejected"):
            sids = pref_suffix_ids[side]
            o2 = pref_cache_base.model(input_ids=torch.tensor([sids]), cache=state, use_cache=True)
            pref_mini[side] = o2.last_hidden_state[0].detach().clone()
            state.crop(-len(sids))
            if state.get_seq_length() != len(pids):
                raise RuntimeError("self-test preference cache length mismatch")
    lora = LoraConfig(
        r=4, lora_alpha=8, lora_dropout=0.0, bias="none", task_type="CAUSAL_LM",
        target_modules=TARGET_MODULES, layers_to_transform=[num_layers - 1],
    )
    model = get_peft_model(base, lora)
    # PEFT initialises lora_B to zero, which would leave lora_A gradients zero and
    # make the gradient comparison vacuous for half the parameters.
    with torch.no_grad():
        for name, p in model.named_parameters():
            if "lora_B" in name:
                p.normal_(0.0, 0.02)
    model.train()
    all_ok = True
    for row in rows:
        prefix_ids, suffix_ids, suffix_labels = split_row(tokenizer, row)
        ids = torch.tensor([prefix_ids + suffix_ids], dtype=torch.long)
        labels = torch.tensor([[-100] * len(prefix_ids) + suffix_labels], dtype=torch.long)
        model.zero_grad(set_to_none=True)
        ref_loss = model(input_ids=ids, labels=labels, use_cache=False).loss
        ref_loss.backward()
        ref_grads = {n: p.grad.detach().clone() for n, p in model.named_parameters() if p.requires_grad}
        prefix_hidden, suffix_hidden = mini[row["id"]]
        model.zero_grad(set_to_none=True)
        cached_loss = cached_layer_nll(
            model, prefix_hidden, suffix_hidden.unsqueeze(0),
            torch.tensor(suffix_labels, dtype=torch.long), num_layers - 1, torch.device("cpu"))
        cached_loss.backward()
        loss_diff = abs(float(ref_loss.item() - cached_loss.item()))
        max_grad_diff = 0.0
        worst_name = ""
        for n, p in model.named_parameters():
            if not p.requires_grad:
                continue
            d = float((p.grad - ref_grads[n]).abs().max().item())
            if d > max_grad_diff:
                max_grad_diff, worst_name = d, n
        print(f"self-test {row['id']}: ref_loss={ref_loss.item():.8f} cached_loss={cached_loss.item():.8f} "
              f"loss_diff={loss_diff:.3e} max_grad_diff={max_grad_diff:.3e} ({worst_name})", flush=True)
        if loss_diff > 1e-5 or max_grad_diff > 1e-4:
            all_ok = False

    device_cpu = torch.device("cpu")
    full_ids, full_labels = {}, {}
    for side in ("chosen", "rejected"):
        full_ids[side] = torch.tensor([pref_prefix_ids[side] + pref_suffix_ids[side]], dtype=torch.long)
        full_labels[side] = torch.tensor(
            [[-100] * len(pref_prefix_ids[side]) + pref_labels[side]], dtype=torch.long)

    def full_logprob(ids, labels):
        out = model(input_ids=ids, use_cache=False)
        logits = out.logits[0, :-1].float()
        targets = labels[0, 1:]
        mask = targets != -100
        logp = torch.log_softmax(logits[mask], dim=-1)
        return logp.gather(-1, targets[mask].unsqueeze(-1)).sum()

    model.eval()
    cached_logps, full_logps, ref_cached_logps, ref_full_logps = {}, {}, {}, {}
    with torch.no_grad():
        for side in ("chosen", "rejected"):
            full_logps[side] = full_logprob(full_ids[side], full_labels[side])
            cached_logps[side] = cached_layer_logprob(
                model, pref_prefix_hidden, pref_mini[side].unsqueeze(0),
                torch.tensor(pref_labels[side], dtype=torch.long), num_layers - 1, device_cpu)
            with model.disable_adapter():
                ref_full_logps[side] = full_logprob(full_ids[side], full_labels[side])
                ref_cached_logps[side] = cached_layer_logprob(
                    model, pref_prefix_hidden, pref_mini[side].unsqueeze(0),
                    torch.tensor(pref_labels[side], dtype=torch.long), num_layers - 1, device_cpu)
    logp_diffs = {}
    for side in ("chosen", "rejected"):
        d = abs(float(full_logps[side].item() - cached_logps[side].item()))
        dr = abs(float(ref_full_logps[side].item() - ref_cached_logps[side].item()))
        logp_diffs[side] = (d, dr)
    print("self-test preference logprob: " + " ".join(
        f"{side}_diff={logp_diffs[side][0]:.3e} ref_diff={logp_diffs[side][1]:.3e}"
        for side in ("chosen", "rejected")), flush=True)
    if any(max(d, dr) > 1e-4 for d, dr in logp_diffs.values()):
        all_ok = False

    beta = 0.1

    def cached_dpo_loss():
        margin = ((cached_layer_logprob(
            model, pref_prefix_hidden, pref_mini["chosen"].unsqueeze(0),
            torch.tensor(pref_labels["chosen"], dtype=torch.long), num_layers - 1, device_cpu)
            - ref_cached_logps["chosen"])
            - (cached_layer_logprob(
                model, pref_prefix_hidden, pref_mini["rejected"].unsqueeze(0),
                torch.tensor(pref_labels["rejected"], dtype=torch.long), num_layers - 1, device_cpu)
               - ref_cached_logps["rejected"]))
        return -torch.nn.functional.logsigmoid(torch.tensor(beta) * margin)

    def full_dpo_loss():
        margin = ((full_logprob(full_ids["chosen"], full_labels["chosen"]) - ref_full_logps["chosen"])
                  - (full_logprob(full_ids["rejected"], full_labels["rejected"]) - ref_full_logps["rejected"]))
        return -torch.nn.functional.logsigmoid(torch.tensor(beta) * margin)

    model.train()
    model.zero_grad(set_to_none=True)
    dpo_cached = cached_dpo_loss()
    dpo_cached.backward()
    dpo_cached_grads = {n: p.grad.detach().clone() for n, p in model.named_parameters() if p.requires_grad}
    model.zero_grad(set_to_none=True)
    dpo_full = full_dpo_loss()
    dpo_full.backward()
    dpo_loss_diff = abs(float(dpo_full.item() - dpo_cached.item()))
    dpo_grad_diff, dpo_worst, nonzero = 0.0, "", 0
    for n, p in model.named_parameters():
        if not p.requires_grad:
            continue
        if float(p.grad.abs().max().item()) > 0:
            nonzero += 1
        d = float((p.grad - dpo_cached_grads[n]).abs().max().item())
        if d > dpo_grad_diff:
            dpo_grad_diff, dpo_worst = d, n
    print(f"self-test dpo: full_loss={dpo_full.item():.8f} cached_loss={dpo_cached.item():.8f} "
          f"loss_diff={dpo_loss_diff:.3e} max_grad_diff={dpo_grad_diff:.3e} ({dpo_worst}) "
          f"nonzero_grad_tensors={nonzero}/{len(dpo_cached_grads)}", flush=True)
    if dpo_loss_diff > 1e-5 or dpo_grad_diff > 1e-4:
        all_ok = False
    if not all_ok:
        raise SystemExit("self-test FAILED: cached last-layer loss/logprob/gradients differ from full forward")
    print("self-test PASSED: cached last-layer loss, preference log-probabilities and DPO gradients "
          "match full-model forward/backward", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=["cache", "train", "all", "self-test", "dpo"], default="all")
    ap.add_argument("--build-dir", default="agent/training/build")
    ap.add_argument("--cache-dir", default="agent/training/cache")
    ap.add_argument("--out", default="agent/training/adapter-layer27")
    ap.add_argument("--model", default="Qwen/Qwen3-0.6B")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--splits", default="train,dev,test", help="for --stage cache")
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--dropout", type=float, default=0.05)
    ap.add_argument("--accum", type=int, default=8)
    ap.add_argument("--eval-every", type=int, default=10)
    ap.add_argument("--patience", type=int, default=3)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--adapter", default="agent/training/adapter-layer27",
                    help="for --stage dpo: SFT adapter to start from (left unchanged)")
    ap.add_argument("--pairs", default="agent/training/preferences/v0-dpo-2026-12-20.jsonl")
    ap.add_argument("--pref-cache", default="agent/training/pref-cache-dpo")
    ap.add_argument("--beta", type=float, default=0.1, help="for --stage dpo: DPO beta")
    ap.add_argument("--dpo-epochs", type=int, default=3)
    ap.add_argument("--dpo-lr", type=float, default=5e-5)
    ap.add_argument("--dpo-accum", type=int, default=4)
    ap.add_argument("--dpo-eval-every", type=int, default=1)
    ap.add_argument("--dpo-patience", type=int, default=3)
    args = ap.parse_args()

    try:
        import torch
        import transformers
        import peft
    except ImportError as err:
        sys.exit(f"Missing training dependency: {err}. Install with: pip install torch transformers peft")

    # CPU matmul through lm_head slowed ~3x on subnormal cross-entropy gradients;
    # flushing subnormals to zero is numerically negligible here and a large speedup.
    if hasattr(torch, "set_flush_denormal"):
        torch.set_flush_denormal(True)

    if args.stage == "self-test":
        self_test(args)
    elif args.stage == "cache":
        precompute(args)
    elif args.stage == "train":
        train(args)
    elif args.stage == "dpo":
        dpo(args)
    else:
        precompute(args)
        train(args)


if __name__ == "__main__":
    main()

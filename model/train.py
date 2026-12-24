#!/usr/bin/env python3
"""Train Aidal's own model from scratch (v0, tiny).

A small subword transformer language model trained only on material this repo
has rights to use (see build-corpus.cjs). This is a seed: it proves the full
own-model pipeline (corpus -> tokenizer -> training -> weights -> generation ->
eval) that scales to adapters/distillation/bigger runs in research/OWN-MODEL.md (PR #19's research, kept as a reference).

  node model/build-corpus.cjs
  python3 model/train.py [--steps 1500] [--out model/build]
"""
import argparse, hashlib, json, math, os, random, re, time
import torch
import torch.nn as nn
import torch.nn.functional as F
import policy_gate
from corpus_split import prepare, tokenizer_metadata, verify_tokenizer, file_sha256

TOKEN = re.compile(r"[A-Za-z]+|[\u0590-\u05FF]+|[0-9]+|[^\sA-Za-z\u0590-\u05FF0-9]")

def tokenize(text):
    return TOKEN.findall(text)

# Architecture adapted from what open models proved works (Llama/Qwen/Gemma family
# papers and code, all permissively licensed): RMSNorm, SwiGLU, rotary position
# embeddings (RoPE), tied input/output embeddings, pre-norm blocks.
class RMSNorm(nn.Module):
    def __init__(self, d):
        super().__init__(); self.w = nn.Parameter(torch.ones(d))
    def forward(self, x):
        return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + 1e-6) * self.w

def rope(x, base=10000.0):
    # x: (batch, heads, seq, head_dim)
    seq, dim = x.size(2), x.size(3)
    freqs = 1.0 / (base ** (torch.arange(0, dim, 2, device=x.device).float() / dim))
    ang = torch.outer(torch.arange(seq, device=x.device).float(), freqs)
    cos, sin = ang.cos()[None, None], ang.sin()[None, None]
    x1, x2 = x[..., 0::2], x[..., 1::2]
    out = torch.empty_like(x)
    out[..., 0::2] = x1 * cos - x2 * sin
    out[..., 1::2] = x1 * sin + x2 * cos
    return out

class Block(nn.Module):
    def __init__(self, d, heads):
        super().__init__()
        self.heads, self.hd = heads, d // heads
        self.n1, self.n2 = RMSNorm(d), RMSNorm(d)
        self.qkv = nn.Linear(d, 3 * d, bias=False)
        self.q_norm, self.k_norm = RMSNorm(self.hd), RMSNorm(self.hd)  # QK-norm
        self.proj = nn.Linear(d, d, bias=False)
        self.gate = nn.Linear(d, d * 3, bias=False)
        self.up = nn.Linear(d, d * 3, bias=False)
        self.down = nn.Linear(d * 3, d, bias=False)
        self.drop = nn.Dropout(0.1)
    def forward(self, x):
        B, T, D = x.shape
        q, k, v = self.qkv(self.n1(x)).chunk(3, dim=-1)
        shape = lambda t: t.view(B, T, self.heads, self.hd).transpose(1, 2)
        q, k, v = rope(self.q_norm(shape(q))), rope(self.k_norm(shape(k))), shape(v)
        att = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + self.proj(att.transpose(1, 2).contiguous().view(B, T, D))
        h = self.n2(x)
        x = x + self.drop(self.down(F.silu(self.gate(h)) * self.up(h)))
        return x

class TinyLM(nn.Module):
    def __init__(self, vocab, d=256, layers=6, heads=8, ctx=128):
        super().__init__()
        self.ctx = ctx
        self.emb = nn.Embedding(vocab, d)
        self.blocks = nn.ModuleList([Block(d, heads) for _ in range(layers)])
        self.norm = RMSNorm(d)
        self.head = nn.Linear(d, vocab, bias=False)
        self.head.weight = self.emb.weight  # tied embeddings, as in Gemma/Qwen small models
        # GPT-style init (nanoGPT, MIT): small normal weights, residual projections
        # scaled down by depth. Default PyTorch init made early loss explode.
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.normal_(m.weight, std=0.02)
            elif isinstance(m, nn.Embedding):
                nn.init.normal_(m.weight, std=0.02)
        for b in self.blocks:
            nn.init.normal_(b.proj.weight, std=0.02 / math.sqrt(2 * layers))
            nn.init.normal_(b.down.weight, std=0.02 / math.sqrt(2 * layers))
    def forward(self, x):
        h = self.emb(x)
        for b in self.blocks: h = b(h)
        return self.head(self.norm(h))

class Muon(torch.optim.Optimizer):
    """Muon (Keller Jordan, MIT): momentum + Newton-Schulz orthogonalization
    for 2D weight matrices. Norms/embeddings stay on AdamW."""
    def __init__(self, params, lr=0.02, momentum=0.95):
        super().__init__(params, dict(lr=lr, momentum=momentum))
    @torch.no_grad()
    def step(self):
        for group in self.param_groups:
            for p in group["params"]:
                if p.grad is None: continue
                st = self.state[p]
                if "buf" not in st: st["buf"] = torch.zeros_like(p)
                buf = st["buf"]; buf.mul_(group["momentum"]).add_(p.grad)
                g = p.grad.add(buf, alpha=group["momentum"])
                X = g.float()
                transposed = X.size(0) > X.size(1)
                if transposed: X = X.T
                X = X / (X.norm() + 1e-7)
                for _ in range(5):
                    A = X @ X.T
                    X = 1.5 * X - 0.5 * (A @ X)
                if transposed: X = X.T
                p.add_(X.to(p.dtype), alpha=-group["lr"] * max(1.0, p.size(0) / p.size(1)) ** 0.5)

def cuda_rng_to_restore(ckpt, device):
    """The CUDA random state to restore on resume, or None when there is none to restore.
    A CUDA checkpoint resumed on CUDA must carry it, or the run would go on from another random stream."""
    if device != "cuda" or ckpt.get("device", "cpu") != "cuda":
        return None
    if ckpt.get("cuda_rng") is None:
        raise ValueError("this CUDA checkpoint has no CUDA random state, so resuming on CUDA would not continue the run")
    return ckpt["cuda_rng"]


def main():
    approval = policy_gate.require_training_approval()  # POLICY.md: no run without the owner's written approval
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=1500, help="additional steps this invocation")
    ap.add_argument("--schedule-steps", type=int, help="total LR schedule length, defaults to first run's --steps. "
                    "For 5000 steps in chunks, start with --schedule-steps 5000 --steps 1000, "
                    "then --resume --steps 1000. LR stays at its floor after the schedule.")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "build"))
    ap.add_argument("--resume", action="store_true", help="restore full training state (weights, optimizers, schedulers, RNG, global step)")
    ap.add_argument("--ctx", type=int, default=256)
    ap.add_argument("--dim", type=int, default=320)
    ap.add_argument("--layers", type=int, default=8)
    ap.add_argument("--vocab-size", type=int, default=6000)
    ap.add_argument("--name", default="aidal")
    ap.add_argument("--run", help="the run's name; it must be the one the approved run file names (POLICY.md)")
    ap.add_argument("--muon", action="store_true", help="Muon for 2D weights, AdamW for the rest")
    ap.add_argument("--corpus", help="structured JSONL corpus (preferred), or legacy corpus.txt")
    ap.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    ap.add_argument("--patience", type=int, default=10,
                    help="scheduled evaluations without val improvement before early stopping; 0 disables")
    ap.add_argument("--lr", type=float, default=1.5e-3)
    ap.add_argument("--finetune-from", default="",
                    help="checkpoint to initialise weights from with a fresh optimizer/schedule (dialogue fine-tune phase)")
    ap.add_argument("--parent-split", help="inherit partitions for a dialogue subset")
    ap.add_argument("--tokenizer-from", default="",
                    help="directory whose tokenizer.model to reuse (must match --finetune-from checkpoint)")
    ap.add_argument("--seed", type=int, default=None,
                    help="random seed of a fresh run (default 7, the seed every earlier run used); recorded in the "
                         "checkpoint, and a resume keeps it. Several seeds measure run-to-run noise")
    ap.add_argument("--min-delta", type=float, default=0.0,
                    help="minimum val improvement that resets early-stopping patience")
    ap.add_argument("--mix", help="the corpus's books/dialogue mix (for example 80/20); it must be the run file's")
    args = ap.parse_args()
    if args.dim < 16 or args.dim % 16 or args.layers < 1:
        ap.error("eight RoPE heads require a positive multiple of 16 for dim and positive layers")
    device = args.device
    if device == "cuda" and not torch.cuda.is_available():
        ap.error("CUDA requested but no GPU available")
    print("Training on", torch.cuda.get_device_name() if device == "cuda" else device, flush=True)
    if args.steps < 1:
        ap.error("--steps must be positive")
    if args.patience < 0 or args.min_delta < 0:
        ap.error("--patience and --min-delta must be non-negative")
    torch.set_num_threads(max(1, os.cpu_count() or 1))
    seed = 7 if args.seed is None else args.seed  # a resume restores the saved random state over this
    random.seed(seed); torch.manual_seed(seed)

    if args.corpus is None:
        build = os.path.join(os.path.dirname(__file__), "build")
        structured = os.path.join(build, "corpus.records.jsonl")
        args.corpus = structured if os.path.exists(structured) else os.path.join(build, "corpus.txt")
    # POLICY.md: only the corpus, tokenizer and parent the owner's run file names, from approved sources
    run = policy_gate.require_approved_data(approval, args.corpus, args.tokenizer_from, args.finetune_from, args.run,
                                            parent_split=args.parent_split)
    # the data's credits and licences go with the model: inside every checkpoint and beside it (DATA_NOTICE.md)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "DATA_NOTICE.md"), encoding="utf-8") as f:
        data_notice = f.read()
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "DATA_NOTICE.md.tmp"), "w", encoding="utf-8") as f:
        f.write(data_notice)
    os.replace(os.path.join(args.out, "DATA_NOTICE.md.tmp"), os.path.join(args.out, "DATA_NOTICE.md"))
    train_text, val_text, split_manifest = prepare(args.corpus, args.out, args.parent_split)
    # the bytes prepare() read are the ones the gate checked: a file replaced in between stops here (break test)
    if split_manifest["input"]["sha256"] != run["corpus_sha256"]:
        raise SystemExit("Stop: the corpus read for training is not the one the run file names (it changed after "
                         "the policy gate checked it).")
    # the same for the parent split, the tokenizer and the parent checkpoint (Fable review of dbc6821)
    if args.parent_split and split_manifest.get("parent_split_file_sha256") != run.get("parent_split_sha256"):
        raise SystemExit("Stop: the parent split read for training is not the one the run file names (it changed "
                         "after the policy gate checked it).")
    train_file = os.path.join(args.out, "train-split.txt")
    sp_prefix = os.path.join(args.out, "tokenizer")
    sp_model = sp_prefix + ".model"
    sp_meta = os.path.join(args.out, "tokenizer-meta.json")
    train_hash = split_manifest["train_sha256"]
    if args.tokenizer_from:
        import shutil
        source = os.path.join(args.tokenizer_from, "tokenizer.model")
        source_hash = file_sha256(source)
        if source_hash != run.get("tokenizer_sha256"):
            raise SystemExit("Stop: the tokenizer read for training is not the one the run file names (it changed "
                             "after the policy gate checked it).")
        if not os.path.exists(sp_model):
            if args.resume:
                raise ValueError("resume requires the original matching tokenizer")
            shutil.copyfile(source, sp_model + ".tmp")
            os.replace(sp_model + ".tmp", sp_model)
        if file_sha256(sp_model) != source_hash:
            raise ValueError("copied tokenizer differs from source")
        token_meta = {"model_sha256": source_hash, "reused": True,
                      "requested_vocab_size": args.vocab_size, "target_train_sha256": train_hash}
        if os.path.exists(sp_meta):
            with open(sp_meta, encoding="utf-8") as f:
                if json.load(f) != token_meta:
                    raise ValueError("reused tokenizer metadata mismatch")
        else:
            with open(sp_meta + ".tmp", "w", encoding="utf-8") as f:
                json.dump(token_meta, f, indent=2)
            os.replace(sp_meta + ".tmp", sp_meta)
        print(f"reusing tokenizer from {args.tokenizer_from}", flush=True)
    elif os.path.exists(sp_model):
        token_meta = verify_tokenizer(sp_model, sp_meta, train_hash, args.vocab_size)
    else:
        if args.resume:
            raise ValueError("resume requires the original matching tokenizer")
        import sentencepiece as spm
        from spm_lines import max_sentence_length
        spm.SentencePieceTrainer.train(
            input=train_file, model_prefix=sp_prefix, vocab_size=args.vocab_size,
            model_type="bpe", character_coverage=0.9995, byte_fallback=True,
            user_defined_symbols=["<|end|>"],
            max_sentence_length=max_sentence_length([train_file]))  # the default 4,192 bytes drops long lines
        token_meta = tokenizer_metadata(sp_model, train_hash, args.vocab_size)
        with open(sp_meta, "w", encoding="utf-8") as f:
            json.dump(token_meta, f, indent=2)
    print(f"grouped split: {split_manifest['groups']}; train SHA256 {train_hash}", flush=True)
    import sentencepiece as spm
    sp = spm.SentencePieceProcessor(model_file=sp_prefix + ".model")
    vocab = list(range(sp.vocab_size()))
    if len(vocab) != args.vocab_size:
        raise ValueError("tokenizer vocabulary size mismatch")

    def encode(text):
        # Bound SentencePiece working memory on large corpora. The BPE
        # recipe maps whitespace to word boundaries including at chunk start.
        chunks = []
        start = 0
        while start < len(text):
            end = text.find("\n\n", start + 500000)
            if end < 0:
                end = len(text)
            chunks.append(torch.tensor(sp.encode(text[start:end]), dtype=torch.long))
            start = end + 2
        return torch.cat(chunks)

    train, val = encode(train_text), encode(val_text)
    val_bytes_per_token = len(val_text.encode("utf-8")) / max(1, len(val))
    print(f"corpus tokens={len(train)+len(val)} vocab={len(vocab)} train={len(train)} val={len(val)}", flush=True)

    ctx, batch = args.ctx, 16
    if ctx < 1 or min(len(train), len(val)) < ctx + 1:
        raise ValueError("train and validation must each contain at least ctx + 1 tokens; use more data or a shorter context")
    model = TinyLM(len(vocab), d=args.dim, layers=args.layers, ctx=ctx).to(device)
    print(f"parameters={sum(p.numel() for p in model.parameters())/1e6:.2f}M", flush=True)
    if args.resume:
        ckpt = torch.load(os.path.join(args.out, args.name + ".pt"), map_location="cpu", weights_only=True)
        if ckpt.get("approved_run_sha256") != policy_gate.run_sha256(run):  # GPT's review of 27eb5a4
            raise SystemExit("Stop: the checkpoint in --out was not made under this approved run file, so it "
                             "cannot be resumed under it; start a fresh run or resume with the run file that made it.")
        if ckpt.get("tokenizer_sha256") != token_meta["model_sha256"] or ckpt.get("train_sha256") != train_hash or ckpt.get("validation_sha256") != split_manifest["validation_sha256"]:
            raise ValueError("checkpoint corpus/tokenizer identity mismatch; start a fresh run")
        if (ckpt["ctx"], ckpt.get("dim"), ckpt.get("layers")) != (ctx, args.dim, args.layers):
            raise ValueError("checkpoint model configuration mismatch")
        saved_seed = ckpt.get("seed", 7)  # checkpoints before --seed existed all used 7
        if args.seed is not None and args.seed != saved_seed:
            raise ValueError(f"cannot change seed on resume (the run used {saved_seed})")
        seed = saved_seed
        model.load_state_dict(ckpt["state"])
        print(f"resumed from step {ckpt['step']} val {ckpt['val_loss']:.3f}", flush=True)
        if ckpt.get("early_stopped"):
            print(f"early stopping already triggered at step {ckpt['step']} "
                  f"(best val {ckpt.get('best_val_loss')} at step {ckpt.get('best_step')}); nothing to do", flush=True)
            return
    else:
        ckpt = None
    if args.finetune_from and not args.resume:
        import io
        with open(args.finetune_from, "rb") as f:
            data = f.read()  # one read: hashed and loaded
        if hashlib.sha256(data).hexdigest() != run.get("parent_sha256"):
            raise SystemExit("Stop: the parent checkpoint read for training is not the one the run file names (it "
                             "changed after the policy gate checked it).")
        ft = torch.load(io.BytesIO(data), map_location="cpu", weights_only=True)
        if ft.get("tokenizer_sha256") != token_meta["model_sha256"]:
            raise ValueError("finetune checkpoint/tokenizer mismatch")
        if (ft["ctx"], ft.get("dim"), ft.get("layers")) != (ctx, args.dim, args.layers):
            raise ValueError("finetune checkpoint model configuration mismatch")
        model.load_state_dict(ft["state"])
        print(f"fine-tuning from {args.finetune_from} (step {ft['step']} val {ft['val_loss']:.3f}) at lr {args.lr}", flush=True)
    matrix = [p for n, p in model.named_parameters() if p.ndim == 2 and "emb" not in n and "head" not in n]
    other = [p for n, p in model.named_parameters() if not (p.ndim == 2 and "emb" not in n and "head" not in n)]
    if args.muon:
        opts = [Muon(matrix, lr=0.02),
                torch.optim.AdamW(other, lr=args.lr, weight_decay=0.0, betas=(0.9, 0.95))]
    else:
        opts = [torch.optim.AdamW(
            [{"params": matrix, "weight_decay": 0.01}, {"params": other, "weight_decay": 0.0}],
            lr=args.lr, betas=(0.9, 0.95))]
    start_step = ckpt["step"] if ckpt else 0
    names = [type(o).__name__ for o in opts]
    horizon = args.schedule_steps
    if ckpt is None:
        if horizon is None:
            horizon = args.steps
    else:
        if any(ckpt.get(k) is None for k in ("optimizers", "schedulers", "rng", "py_rng")):
            raise ValueError("incomplete training checkpoint")
        if any(len(ckpt[k]) != len(opts) for k in ("optimizers", "schedulers")):
            raise ValueError("optimizer or scheduler count mismatch")
        if "schedule_steps" in ckpt:
            if ckpt.get("optimizer_names") != names:
                raise ValueError("optimizer mismatch")
            if horizon is not None and horizon != ckpt["schedule_steps"]:
                raise ValueError("cannot change schedule on resume")
            horizon = ckpt["schedule_steps"]
        else:
            if horizon is None or horizon <= 100:
                raise ValueError("legacy checkpoint requires explicit --schedule-steps above 100")
            print("Legacy migration: prior LR history cannot be verified.", flush=True)
    if type(horizon) is not int or horizon < 1:
        ap.error("--schedule-steps must be positive")
    warmup = min(100, max(1, horizon - 1))
    # POLICY.md: the configuration the owner's run file names, by hash, and no more tokens than its cap
    policy_gate.require_approved_config(
        run, dict(seed=seed, sequence_length=ctx, optimiser="muon+adamw" if args.muon else "adamw", lr=args.lr,
                  batch=batch, steps=horizon, mix=args.mix, patience=args.patience, min_delta=args.min_delta,
                  device=device),
        tokens=(start_step + args.steps) * batch * ctx)

    def factor(st):
        if st >= horizon:
            return 0.1
        if st < warmup:
            return (st + 1) / warmup
        return 0.1 + 0.45 * (1 + math.cos(math.pi * (st - warmup) / (horizon - warmup)))

    # Construct schedulers first. Their initial step would reset restored optimizer LRs.
    scheds = [torch.optim.lr_scheduler.LambdaLR(o, factor) for o in opts]
    if ckpt is not None:
        for i, (o, sc) in enumerate(zip(opts, scheds)):
            sc.load_state_dict(ckpt["schedulers"][i])
            o.load_state_dict(ckpt["optimizers"][i])
            if sc.last_epoch != start_step or sc.get_last_lr() != [g["lr"] for g in o.param_groups]:
                raise ValueError("checkpoint optimizer and scheduler are out of sync")
        torch.set_rng_state(ckpt["rng"])
        random.setstate(ckpt["py_rng"])
        cuda_state = cuda_rng_to_restore(ckpt, device)
        if cuda_state is not None:
            torch.cuda.set_rng_state(cuda_state)
        if device != ckpt.get("device", "cpu"):
            print("Device changed. Continuation may differ numerically.", flush=True)

    def get_batch(data, generator=None):
        ix = torch.randint(0, len(data) - ctx, (batch,), generator=generator)
        x = torch.stack([data[i:i + ctx] for i in ix])
        y = torch.stack([data[i + 1:i + ctx + 1] for i in ix])
        return x.to(device), y.to(device)

    @torch.no_grad()
    def val_loss():
        model.eval(); losses = []
        eval_rng = torch.Generator().manual_seed(12345)
        for _ in range(20):
            x, y = get_batch(val, eval_rng)
            with torch.autocast(device, dtype=torch.bfloat16, enabled=device == "cpu"):
                losses.append(F.cross_entropy(model(x).reshape(-1, len(vocab)), y.reshape(-1)).item())
        model.train()
        return sum(losses) / len(losses)

    # Best-checkpoint / early-stopping state persists in every checkpoint so a
    # resumed run continues the same patience count. Only scheduled evaluations
    # (every 100 steps, plus the schedule horizon) update it, so segment-end
    # evaluations after an interruption cannot change the count.
    best_val = ckpt.get("best_val_loss", float("inf")) if ckpt else float("inf")
    best_step = ckpt.get("best_step") if ckpt else None
    evals_since_best = ckpt.get("evals_since_best", 0) if ckpt else 0
    t0 = time.time()
    for step in range(start_step + 1, start_step + args.steps + 1):
        x, y = get_batch(train)
        with torch.autocast(device, dtype=torch.bfloat16, enabled=device == "cpu"):
            loss = F.cross_entropy(model(x).reshape(-1, len(vocab)), y.reshape(-1))
        [o.zero_grad() for o in opts]; loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
        [o.step() for o in opts]; [sc.step() for sc in scheds]
        if step % 100 == 0 or step == 1 or step == start_step + args.steps:
            vl = val_loss()
            print(f"step {step}/{start_step + args.steps} train {loss.item():.3f} val {vl:.3f} "
                  f"ppl {math.exp(vl):.1f} bpc {vl / math.log(2) / val_bytes_per_token:.3f} elapsed {time.time()-t0:.0f}s", flush=True)
            os.makedirs(args.out, exist_ok=True)
            if step % 500 == 0:
                model.eval()
                ids_s = sp.encode("User: What are your principles?\nAidal:")
                sample_rng = torch.Generator().manual_seed(54321 + step)
                with torch.no_grad():
                    for _ in range(60):
                        logits = model(torch.tensor([ids_s[-ctx:]], device=device))[0, -1] / 0.8
                        ids_s.append(torch.multinomial(F.softmax(logits.cpu(), -1), 1, generator=sample_rng).item())
                print("SAMPLE:", sp.decode(ids_s).replace("\n", " | ")[:300], flush=True)
                model.train()
            scheduled_eval = step % 100 == 0 or step == horizon
            improved = scheduled_eval and vl < best_val - args.min_delta
            if scheduled_eval:
                if improved:
                    best_val, best_step, evals_since_best = vl, step, 0
                else:
                    evals_since_best += 1
            early_stopped = bool(args.patience and scheduled_eval
                                 and evals_since_best >= args.patience)
            payload = {"state": model.state_dict(), "vocab": vocab, "ctx": ctx,
                        "step": step, "val_loss": vl, "dim": args.dim, "layers": args.layers, "seed": seed,
                        "tokenizer_sha256": token_meta["model_sha256"], "train_sha256": train_hash,
                        "validation_sha256": split_manifest["validation_sha256"],
                        "schedule_steps": horizon, "optimizer_names": names,
                        "optimizers": [o.state_dict() for o in opts],
                        "schedulers": [sc.state_dict() for sc in scheds],
                        "device": device,
                        "best_val_loss": best_val, "best_step": best_step,
                        "evals_since_best": evals_since_best,
                        "early_stopped": early_stopped,
                        "cuda_rng": torch.cuda.get_rng_state() if device == "cuda" else None,
                        "rng": torch.get_rng_state(), "py_rng": random.getstate(),
                        "run": args.run, "approved_run_sha256": policy_gate.run_sha256(run),
                        "parent_sha256": run.get("parent_sha256"), "data_notice": data_notice}
            checkpoint_path = os.path.join(args.out, args.name + ".pt")
            torch.save(payload, checkpoint_path + ".tmp")
            os.replace(checkpoint_path + ".tmp", checkpoint_path)
            if improved:
                best_path = os.path.join(args.out, args.name + "-best.pt")
                torch.save(payload, best_path + ".tmp")
                os.replace(best_path + ".tmp", best_path)
                print(f"  new best val {vl:.3f} at step {step} -> {args.name}-best.pt", flush=True)
            if early_stopped:
                print(f"early stopping at step {step}: {evals_since_best} scheduled evaluations "
                      f"without improvement; best val {best_val:.3f} at step {best_step}", flush=True)
                break
    if device == "cuda":
        print("peak allocated CUDA bytes", torch.cuda.max_memory_allocated(), flush=True)
    print("done", flush=True)

if __name__ == "__main__":
    main()

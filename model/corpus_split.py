"""Auditable, duplicate-safe train/validation preparation for Aidal pretraining.

Inspired by the frozen split, provenance and duplicate gates in archived Aidal PR #15
(agent/training/build.cjs). No Qwen, adapter, preset or external model dependency.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import re


VERSION = "aidal-grouped-split-v1"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def file_sha256(path):
    return sha256(Path(path).read_bytes())


def normal(text):
    return " ".join(text.casefold().split())


def read_records(path):
    """Read structured JSONL or legacy blank-line-separated text."""
    path = Path(path)
    payload = path.read_bytes()
    text = payload.decode("utf-8")
    if path.suffix == ".jsonl":
        rows = []
        for line_no, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise ValueError(f"{path}:{line_no}: invalid JSONL: {e}") from e
        kind = "records-jsonl"
    else:
        blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]
        rows = [
            {"id": f"legacy:{i}", "source": "legacy-text (unverified provenance)",
             "group": f"legacy:{i}", "text": block, "repeat": 1,
             "source_refs": []}
            for i, block in enumerate(blocks)
        ]
        kind = "legacy-text"
    return rows, {"format": kind, "sha256": sha256(payload)}


def validate_records(rows):
    seen = set()
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError(f"record {i}: expected an object")
        for field in ("id", "source", "group", "text"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f"record {i}: missing or invalid {field}")
        if row["id"] in seen:
            raise ValueError(f"record {i}: duplicate record id (an earlier record has the same id)")
        seen.add(row["id"])
        repeat = row.get("repeat", 1)
        if type(repeat) is not int or not 1 <= repeat <= 1000:
            raise ValueError(f"record {i}: repeat must be an integer in 1..1000")
        if row.get("split") not in (None, "train"):
            raise ValueError(f"record {i}: split must be 'train' when present")
        refs = row.get("source_refs", [])
        if not isinstance(refs, list) or any(not isinstance(x, str) or not x.strip() for x in refs):
            raise ValueError(f"record {i}: source_refs must be a list of nonempty strings")


def keys(row):
    text = row["text"]
    result = ["group:" + row["group"], "content:" + sha256(normal(text).encode())]
    # Different answers to the same dialogue prompt must stay on one side.
    prompt = re.match(r"\s*User:\s*(.*?)\s*\nAidal:", text, re.DOTALL | re.IGNORECASE)
    if prompt and normal(prompt[1]):
        result.append("prompt:" + sha256(normal(prompt[1]).encode()))
    return result


def split_records(rows, *, val_fraction=0.05, parent_split=None):
    """Group by source/lesson, normalized text and dialogue prompt, then split.

    Only the training partition is upsampled. Validation is exact-content deduplicated.
    Assignment is deterministic for the same records, independent of input order.
    """
    if not 0 < val_fraction < 1:
        raise ValueError("val_fraction must be strictly between zero and one")
    validate_records(rows)
    rows = sorted(rows, key=lambda r: r["id"])
    parent = list(range(len(rows)))

    def root(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    by_key = {}
    for i, row in enumerate(rows):
        for key in keys(row):
            if key in by_key:
                a, b = root(i), root(by_key[key])
                parent[max(a, b)] = min(a, b)
            else:
                by_key[key] = i
    groups = {}
    for i, row in enumerate(rows):
        groups.setdefault(root(i), []).append(row)
    if len(groups) < 2:
        raise ValueError("need at least two independent corpus groups for train/validation")

    def group_order(group):
        identity = min(key for row in group for key in keys(row))
        return sha256((VERSION + "\0" + identity).encode()), identity

    ordered = sorted(groups.values(), key=group_order)
    # Records explicitly marked split=train (handwritten core dialogues) never
    # land in validation; they are the behaviour being taught, not held out.
    forced = [g for g in ordered if any(r.get("split") == "train" for r in g)]
    forced_ids = {id(g) for g in forced}
    rest = [g for g in ordered if id(g) not in forced_ids]
    n_val = min(len(rest) - 1, max(1, int(len(ordered) * val_fraction)))
    ordered = rest[:n_val] + rest[n_val:] + forced
    if parent_split is not None:
        # Filtering FineWeb changes the 5% cutoff. Inherit the original
        # assignment for every remaining dialogue before training begins.
        mapping = {a["id"]: a for a in parent_split["assignments"]}
        partitions = {"validation": [], "train": []}
        for group in ordered:
            sides = set()
            for row in group:
                old = mapping.get(row["id"])
                if (old is None or old["source"] != row["source"] or
                        old["content_sha256"] != sha256(normal(row["text"]).encode())):
                    raise ValueError("dialogue differs from parent split")
                sides.add(old["split"])
            if len(sides) != 1 or not sides <= partitions.keys():
                raise ValueError("inconsistent parent split")
            partitions[sides.pop()].append(group)
        n_val = len(partitions["validation"])
        if not 0 < n_val < len(ordered):
            raise ValueError("empty inherited partition")
        ordered = partitions["validation"] + partitions["train"]
    # validation groups are the first n_val of `ordered` below
    train, val, assignments = [], [], []
    val_seen = set()
    split_sources = {"train": Counter(), "validation": Counter()}
    for i, group in enumerate(ordered):
        split = "validation" if i < n_val else "train"
        group_key = group_order(group)[1]
        for row in group:
            text = row["text"].strip()
            content_hash = sha256(normal(text).encode())
            repeat = row.get("repeat", 1)
            split_sources[split][row["source"]] += 1
            if split == "train":
                train.extend([text] * repeat)
            elif content_hash not in val_seen:
                val.append(text)
                val_seen.add(content_hash)
            assignments.append({
                "id": row["id"], "source": row["source"],
                "source_refs": row.get("source_refs", []),
                "group": group_key, "content_sha256": content_hash,
                "split": split, "requested_repeat": repeat,
            })
    # Validation must not see any identical normalized records from the training set.
    train_keys = {key for a in assignments if a["split"] == "train"
                  for key in (a["group"], a["content_sha256"])}
    val_keys = {key for a in assignments if a["split"] == "validation"
                for key in (a["group"], a["content_sha256"])}
    if train_keys & val_keys:
        raise ValueError("train/validation identity overlap")
    random.Random(7).shuffle(train)
    random.Random(7).shuffle(val)
    train_text, val_text = "\n\n".join(train), "\n\n".join(val)
    manifest = {
        "version": VERSION, "val_fraction_of_groups": val_fraction,
        "groups": {"train": len(ordered) - n_val, "validation": n_val},
        "source_record_counts": {k: dict(v) for k, v in split_sources.items()},
        "train_blocks_after_repetition": len(train),
        "validation_blocks_after_dedup": len(val),
        "train_sha256": sha256(train_text.encode("utf-8")),
        "validation_sha256": sha256(val_text.encode("utf-8")),
        "assignments": sorted(assignments, key=lambda a: a["id"]),
    }
    return train_text, val_text, manifest


def prepare(corpus, out_dir, parent_path=None):
    rows, source = read_records(corpus)
    parent_bytes = Path(parent_path).read_bytes() if parent_path else None  # one read: hashed and parsed
    parent = json.loads(parent_bytes) if parent_path else None
    train, val, manifest = split_records(rows, parent_split=parent)
    if parent:
        manifest["parent_validation_sha256"] = parent["validation_sha256"]
        manifest["parent_split_file_sha256"] = sha256(parent_bytes)
    manifest["input"] = source
    out = Path(out_dir)
    manifest_file = out / "split-manifest.json"
    if manifest_file.exists():
        if json.loads(manifest_file.read_text(encoding="utf-8")) != manifest:
            raise ValueError("corpus/split changed; use a new --out directory to preserve the prior run")
    elif (out / "tokenizer.model").exists():
        raise ValueError("legacy tokenizer has no split manifest; use a new --out directory")
    out.mkdir(parents=True, exist_ok=True)
    (out / "train-split.txt").write_bytes(train.encode("utf-8"))
    (out / "val-split.txt").write_bytes(val.encode("utf-8"))
    if not manifest_file.exists():
        tmp = manifest_file.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, sort_keys=True)
            f.write("\n")
        tmp.replace(manifest_file)
    return train, val, manifest


def tokenizer_metadata(model_path, train_sha256, vocab_size):
    return {"version": VERSION, "train_sha256": train_sha256,
            "requested_vocab_size": vocab_size, "model_sha256": file_sha256(model_path),
            "recipe": {"model_type": "bpe", "character_coverage": 0.9995, "byte_fallback": True}}


def verify_tokenizer(model_path, meta_path, train_sha256, vocab_size):
    expected = tokenizer_metadata(model_path, train_sha256, vocab_size)
    if not Path(meta_path).exists() or json.loads(Path(meta_path).read_text(encoding="utf-8")) != expected:
        raise ValueError("tokenizer provenance/configuration mismatch; use a new --out directory")
    return expected


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus")
    parser.add_argument("out")
    args = parser.parse_args()
    _, _, manifest = prepare(args.corpus, args.out)
    print(json.dumps({k: v for k, v in manifest.items() if k != "assignments"}, indent=2))

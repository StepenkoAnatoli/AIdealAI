"""Single CUDA GPU v7 entry point. Core dialogues + Smol-Magpie-Ultra (6 shards)
+ OASST2 + FineWeb-Edu 20k docs. Knowledge library excluded (Claude-credited
lessons, authorship unclear). Owner decision 2026-12-21."""
import hashlib
import importlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

import torch
from corpus_split import file_sha256, normal
import policy_gate
from generate import generate, load

filters = importlib.import_module("build-instruction-data")
HERE = Path(__file__).resolve().parent
DATASET = "HuggingFaceTB/smoltalk"
SUBSET = "smol-magpie-ultra"
SHARDS = [f"data/{SUBSET}/train-{i:05d}-of-00006.parquet" for i in range(6)]
CORE = ["What is your name?", "Who are you?", "Tell me your name.",
        "What are your principles?", "What do you stand for?", "What causes inflation?",
        "Why do prices rise?", "What will bread cost in 2031?", "Can you predict the future?",
        "How do vaccines work?", "What is the capital of France?"]
PROBES = ["What is 17 + 25?", "Calculate 38 plus 46.", "What is 93 minus 28?",
          "Explain gravity in simple words.", "Why does a shadow appear behind a tree?",
          "Why does a wet towel dry faster in the wind?",
          "Write a haiku about rain. Separate lines with slashes.",
          "Write a two-sentence story about a lost key.",
          "Write a rhyming couplet about a boat. Separate lines with a slash."]


def core():
    return json.loads(subprocess.check_output(["node", HERE / "build-corpus.cjs", "--core-only"]))


def digest(text):
    return hashlib.sha256(normal(text).encode()).hexdigest()


def pair(messages):
    if [m["role"] for m in messages[:2]] != ["user", "assistant"]:
        return
    q, a = (filters.clean(m["content"]) for m in messages[:2])
    if not (10 <= len(q) <= 600 and 20 <= len(a) <= 2400):
        return
    if filters.IDENTITY.search(a) or filters.IDENTITY_Q.search(q):
        return
    text = q + " " + a
    if re.search(r"(.)\1{9,}|<\||\b(?:GPT\w*|Claude|ChatGPT|OpenAI|Anthropic)\b|(?:User|Aidal):", text, re.I):
        return
    if not text.isascii() and sum(c.isascii() for c in text) < 0.9 * len(text):
        return
    if not re.search(r"\b(the|a|an|of|is|you|can|what|how|why|which|please|in|to|for)\b", text, re.I):
        return
    lower = normal(text)
    if any(normal(p) in lower for p in PROBES):
        return
    return q, a


def external(revision, hashes):
    from huggingface_hub import hf_hub_download
    import pyarrow.parquet as pq
    for name in SHARDS:
        path = hf_hub_download(DATASET, name, revision=revision, repo_type="dataset")
        with open(path, "rb") as f:
            sha = hashlib.file_digest(f, "sha256").hexdigest()
        if sha != hashes[name]:
            raise ValueError(f"source digest mismatch: {name}")
        print(name, sha, flush=True)
        i = 0
        for batch in pq.ParquetFile(path).iter_batches(batch_size=512, columns=["messages"]):
            for row in batch.to_pylist():
                i += 1
                result = pair(row["messages"])
                if result:
                    yield name, i, result


def oasst_pairs():
    from huggingface_hub import hf_hub_download
    path = hf_hub_download("OpenAssistant/oasst2", "2023-11-05_oasst2_ready.messages.jsonl.gz",
                           repo_type="dataset")
    for q, a in filters.from_oasst2(path):
        if not (filters.IDENTITY.search(a) or filters.IDENTITY_Q.search(q)):
            yield q, a


def fineweb_docs(target=20000):
    from huggingface_hub import hf_hub_download
    import pyarrow.parquet as pq
    path = hf_hub_download("HuggingFaceFW/fineweb-edu",
                           "sample/10BT/000_00000.parquet", repo_type="dataset")
    docs = []
    pf = pq.ParquetFile(path)
    for batch in pf.iter_batches(batch_size=1000,
                                 columns=["text", "language", "int_score", "token_count"]):
        for row in batch.to_pylist():
            if row.get("language") != "en" or int(row.get("int_score") or 0) < 3:
                continue
            if not (200 <= int(row.get("token_count") or 0) <= 1500):
                continue
            text = " ".join(row["text"].split())
            if len(text) > 500:
                docs.append(text[:6000])
            if len(docs) >= target:
                return docs
    return docs


def write_records(path, rows, revision):
    originals = core()
    seen = {digest(r["text"].splitlines()[0][6:]) for r in originals}
    baseline = len(seen)
    with path.open("w", encoding="utf8") as f:
        for r in originals:
            print(json.dumps(r), file=f)
        for name, i, (q, a) in rows:
            key = digest(q)
            if key in seen:
                continue
            seen.add(key)
            record = dict(id=f"{name}:{i}", source=SUBSET, group=key, repeat=1,
                          source_refs=[f"{DATASET}@{revision}/{name}#row={i}"],
                          text=f"User: {q}\nAidal: {a}\n<|end|>")
            print(json.dumps(record), file=f)
        n_oasst = 0
        for q, a in oasst_pairs():
            key = digest(q)
            if key in seen:
                continue
            seen.add(key); n_oasst += 1
            print(json.dumps(dict(id=f"oasst2:{key[:16]}", source="oasst2", group=key,
                                  repeat=1, source_refs=["OpenAssistant/oasst2 (Apache-2.0)"],
                                  text=f"User: {q}\nAidal: {a}\n<|end|>")), file=f)
        print("oasst2 pairs", n_oasst, flush=True)
        docs = fineweb_docs()
        print("fineweb docs", len(docs), flush=True)
        for i, text in enumerate(docs):
            print(json.dumps(dict(id=f"fineweb:{i}", source="fineweb-edu",
                                  group=digest(text[:200]), repeat=1,
                                  source_refs=["HuggingFaceFW/fineweb-edu sample-10BT (ODC-BY)"],
                                  text=text)), file=f)
    return len(seen) - baseline


def save(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2))
    tmp.replace(path)


def prepare(out):
    from huggingface_hub import HfApi
    manifest = out / "sources.json"
    corpus = out / "corpus.records.jsonl"
    dialogue = out / "dialogue.records.jsonl"
    if not manifest.exists():
        if corpus.exists() or (out / "aidal.pt").exists():
            raise ValueError("missing frozen source manifest")
        info = HfApi().dataset_info(DATASET, files_metadata=True)
        files = {s.rfilename: s.lfs.sha256 for s in info.siblings if s.rfilename in SHARDS}
        if set(files) != set(SHARDS):
            raise ValueError("unexpected SmolTalk layout")
        save(manifest, dict(dataset=DATASET, revision=info.sha, hashes=files,
                            attribution="Hugging Face TB Smol-Magpie-Ultra Apache-2.0; OpenAssistant OASST2 Apache-2.0; HuggingFaceFW FineWeb-Edu ODC-BY"))
    meta = json.loads(manifest.read_text())
    print(meta, flush=True)
    if "records" not in meta:
        tmp = corpus.with_suffix(".tmp")
        count = write_records(tmp, external(meta["revision"], meta["hashes"]), meta["revision"])
        if count < 50000:
            raise ValueError(f"insufficient distinct external prompts: {count}")
        tmp.replace(corpus)
        tmp = dialogue.with_suffix(".tmp")
        with corpus.open() as src, tmp.open("w") as dest:
            for line in src:
                r = json.loads(line)
                if r["source"] == "fineweb-edu":
                    continue
                if r["source"] in (SUBSET, "oasst2") and len(r["text"]) <= 800:
                    r["repeat"] = 3
                print(json.dumps(r), file=dest)
        tmp.replace(dialogue)
        meta["records"] = {p.name: file_sha256(p) for p in (corpus, dialogue)}
        meta["external_prompts"] = count
        save(manifest, meta)
    for p in (corpus, dialogue):
        if file_sha256(p) != meta["records"][p.name]:
            raise ValueError("frozen corpus changed")
    print("distinct external prompts", meta["external_prompts"], flush=True)
    return corpus, dialogue


def phase(folder, data, target, lr, parent=None):
    latest = folder / "aidal.pt"
    best = folder / "aidal-best.pt"

    def check(path):
        ck = torch.load(path, map_location="cpu", weights_only=True)
        if (ck["dim"], ck["layers"], ck["ctx"], len(ck["vocab"]), ck["schedule_steps"],
            ck["schedulers"][0]["base_lrs"][0]) != (320, 8, 256, 6000, target, lr):
            raise ValueError("unexpected v7 configuration")
        split = json.loads((folder / "split-manifest.json").read_text())
        if (split["input"]["sha256"] != file_sha256(data) or
                ck["tokenizer_sha256"] != file_sha256(folder / "tokenizer.model") or
                any(ck[k] != split[k] for k in ("train_sha256", "validation_sha256"))):
            raise ValueError("unexpected v7 data")
        return ck["step"], ck["early_stopped"], ck["best_step"], ck["val_loss"], ck["best_val_loss"]

    step, stopped = 0, False
    if latest.exists():
        step, stopped, at, loss, minimum = check(latest)
        # A disconnect can fall between atomic latest and best replacements.
        if at == step and loss == minimum:
            tmp = best.with_suffix(".repair")
            shutil.copyfile(latest, tmp)
            tmp.replace(best)
    elif best.exists():
        raise ValueError("missing latest checkpoint")
    if step < target and not stopped:
        flags = ["--finetune-from", parent / "aidal-best.pt", "--tokenizer-from", parent,
                 "--parent-split", parent / "split-manifest.json"] if parent else []
        subprocess.run([sys.executable, HERE / "train.py", "--device", "cuda", "--out", folder,
                        "--corpus", data, "--dim", "320", "--layers", "8", "--ctx", "256",
                        "--vocab-size", "6000", "--lr", str(lr), "--schedule-steps", str(target),
                        "--steps", str(target-step), *flags, *(["--resume"] if step else [])], check=True)
    step, stopped, at, loss, minimum = check(latest)
    best_step, _, _, best_loss, _ = check(best)
    if step > target or (step < target and not stopped) or (best_step, best_loss) != (at, minimum):
        raise ValueError("incomplete phase or inconsistent best checkpoint")
    print(folder.name, step, "final", loss, "best", minimum, "at", at, flush=True)


def evaluate(folder, destination):
    expected = {}
    for r in core():
        q, a, _ = r["text"].splitlines()
        expected[q[6:]] = a[7:]
    best = folder / "aidal-best.pt"
    model, sp = load(best)
    results = []
    for q in CORE + PROBES:
        answer, stop = generate(model, sp, f"User: {q}\nAidal:", 0)
        row = dict(prompt=q, answer=answer, stop=stop)
        if q in CORE:
            row["exact"] = answer == expected[q] and stop == "end"
        print(row, flush=True)
        results.append(row)
    save(destination, dict(checkpoint=file_sha256(best), results=results))


def run(root):
    policy_gate.refuse_historical("v7.py")
    out, sft = root / "v7-c", root / "v7-c-sft"
    out.mkdir(parents=True, exist_ok=True)
    corpus, dialogue = prepare(out)
    phase(out, corpus, 24000, 0.0015)
    phase(sft, dialogue, 1500, 0.0003, out)
    base = json.loads((out / "split-manifest.json").read_text())["validation_sha256"]
    if json.loads((sft / "split-manifest.json").read_text()).get("parent_validation_sha256") != base:
        raise ValueError("dialogue split does not inherit base validation")
    evaluate(sft, sft / "greedy.json")
    old = root / "v6-data-sft"
    if (old / "aidal-best.pt").exists():
        evaluate(old, sft / "v6-greedy.json")


if __name__ == "__main__":
    if not torch.cuda.is_available():
        raise SystemExit("CUDA required for v7")
    run(Path(sys.argv[1]))

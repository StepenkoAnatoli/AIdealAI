#!/usr/bin/env python3
"""Train a from-scratch AIdeal language model.

No pretrained checkpoint is loaded. Weights start at random.
"""
import os
import json
import random
import re
from pathlib import Path

import torch
import torch.nn as nn

HERE = Path(__file__).resolve().parent
ANDROID = HERE.parent / "android"
SPECIAL = ["<pad>", "<bos>", "<sep>", "<eos>", "<unk>"]
LABELS = ["poverty", "safety", "opportunity", "hunger", "jobs", "health", "education", "balance"]
POLICIES = ["independent", "federation", "safety", "education"]


def tokenize(text):
    return re.findall(r"\d|[a-z']+|[^\s\w]", text.lower())


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line]


class Net(nn.Module):
    def __init__(self, vocab, dim, hidden):
        super().__init__()
        self.embed = nn.Embedding(vocab, dim, padding_idx=0)
        self.rnn = nn.GRU(dim, hidden, num_layers=2, batch_first=True)
        self.norm = nn.LayerNorm(hidden)
        self.out = nn.Linear(hidden, vocab)
        nn.init.normal_(self.out.weight, std=0.02)
        nn.init.zeros_(self.out.bias)

    def features(self, tokens):
        return self.norm(self.rnn(self.embed(tokens))[0])


def encode(text, vocab, limit=140):
    ids = [vocab.get(tok, 4) for tok in tokenize(text)]
    return ids[:limit]


def example(row, vocab):
    user = encode(row["user"], vocab, 120)
    answer = encode(row["assistant"], vocab, 80)
    ids = [1] + user + [2] + answer + [3]
    return ids, 1 + len(user)


def mixture(rows, rng):
    buckets = {}
    for row in rows:
        buckets.setdefault(row["kind"], []).append(row)
    caps = {"math": 900, "policy": 420, "goal": 420, "compare": 400, "order": 250}
    picked = []
    for kind, items in buckets.items():
        pool = items[:]
        rng.shuffle(pool)
        take = pool[:caps.get(kind, len(pool))]
        picked.extend(take)
        if kind in {"talk", "knowledge", "project", "format", "skill"}:
            picked.extend(take)
            picked.extend(take)
    rng.shuffle(picked)
    return picked


def batches(rows, vocab, size, rng):
    data = mixture(rows, rng)
    step = 0
    while step < len(data):
        chunk = data[step:step + size]
        step += size
        made = [example(row, vocab) for row in chunk]
        width = max(len(ids) for ids, _ in made)
        tokens = torch.zeros(len(made), width, dtype=torch.long)
        mask = torch.zeros(len(made), width, dtype=torch.bool)
        for i, (ids, sep) in enumerate(made):
            tokens[i, :len(ids)] = torch.tensor(ids)
            mask[i, sep + 1:len(ids)] = True
        yield tokens, mask


def run_epoch(model, rows, vocab, opt, rng):
    model.train()
    total, seen, skipped = 0.0, 0, 0
    loss_fn = nn.CrossEntropyLoss(reduction="none")
    for tokens, mask in batches(rows, vocab, 32, rng):
        logits = model.out(model.features(tokens[:, :-1]))
        target = tokens[:, 1:]
        raw = loss_fn(logits.reshape(-1, logits.size(-1)), target.reshape(-1))
        use = mask[:, 1:]
        if int(use.sum()) == 0:
            continue
        loss = raw[use.reshape(-1)].mean()
        if not torch.isfinite(loss):
            skipped += 1
            opt.zero_grad(set_to_none=True)
            continue
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1)
        opt.step()
        total += float(loss) * len(tokens)
        seen += len(tokens)
    return total / max(1, seen), skipped


@torch.no_grad()
def reply(model, vocab, inv, prompt, limit=48):
    model.eval()
    ids = [1] + encode(prompt, vocab) + [2]
    for _ in range(limit):
        logits = model.out(model.features(torch.tensor([ids])))[0, -1]
        if len(ids) > 3:
            logits[ids[-1]] -= 2
        nxt = int(logits.argmax())
        if nxt in (0, 3):
            break
        ids.append(nxt)
    words = []
    for tok in ids[ids.index(2) + 1:]:
        piece = inv.get(tok, "")
        if piece in SPECIAL:
            continue
        words.append(piece)
    return detokenize(words)


def detokenize(words):
    text = ""
    for word in words:
        if not text:
            text = word
        elif re.fullmatch(r"\d|[^\w\s]", word) or (text[-1:].isdigit() and word.isdigit()):
            text += word
        elif word.startswith("'"):
            text += word
        else:
            text += " " + word
    return text


def closed_hit(text, expected, kind):
    got = text.lower().strip()
    if kind == "math":
        return expected.split("= ")[-1] == "".join(re.findall(r"\d+", got)[-1:]) if re.findall(r"\d+", got) else False
    if kind == "goal":
        return expected.split("is ", 1)[-1].rstrip(".") in got
    if kind == "policy":
        return got.split()[:1] == [expected]
    if kind in {"compare", "format"} and expected in {"yes", "no"}:
        return got.split()[:1] == [expected]
    return expected.lower().rstrip(".") in got


def evaluate(model, vocab, inv):
    rows = read_jsonl(HERE / "test.jsonl")
    rng = random.Random(3)
    rng.shuffle(rows)
    picked = []
    counts = {}
    limits = {"math": 30, "policy": 40, "goal": 20, "format": 12, "skill": 16, "compare": 16, "order": 8}
    for row in rows:
        if counts.get(row["kind"], 0) >= limits.get(row["kind"], 0):
            continue
        counts[row["kind"]] = counts.get(row["kind"], 0) + 1
        picked.append(row)
    scores = {}
    shown = []
    for row in picked:
        text = reply(model, vocab, inv, row["user"])
        hit = closed_hit(text, row["assistant"].lower(), row["kind"])
        bucket = scores.setdefault(row["kind"], [0, 0])
        bucket[0] += hit
        bucket[1] += 1
        if row["kind"] in {"skill", "math", "compare", "order"} or bucket[1] <= 1:
            shown.append({"kind": row["kind"], "user": row["user"], "expected": row["assistant"], "got": text, "hit": hit})
    fresh_hit = fresh_n = 0
    for line in (ANDROID / "adapter" / "fresh.tsv").read_text().splitlines():
        label, text = line.split("\t", 1)
        got = reply(model, vocab, inv, text)
        fresh_hit += LABELS[int(label)] in got.lower()
        fresh_n += 1
    scores["fresh_goals"] = [fresh_hit, fresh_n]
    return scores, shown


def save(obj, path):
    """torch.save to a temporary name and rename, so a cut-off save leaves the committed model.pt whole."""
    tmp = path.with_name(path.name + ".part")
    torch.save(obj, tmp)
    os.replace(tmp, path)


def main():
    torch.manual_seed(7)
    torch.set_num_threads(2)
    train_rows = read_jsonl(HERE / "train.jsonl")
    texts = []
    for row in train_rows:
        texts.extend(tokenize(row["user"]))
        texts.extend(tokenize(row["assistant"]))
    words = []
    seen = set(SPECIAL)
    for tok in texts:
        if tok not in seen:
            seen.add(tok)
            words.append(tok)
    vocab = {tok: i for i, tok in enumerate(SPECIAL + words)}
    inv = {i: tok for tok, i in vocab.items()}
    model = Net(len(vocab), 128, 256)
    opt = torch.optim.AdamW(model.parameters(), lr=8e-4, weight_decay=0.01)
    rng = random.Random(7)
    history = []
    for epoch in range(8):
        loss, skipped = run_epoch(model, train_rows, vocab, opt, rng)
        history.append({"epoch": epoch + 1, "loss": round(loss, 4), "skipped": skipped})
        print(f"epoch {epoch + 1} loss {loss:.4f} skipped {skipped}", flush=True)
    scores, shown = evaluate(model, vocab, inv)
    save({"vocab": vocab, "dim": 128, "hidden": 256, "state": model.state_dict()}, HERE / "model.pt")
    result = {
        "parameters": sum(p.numel() for p in model.parameters()),
        "vocab": len(vocab),
        "train_rows": len(train_rows),
        "history": history,
        "scores": scores,
        "samples": shown,
    }
    (HERE / "last_run.json").write_text(json.dumps(result, indent=2))
    print(json.dumps({"parameters": result["parameters"], "scores": scores}, indent=2))


if __name__ == "__main__":
    main()

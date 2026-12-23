"""Greedy generation for benchmark v2.

The same algorithm as generate.generate (greedy, repetition penalty 1.2 on
every id seen, stop at <|end|>) with the number of new tokens as a parameter:
80 for the strict track, as in v1, and 160 for free-text replies.
generate.py itself is left unchanged because benchmark v1 records its hash.
"""
import torch

from generate import load  # noqa: F401  (re-exported for callers)


@torch.no_grad()
def generate(model, sp, prompt, max_new=80):
    ids = sp.encode(prompt)
    out = []
    end = sp.piece_to_id("<|end|>")
    for _ in range(max_new):
        logits = model(torch.tensor([ids[-model.ctx:]]))[0, -1].clone()
        for seen in set(ids):
            logits[seen] = logits[seen] / 1.2 if logits[seen] > 0 else logits[seen] * 1.2
        nxt = int(torch.argmax(logits))
        if nxt == end and end != sp.unk_id():
            return sp.decode(out).strip(), "end"
        ids.append(nxt)
        out.append(nxt)
    return sp.decode(out).strip(), "limit"

#!/usr/bin/env python3
"""Generate with a local Aidal checkpoint and its own tokenizer."""
import sys
from pathlib import Path

import sentencepiece as spm
import torch
from train import TinyLM
from corpus_split import file_sha256


def load(path):
    ckpt = torch.load(path, map_location="cpu", weights_only=True)
    tokenizer = Path(path).with_name("tokenizer.model")
    if "tokenizer_sha256" in ckpt and file_sha256(tokenizer) != ckpt["tokenizer_sha256"]:
        raise ValueError("checkpoint/tokenizer mismatch")
    sp = spm.SentencePieceProcessor(model_file=str(tokenizer))
    if sp.vocab_size() != len(ckpt["vocab"]):
        raise ValueError("checkpoint/tokenizer vocabulary size mismatch")
    model = TinyLM(sp.vocab_size(), d=ckpt.get("dim", 256), layers=ckpt.get("layers", 6), ctx=ckpt["ctx"])
    model.load_state_dict(ckpt["state"])
    return model.eval(), sp


@torch.no_grad()
def generate(model, sp, prompt, temperature=0):
    ids = sp.encode(prompt)
    out = []
    end = sp.piece_to_id("<|end|>")
    for _ in range(80):
        logits = model(torch.tensor([ids[-model.ctx:]]))[0, -1].clone()
        for seen in set(ids):
            logits[seen] = logits[seen] / 1.2 if logits[seen] > 0 else logits[seen] * 1.2
        nxt = (int(torch.argmax(logits)) if temperature <= 0 else
               torch.multinomial(torch.softmax(logits / temperature, -1), 1).item())
        if nxt == end and end != sp.unk_id():
            return sp.decode(out).strip(), "end"
        ids.append(nxt)
        out.append(nxt)
    return sp.decode(out).strip(), "limit"


if __name__ == "__main__":
    path = Path(__file__).parent / "build" / (sys.argv[2] if len(sys.argv) > 2 else "aidal.pt")
    prompt = sys.argv[1] if len(sys.argv) > 1 else "User: What are your principles?\nAidal:"
    text, _ = generate(*load(path), prompt, float(sys.argv[3]) if len(sys.argv) > 3 else 0.3)
    print(prompt + text.split("\nUser:")[0].split("\n\n")[0].strip())

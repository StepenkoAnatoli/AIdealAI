#!/usr/bin/env python3
"""Generate text with AIdealAI's own tiny model. Usage: python3 model/generate.py "User: ... AIdealAI:" """
import os, sys
import torch
import torch.nn.functional as F
from train import TinyLM
import sentencepiece as spm
from corpus_split import file_sha256

path = os.path.join(os.path.dirname(__file__), "build", sys.argv[2] if len(sys.argv) > 2 else "aidal.pt")
ckpt = torch.load(path, map_location="cpu", weights_only=False)
vocab, ctx = ckpt["vocab"], ckpt["ctx"]
tokenizer_path = os.path.join(os.path.dirname(path), "tokenizer.model")
if "tokenizer_sha256" in ckpt and file_sha256(tokenizer_path) != ckpt["tokenizer_sha256"]:
    raise ValueError("checkpoint/tokenizer mismatch")
sp = spm.SentencePieceProcessor(model_file=tokenizer_path)
if sp.vocab_size() != len(vocab):
    raise ValueError("checkpoint/tokenizer vocabulary size mismatch")
model = TinyLM(len(vocab), d=ckpt.get("dim",256), layers=ckpt.get("layers",6), ctx=ctx)
model.load_state_dict(ckpt["state"]); model.eval()
prompt = sys.argv[1] if len(sys.argv) > 1 else "User: What are your principles?\nAidal:"
ids = sp.encode(prompt)
out = []
with torch.no_grad():
    for _ in range(80):
        x = torch.tensor([ids[-ctx:]])
        logits = model(x)[0, -1] / 0.8
        nxt = torch.multinomial(F.softmax(logits, -1), 1).item()
        ids.append(nxt); out.append(nxt)
text = sp.decode(out)
for stop in ["<|end|>", "\nUser:", "\n\n"]:
    if stop in text: text = text.split(stop)[0]
print(prompt + text.strip())

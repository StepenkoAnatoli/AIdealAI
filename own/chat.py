#!/usr/bin/env python3
"""Talk to the from-scratch AIdeal model. One prompt as an argument, or stdin."""
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from train import Net, reply

HERE = Path(__file__).resolve().parent


def load():
    blob = torch.load(HERE / "model.pt", map_location="cpu", weights_only=False)
    model = Net(len(blob["vocab"]), blob["dim"], blob["hidden"])
    model.load_state_dict(blob["state"])
    model.eval()
    inv = {i: tok for tok, i in blob["vocab"].items()}
    return model, blob["vocab"], inv


def answer(prompt, model=None, vocab=None, inv=None):
    if model is None:
        model, vocab, inv = load()
    return reply(model, vocab, inv, prompt)


if __name__ == "__main__":
    model, vocab, inv = load()
    prompt = " ".join(sys.argv[1:]).strip() or sys.stdin.read().strip()
    print(answer(prompt, model, vocab, inv))

#!/usr/bin/env python3
"""Train AIdealAI's own model from scratch (v0, tiny).

A small word-level transformer language model trained only on material this repo
has rights to use (see build-corpus.cjs). This is a seed: it proves the full
own-model pipeline (corpus -> tokenizer -> training -> weights -> generation ->
eval) that scales to adapters/distillation/bigger runs in research/OWN-MODEL.md.
It is not a replacement for the phone engine yet, and MODEL-AB.md says so plainly.

  node model/build-corpus.cjs
  python3 model/train.py [--steps 1500] [--out model/build]
"""
import argparse, json, math, os, random, re, time
import torch
import torch.nn as nn
import torch.nn.functional as F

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
        self.proj = nn.Linear(d, d, bias=False)
        self.gate = nn.Linear(d, d * 3, bias=False)
        self.up = nn.Linear(d, d * 3, bias=False)
        self.down = nn.Linear(d * 3, d, bias=False)
        self.drop = nn.Dropout(0.1)
    def forward(self, x):
        B, T, D = x.shape
        q, k, v = self.qkv(self.n1(x)).chunk(3, dim=-1)
        shape = lambda t: t.view(B, T, self.heads, self.hd).transpose(1, 2)
        q, k, v = rope(shape(q)), rope(shape(k)), shape(v)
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

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=1500)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "build"))
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--corpus", default=os.path.join(os.path.dirname(__file__), "build", "corpus.txt"))
    args = ap.parse_args()
    torch.set_num_threads(max(1, os.cpu_count() or 1))
    random.seed(7); torch.manual_seed(7)

    os.makedirs(args.out, exist_ok=True)
    sp_prefix = os.path.join(args.out, "tokenizer")
    if not os.path.exists(sp_prefix + ".model"):
        import sentencepiece as spm
        spm.SentencePieceTrainer.train(
            input=args.corpus, model_prefix=sp_prefix, vocab_size=4000,
            model_type="bpe", character_coverage=0.9995, byte_fallback=True)
    import sentencepiece as spm
    sp = spm.SentencePieceProcessor(model_file=sp_prefix + ".model")
    text = open(args.corpus, encoding="utf-8").read()
    vocab = list(range(sp.vocab_size()))
    ids = torch.tensor(sp.encode(text), dtype=torch.long)
    split = int(len(ids) * 0.95)
    train, val = ids[:split], ids[split:]
    print(f"corpus tokens={len(ids)} vocab={len(vocab)} train={len(train)} val={len(val)}", flush=True)

    ctx, batch = 128, 16
    model = TinyLM(len(vocab), ctx=ctx)
    print(f"parameters={sum(p.numel() for p in model.parameters())/1e6:.2f}M", flush=True)
    if args.resume:
        ckpt = torch.load(os.path.join(args.out, "aideal-tiny-v0.pt"), map_location="cpu", weights_only=False)
        model.load_state_dict(ckpt["state"])
        print(f"resumed from step {ckpt['step']} val {ckpt['val_loss']:.3f}", flush=True)
    opt = torch.optim.AdamW(model.parameters(), lr=1.5e-3, weight_decay=0.01, betas=(0.9, 0.95))
    warmup = 100
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda st: (st + 1) / warmup if st < warmup
        else 0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * (st - warmup) / max(1, args.steps - warmup))))

    def get_batch(data):
        ix = torch.randint(0, len(data) - ctx - 1, (batch,))
        x = torch.stack([data[i:i + ctx] for i in ix])
        y = torch.stack([data[i + 1:i + ctx + 1] for i in ix])
        return x, y

    @torch.no_grad()
    def val_loss():
        model.eval(); losses = []
        for _ in range(20):
            x, y = get_batch(val)
            with torch.autocast("cpu", dtype=torch.bfloat16):
                losses.append(F.cross_entropy(model(x).reshape(-1, len(vocab)), y.reshape(-1)).item())
        model.train()
        return sum(losses) / len(losses)

    t0 = time.time()
    for step in range(1, args.steps + 1):
        x, y = get_batch(train)
        with torch.autocast("cpu", dtype=torch.bfloat16):
            loss = F.cross_entropy(model(x).reshape(-1, len(vocab)), y.reshape(-1))
        opt.zero_grad(); loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step(); sched.step()
        if step % 100 == 0 or step == 1:
            vl = val_loss()
            print(f"step {step}/{args.steps} train {loss.item():.3f} val {vl:.3f} "
                  f"ppl {math.exp(vl):.1f} elapsed {time.time()-t0:.0f}s", flush=True)
            os.makedirs(args.out, exist_ok=True)
            torch.save({"state": model.state_dict(), "vocab": vocab, "ctx": ctx,
                        "step": step, "val_loss": vl},
                       os.path.join(args.out, "aideal-tiny-v0.pt"))
    print("done", flush=True)

if __name__ == "__main__":
    main()

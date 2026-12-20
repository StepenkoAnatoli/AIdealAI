#!/usr/bin/env python3
"""LoRA fine-tune Qwen3 on the compiled AIdealAI agent training rows.

Each row in training/build/{train,dev}.jsonl already carries the exact compiled
system prompt for its preset (`system`) plus user/assistant `messages`. The
trainer adds the chat template, masks everything except assistant content, and
trains a LoRA adapter on the train split, stopping on dev loss. The test split
is never read here; evaluate it separately with EVAL.md and report once.

Install (GPU machine recommended; CPU works for --smoke only):
    pip install torch transformers peft
Run:
    python agent/train.py --build-dir agent/training/build --out agent/training/adapter
Smoke test the whole loop on a tiny randomly initialised model (no 0.6B download):
    python agent/train.py --smoke --build-dir agent/training/build
"""
import argparse, json, math, random, sys, time
from pathlib import Path


def read_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def apply_template(tokenizer, messages, add_generation_prompt=False):
    try:
        return tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=add_generation_prompt,
            enable_thinking=False)
    except TypeError:
        return tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=add_generation_prompt)


def find_subsequence(haystack, needle, start):
    if not needle:
        return -1
    n = len(needle)
    for i in range(start, len(haystack) - n + 1):
        if haystack[i:i + n] == needle:
            return i
    return -1


def encode_example(tokenizer, row, max_len):
    """Token ids plus labels; only assistant content (and its end token) is learned."""
    messages = [{"role": "system", "content": row["system"]}] + row["messages"]
    text = apply_template(tokenizer, messages, add_generation_prompt=False)
    enc = tokenizer(text, add_special_tokens=False)
    ids = enc["input_ids"]
    labels = [-100] * len(ids)
    cursor = 0
    for message in messages:
        if message["role"] != "assistant":
            continue
        content_ids = tokenizer(message["content"], add_special_tokens=False)["input_ids"]
        at = find_subsequence(ids, content_ids, cursor)
        if at < 0:
            raise RuntimeError(f"{row['id']}: assistant content not found in templated text")
        labels[at:at + len(content_ids)] = ids[at:at + len(content_ids)]
        end = at + len(content_ids)
        im_end = tokenizer.convert_tokens_to_ids("<|im_end|>")
        if isinstance(im_end, int) and im_end >= 0 and end < len(ids) and ids[end] == im_end:
            labels[end] = ids[end]
            end += 1
        cursor = end
    if not any(label != -100 for label in labels):
        raise RuntimeError(f"{row['id']}: no assistant tokens to learn")
    ids, labels = ids[:max_len], labels[:max_len]
    if not any(label != -100 for label in labels):
        return None  # prompt filled the whole window; no assistant token to learn from
    return {"input_ids": ids, "labels": labels}


def make_batch(tokenizer, examples, device):
    import torch
    pad_id = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else tokenizer.eos_token_id
    width = max(len(e["input_ids"]) for e in examples)
    input_ids, labels, attention = [], [], []
    for e in examples:
        pad = width - len(e["input_ids"])
        input_ids.append(e["input_ids"] + [pad_id] * pad)
        labels.append(e["labels"] + [-100] * pad)
        attention.append([1] * len(e["input_ids"]) + [0] * pad)
    return {
        "input_ids": torch.tensor(input_ids, dtype=torch.long, device=device),
        "labels": torch.tensor(labels, dtype=torch.long, device=device),
        "attention_mask": torch.tensor(attention, dtype=torch.long, device=device),
    }


def evaluate_loss(model, tokenizer, rows, device, max_len, batch_size=2):
    import torch
    model.eval()
    total_nll, total_tokens = 0.0, 0
    encoded = [e for r in rows if (e := encode_example(tokenizer, r, max_len)) is not None]
    if not encoded:
        raise RuntimeError(f"No dev rows fit inside max_len={max_len}; raise --max-len")
    with torch.no_grad():
        for i in range(0, len(encoded), batch_size):
            batch = make_batch(tokenizer, encoded[i:i + batch_size], device)
            out = model(**batch)
            tokens = int((batch["labels"] != -100).sum().item())
            total_nll += float(out.loss.item()) * tokens
            total_tokens += tokens
    return total_nll / max(total_tokens, 1)


def tiny_model(tokenizer, args):
    """A tiny randomly initialised Qwen3 for --smoke: same code path, seconds on CPU."""
    from transformers import AutoModelForCausalLM, Qwen3Config
    vocab = len(tokenizer)
    config = Qwen3Config(
        vocab_size=vocab, hidden_size=64, intermediate_size=128,
        num_hidden_layers=2, num_attention_heads=4, num_key_value_heads=2,
        head_dim=16, max_position_embeddings=4096, tie_word_embeddings=True,
        bos_token_id=tokenizer.bos_token_id, eos_token_id=tokenizer.eos_token_id,
        pad_token_id=tokenizer.pad_token_id or tokenizer.eos_token_id,
    )
    return AutoModelForCausalLM.from_config(config)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--build-dir", default="agent/training/build")
    ap.add_argument("--out", default="agent/training/adapter")
    ap.add_argument("--model", default="Qwen/Qwen3-0.6B")
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--dropout", type=float, default=0.05)
    ap.add_argument("--accum", type=int, default=8)
    ap.add_argument("--max-len", type=int, default=3200)
    ap.add_argument("--eval-every", type=int, default=10, help="optimizer steps between dev evaluations")
    ap.add_argument("--patience", type=int, default=3, help="dev evaluations without improvement before stopping")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--smoke", action="store_true", help="tiny random model, few steps, no base model download")
    ap.add_argument("--smoke-steps", type=int, default=4)
    args = ap.parse_args()

    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        from peft import LoraConfig, get_peft_model
    except ImportError as err:
        sys.exit(f"Missing training dependency: {err}. Install with: pip install torch transformers peft")

    build = Path(args.build_dir)
    for name in ("train.jsonl", "dev.jsonl"):
        if not (build / name).exists():
            sys.exit(f"Missing {build / name}. Run: node agent/training/build.cjs --write")
    train_rows = read_jsonl(build / "train.jsonl")
    dev_rows = read_jsonl(build / "dev.jsonl")
    if args.smoke:
        train_rows, dev_rows, args.epochs, args.accum = train_rows[:4], dev_rows[:2], 1, 1
        args.eval_every, args.patience = 2, 2

    random.seed(args.seed)
    torch.manual_seed(args.seed)
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if args.smoke:
        model = tiny_model(tokenizer, args).to(device)
    else:
        dtype = torch.bfloat16 if device.type == "cuda" else torch.float32
        model = AutoModelForCausalLM.from_pretrained(args.model, dtype=dtype).to(device)
        model.gradient_checkpointing_enable()
        model.config.use_cache = False
    lora = LoraConfig(
        r=args.rank, lora_alpha=args.alpha, lora_dropout=args.dropout, bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(model, lora)
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"device={device.type} train={len(train_rows)} dev={len(dev_rows)} trainable_params={trainable}", flush=True)

    encoded_train = [e for r in train_rows if (e := encode_example(tokenizer, r, args.max_len)) is not None]
    skipped = len(train_rows) - len(encoded_train)
    if skipped:
        print(f"skipped {skipped} train rows longer than max_len={args.max_len} (no assistant tokens left)", flush=True)
    if not encoded_train:
        sys.exit("No train rows fit inside max_len; raise --max-len")
    optimizer = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=args.lr)
    steps_per_epoch = math.ceil(len(encoded_train) / args.accum)
    total_steps = max(1, args.epochs * steps_per_epoch)
    warmup = max(1, int(0.06 * total_steps))

    def lr_at(step):
        if step < warmup:
            return args.lr * (step + 1) / warmup
        progress = (step - warmup) / max(1, total_steps - warmup)
        return args.lr * max(0.1, 0.5 * (1 + math.cos(math.pi * progress)))

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    best_dev, best_step, stale, step = float("inf"), 0, 0, 0
    history, started = [], time.time()
    stop = False
    for epoch in range(1, args.epochs + 1):
        model.train()
        order = list(range(len(encoded_train)))
        random.shuffle(order)
        running = 0.0
        optimizer.zero_grad()
        for pos, idx in enumerate(order):
            batch = make_batch(tokenizer, [encoded_train[idx]], device)
            loss = model(**batch).loss / args.accum
            loss.backward()
            running += float(loss.item())
            if (pos + 1) % args.accum == 0 or pos == len(order) - 1:
                torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 1.0)
                for group in optimizer.param_groups:
                    group["lr"] = lr_at(step)
                optimizer.step()
                optimizer.zero_grad()
                step += 1
                if step % args.eval_every == 0 or step == total_steps or (args.smoke and step >= args.smoke_steps):
                    dev = evaluate_loss(model, tokenizer, dev_rows, device, args.max_len)
                    entry = {"step": step, "epoch": epoch, "train_loss": round(running / ((pos % args.accum) + 1), 5),
                             "dev_nll": round(dev, 5), "lr": round(lr_at(step), 8)}
                    history.append(entry)
                    print(json.dumps(entry), flush=True)
                    if dev < best_dev - 1e-4:
                        best_dev, best_step, stale = dev, step, 0
                        model.save_pretrained(out)
                        tokenizer.save_pretrained(out)
                    else:
                        stale += 1
                    if stale >= args.patience or (args.smoke and step >= args.smoke_steps):
                        stop = True
                        break
                    model.train()
                running = 0.0
            if stop:
                break
        if stop:
            break

    tokenizer.save_pretrained(out)
    report = {
        "base_model": "tiny-random-qwen3" if args.smoke else args.model,
        "adapter": str(out), "seed": args.seed, "smoke": args.smoke,
        "train_rows": len(train_rows), "dev_rows": len(dev_rows), "trainable_params": trainable,
        "best_step": best_step, "best_dev_nll": round(best_dev, 5),
        "elapsed_seconds": round(time.time() - started, 1), "history": history,
        "note": "Dev split used for early stopping; test split was not used. Score test once with EVAL.md.",
    }
    (out / "training_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"best_dev_nll={best_dev:.4f} step={best_step} saved={out} seconds={report['elapsed_seconds']}", flush=True)


if __name__ == "__main__":
    main()

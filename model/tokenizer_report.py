#!/usr/bin/env python3
"""How much a SentencePiece tokenizer costs per language on the business benchmark.

For each language: mean prompt tokens, tokens per character, the share of
tokens that are byte fallback or unknown, and how many prompts exceed the
context or reference answers exceed the 80-token reply budget that
generate.py allows. A tokenizer trained without Hebrew spells Hebrew letter
by letter in UTF-8 bytes (two tokens per letter), which shows up here as a
byte share near 1.

Usage:
  python model/tokenizer_report.py TOKENIZER.model [--ctx 256] [--reply-tokens 80]
  python model/tokenizer_report.py --proxy TEXT_FILE...   train a stand-in with
      train.py's recipe (BPE, vocab 6000, coverage 0.9995, byte fallback) on the
      given text first, for when the real tokenizer is not at hand
"""
import argparse
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import business_tasks as bt  # noqa: E402

PROMPT = "User: {q}\nAidal:"


from spm_lines import max_sentence_length  # noqa: E402  (kept here too for tokenizer_report's callers)


def train_proxy(text_files, prefix, vocab_size=6000):
    import sentencepiece as spm
    spm.SentencePieceTrainer.train(
        input=",".join(map(str, text_files)), model_prefix=str(prefix), vocab_size=vocab_size,
        model_type="bpe", character_coverage=0.9995, byte_fallback=True,
        user_defined_symbols=["<|end|>"], minloglevel=2, max_sentence_length=max_sentence_length(text_files))
    return Path(f"{prefix}.model")


def report(sp, items, ctx=256, reply_tokens=80):
    out = {}
    for lang in bt.LANGS:
        rows = [x for x in items if x["lang"] == lang]
        prompts = [sp.encode(PROMPT.format(q=x["q"])) for x in rows]
        answers = [sp.encode(x["answer"]) for x in rows]
        ids = [i for p in prompts for i in p]
        chars = sum(len(PROMPT.format(q=x["q"])) for x in rows)
        out[lang] = {
            "items": len(rows),
            "mean_prompt_tokens": round(len(ids) / len(rows), 1),
            "max_prompt_tokens": max(map(len, prompts)),
            "tokens_per_character": round(len(ids) / chars, 3),
            "byte_fallback_share": round(sum(sp.is_byte(i) for i in ids) / len(ids), 3),
            "unknown_share": round(sum(sp.is_unknown(i) for i in ids) / len(ids), 3),
            "prompts_over_context": sum(len(p) > ctx for p in prompts),
            "reference_answers_over_reply_budget": sum(len(a) > reply_tokens for a in answers),
            "prompt_plus_reference_over_context": sum(len(p) + len(a) > ctx for p, a in zip(prompts, answers)),
        }
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("tokenizer", nargs="?", type=Path)
    parser.add_argument("--proxy", nargs="+", type=Path)
    parser.add_argument("--ctx", type=int, default=256)
    parser.add_argument("--reply-tokens", type=int, default=80)
    args = parser.parse_args()
    import sentencepiece as spm
    with tempfile.TemporaryDirectory() as tmp:
        if args.proxy:
            path, kind = train_proxy(args.proxy, Path(tmp) / "proxy"), "proxy trained on " + ", ".join(map(str, args.proxy))
        elif args.tokenizer:
            path, kind = args.tokenizer, str(args.tokenizer)
        else:
            parser.error("give a tokenizer or --proxy")
        sp = spm.SentencePieceProcessor(model_file=str(path))
        result = {"tokenizer": kind, "vocab_size": sp.vocab_size(), "ctx": args.ctx,
                  "reply_tokens": args.reply_tokens, "by_language": report(sp, bt.eval_set(), args.ctx, args.reply_tokens)}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

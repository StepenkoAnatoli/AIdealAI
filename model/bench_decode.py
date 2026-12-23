"""Second decoding column for re-scoring: greedy with repetition penalty 1.0.

Declared on 23 December 2026, before any checkpoint was scored, and approved by the
owner with the v9 phase. The frozen benchmarks decode greedily with repetition penalty
1.2 on every token already seen, the prompt included, which pushes a reply away from the
question's numbers and the JSON skeleton it must copy (the v9 design's "Cautions", in PR #19's
research at commit 1ba79bf). This column decodes the same English items without the penalty, so the two
can be compared. It is a column beside the frozen results, never in place of them: the
frozen files (benchmark_v2.py, bench_v2_generate.py, benchmark_v3.py and their items) are
not changed, and this module only imports them.

Usage: python3 model/bench_decode.py run <checkpoint or folder> --out <folder>
writes <out>/v2/strict-en.replies.jsonl, <out>/v2/report-en.json,
<out>/v3/numeric-en.replies.jsonl and <out>/v3/report-en.json (rescore.sh uses <run>/p1.0).
"""
import argparse
import json
from pathlib import Path

PENALTY = 1.0


def decoder_sha256():
    """This file's hash: the second column's reports record which decoder wrote them (Fable's review of #29)."""
    import hashlib
    return hashlib.sha256(Path(__file__).resolve().read_bytes()).hexdigest()


METHOD = "greedy, repetition penalty 1.0 (second column; the frozen column is 1.2)"
LANG = "en"


def generate(model, sp, prompt, max_new=80, penalty=PENALTY):
    """bench_v2_generate.generate with the penalty as a parameter: at 1.2 it gives the frozen
    column's replies, at 1.0 plain greedy (dividing or multiplying by 1.0 changes nothing)."""
    import torch
    with torch.no_grad():
        ids = sp.encode(prompt)
        out = []
        end = sp.piece_to_id("<|end|>")
        for _ in range(max_new):
            logits = model(torch.tensor([ids[-model.ctx:]]))[0, -1].clone()
            if penalty != 1.0:
                for seen in set(ids):
                    logits[seen] = logits[seen] / penalty if logits[seen] > 0 else logits[seen] * penalty
            nxt = int(torch.argmax(logits))
            if nxt == end and end != sp.unk_id():
                return sp.decode(out).strip(), "end"
            ids.append(nxt)
            out.append(nxt)
        return sp.decode(out).strip(), "limit"


def _write(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def run_checkpoint(path, out_dir):
    """English v2 strict and v3 numeric, scored by the frozen scorers, in the frozen layout."""
    import benchmark_v2 as b2
    import benchmark_v3 as b3
    from bench_v2_generate import load
    ckpt = path / "aidal-best.pt" if path.is_dir() else path
    model, sp = load(ckpt)
    checkpoint = {"path": str(ckpt), "sha256": b2.sha256(ckpt),
                  "tokenizer_sha256": b2.sha256(Path(ckpt).with_name("tokenizer.model")),
                  "parameters": sum(p.numel() for p in model.parameters()), "ctx": model.ctx}
    reports = {}
    for b, name, prefix, tokens, fields in (
            (b2, "v2", "strict", b2.STRICT_TOKENS, ("family", "split")),
            (b3, "v3", "numeric", b3.NEW_TOKENS, ("pair", "family", "variant", "role"))):
        d = out_dir / name
        d.mkdir(parents=True, exist_ok=True)
        items, rows, replies = b.tasks.load(LANG), [], {}
        for x in items:
            prompt = b.PROMPT.format(q=x["prompt"])
            reply, stop = generate(model, sp, prompt, tokens)
            ok, category, reason = b.safe_score(x, reply)
            replies[x["id"]] = reply
            n = len(sp.encode(prompt))
            rows.append({"id": x["id"], **{k: x[k] for k in fields}, "stop": stop, "prompt_tokens": n,
                         "truncated": n > model.ctx, "passed": ok, "category": category, "reason": reason,
                         "reply": reply})
        _write(d / f"{prefix}-{LANG}.replies.jsonl", rows)
        meta = {"benchmark": b.BENCHMARK, "manifest": b.check_manifest(), "code_sha256": b.code_sha256(),
                "checkpoint": checkpoint, "lang": LANG}
        over = sum(r["truncated"] for r in rows)
        if name == "v2":
            report = dict(meta, decoding={"method": METHOD, "code_sha256": decoder_sha256(), "prompt": b.PROMPT, "strict_new_tokens": tokens},
                          strict=b.score_replies(items, replies), strict_prompts_over_context=over)
        else:
            report = dict(meta, decoding={"method": METHOD, "code_sha256": decoder_sha256(), "prompt": b.PROMPT, "new_tokens": tokens},
                          numeric=b.score_replies(items, replies), prompts_over_context=over)
        (d / f"report-{LANG}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        reports[name] = report
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="decode English v2 strict and v3 at penalty 1.0")
    run.add_argument("checkpoint", type=Path)
    run.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    reports = run_checkpoint(args.checkpoint, args.out)
    print(json.dumps({"v2 decision pairs": reports["v2"]["strict"]["eval"]["decisions"]["pairs"],
                      "v3 pairs": reports["v3"]["numeric"]["pairs"]}, indent=2))


if __name__ == "__main__":
    main()

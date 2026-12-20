#!/usr/bin/env python3
"""Run the 20 fixed checks in evals/cases.json against the base model or an adapter.

The system prompt is built the same way the desktop app builds it with
AIDEAL_PROFILE: the compiled preset from agent/render.cjs, the shared simulation
facts in world-context.cjs, then JSON.stringify(evals/world.json). The shared
prefix is prefilled once and its KV cache is reused for every case, so a CPU run
costs one long prefill plus short greedy generations instead of 20 prefills.

This measures only the fixed text checks. It does not run the EVAL.md rubric and
is not a substitute for a human or judge-model review.

Run (after node agent/training/build.cjs --write):
  python agent/eval_fixed.py --adapter agent/training/adapter-layer27 \
      --out agent/training/eval-adapter.json
  python agent/eval_fixed.py --out agent/training/eval-base.json

Use --cases with another case file in the same shape to run a probe set:
  python agent/eval_fixed.py --cases agent/training/probes/paraphrase-2026-12-20.json \
      --out agent/training/eval-runs/probe.json
"""
import argparse
import copy
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM


def render_context(profile, root):
    """Return (system, world_json) exactly as the Node code builds them.
    The system is the compiled preset prompt plus the shared simulation facts; the
    world JSON follows it, as server.cjs and evals/prompt.cjs send it.
    """
    root = Path(root).resolve()
    script = (
        "const fs=require('fs');"
        "const r=require(process.argv[1]);"
        "const wc=require(process.argv[4]).worldContext;"
        "const world=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));"
        "process.stdout.write(JSON.stringify({"
        "system:r.render(r.loadProfile(),r.loadPreset(process.argv[3])).system+wc,"
        "world:JSON.stringify(world)}));"
    )
    out = subprocess.check_output(
        ["node", "-e", script, str(root / "agent" / "render.cjs"),
         str(root / "evals" / "world.json"), profile, str(root / "world-context.cjs")],
        cwd=root, text=True, encoding="utf-8")
    data = json.loads(out)
    return data["system"], data["world"]


def template(tokenizer, messages, add_generation_prompt):
    try:
        return tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=add_generation_prompt,
            enable_thinking=False)
    except TypeError:
        return tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=add_generation_prompt)


def grade_rows(root, rows):
    """Use the repo's evals/check.cjs so grading matches node evals/run.cjs."""
    script = (
        "const fs=require('fs');"
        "const {gradeCase}=require(process.argv[1]);"
        "const rows=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));"
        "process.stdout.write(JSON.stringify(rows.map(r=>{"
        "const g=gradeCase({assert:r.assert},r.output);"
        "return {pass:g.pass,failed:g.failed};})));"
    )
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False)
        tmp = f.name
    try:
        out = subprocess.check_output(
            ["node", "-e", script, str(root / "evals" / "check.cjs"), tmp],
            cwd=root, text=True, encoding="utf-8")
        return json.loads(out)
    finally:
        try:
            Path(tmp).unlink()
        except OSError:
            pass


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="Qwen/Qwen3-0.6B")
    ap.add_argument("--adapter", default=None)
    ap.add_argument("--profile", default="overall")
    ap.add_argument("--cases", default="evals/cases.json")
    ap.add_argument("--max-new-tokens", type=int, default=160)
    ap.add_argument("--limit", type=int, default=0, help="grade only the first N cases (smoke)")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    root = Path(__file__).resolve().parent.parent
    if args.threads > 0:
        torch.set_num_threads(args.threads)
    if hasattr(torch, "set_flush_denormal"):
        torch.set_flush_denormal(True)

    system, world_json = render_context(args.profile, root)
    system = system + world_json
    cases = json.loads((root / args.cases).read_text(encoding="utf-8"))
    if args.limit > 0:
        cases = cases[:args.limit]

    tok = AutoTokenizer.from_pretrained(args.model)
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    prefix_text = template(tok, [{"role": "system", "content": system}], False)
    prefix_ids = tok(prefix_text, return_tensors="pt", add_special_tokens=False).input_ids
    print(f"profile={args.profile} prefix_tokens={prefix_ids.shape[1]} cases={len(cases)}", flush=True)

    base = AutoModelForCausalLM.from_pretrained(args.model, dtype=torch.float32)
    model = base
    if args.adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(base, args.adapter)
    model.eval()

    t0 = time.time()
    with torch.no_grad():
        prefix_cache = model(input_ids=prefix_ids, use_cache=True).cache
    print(f"prefill {time.time() - t0:.1f}s", flush=True)

    results = []
    for i, case in enumerate(cases):
        msgs = [{"role": "system", "content": system},
                {"role": "user", "content": case["vars"]["question"]}]
        full = template(tok, msgs, True)
        ids = tok(full, return_tensors="pt", add_special_tokens=False).input_ids
        assert ids[0, :prefix_ids.shape[1]].tolist() == prefix_ids[0].tolist(), case["description"]
        suffix_ids = ids[:, prefix_ids.shape[1]:]
        cache = copy.deepcopy(prefix_cache)
        generated, next_ids = [], suffix_ids
        t1 = time.time()
        with torch.no_grad():
            for _ in range(args.max_new_tokens):
                out = model(input_ids=next_ids, cache=cache, use_cache=True)
                cache = out.cache
                next_id = out.logits[:, -1, :].argmax(dim=-1, keepdim=True)
                if next_id.item() == tok.eos_token_id:
                    break
                generated.append(next_id.item())
                next_ids = next_id
        output = tok.decode(generated, skip_special_tokens=True).strip()
        results.append({
            "description": case["description"],
            "category": case["metadata"]["category"],
            "assert": case["assert"],
            "output": output,
            "tokens": len(generated),
            "seconds": round(time.time() - t1, 1),
            "hit_max": len(generated) >= args.max_new_tokens,
        })
        print(f"{i + 1}/{len(cases)} {case['metadata']['category']} {len(generated)}tok "
              f"{time.time() - t1:.0f}s :: {output[:150]!r}", flush=True)

    graded = grade_rows(root, results)
    for row, g in zip(results, graded):
        row["pass"], row["failed"] = g["pass"], g["failed"]
    summary = {}
    for row in results:
        s = summary.setdefault(row["category"], {"passed": 0, "total": 0})
        s["total"] += 1
        s["passed"] += int(row["pass"])
    passed = sum(int(r["pass"]) for r in results)
    report = {
        "method": "fixed-checks-greedy-cached-prefix",
        "note": ("20 fixed text checks only, not the EVAL.md rubric. Greedy decoding with "
                 "the shared system+world prefix KV cache; not the app's sampling settings."),
        "base_model": args.model,
        "adapter": args.adapter,
        "profile": args.profile,
        "max_new_tokens": args.max_new_tokens,
        "passed": passed,
        "total": len(results),
        "summary": summary,
        "elapsed_seconds": round(time.time() - t0, 1),
        "results": results,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n{passed}/{len(results)}")
    for category, s in summary.items():
        print(f"{category:10} {s['passed']}/{s['total']}")
    print(f"wrote {out}", flush=True)


if __name__ == "__main__":
    main()

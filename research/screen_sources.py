#!/usr/bin/env python3
"""Screen GitHub repos (via Muse github connector) + Hugging Face models/datasets/spaces.
Output: screened.json + screened.csv (deterministic licence classification below).
Reproduce: python3 research/screen_sources.py  # writes both files next to the script
Only records metadata; license decision made downstream. No code copied."""
import json, subprocess, urllib.request, urllib.parse, time, pathlib, sys
OUT = pathlib.Path(__file__).parent / "screened.json"

GH_QUERIES = [
    ("llm-inference", "topic:llm-inference stars:>200"),
    ("llm", "topic:llm stars:>2000"),
    ("ai-agents", "topic:ai-agents stars:>500"),
    ("agents", "topic:agents stars:>1000 language:python"),
    ("rag", "topic:rag stars:>500"),
    ("retrieval-augmented-generation", "topic:retrieval-augmented-generation stars:>200"),
    ("vector-database", "topic:vector-database stars:>200"),
    ("embeddings", "topic:embeddings stars:>300"),
    ("mcp", "topic:mcp stars:>300"),
    ("model-context-protocol", "topic:model-context-protocol stars:>200"),
    ("llm-evaluation", "topic:llm-evaluation stars:>100"),
    ("benchmark", "topic:benchmark llm stars:>500"),
    ("fine-tuning", "topic:fine-tuning llm stars:>300"),
    ("lora", "topic:lora stars:>300"),
    ("rlhf", "topic:rlhf stars:>200"),
    ("chatbot", "topic:chatbot llm stars:>1000"),
    ("local-ai", '"local llm" stars:>500'),
    ("android-llm", "android llm inference stars:>50"),
    ("llama-cpp", "topic:llama-cpp stars:>100"),
    ("gguf", "topic:gguf stars:>50"),
    ("speech", "topic:speech-to-text stars:>500"),
    ("tts", "topic:text-to-speech stars:>500"),
    ("multimodal", "topic:multimodal llm stars:>500"),
    ("memory", '"llm memory" stars:>200'),
    ("guardrails", "topic:guardrails llm stars:>50"),
    ("prompt-engineering", "topic:prompt-engineering stars:>1000"),
    ("simulation", "topic:agent-based-modeling stars:>200"),
    ("hebrew-nlp", "hebrew nlp stars:>20"),
    ("knowledge-graph", "topic:knowledge-graph llm stars:>200"),
    ("document-ai", "topic:document-understanding stars:>200"),
    ("code-assistant", "topic:code-assistant stars:>500"),
    ("reasoning", '"llm reasoning" stars:>300'),
]

def gh_search(query, per=100):
    args = json.dumps({"query": query, "perPage": per, "sort": "stars", "minimal_output": False})
    r = subprocess.run(["/opt/hatch/bin/github", "call-read-tool", "--name", "search_repositories",
                        "--arguments-json", args], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        print("GH FAIL", query, r.stderr[:300], file=sys.stderr); return []
    d = json.loads(r.stdout)
    txt = d["result"]["content"][0]["text"]
    return json.loads(txt).get("items", [])

records = {}
for cat, q in GH_QUERIES:
    items = gh_search(q)
    print(f"github {cat}: {len(items)}")
    for it in items:
        key = "gh:" + it["full_name"].lower()
        lic = (it.get("license") or {}).get("spdx_id")
        if key in records:
            if cat not in records[key]["categories"]: records[key]["categories"].append(cat)
            continue
        records[key] = {
            "source": "github", "name": it["full_name"], "url": it["html_url"],
            "description": (it.get("description") or "")[:300], "license": lic,
            "stars": it.get("stargazers_count"), "forks": it.get("forks_count"),
            "language": it.get("language"), "pushed_at": it.get("pushed_at"),
            "archived": it.get("archived"), "topics": it.get("topics", [])[:12],
            "categories": [cat],
        }
    time.sleep(0.3)

HF = [
    ("models", "text-generation", {"pipeline_tag": "text-generation", "sort": "downloads"}),
    ("models", "image-text-to-text", {"pipeline_tag": "image-text-to-text", "sort": "downloads"}),
    ("models", "feature-extraction", {"pipeline_tag": "feature-extraction", "sort": "downloads"}),
    ("models", "sentence-similarity", {"pipeline_tag": "sentence-similarity", "sort": "downloads"}),
    ("models", "automatic-speech-recognition", {"pipeline_tag": "automatic-speech-recognition", "sort": "downloads"}),
    ("models", "text-to-speech", {"pipeline_tag": "text-to-speech", "sort": "downloads"}),
    ("models", "gguf", {"search": "GGUF", "sort": "downloads"}),
    ("models", "hebrew", {"search": "hebrew", "sort": "downloads"}),
    ("datasets", "instruction", {"search": "instruction", "sort": "downloads"}),
    ("datasets", "reasoning", {"search": "reasoning", "sort": "downloads"}),
    ("datasets", "hebrew", {"search": "hebrew", "sort": "downloads"}),
    ("spaces", "llm", {"search": "llm", "sort": "likes"}),
]
for kind, cat, params in HF:
    params = dict(params, limit=100, direction=-1, full="false")
    url = f"https://huggingface.co/api/{kind}?" + urllib.parse.urlencode(params)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "AIdealAI-research/1.0"})
        items = json.loads(urllib.request.urlopen(req, timeout=60).read())
    except Exception as e:
        print("HF FAIL", kind, cat, e, file=sys.stderr); continue
    print(f"hf {kind}/{cat}: {len(items)}")
    for it in items:
        name = it.get("id") or it.get("modelId")
        if not name: continue
        key = f"hf-{kind}:{name.lower()}"
        tags = it.get("tags", []) or []
        lic = next((t.split(":", 1)[1] for t in tags if t.startswith("license:")), None)
        if key in records:
            if cat not in records[key]["categories"]: records[key]["categories"].append(cat)
            continue
        records[key] = {
            "source": f"huggingface-{kind}", "name": name,
            "url": f"https://huggingface.co/{'datasets/' if kind=='datasets' else 'spaces/' if kind=='spaces' else ''}{name}",
            "description": "", "license": lic, "downloads": it.get("downloads"),
            "likes": it.get("likes"), "gated": it.get("gated"), "private": it.get("private"),
            "pipeline_tag": it.get("pipeline_tag"), "last_modified": it.get("lastModified"),
            "tags": [t for t in tags if not t.startswith(("dataset:", "base_model:"))][:15],
            "categories": [cat],
        }
    time.sleep(0.3)

out = sorted(records.values(), key=lambda r: (-(r.get("stars") or r.get("downloads") or 0)))
OUT.write_text(json.dumps(out, indent=1))
from collections import Counter
print("TOTAL deduped:", len(out))
print(Counter(r["source"] for r in out))
print("licenses:", Counter(r["license"] for r in out).most_common(25))
print("with license:", sum(1 for r in out if r["license"] and r["license"] != "NOASSERTION"))


# --- Deterministic CSV inventory + licence classification (the committed screened.csv) ---
import csv
PERMISSIVE = {"mit","apache-2.0","bsd-2-clause","bsd-3-clause","cc-by-4.0","cc-by-3.0",
              "cc0-1.0","odc-by","mpl-2.0","epl-2.0","isc","unlicense","bsl-1.0","ofl-1.1"}
COPYLEFT = {"gpl-2.0","gpl-3.0","agpl-3.0","lgpl-2.1","lgpl-3.0","cc-by-sa-4.0","cc-by-sa-3.0"}
def license_class(lic):
    lic = (lic or "").strip().lower()
    if lic in PERMISSIVE: return "permissive"
    if lic in COPYLEFT: return "copyleft"
    return "restricted-or-unknown"
csv_path = pathlib.Path(__file__).parent / "screened.csv"
with csv_path.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["source","name","url","license","license_class","stars","downloads","likes",
                "language_or_pipeline","updated","categories","description"])
    for r in out:
        w.writerow([r.get("source"), r.get("name"), r.get("url"), r.get("license") or "",
                    license_class(r.get("license")), r.get("stars") or "", r.get("downloads") or "",
                    r.get("likes") or "", r.get("language") or r.get("pipeline_tag") or "",
                    r.get("last_modified") or r.get("updated") or "",
                    ";".join(r.get("categories") or []), (r.get("description") or "")[:200]])
print("license classes:", Counter(license_class(r.get("license")) for r in out))

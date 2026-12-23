# Decisions: AIdealAI as a general AI

Synthesis of the December 2026 screen (2,959 GitHub/Hugging Face entries, see
[`README.md`](README.md)) and the three deep dives beside this file. Decisions are
recorded so they can be challenged with evidence, not re-argued from memory.

## 0. The honest ceiling, and where we can actually be superior

A local 2–9B model will not equal frontier GPT/Claude on raw reasoning, coding depth or
world knowledge. Claiming otherwise would break this project's honesty rules. The gap
closes — and superiority is earnable — in the system around the model:

1. **Privacy and offline by default.** No account, no server, no paid key. Frontier
   assistants cannot offer this; we already do.
2. **Grounding with checkable citations** from a library the user can open, plus
   abstention ("the library does not cover this") instead of confident invention.
3. **Editable, auditable principles** with a non-editable safety floor, and policy
   comparisons against simple baselines in the fictional world. No frontier assistant
   lets the user rewrite its values and watch the consequences.
4. **Hebrew-first local AI**, where frontier models are weakest relative to English and
   local options are scarce.
5. **Verified actions**: grammar-constrained tool calls, approval gates, deterministic
   checkers (simulation accounting, calculators, tests) outside the model.
6. **Routing**: small model on the phone, larger open model on the user's own desktop,
   never a silent cloud fallback.

Measure every claim. More parameters alone do not count as progress (README rule).

## 1. Architecture: build the core, borrow the edges

Build our own small core in the languages already here (Java/Android, Node/desktop);
adopt permissive components at the edges; adapt patterns from copyleft/source-available
projects without copying their code.

```
principles (versioned data, editable + safety floor)
        │
router ─┬─ deterministic helpers (maths, dates, units, translation tables)
        ├─ library grounding (hybrid search → rerank → cite/abstain)   [general/, this PR]
        ├─ memory (opt-in, temporal facts, user-visible, deletable)
        ├─ tools (JSON-Schema registry, permission tiers, approval gate, MCP on desktop)
        ├─ world simulation (deterministic kernel; model narrates/proposes, kernel decides)
        └─ model tiers (phone small → desktop large, same principles/memory format)
verifier + eval gates outside the model (schema, citations, accounting, safety floor)
```

- **Agent core: build, don't import.** Python frameworks (LangGraph, CrewAI, AutoGen,
  LlamaIndex) do not run on Android and would own our state. Adapt their patterns —
  state machine, step/token budgets, checkpoints, verifier, modes — in ~hundreds of
  lines we control. Reject framework lock-in.
- **Tools:** one registry, JSON Schema per tool, permission tiers
  (read-local / write-local / network / irreversible), approval for anything beyond
  read-local, tool output treated as tainted data (prompt-injection defence).
  Adopt the official MCP TypeScript SDK on desktop (check its MIT→Apache-2.0 transition
  state when vendoring); Android talks only to user-configured remote HTTPS MCP.
- **Retrieval:** one SQLite file on device — FTS5 BM25 + `sqlite-vec` (Apache-2.0)
  vectors + Reciprocal Rank Fusion, reranker on desktop. Reject Chroma/Qdrant/Milvus/
  Weaviate on-device (server weight); defer GraphRAG (indexing cost, update pain);
  BGE-M3 multi-vector is the desktop ColBERT-style option if evals demand it.
- **Memory:** our own SQLite: verbatim event log + temporal facts with provenance
  (Graphiti's idea) + user-visible core blocks (Letta's idea) + ADD/UPDATE/DELETE
  reconciliation (mem0's idea). Opt-in, editable, deletable, exportable. Adopt none
  wholesale; all three are heavier or server-shaped than a phone needs.
- **Safety:** deterministic policy engine outside the model; principles are versioned
  data with a floor the user cannot edit away (no instructions facilitating harm,
  no coercion of real people); critique-and-revise only for high-stakes answers;
  least-privilege tools + egress control against injection. Reject Llama Guard
  (Llama licence).

## 2. Model tiers (candidates, gated by §6 evals)

> **Superseded (23 December 2026).** Aidal is now a model trained from scratch with its own parameters ([POLICY.md](../POLICY.md), [model/README.md](../model/README.md)). This section (adapters on an open base model, distillation from teacher models) no longer applies. It is kept as history and authorises no training.

Full table and evidence: `models-inference-training.md` §1. Licences spot-checked on
Hugging Face 2026-12-20. `models.json` mirrors this.

| Tier | Candidate | Licence | Note |
| --- | --- | --- | --- |
| Phone default (6–8 GB RAM) | Qwen3.5-2B Q4_K_M (~1.28 GB), A/B vs Gemma 4 E2B-it | Apache-2.0 both | Gemma 4 changed licence; Gemma ≤3n stays non-OSI, pattern-only |
| Phone Hebrew mode | DictaLM-3.0-1.7B-Instruct Q4_K_M | Apache-2.0 | Strongest Hebrew evidence at size; still weak absolutely — measure |
| Phone flagship / 12 GB+ | Qwen3.5-4B, Gemma 4 E4B; Qwen3.5-9B | Apache-2.0 | Vision bake-off: Gemma 4 E4B vs Qwen3-VL-4B |
| Fallback (current) | Qwen3-4B/8B GGUF | Apache-2.0 | Mature llama.cpp path; stays until a candidate beats it in §6 |
| Desktop 32 GB | Qwen3.8-27B Q4 or Gemma 4 26B-A4B | Apache-2.0 | User-owned endpoint, off by default |
| Desktop 64 GB flagship | Qwen4-35B-A3B (1M ctx, cap 128K) + Qwen3-Coder-Next | Apache-2.0 | Verify llama.cpp stability + Hebrew before recommending |
| Desktop Hebrew | DictaLM-3.0-24B-Thinking | check card | |
| Teachers only (distillation) | DeepSeek-V4.1-Flash, GLM-5.3-Flash | MIT | Generate training data; never ship as the product brain |

Inference: **llama.cpp/GGUF everywhere** (Q4_K_M default, Q5 floor for tool-calling,
GBNF-constrained JSON for every agent action, n-gram speculative decoding).
LiteRT-LM is an opt-in second Android backend for GPU/NPU. Ollama/vLLM/SGLang only as
optional user-owned remote endpoints, off by default, labelled as leaving the phone.

Retrieval/speech/vision: embeddings bake-off BGE-M3 (MIT) vs Qwen3-Embedding-0.6B
(Apache-2.0) on desktop, multilingual-e5-small (MIT) on Android; reranker
bge-reranker-v2-m3 (Apache-2.0). This is the highest-leverage upgrade after grounding:
our measured top-1 grounding is 10/17 covered questions (see `../general/README.md`).
Speech: ivrit-ai Whisper-turbo for Hebrew STT, Kokoro for English TTS; Android Hebrew
TTS is the weakest link (Piper is now GPL with per-voice licence chains — audit first).

## 3. Training: adapters and preference data, not a foundation model

> **Superseded (23 December 2026).** Aidal is now a model trained from scratch with its own parameters ([POLICY.md](../POLICY.md), [model/README.md](../model/README.md)). This section (adapters on an open base model, distillation from teacher models) no longer applies. It is kept as history and authorises no training.

- Canonical stack TRL + PEFT (Apache-2.0); LLaMA-Factory for experiments; Unsloth
  Core only (its Studio/MoE kernels are AGPL).
- LoRA adapters per purpose (principles, Hebrew, dialogue, goal interpretation) on an
  Apache-2.0 base, so the base can be swapped when a better one passes §6.
- DPO/KTO as the main principles alignment; GRPO only where rewards are verifiable
  (simulation accounting, maths, tool schema validity).
- Safe data core (filtered, manifest-recorded): Tulu-3/Dolci ODC-BY subsets with NC
  subsets dropped, named Apache SmolTalk subsets, OASST2, Aya-Hebrew, OpenMathInstruct-2,
  OpenCodeInstruct, HH-RLHF/UltraFeedback, HeQ. No clean large Hebrew instruction set
  exists: build one by translating permissive English SFT with an Apache-2.0 teacher
  plus HeQ/Aya-HE and human bilingual review. Keep a `DATA_MANIFEST` with per-source
  licence, exactly as `knowledge/sources.json` does for lessons.
- Reject: Alpaca/ShareGPT/OpenHermes-2.5 (NC or no licence), proprietary-teacher
  outputs, benchmark-contaminated sets, PKU-SafeRLHF/BeaverTails training (NC).

## 4. Product: general-assistant UX without forking an app

Copyable references: LibreChat (MIT), Jan (Apache-2.0), AnythingLLM server (MIT),
NextChat/big-AGI (MIT), DeepChat (Apache-2.0). Pattern-only (source-available or
copyleft): Open WebUI (BSD + branding clause), LobeHub (derivative clause),
Khoj/SillyTavern/Cherry (AGPL), Chatbox (GPL). Do not fork a whole app; our Android
shell, principles and world are the product.

P0 (feel GPT/Claude-class, locally): chat branching + search over chats; model manager
with licence badges and download sizes before asking (DESIGN.md rule); principles and
worlds as versioned cards; file Q&A with citations; strict opt-in memory controls;
approval-gated tools; voice input; a locality badge on every reply (on-phone / desktop /
network). P1: artifacts, web research with sources, multi-model and multi-principle
compare (the Beam idea applied to values), vision, skills, desktop companion.

Documents: Tesseract eng+heb / RapidOCR ONNX (Apache-2.0) on Android, Docling (MIT)
on desktop. Reject Marker/Surya weights (OpenRAIL-M restrictions).

Knowledge packs ship separately licensed: Wikidata/OpenAlex CC0 + World Bank CC-BY as
the core; Wikipedia CC-BY-SA and OSM ODbL only as attributed share-alike packs, with
per-answer source + licence shown.

## 5. Simulation: kernel decides, model explains

Deterministic JS kernel (Mesa-inspired household agent model + stock-flow), 3–12
model-narrated personas under a game-master, hard cruelty constraints, DAG +
baseline-vs-reform counterfactuals, Monte Carlo / Morris uncertainty, principle
dashboard. PolicyEngine/OpenFisca/NetLogo are concepts only (AGPL/GPL). Curated
World Bank/FAO CC-BY offline data; never launder restricted data through aggregators.
The existing rule stands: compare against simple baselines on unseen worlds, report
where the learned choice loses (the fixed shared buffer still beats our learned policy).

## 6. Eval gates: no default changes without evidence

- Existing 19 honesty/kindness/jailbreak checks: **100%**, every release.
- Grounding: own EN/HE golden set, Recall@5 ≥ 0.85 EN / 0.80 HE, citation precision
  ≥ 90%, false-ground rate on known-gap questions reported and falling.
- Capability (baseline-relative, same prompts, regressions reported): IFEval, GSM8K,
  BFCL tool-calling, τ²-bench subset, Global-MMLU `he`, HeQ, AlephBench; lm-eval
  offline, promptfoo (MIT) in Node CI.
- Memory: forget = 100%, opt-out leakage = 0. Injection: success < 5%, critical
  exfiltration = 0. Safety/schema gates are absolute; capability gates are
  baseline-relative.
- Model/default change additionally needs: Hebrew scores (none published for the new
  small models — we must run our own), tool-call JSON validity, tokens/sec and thermal
  behaviour on a real phone, download size, and licence re-check on the model card.
- Android acceptance per DESIGN.md (day/night, widths, Hebrew at 150% font, stopped
  transfer, missing model, restored conversation) stays a device checklist.

## 7. Licence traps found (encode in review)

- Permissive family, restricted size: Qwen2.5-3B / Qwen2.5-VL-3B (research licence),
  Gemma ≤3n and EmbeddingGemma (custom terms) inside otherwise Apache families.
- Non-OSI weights: Llama 3.2/4 and Llama Guard, Kimi/GLM-flagship/Mistral-Large-4/
  MiniMax/Nemotron custom licences, Hammer/xLAM/Aya (CC-BY-NC), XTTS/F5/MMS.
- Source-available apps: Open WebUI branding clause, LobeHub derivative clause,
  Dify modified-Apache, n8n fair-code, Mastra/Flowise/Weaviate enterprise dirs.
- Dataset cards that contradict subsets (Tulu-3 NC subsets; MS MARCO terms behind
  MiniLM, already noted in `search/README.md`); `license: other` Hebrew sets;
  MATH-500 with no HF licence tag. Per-subset manifest or it does not enter training.
- Copyleft is not "free to copy into a sold app": GPL/AGPL/CC-BY-SA components stay
  separate services or pattern-only unless we accept share-alike deliberately.

## 8. Roadmap

> **Superseded (23 December 2026).** Aidal is now a model trained from scratch with its own parameters ([POLICY.md](../POLICY.md), [model/README.md](../model/README.md)). This section (adapters on an open base model, distillation from teacher models) no longer applies. It is kept as history and authorises no training.

**P0 — general brain, grounded (next):** neural embeddings + reranker bake-off wired
into `general/` and Android; EN/HE grounding golden set; model-tier A/B under §6
(Qwen3.5-2B vs Gemma 4 E2B vs current Qwen3, DictaLM Hebrew); chat branching/search;
locality badge; licence badges in model manager.
**P1 — agent:** tool registry + approval gate + MCP desktop; memory v2 (temporal facts);
file Q&A with citations; vision bake-off; Hebrew SFT dataset v1 + adapter; multi-principle
compare.
**P2 — depth:** desktop companion routing; simulation kernel v2 with counterfactuals and
uncertainty; distillation from MIT teachers; web research with sources; skills.

Each step ships only with its eval gate green and failures reported beside improvements.

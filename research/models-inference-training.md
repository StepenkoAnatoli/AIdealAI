# AIdealAI — Models, Inference, Training/Fine-tuning Research

> **Superseded for Aidal's training (23 December 2026).** [POLICY.md](../POLICY.md) keeps model-written, synthetic, distilled and machine-translated text out of Aidal's training, and Aidal takes no adapters or base weights. Its training recommendations (adapters on open bases, SFT on teacher outputs) do not apply to Aidal; the model and engine notes still serve the apps, which use external models (POLICY.md section 6). It is kept as history and authorises no training.

**Date:** 20 December 2026 · **Scope:** open-weight LLMs (Android small, desktop/server large, Hebrew/multilingual, reasoning, coding, tool-calling, long context, multimodal/vision), embeddings, rerankers, speech STT/TTS, OCR, inference engines, quantization, LoRA/DPO/GRPO training stacks, speculative decoding, MoE/routing.
**Rule applied:** only open-source-licensed (OSI: Apache-2.0, MIT, BSD, GPL) weights/code are recommended to use/copy/adapt. Non-OSI licenses (Llama Community, Gemma Terms pre-4, Qwen Research, Mistral Research/Ecosystem modified-MIT, Kimi/GLM/MiniMax custom, NVIDIA Nemotron/OpenMDW, CC-BY-NC, revenue-capped licenses) are flagged in §7 and **not** recommended for copying. CC-BY-4.0 (Parakeet) is permissive-with-attribution but not an OSI software license — flagged separately.
**Method:** live web / GitHub / Hugging Face search on 20 Dec 2026, in five parallel slices. Vendor benchmarks are labelled vendor-reported and were not independently reproduced. Licenses/sizes below are from model cards / license files / secondary sources citing them; **re-verify the exact checkpoint's LICENSE file and pin revision hash + SHA-256 before shipping** — licenses differ *within* families (see §7).

## Screened count

**~226 screened entries across the five slices** (≈200 unique after de-duplication): small/Android/Hebrew ~42 checkpoints / 21 families; desktop/server ~62 checkpoints / 18 families; multimodal/embeddings/rerankers/speech/OCR 47 families/variants; inference engines 23; training/quantization/speculative/MoE tools & methods 52. This slice alone is not 1,000 — it is the models/inference/training portion of the wider screen; the shortlist below is the ~45 candidates that survived license + fit filtering.

## 0. Honest ceiling — read this first

A local 4–8B model **cannot equal frontier GPT/Claude on raw reasoning**, and in Dec 2026 that is still true despite large small-model gains (Qwen3.5-9B vendor GPQA-Diamond 81.7; Qwen3.8-27B vendor SWE-bench Pro 61.7). Frontier systems combine far more parameters/active compute, better data, RL at scale, and tool infrastructure. Claiming parity in the README would be false and easily falsified by users.

Where AIdealAI *can* close much of the practical gap — and be genuinely superior on its own axes:

1. **Privacy/offline/Hebrew-first:** no frontier API offers offline, on-device, Hebrew-specialist + editable principles. That is a real, defensible superiority, not a benchmark claim.
2. **Retrieval grounding:** Qwen3-Embedding + BGE-M3 hybrid + Qwen3-Reranker over the offline EN/HE library and opt-in memory attacks hallucination, the small model's worst failure, better than +2B parameters.
3. **Tools + grammar-constrained decoding:** GBNF/JSON-schema constrained tool calls, calculators, code execution, search — a 4B model with verified tools beats a 27B model guessing, on verifiable tasks.
4. **Routing:** small dense on phone → larger dense/MoE on user's desktop → optional user-owned server (Ollama/vLLM/SGLang) — never silently to a third-party cloud.
5. **Verifiers/self-consistency for simulations:** policy/world simulations can be scored programmatically (constraints, consistency) and re-sampled; GRPO only on such verifiable rewards.
6. **Distillation:** train the Android student from a larger Apache/MIT teacher (Qwen3.8-27B, Qwen4-35B-A3B, GLM-5.3-Flash-MIT, DeepSeek-V4.1-Flash-MIT) on EN/HE + principles data.
7. **Editable principles in prompt+retrieval, reinforced (not replaced) by DPO:** auditable values are a feature frontier closed models structurally cannot copy.

Positioning decision: *"as useful as possible locally, private, Hebrew+English, principles you control"* — not "smarter than GPT/Claude."

## 1. DECISIONS for AIdealAI

### 1.1 Default model tiers by RAM (all Apache-2.0 unless noted)

| Tier | Default | Quant / size | Notes |
|---|---|---|---|
| Android 4–6 GB RAM | Qwen3.5-0.8B (router/draft/general-lite) **or** DictaLM-3.0-1.7B-Instruct Q3_K_M (0.94 GB) for Hebrew-first | Q4_K_M ~0.53 GB / Q3–Q4 0.94–1.11 GB | 0.8B is not a full assistant; set expectations, rely on retrieval |
| **Android 6–8 GB (likely default)** | **Qwen3.5-2B Q4_K_M (~1.28 GB)** — A/B vs **Gemma 4 E2B-it** (LiteRT-LM ~2.58 GB, Apache-2.0) | Q4_K_M / LiteRT INT4 | Decide by AIdealAI's own Hebrew + tool-call + thermal test (§8); no published Hebrew scores exist for either |
| Android Hebrew mode (any tier) | **DictaLM-3.0-1.7B-Instruct/Thinking Q4_K_M (1.11 GB)** as second model | Q4_K_M, plain Qwen3 arch | Strongest Hebrew evidence at this size; weak absolute generation — ground with retrieval |
| Android 8–12 GB / flagship | Qwen3.5-4B Q4_K_M (~2.8 GB) or Gemma 4 E4B-it (QAT/LiteRT ~3.4–3.65 GB, image+audio) | Q4_K_M / official QAT Q4_0 | Disable thinking by default for latency; vision tower is overhead if text-only |
| Android 12 GB+ / desktop 16 GB | Qwen3.5-9B Q4_K_M (~5.68 GB) | Q4_K_M, cap ctx 32K | Best sub-10B generalist in Dec-2026 sources; native vision |
| Desktop 32 GB | Qwen3.8-27B Q4 (~17.7 GiB) general+coding, or Gemma 4 26B-A4B (faster MoE), or gpt-oss-20b (~14 GB, tool/reasoning) | Q4_K_M / MXFP4 | gpt-oss: harmony format required, mostly-English training = Hebrew risk |
| Desktop 64 GB (flagship) | **Qwen4-35B-A3B** (35B/3B active +20B n-gram emb. +2B MTP, 1M ctx, cap 128K) + Qwen3-Coder-Next 80B-A3B for coding mode | Q4/Q5 GGUF ~44 GB class | Qwen4 released 4 Dec 2026 — verify llama.cpp arch stability + Hebrew before making default |
| Desktop 96–128 GB | gpt-oss-120b MXFP4 (~65 GB) or Mistral Small 4 119B-A6.5B or Qwen3.5-122B-A10B | MXFP4/Q4 | Optional power tier |
| Server / teacher only (not shipped) | DeepSeek-V4.1-Flash (MIT), GLM-5.3-Flash (MIT) | server | Distillation/eval/simulation generation; MIT permits derivative training data use |
| **Stable fallback** | **Qwen3-4B / Qwen3-8B** (current stack) | Q4_K_M/Q5_K_M | Mature arch/GGUF ecosystem if Qwen3.5/Gemma4/Qwen4 arch support regresses on Android Vulkan |

Context decision: cap at 8–32K on Android, 32–128K on desktop regardless of 262K–1M card claims — KV cache is RAM/battery. Use retrieval + summarised memory instead of stuffing context.

### 1.2 Inference decisions

- **Primary engine: llama.cpp (MIT) + GGUF everywhere.** Q4_K_M default, Q5_K_M floor for tool-heavy/desktop, Q6_K desktop quality, imatrix IQ4/IQ3 only with EN+HE calibration. GBNF/JSON-schema constrained decoding for *every* structured/agent action.
- **Second Android backend: LiteRT-LM (Apache-2.0)**, opt-in, for Gemma 4/Qwen `.litertlm` where GPU/NPU measurably wins on tok/s, battery, thermals. One internal `InferenceBackend` interface; route by measurement, never vendor claim.
- **Optional remote backends** (user's own Ollama/vLLM/SGLang/LocalAI endpoint), off by default, explicit consent per endpoint — preserves offline/privacy promise.
- ExecuTorch/MNN/MLC-LLM/ONNX Runtime GenAI: benchmark pilots only (vendor NPU / Windows DirectML), not core. MediaPipe LLM Inference: maintenance-only, do not start new code on it.
- **Speculative decoding:** enable llama.cpp n-gram speculation where measured beneficial; same-tokenizer draft (0.8B→4B/9B) or EAGLE-3/MTP head only when one exists for the exact target. Measure acceptance on EN *and* HE chat.

### 1.3 Multimodal / retrieval / speech decisions

- **Vision:** bake-off Gemma 4 E4B-it (text+image+audio, Apache-2.0) vs Qwen3-VL-4B-Instruct (Apache-2.0, document/OCR pedigree) on 100 EN/HE images/documents + 50 Hebrew audio clips; ship one multimodal core. SmolVLM2-500M (Apache-2.0) as low-end visual gate. Note Qwen3.5 small series is already natively multimodal — if it wins §1.1, a separate VLM may be unnecessary.
- **Embeddings/reranker (highest-leverage upgrade):** Qwen3-Embedding-0.6B (Apache-2.0, GGUF) default + BGE-M3 (MIT) sparse/hybrid for exact terms → Qwen3-Reranker-0.6B (Apache-2.0) on top-20. bge-reranker-v2-m3 (Apache-2.0) low-end alternative.
- **STT:** ivrit-ai/whisper-large-v3-turbo (Apache-2.0 weights, Hebrew fine-tune, whisper.cpp; pin `-l he`) default Hebrew; stock Whisper small/turbo (MIT) for English/mixed; Moonshine (MIT) streaming English only (no Hebrew).
- **TTS:** Kokoro-82M (Apache-2.0) English default — **no Hebrew**. Hebrew TTS is the weakest link: VoxCPM2 (Apache-2.0, Hebrew included, 2.29B) desktop; Android only an audited Piper Hebrew voice via sherpa-onnx (Piper engine GPL-3.0, per-voice dataset license decides — audit full training chain before shipping).
- **OCR/documents:** PaddleOCR + paddleocr-hebrew (Apache-2.0, ONNX) on-device; Tesseract 5+heb (Apache-2.0) fallback; Docling (MIT) desktop ingestion into the same embedding index. Preserve logical-order Hebrew; test RTL separately.

### 1.4 Training decisions

Pipeline (do not build a trainer/quantizer/MoE/speculative decoder):

1. **SFT:** TRL+PEFT (Apache-2.0) canonical; LLaMA-Factory (Apache-2.0) for experiments; Unsloth **Core only** (Apache-2.0; Studio/MoE kernels AGPL-3.0 — do not redistribute/host those parts).
2. **LoRA first, QLoRA when VRAM-limited.** Separate versioned adapters: principles / Hebrew / English / task skills. Bases: DictaLM-3.0-1.7B (Hebrew+principles) and Qwen3.5-2B/4B (generalist).
3. **DPO/KTO as main principles alignment** — bilingual chosen/rejected pairs differing mainly in principle adherence, including freedom-to-disagree and non-refusal pairs. Keep principles editable in prompt/retrieval too.
4. **GRPO narrowly only** for verifiable rewards (tool/JSON validity, code tests, schema/citation checks, simulation constraints). Never a vague "compassion score" — reward hacking.
5. **Distillation phase 2:** SFT on Apache/MIT teacher outputs first, on-policy GKD second.
6. **Release:** merge → GGUF Q4_K_M default / Q5–Q6 desktop → evaluate EN and HE separately at each quant (quantization changes Hebrew and refusal behaviour).

### 1.5 What NOT to use

Llama 3.2/4 (Community License, Hebrew out of scope for 3.2), Gemma 3/3n/FunctionGemma/EmbeddingGemma (Gemma Terms, gated — Gemma **4** is Apache-2.0, earlier Gemma is not), Qwen2.5-3B/72B & Qwen2.5-VL-3B/72B (Qwen Research/License traps inside an otherwise Apache family), Ministral 2024 generation (research license; Ministral 3 2512 is Apache-2.0), EXAONE (NC), LFM2.5 (revenue cap), Hammer/xLAM/Aya-Expanse/Jina embeddings & rerankers (CC-BY-NC), XTTS-v2 (Coqui NC, vendor defunct), F5-TTS (MIT code, CC-BY-NC weights), MMS/MMS-TTS-heb (CC-BY-NC), MinerU/Marker (custom/OpenRAIL), LM Studio (proprietary app), TensorRT-LLM (mixed NVIDIA license dirs), KoboldCpp code (AGPL-3.0), EAGLE-4 (source-available, revenue/competition caps), QuIP# (GPL, unmaintained), torchtune/AutoGPTQ/AutoAWQ/ExLlamaV2 (archived/unmaintained), Kimi K2/K3, GLM-5.3 flagship, Mistral Large 4/Medium/Devstral 2, MiniMax, DeepSeek-V3 weights, Nemotron (all custom/modified licenses — use their MIT/Apache siblings instead where listed).

## 2. Candidate table — small / Android / Hebrew / tool-calling

| Model | URL | License | Size / ctx | Strengths | Android fit | Verdict |
|---|---|---|---|---|---|---|
| Qwen3.5-4B | huggingface.co/Qwen/Qwen3.5-4B | Apache-2.0 | ~4.66B w/ vision, 262K | Native multimodal, thinking toggle, tool-calling (vendor BFCL-V4 50.3) | Q4_K_M ~2.8 GB, flagship tier; newer `qwen35` arch — test Vulkan | **Adopt** high-RAM |
| Qwen3.5-2B / 0.8B | huggingface.co/Qwen/Qwen3.5-2B | Apache-2.0 | 2.27B / 0.87B, 262K | Same family; 0.8B = router/draft | Q4 ~1.28 GB / 0.53 GB | **Adopt 2B likely default** |
| Gemma 4 E4B-it / E2B-it | huggingface.co/google/gemma-4-E4B-it | Apache-2.0 | 4.5B eff./8B stored; 2.3B/5.1B, 128K | Text+image+audio, function calling, official QAT GGUF + LiteRT-LM | Best-documented Android path; E2B 8GB-RAM class, E4B 12GB class | **Adopt co-flagship / A-B default** |
| DictaLM-3.0-1.7B-Instruct | huggingface.co/dicta-il/DictaLM-3.0-1.7B-Instruct | Apache-2.0 | 1.7B (from Qwen3-1.7B-Base), 65K family claim | Hebrew+English continued pretraining, tool-calling claimed | Q4_K_M 1.11 GB, safest arch | **Adopt Hebrew specialist + LoRA base** |
| Qwen3-4B/1.7B/0.6B | huggingface.co/Qwen/Qwen3-4B | Apache-2.0 | 4.0B, 32K→131K YaRN | Proven text-only, 119 languages incl. Hebrew listed | Official GGUF Q4 ~2.50 GB | **Keep as stable fallback** |
| Ministral 3 3B-2512 | huggingface.co/mistralai/Ministral-3-3B-Instruct-2512 | Apache-2.0 | ~3.85B w/ vision, 256K | Vision, function calling + JSON | ~2–2.5 GB Q4 est. | Adapt, third option |
| Granite 4.2-3B | huggingface.co/ibm-granite/granite-4.2-3b | Apache-2.0 | 3.7B, 128K | Tool/agentic focus (vendor BFCL-v4 52.41); Hebrew not in tested list | Dense, GGUF-friendly (avoid 4.0 hybrid Mamba) | Adapt as tool specialist candidate |
| Phi-4-mini-instruct | huggingface.co/microsoft/Phi-4-mini-instruct | MIT | 3.8B, 128K | Math/code/reasoning per size | Q4 ~2.3 GB | Adapt desktop/reasoning; EN-centric |
| SmolLM3-3B | huggingface.co/HuggingFaceTB/SmolLM3-3B | Apache-2.0 | 3B, 64K→128K | Fully open weights+data+recipe, tool calling | ~1.9 GB Q4 est. | Reject as main (no Hebrew); adapt recipe |
| Apertus-8B-Instruct | huggingface.co/swiss-ai/Apertus-8B-Instruct-2509 | Apache-2.0 + AUP | 8B, 65K | Fully open, 1,811 languages claimed | Q4 ~4.5 GB desktop/high-RAM | Adapt research/desktop |
| OLMo 3-7B-Instruct | huggingface.co/allenai/Olmo-3-7B-Instruct | Apache-2.0 | 7.3B, 65K | Fully open pipeline | Desktop only | Reject product (English-only); recipe reference |

**Hebrew evidence (honest):** no independent small-model Hebrew generation benchmark was found; no published Hebrew scores for Qwen3.5-2B/4B or Gemma 4 E2B/E4B (201 / 140+ language claims are not Hebrew evidence). Dicta's own report: DictaLM-3.0-1.7B-Instruct Hebrew chat Summarization 9.72 / Translation 2.16 / Nikud 52.76 vs Gemma-3-1B-it 0.35/0.15/3.44 and Qwen3-1.7B-think 0.4/0/2.93; base leaderboard avg 51.5 vs Qwen3-1.7B-Base 43.3. Conclusion: Dicta 1.7B is relatively far better for Hebrew morphology/nikud, still weak absolutely. **No ≤4B model should be trusted unattended for high-stakes Hebrew** — retrieval grounding + larger-model routing required.

## 3. Candidate table — desktop/server large, reasoning, coding, long context

| Model | URL | License | Size total/active, ctx | Strengths | Fit (Q4) | Verdict |
|---|---|---|---|---|---|---|
| Qwen4-35B-A3B (4 Dec 2026) | huggingface.co/Qwen/Qwen4-35B-A3B | Apache-2.0 | 35B/3B +20B emb +2B MTP, 1M, vision | Hybrid DeltaNet+sparse attn, controllable reasoning, agentic/coding; benchmarks unverified | ~44 GB Q5 class, 64GB desktop | **Adopt flagship candidate**, verify first |
| Qwen3.8-27B | (Qwen HF, Aug 2026) | Apache-2.0 | 27.8B dense, 262K→1M, vision | Vendor SWE-bench Pro 61.7, GPQA 89.2 | Q4 ~17.7 GiB, 32GB | **Adopt** single-GPU dense |
| Qwen3-Coder-Next | (Qwen HF, Feb 2026) | Apache-2.0 | 80B/3B MoE, 262K→1M | Agentic coding specialist | Q4 ~45–48 GB, 64GB | **Adopt coding mode** |
| Gemma 4 31B / 26B-A4B | huggingface.co/google (Gemma 4) | Apache-2.0 | 30.7B dense / 25.2B-3.8B, 256K | >140 languages, reasoning+tools, official QAT | 32GB / 24GB | **Adopt alt general** |
| gpt-oss-120b / 20b | github.com/openai/gpt-oss | Apache-2.0 + usage policy | 117B/5.1B; 21B/3.6B, 128K | Configurable reasoning, function calling, structured output; OpenAI: near o4-mini / ≥o3-mini | ~65 GB MXFP4 / ~14 GB | **Adopt big-desktop / fast reasoner**; harmony format, HE risk |
| Mistral Small 4 | (Mistral, Mar 2026) | Apache-2.0 | 119B/6.5B, 256K, vision | Instruct+reasoning+coding unified, reasoning_effort | Q4 ~77 GB, 96–128GB | Adapt EU/generalist alt |
| Qwen3.5-122B-A10B | huggingface.co/Qwen (Feb 2026) | Apache-2.0 | 122B/10B, 262K→1M, vision | 201 languages, agentic | Q4 ~68–83 GB, 128GB | Adapt desktop-max |
| GLM-5.3-Flash | huggingface.co (Z.ai, Aug 2026) | MIT | 320B/18B, 1M, multimodal | Vendor: approaching Claude Opus 4.8 coding/agentic | Q4 ~180GB+, server | Adapt teacher/server |
| DeepSeek-V4.1-Flash-1214 | huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash | MIT | 552B+196B Engram, 8/16B active, 1M | Multimodal, tool calling, controllable effort | ~476 GiB native, multi-GPU | Adapt frontier teacher only |
| Devstral Small 2 | (Mistral, Dec 2025) | Apache-2.0 | 24B dense, 256K | Vendor SWE-bench Verified 68.0 | Q4 ~14 GB, 32GB | Adopt lightweight coding alt |
| DictaLM-3.0-24B-Thinking | huggingface.co/dicta-il | Apache-2.0 | 24B (from Mistral-Small-3.1), 65K | Hebrew reasoning + tool-calling, SOTA Hebrew claim | Q4 ~14 GB class, 32GB | **Adopt desktop Hebrew tier** (verify GGUF) |
| Granite 4.2-30B | ibm-granite (Aug 2026) | Apache-2.0 | 30B, 128K→512K | Reasoning-aware tool calling, enterprise/RAG | Q4 ~18 GB | Adapt niche, not flagship |
| OLMo 3.1-32B Think | allenai (Dec 2025) | Apache-2.0 | 32.2B, 65K | Fully open data/code/checkpoints | Q4 ~20 GB | Adapt research; English-only |
| Apertus 1.5-70B | swiss-ai (Jul 2026) | Apache-2.0, gated+AUP | 70B, 262K, multimodal in | Fully open, >1,000 languages, charter alignment | Q4 ~48 GB, 64GB | Adapt values/multilingual research |

Superseded-but-valid fallbacks: Qwen3-32B/30B-A3B/235B-A22B, Qwen3-Next-80B-A3B, Qwen3-Coder-480B-A35B (server teacher), Mistral Large 3 (Apache-2.0 server), DeepSeek-R1-0528 (MIT server), R1-Distill-Qwen-32B (MIT over Apache base; Llama distills inherit Llama license). MoE note: active params set speed, **total params set memory** — a 30B-A3B is not a phone model.

## 4. Candidate table — multimodal, embeddings, rerankers, speech, OCR

| Model | URL | License | Size | Strengths / Hebrew | Fit | Verdict |
|---|---|---|---|---|---|---|
| Qwen3-VL-4B-Instruct (2B/8B) | huggingface.co/Qwen | Apache-2.0 | Q4 ~2.5 GB + mmproj | Documents/OCR/charts/video, 256K; Hebrew unproven | 2B Android, 4B flagship, 8B desktop | **Adopt vision tier** |
| Gemma 4 E4B/E2B-it | huggingface.co/google | Apache-2.0 | QAT Q4 5.15/3.35 GB + mmproj | Text+image+audio one model | Android | **Adopt/Adapt bake-off** |
| SmolVLM2-500M/2.2B | huggingface.co/HuggingFaceTB | Apache-2.0 | ~1.2/5.2 GB RAM | Tiny captioning/DocVQA; EN-centric | Low-end Android gate | Adapt pre-filter |
| MiniCPM-V 4.5 | huggingface.co/openbmb/MiniCPM-V-4_5 | Apache-2.0 | 8.7B, Q4 5.03+1.10 GB | OCR/document parsing | Desktop/high-end | Adapt document tier |
| InternVL3.5-4B | github.com/OpenGVLab/InternVL | Apache-2.0 (3.5) | 4.7B total | Documents/GUI/multi-image | Desktop, LiteRT exp. | Adapt alternative |
| Qwen3-Embedding-0.6B/4B | huggingface.co/Qwen | Apache-2.0 | 0.6B, 32K, 1024-d MRL | Best small multilingual retrieval (vendor MMTEB-R 64.64) | GGUF Android+desktop | **Adopt embedder** |
| BGE-M3 | huggingface.co/BAAI/bge-m3 | MIT | 568M, 1024-d, 8K | Dense+sparse+ColBERT hybrid; Hebrew listed | ONNX Android | **Adopt hybrid complement** |
| multilingual-e5-large-instruct | huggingface.co/intfloat | MIT | ~560M, 512-token limit | Mature baseline | ONNX | Adapt baseline only |
| Qwen3-Reranker-0.6B/4B | huggingface.co/Qwen/Qwen3-Reranker-4B | Apache-2.0 | 0.6B Q8 GGUF ~0.64 GB, 32K | Beats bge-reranker in vendor eval | llama.cpp rerank, top-20 | **Adopt reranker** |
| bge-reranker-v2-m3 | huggingface.co/BAAI | Apache-2.0 | 568M, Q4 438 MB | Most-used open reranker | Low-end Android | Adapt alternative |
| ivrit-ai/whisper-large-v3-turbo | huggingface.co/ivrit-ai/whisper-large-v3-turbo | Apache-2.0 weights | 809M, Q4 ~452 MB | Hebrew fine-tune, up to 29% WER ↓ (vendor) | whisper.cpp Android/desktop | **Adopt Hebrew STT** |
| Whisper small / large-v3-turbo | github.com/openai/whisper | MIT | 244M / 809M | 99 languages | small Android, turbo desktop | **Adopt EN/mixed STT** |
| Parakeet TDT 0.6B v3 + HE fine-tune | huggingface.co/nvidia + community | CC-BY-4.0 ⚠️ | 600M, HE Q8 741 MB | Very fast; base has **no Hebrew** | Android latency | Adapt, evaluate; attribution |
| Moonshine Streaming | (Moonshine AI) | MIT (streaming/EN) | 34–245M | True streaming; **no Hebrew** | Phone EN dictation | Adapt EN only |
| Kokoro-82M | huggingface.co/hexgrad/Kokoro-82M | Apache-2.0 | 82M, ~132 MB int8 | Best small permissive TTS; **no Hebrew** | CPU Android/desktop | **Adopt English TTS** |
| VoxCPM2 | huggingface.co/openbmb/VoxCPM2 | Apache-2.0 | 2.29B, Q4 GGUF ~1.5 GB community | 30 languages **incl. Hebrew**, cloning | Desktop; Android experiment | **Adopt/Adapt Hebrew TTS desktop** |
| Piper + Hebrew voice | github.com/OHF-Voice/piper1-gpl | GPL-3.0 engine; voice varies ⚠️ | Voice 20–60 MB | Only tiny Hebrew TTS path | Android size ideal | Adapt conditionally, audit voice |
| PaddleOCR + paddleocr-hebrew | github.com/RivoksLab/paddleocr-hebrew | Apache-2.0 | Hebrew ONNX 60–73 MB | Hebrew OCR (vendor CER claim unverified) | ONNX Android/desktop | **Adopt OCR**, benchmark |
| Tesseract 5 + heb | github.com/tesseract-ocr | Apache-2.0 | ~25 MB | Clean scans, searchable PDF | Everywhere | Adapt fallback |
| Docling | github.com/docling-project/docling | MIT code | Desktop pipeline | PDF/DOCX→Markdown, layout/tables | Desktop ingestion | Adapt |

## 5. Candidate table — inference engines

| Engine | URL | License | Platforms / formats | Strengths / limits | Verdict |
|---|---|---|---|---|---|
| llama.cpp | github.com/ggml-org/llama.cpp | MIT | Android/iOS/desktop/server; GGUF Q2–Q8/IQ, KV quant; Vulkan/OpenCL/CUDA/Metal/HIP/SYCL | Widest model/hardware support (~140k★, v1.1–1.2 Dec 2026), GBNF grammar, tool parsers, speculative; no general Android NPU | **Adopt primary** |
| LiteRT-LM | github.com/google-ai-edge/LiteRT-LM | Apache-2.0 | Android-first + iOS/desktop/web; `.litertlm` INT4/INT8 | Android GPU+NPU, Kotlin API, multimodal; smaller catalogue, conversion pipeline | **Adopt second backend** |
| ExecuTorch | github.com/pytorch/executorch | BSD-3-Clause | Android/iOS/embedded; `.pte` per target, INT4/INT8 | Vendor NPU (QNN/MediaTek/Exynos); per-device export complexity | Adapt/pilot |
| MLC-LLM | github.com/mlc-AI/mlc-LLM | Apache-2.0 | Android/iOS/desktop/web; compiled libs, 4-bit group quant | Compiler kernels, WebGPU; TVM toolchain burden | Adapt/benchmark |
| ONNX Runtime GenAI | github.com/microsoft/onnxruntime-genai | MIT | Desktop/Android; ONNX INT4/AWQ/INT8, DirectML/QNN | Grammar tool calling, multi-LoRA; 0.x churn | Adapt Windows/desktop |
| MNN-LLM | github.com/alibaba/MNN | Apache-2.0 | Android/iOS/PC; INT4 W4A16, Hexagon | Tiny ARM footprint, Qwen conversions; Chinese-first docs | Adapt/benchmark |
| Ollama | github.com/ollama/ollama | MIT | Desktop/server, no Android embed; GGUF store | Best UX/API to copy; vendored llama.cpp lags | Adapt patterns + optional endpoint; reject embedded |
| vLLM | github.com/vllm-project/vllm | Apache-2.0 | Linux GPU server; FP8/AWQ/GPTQ/GGUF | Throughput, PagedAttention, xgrammar structured output | Adapt optional server |
| SGLang | github.com/sgl-project/sglang | Apache-2.0 | Linux GPU server | RadixAttention prefix reuse, XGrammar/EBNF | Adapt optional server |
| mistral.rs | github.com/EricLBuehler/mistral.rs | MIT | Desktop/server, no Android; GGUF/UQFF/ISQ | Rust, continuous batching; pre-1.0 | Adapt only if desktop goes Rust |
| LocalAI | github.com/mudler/LocalAI | MIT | Server/Docker, 80+ backends | One multimodal API; heavy platform | Adapt ideas/optional server |
| Candle | github.com/huggingface/candle | MIT OR Apache-2.0 | Desktop/WASM; safetensors/GGUF | Clean Rust framework, no chat/tool runtime | Reject engine |

Screened out: MediaPipe LLM (maintenance-only → LiteRT-LM), NCNN (BSD-3, vision not LLM), TensorRT-LLM (mixed NVIDIA license), LM Studio (proprietary), KoboldCpp (AGPL-3.0), ramalama (container wrapper), llamafile/Jan/MLX-LM (MLX-LM MIT, revisit for macOS-native)/LMDeploy.

## 6. Candidate table — training, quantization, speculative, routing

| Tool/method | URL | License | What / hardware | Verdict |
|---|---|---|---|---|
| TRL + PEFT | github.com/huggingface/trl | Apache-2.0 | SFT/DPO/KTO/GRPO/distillation reference; QLoRA 7–8B ~12–16GB VRAM | **Adopt canonical** |
| Unsloth Core | github.com/unslothai/unsloth | Apache-2.0 core; **AGPL-3.0 Studio/MoE kernels** | Fastest single-GPU LoRA/QLoRA/GRPO, GGUF export | **Adopt core only** |
| LLaMA-Factory | github.com/hiyouga/LlamaFactory | Apache-2.0 | Zero-code CLI/WebUI, SFT/DPO/KTO/ORPO/SimPO | **Adopt experiments** |
| Axolotl | github.com/axolotl-ai-cloud/axolotl | Apache-2.0 root; **Community License integrations** | YAML reproducible, DPO/GRPO/QAT, multi-GPU | Adapt alternative |
| MS-Swift | github.com/modelscope/ms-swift | Apache-2.0 | 600+ models, strong Qwen day-0, GKD | Adapt/watch fallback |
| LoRA/QLoRA/DoRA + bitsandbytes | github.com/huggingface/peft | Apache-2.0 / MIT | MB adapters, consumer-GPU enabler | **Adopt LoRA** |
| DPO/KTO | via TRL etc. | Apache-2.0 impl. | Chosen/rejected preference, no reward model | **Adopt principles alignment** |
| GRPO | via TRL/Unsloth/MS-Swift | Apache-2.0 impl. | Group-relative RL, rollout-heavy | Adapt verifiable rewards only |
| GKD on-policy distillation | TRL DistillationTrainer | Apache-2.0 impl.; teacher license separate | Student generates, teacher scores | **Adopt phase 2** |
| GGUF K-quants | llama.cpp | MIT | Q4_K_M default; 8B Q4 ~4.6 GiB, Q5 ~5.3, Q6 ~6.1 | **Adopt release format** |
| GGUF IQ + imatrix | llama.cpp | MIT | Best <4-bit; calibration-sensitive | Adapt with EN+HE imatrix |
| Speculative: n-gram/draft/EAGLE-3/MTP | llama.cpp `--spec-type` | MIT; heads separate | No-model n-gram → exact-target heads | **Adopt n-gram first** |
| MLX-LM | github.com/ml-explore/mlx-lm | MIT | Apple Silicon inference+LoRA | Adapt if Mac-centred |
| GPTQ/AWQ (GPTQModel, llm-compressor) | PyPI/GitHub | verify per package | GPU-server 4-bit; AutoGPTQ/AutoAWQ archived 2025 | Reject main release; server only |
| veRL / OpenRLHF | github.com/verl-project/verl | Apache-2.0 | Distributed RL, cluster-scale | Reject now, revisit at scale |

Also screened: LitGPT (Apache-2.0, learning), torchtune (BSD-3, unmaintained — reject), EXL2/EXL3 (NVIDIA-desktop fragmenting), HQQ (Apache-2.0, narrow runtime), QuIP# (GPL — reject), Medusa/EAGLE-1/2 (superseded), EAGLE-4 (source-available — reject), PPO/RLHF (reject initially vs DPO), full fine-tuning (selective for 1–4B Hebrew shift), app-level routing small↔large (adopt; do not train MoE experts).

## 7. Risks & license traps

1. **Family ≠ license.** Qwen2.5-3B/72B and Qwen2.5-VL-3B/72B are research/custom while siblings are Apache-2.0; Gemma 4 is Apache-2.0 while Gemma 3/3n/EmbeddingGemma are Gemma Terms; Ministral 3 (2512) Apache-2.0 vs 2024 Ministral research; DictaLM-3.0-1.7B/24B Apache-2.0 vs Nemotron-12B NVIDIA license; DeepSeek-R1/V4.1-Flash MIT vs V3 custom; GLM-5.3-Flash MIT vs flagship custom. Ollama/HF tags sometimes mislabel (Qwen2.5-VL-3B shown Apache). Pin repo+revision+LICENSE hash per shipped file, including GGUF re-uploads.
2. **Root license ≠ tree.** Unsloth (AGPL Studio/MoE kernels), Axolotl (Community integrations), TensorRT-LLM (NVIDIA dirs), Piper (GPL engine, per-voice data), F5-TTS (MIT code/NC weights), sherpa-onnx runtime vs per-model licenses.
3. **Non-OSI frontier temptation:** Kimi K3.1 Pro, Ergo, Hy4, Mistral Large 4, MiniMax, Llama 4 lead Dec-2026 open-weight rankings under modified/custom licenses with revenue/MaaS clauses. Using them even as teachers may restrict derivative training — do not, under the open-source-only rule. MIT/Apache teachers above are sufficient.
4. **Hebrew is unproven for every new generalist.** Language-count marketing, English perplexity, and English imatrix calibration all silently degrade Hebrew. Gate every default change on AIdealAI's own EN/HE eval (§8).
5. **New-arch risk:** Qwen3.5 (`qwen35`), Gemma 4 PLE embeddings (stored ≫ effective params — RAM by stored), Qwen4 (2 weeks old, MTP module already replaced 7 Dec). Keep Qwen3 fallback shippable; benchmark Vulkan/OpenCL per SoC; thermal throttling on sustained decode.
6. **Quantization quality:** Q4_K_M floor for tool use; below Q4 only imatrix IQ with bilingual calibration; re-evaluate refusal/principles behaviour post-quantization.
7. **Data/teacher-output licensing:** Apache trainer ≠ licensed dataset/teacher. Document provenance for every SFT/DPO/distillation dataset; synthetic data from NC/custom models contaminates the result.
8. **Speech:** Hebrew TTS Android has no clean permissive tiny option today (Kokoro no Hebrew, VoxCPM2 large, Piper voice audit, XTTS/F5/MMS NC). Budget evaluation time; do not ship NC voices.
9. **Benchmark inflation:** most Dec-2026 numbers are vendor-reported, cross-vendor harnesses differ (BFCL variants), Artificial Analysis rankings shift monthly. Directional only.

## 8. Required eval gate before PR/default change

Publish in the PR (a genuine contribution — public small-model Hebrew data barely exists):
100 Hebrew prompts (summarize, translate, nikud, Israeli trivia, instruction-following, principles conflicts) + 50 English equivalents + 50 grammar-constrained tool-call tasks + principles suite (compassion, equal worth, violence prevention, opportunity, cooperation, freedom to disagree, non-refusal) + simulation consistency checks; candidates Qwen3.5-2B vs Gemma 4 E2B vs DictaLM-3.0-1.7B (Android), Qwen3.8-27B vs Gemma 4 26B-A4B vs Qwen4-35B-A3B (desktop); metrics quality (human/judge with rubric), tool-call validity, tok/s prefill/decode, peak RAM, battery/thermal on mid-range Android (Pixel + Snapdragon + MediaTek) and 32/64GB desktop. Adapter-on/off and Q4/Q5/Q6 compared.

## Sources (selected, checked 20 Dec 2026)

- Small-model landscape Dec 2026: https://www.llm.build/models/best-small-language-models · https://gpuwerk.com/blog/best-small-language-models/ · https://computertech.co/qwen-3-5-small-review-2026/
- Qwen licensing/Qwen3.5/Qwen4: https://www.llm.build/models/qwen · https://huggingface.co/steadyworks-hq/Qwen3.5-GGUF · https://trustthebench.com/news/qwen4-35b-a3b-open-weights · https://freshsynapse.com/articles/qwen4-35b-a3b-open-weight-release-2026-12-06/ · https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/README.md
- Gemma 4 Apache-2.0/E2B/E4B: https://huggingface.co/litert-community/gemma-4-E2B-it-litert-lm/blob/main/README.md · https://cyberax.com/ai-playbook/models/gemma-4-small
- DictaLM 3.0 Hebrew: https://dicta.org.il/dicta-lm-3 · https://arxiv.org/pdf/2602.02104 · https://huggingface.co/dicta-il/DictaLM-3.0-1.7B-Base/blob/main/README.md · https://huggingface.co/ADVEU/DictaLM-3.0-1.7B-Instruct-Q3_K_M-GGUF
- gpt-oss: https://github.com/openai/gpt-oss · https://huggingface.co/openai/gpt-oss-120b/blob/main/README.md
- Large-model landscape / non-OSI flags: https://krazimo.com/best-open-weight-models/ · https://www.contextstudios.ai/guides/best-open-weight-llms-2026 · https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/raw/main/README.md
- Embeddings/rerankers: https://cyberax.com/ai-playbook/models/qwen3-embedding · https://cyberax.com/ai-playbook/models/qwen3-reranker · https://huggingface.co/Qwen/Qwen3-Reranker-4B/blob/main/README.md
- Vision/license splits: https://tokenstrom.com/posts/ollama-says-apache-qwen-says-no-we-checked-30-model-licenses/ · https://huggingface.co/openbmb/MiniCPM-V-4_5 · https://github.com/OpenGVLab/InternVL
- Speech: https://huggingface.co/ivrit-ai/whisper-large-v3-turbo · https://huggingface.co/openbmb/VoxCPM2/blob/32279effe8c19989596f05d353d1447f51d9e915/README.md · https://d-central.tech/local-voice-ai-models/ · https://ork.run/voice-providers/self-hosted/
- OCR: https://github.com/RivoksLab/paddleocr-hebrew
- Inference: https://en.wikipedia.org/wiki/Llama.cpp · https://whatworks.dev/t/on-device-llm-in-a-mobile-app-litert-lm-gemini-nano-foundation-models · https://andrew.ooo/answers/best-on-device-llm-runtimes-for-mobile-and-desktop-apps-2026/ · https://github.com/mlc-AI/mlc-LLM · https://github.com/microsoft/onnxruntime-genai · https://github.com/alibaba/MNN/ · https://github.com/mudler/LocalAI · https://github.com/huggingface/candle
- Training: https://indexagentica.com/compare/fine-tuning-frameworks/ · https://fr.zeststream.ai/stack/fine-tuning · https://www.aquanode.io/blog/llm-fine-tuning-frameworks · https://huggingface.co/docs/trl/v1.12.0/distillation_trainer · https://aitamer.news/posts/eagle-4-speculative-decoding-source-available/
- Small specialists/recipes: https://huggingface.co/HuggingFaceTB/SmolLM3-3B/blob/main/README.md · https://huggingface.co/microsoft/Phi-4-mini-instruct/blob/cfbefacb99257ffa30c83adab238a50856ac3083/README.md?code=true · https://arxiv.org/pdf/2601.08584

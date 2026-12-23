# AIdealAI research: general-assistant products/UX, knowledge & datasets, simulation/policy

> **Superseded for Aidal's training (23 December 2026).** [POLICY.md](../POLICY.md) keeps model-written, synthetic, distilled and machine-translated text out of Aidal's training, and Aidal takes no adapters or base weights. Its suggestions of teacher-generated, translated or adapter data do not apply to Aidal; the product and simulation notes stand. It is kept as history and authorises no training.

**Date / snapshot:** 20 Dec 2026. Live web, GitHub and Hugging Face sources checked in Dec 2026.
Stars, downloads, releases and licences below are dated snapshots, not guarantees.
**Re-pin the exact repo/dataset revision and re-read its LICENSE / dataset card at download time.**
This is research, not legal advice.

**Context assumed:** AIdealAI (StepenkoAnatoli/AIdealAI) is a local Android/desktop
conversational AI, 0.008 preview, Qwen3 GGUF via llama.cpp, editable principles
(compassion, equal worth, prevention of violence/cruelty, opportunity, cooperation,
freedom to disagree; expanding freedom for people born into poverty), offline
EN/HE knowledge library, opt-in memory, fictional world/policy simulations
(hunger/health/water/electricity), Android + `index.html`/`world.html` + Node.
Goal: keep that main idea, expand to a much more general AI approaching
GPT/Claude *usefulness*. Constraint from the user: **use/copy/adapt only
open-source-licensed work**, with licence/attribution checks.

**Verdict key**

- **ADOPT** — code/weights/data can be copied/adapted under a permissive licence
  (MIT/Apache-2.0/BSD/CC-BY/CC0/ODC-BY), with attribution/NOTICE.
- **ADAPT** — use filtered subsets, a schema, an architecture or a UX pattern;
  or desktop/train-time only. Conditions are stated per row.
- **ADAPT (pattern only) / REJECT code** — learn from it, do not copy code into
  AIdealAI: GPL/AGPL copyleft, source-available branding/derivative clauses,
  non-commercial or revenue-capped terms, closed source, or no licence at all.
- **REJECT** — do not use for a distributable/commercial-capable AIdealAI.

## Headline decisions (read this first)

1. **Do not fork a whole chat app.** The permissive, copyable UX references are
   **LibreChat (MIT), Jan (Apache-2.0), AnythingLLM server (MIT), NextChat (MIT),
   big-AGI (MIT), DeepChat (Apache-2.0)**. The two most popular references,
   **Open WebUI (~161–162k stars) and LobeHub/LobeChat (~87k stars), are now
   source-available, not OSI open source** — Open WebUI forbids rebranding above
   50 end users/30 days without permission/enterprise licence, LobeHub requires a
   commercial licence for a distributed derivative. AIdealAI is by definition a
   rebranded derivative for >50 users, so both are **pattern-only**.
   Khoj, SillyTavern, Cherry Studio (AGPL-3.0) and Chatbox (GPL-3.0) are also
   pattern-only unless AIdealAI deliberately becomes (A)GPL.
2. **Android document/vision/voice stack:** native text extraction +
   **Tesseract `eng+heb` (Apache-2.0) / RapidOCR ONNX (Apache-2.0)** +
   **Qwen3-VL-2B GGUF (Apache-2.0)** via llama.cpp; **Docling (MIT)** as optional
   desktop/companion parser and as the internal document-JSON schema.
   **Marker/Surya weights are rejected** (modified OpenRAIL-M, <$5M revenue *and*
   funding, non-compete with Datalab). Voice: **whisper.cpp (MIT) +
   sherpa-onnx (Apache-2.0)**; Kokoro-82M (Apache-2.0) for EN TTS, **no Hebrew**;
   Piper is now GPL-3.0 engine + per-voice dataset chains — Hebrew TTS stays
   system-TTS until a clean Hebrew voice is proven.
3. **Training data: “popular” ≠ open.** Almost every large mixture is a collection
   whose headline licence does not relicense its components. Safe core (filtered,
   with a DATA_MANIFEST): **Tulu-3 filtered (ODC-BY, drop CC-BY-NC No Robots),
   SmolTalk named Apache subsets, OASST2 (Apache-2.0), Aya Hebrew slice
   (Apache-2.0), OpenMathInstruct-2 (CC-BY-4.0), OpenThoughts-114k filtered
   (Apache-2.0), OpenCodeInstruct filtered (CC-BY-4.0), HH-RLHF (MIT),
   WildGuardMix (ODC-BY, gated), UltraFeedback-binarized (MIT), HeQ (CC-BY-4.0)**.
   **Reject:** OpenHermes-2.5 as-is (no licence on card), Alpaca (CC-BY-NC),
   ShareGPT/Vicuna (no rights chain), PKU-SafeRLHF/BeaverTails (CC-BY-NC),
   Do-Not-Answer for training (CC-BY-NC-SA, eval only), OSCAR/CulturaX as
   “licensed” corpora, WHO verbatim (CC-BY-NC-SA-3.0-IGO).
   There is **no large clean native Hebrew instruction set** — build it by
   translating permissively-licensed EN SFT with an Apache/MIT teacher (Qwen3
   itself), plus HeQ, Aya-Hebrew, and human-written bilingual AIdealAI data.
4. **Knowledge library ships in separately-licensed packs:** clean core
   **Wikidata (CC0) + OpenAlex metadata (CC0) + World Bank WDI (CC-BY-4.0)**;
   **Wikipedia/Wiktionary (CC-BY-SA-4.0)** and **OpenStreetMap (ODbL-1.0)** only
   as attributed share-alike packs, never merged into code/weights. Every answer
   shows source + licence — provenance as a feature.
5. **Simulation: build a small deterministic JS kernel, do not embed Python.**
   Household-agent ABM (Mesa-inspired, Apache-2.0 concepts) + stock-flow layer
   (PySD-inspired, MIT) + 3–12 persona households narrated by Qwen3 under a
   deterministic “Game Master” (Concordia/Generative-Agents pattern, Apache-2.0).
   PolicyEngine/OpenFisca (AGPL-3.0) and NetLogo (GPL) are concept references
   only. DoWhy/EconML/SALib (MIT) run **offline on desktop** to calibrate and
   validate; the app ships distilled parameters, a causal DAG, baseline-vs-reform
   counterfactuals, Monte Carlo intervals and Morris sensitivity. Optional
   **HiGHS-WASM (MIT)** for budget-allocation optimisation. Ship curated
   **WDI/FAO CC-BY** calibration data with an attribution manifest; **never ship
   IHME GBD** (non-commercial, no redistribution) or launder WHO/GBD via
   Our World in Data (upstream licence still applies).

---

## Top candidates table (~44)

### A. General-assistant products / UX

| # | Name | URL | Licence | Verdict + why | Android fit |
|---|---|---|---|---|---|
| 1 | Open WebUI | https://github.com/open-webui/open-webui | Open WebUI License: BSD-3 + branding clause since v0.6.6 (Apr 2025), not OSI; rebrand only ≤50 users/30d, permission, or enterprise. Code ≤v0.6.5 BSD-3. ~161–162k★ Dec 2026 | **ADAPT pattern only / REJECT code.** Best feature checklist (RAG, tools/MCP, workspace/artifacts, RBAC) but rebranding for >50 users is exactly what is restricted | No: Python+Svelte server/Docker. Pattern only |
| 2 | LibreChat | https://github.com/LibreChat-AI/LibreChat | **MIT** (admin panel separately AGPL). ~48.4k★, active Dec 2026; acquired by ClickHouse Nov 2025, still MIT | **ADOPT patterns + selected MIT code.** Closest permissive ChatGPT/Claude feature set: agents, MCP, artifacts, memory, projects, web search, code interpreter | No native app; heavy Docker (Mongo/Meilisearch/pgvector). Copy UX/data models, reimplement native |
| 3 | Jan | https://github.com/janhq/jan | **Apache-2.0 since May 2025** (was AGPL; LICENSE attribution request, GitHub NOASSERTION). ~46.8k★, Tauri/Rust + llama.cpp | **ADOPT/ADAPT — top desktop reference.** Truly local-first, model hub, local OpenAI-compatible API, MCP. Copy model-manager/engine UX | Desktop only, no Android; concepts transfer, UI rewrite native |
| 4 | AnythingLLM | https://github.com/Mintplex-Labs/anything-llm | **MIT server/frontend/Docker; desktop build under separate Mintplex terms; anythingllm-mobile GPL-3.0; telemetry on by default.** ~69.4k★ | **ADOPT server patterns selectively.** Best workspaces=document-collections, ingestion, embeddable widget, SQLite start. Strip telemetry; check each artefact's licence | Server/web/desktop; mobile GPL + separate. Pattern for file Q&A |
| 5 | Khoj | https://github.com/khoj-ai/khoj | **AGPL-3.0**. ~38.5k★; maintenance mode, successor “Pipali” | **ADAPT pattern only.** Second-brain: personas, scheduled automations, deep research over own docs + web. AGPL + maintenance = do not fork | Python server, no embeddable Android core |
| 6 | GPT4All | https://github.com/nomic-ai/gpt4all | **MIT** app; downloadable models keep own licences. ~77.3k★ but latest release v3.10.0 Feb 2025, slow in 2026 | **ADAPT historically, REJECT as base.** Friendly model catalogue + LocalDocs pioneer, now stale, weak tools/artifacts | Desktop Qt/C++ only |
| 7 | Ollama | https://github.com/ollama/ollama | **MIT**. ~191k★, very active Dec 2026 | **ADAPT as interoperability target.** De-facto local API + model pull/Modelfile UX. Desktop AIdealAI should connect to / expose Ollama- & OpenAI-compatible local server; do not embed Ollama on Android instead of llama.cpp | No official Android; desktop/server/Docker |
| 8 | Chatbox CE | https://github.com/chatboxai/chatbox | **GPL-3.0** community edition; separate pro/cloud product; telemetry opt-out. ~42.8k★ | **ADAPT pattern only.** Polished cross-platform client, provider settings, MCP panel, work-mode approvals. GPL blocks copying into permissive app | Product has mobile, but repo is Electron desktop; pattern only |
| 9 | LobeChat → LobeHub | https://dalao.ai/p/lobechat | **LobeHub Community License: Apache-2.0 + conditions**; derivative distribution needs commercial licence. ~86.8k★ | **REJECT code, design inspiration only.** Best agent-workspace design, licence designed to stop rebranded derivatives | Web/desktop, no Android embed |
| 10 | NextChat | https://github.com/ChatGPTNextWeb/NextChat | **MIT**. ~89k★ but latest release Jul 2025, flat/declining | **ADOPT small MIT patterns, REJECT as base.** Masks/personas, prompt library, local storage; ageing, cloud-API-centric, weak RAG/tools | Web + Tauri builds incl. Android claimed; still web UI, not native llama.cpp |
| 11 | SillyTavern | https://github.com/SillyTavern/SillyTavern | **AGPL-3.0**. ~36.9k★, very active | **ADAPT pattern only — important.** Character cards, personas, World Info/lorebooks, group chat, prompt manager. Map directly to editable principles + fictional worlds as versioned “cards” with activation rules | Node local web UI; phone-browser only, not an embed |
| 12 | Cherry Studio | https://github.com/cherryhq/cherry-studio | **AGPL-3.0** community; commercial/enterprise licence sold. ~54.6k★ | **ADAPT pattern only.** Largest desktop surface: 300+ assistants, KBs, MCP, agents | Desktop Electron only |
| 13 | big-AGI | https://selfhostmap.com/apps/big-agi/ | **MIT** open edition; paid Pro/sync; prebuilt Docker telemetry disclosed — build from source. ~7.2k★ | **ADOPT patterns.** “Beam”: one prompt → many models, compare/merge. Strong for policy sims: same scenario, different principles/models | Next.js web, mobile-responsive; no native runtime |
| 14 | DeepChat | https://github.com/ThinkInAIXYZ/deepchat | **Apache-2.0**. ~6.5k★, active Dec 2026 | **ADOPT patterns/selected code.** Local-first agent desktop, MCP, Skills, session “Tape” traceability — fits principles transparency | Electron desktop only |
| — | Msty, LM Studio | https://anythingllm.com/alternatives/msty | **Proprietary.** Msty free tier personal/non-commercial; LM Studio free personal/internal business, no redistribution/derivatives (its CLI/SDKs/MLX are MIT) | **REJECT code, ADAPT UX ideas.** LM Studio model-manager and Msty split-chats/Knowledge Stacks are the workflow gold standard — copy workflow, not assets | Desktop only |

### B. Document understanding, OCR, multimodal

| # | Name | URL | Licence | Verdict + why | Android fit |
|---|---|---|---|---|---|
| 15 | Docling | https://exabase.io/comparison/docling-review | **MIT code; Granite-Docling models Apache-2.0; downloaded weights keep own licences.** ~70–72k★, LF AI & Data (ex-IBM) | **ADOPT desktop/companion; ADAPT schema on Android.** Best permissive parser PDF/DOCX/PPTX/XLSX/HTML/EPUB/images → Markdown + lossless JSON with layout/tables/provenance. Use DoclingDocument-like JSON as AIdealAI's internal format | No practical embed (Python/PyTorch). Desktop or opt-in LAN companion; native fallback on phone |
| 16 | Marker / Surya | https://agentscamp.com/tools/marker | Code **Apache-2.0 since v2.0** (ex-GPL); **weights modified OpenRAIL-M: free research/personal, commercial only <$5M revenue AND <$5M funding, non-compete with Datalab** | **REJECT weights.** Fast/accurate PDF→Markdown, but cap + vague competition clause is a future trap for a general AI. Do not bundle | Python/GPU, no Android |
| 17 | Unstructured | https://github.com/Unstructured-IO/unstructured | **Apache-2.0 library; hosted API commercial.** ~16k★ | **ADAPT desktop selectively.** Broad partition/element model for odd formats; heavier, quality behind Docling | Python, heavy deps, no Android |
| 18 | Tesseract OCR | https://github.com/tesseract-ocr/tesseract | **Apache-2.0; Leptonica BSD-2; traineddata Apache-2.0 incl. Hebrew `heb`.** ~78k★ | **ADOPT — Android OCR baseline.** 100+ languages incl. Hebrew/RTL, CPU-only, tiny. Weak on photos/layout → pair with VLM fallback | **Yes:** C++ via NDK/JNI or WASM; bundle eng+heb |
| 19 | PaddleOCR + RapidOCR | https://github.com/RapidAI/RapidOCR | **Apache-2.0 code and model artefacts** (verify Hebrew recognition model/dictionary explicitly). PaddleOCR ~92k★ | **ADOPT models via ONNX, not PaddlePaddle framework.** RapidOCR is the practical Android bridge (ONNX/OpenVINO/MNN). Default models zh/en — ship/test EN/HE separately | **Yes — designed for Android/edge** (ONNX Runtime) |
| 20 | Qwen3-VL 2B/4B/8B GGUF | https://qwen3-vl.com/ | **Apache-2.0** family incl. GGUF builds — pin exact HF revision/licence | **ADOPT — primary vision model.** Same family/GGUF workflow as Qwen3 text; image/video, OCR/document/chart/UI grounding. 2B Q4 optional download | **Yes via llama.cpp mmproj**, RAM/thermal gated |
| 21 | Moondream2 / 3.x | https://openmodeldrops.com/models/vikhyatk/moondream2/ | v2 **Apache-2.0** (1.9B); v3 BSL-1.1 preview / v3.1 custom hosted-service restriction | **ADOPT v2 only as low-RAM fallback; REJECT 3.x for now.** Weaker OCR/Hebrew than Qwen3-VL | v2 yes via GGUF/ONNX |
| 22 | whisper.cpp + sherpa-onnx | https://github.com/ggml-org/whisper.cpp | whisper.cpp **MIT** (~55k★); sherpa-onnx **Apache-2.0 runtime**, each model own licence (~16k★) | **ADOPT — Android speech stack.** Same ggml ecosystem; sherpa adds streaming ASR/TTS/VAD/diarisation with Kotlin APIs. Benchmark Hebrew per model size | **Yes, first-class Android/NDK** |
| 23 | Kokoro-82M / Piper TTS | https://huggingface.co/hexgrad/Kokoro-82M/blob/ad865fa460b4ca202b7e460cb0a514acfd2dcfaf/README.md | Kokoro **Apache-2.0 weights** (espeak-ng GPL in some pipelines), 8 languages, **no Hebrew**. Piper: old MIT archived; maintained piper1-gpl **GPL-3.0+**, voices have no project grant — dataset chain decides, some non-commercial | **ADOPT Kokoro EN/European; ADAPT Piper only isolated + voice-by-voice audit.** Do not promise Hebrew neural TTS from either | ONNX via sherpa-onnx yes; Hebrew voice/licence is the blocker |

### C. Datasets & knowledge sources

Fit key: **T** train-time only (never ship in APK), **S** can ship in app library/RAG, **E** eval only.

| # | Name | URL | Licence | Verdict + why | Fit |
|---|---|---|---|---|---|
| 24 | Tulu-3 SFT Mixture | https://huggingface.co/datasets/allenai/tulu-3-sft-mixture | Collection **ODC-BY-1.0; subsets differ, some non-commercial** (No Robots CC-BY-NC-4.0 9.5k). 939k samples | **ADAPT — best general SFT base if filtered.** Drop `no_robots*`, verify FLAN rows, keep per-row source manifest | T |
| 25 | Dolci-Instruct-SFT (Ai2, Olmo 3) | https://huggingface.co/datasets/allenai/Dolci-Instruct-SFT | **ODC-BY-1.0 + component terms; card: “intended for research and educational use”** under Ai2 Responsible Use Guidelines. 2.15M samples, 70+ languages | **ADAPT filtered, read both ODC-BY and Responsible Use terms.** Newest large permissive-tagged SFT mix; do not treat headline tag as blanket commercial clearance | T |
| 26 | SmolTalk | https://huggingface.co/datasets/HuggingFaceTB/smoltalk | **Apache-2.0 for new subsets only; imported subsets keep original licences** (incl. OpenHermes-100k, no licence). ~1.04M | **ADAPT — ideal small-model SFT.** Named Apache subsets + audited components only; exclude openhermes-100k | T |
| 27 | OpenAssistant OASST2 | https://projects.laion.ai/Open-Assistant/docs/faq | **Apache-2.0**, human-written, 35 langs | **ADOPT.** Cleanest human conversational data incl. some Hebrew; dated style, shape from trees, pair with synthetic breadth | T |
| 28 | UltraChat-200k / Dolly-15k | https://huggingface.co/datasets/HuggingFaceH4/ultrachat_200k | UltraChat **MIT** card, ChatGPT-generated; Dolly **CC-BY-SA-3.0**, human, commercial allowed | **ADAPT UltraChat capped ≤30–50%** (teacher-terms provenance risk, GPT-3.5 style); **ADOPT Dolly with SA notice**, good HE-translation seed | T |
| 29 | OpenHermes-2.5, Alpaca, ShareGPT | https://huggingface.co/datasets/teknium/OpenHermes-2.5 | OpenHermes **no licence on official card** (~1M GPT-4-distilled); Alpaca **CC-BY-NC-4.0 research only**; ShareGPT no formal licence, scraped user chats | **REJECT all three for distributable training.** Biggest traps in the field; no grant = all rights reserved | ✗ |
| 30 | OpenMathInstruct-2 + GSM8K/MATH | https://huggingface.co/datasets/nvidia/OpenMathInstruct-2/blob/main/README.md?code=true | **CC-BY-4.0** (Llama-3.1-405B teacher lineage); GSM8K/MATH **MIT**. 14M pairs, use 1M split | **ADOPT filtered.** Best math scale/licence; attribute NVIDIA, note teacher, dedup problems, protect test splits from training | T/E |
| 31 | OpenThoughts-114k / OpenR1-Math-220k | https://www.aipotluck.org/product/openthoughts-114k | **Apache-2.0**; DeepSeek-R1 (MIT) traces; some question subsets CC-BY-NC downstream | **ADAPT — top reasoning set, pick one.** Length-cap traces to 2–4k tokens or small Android model drowns in `<think>`; remove NC question sources | T |
| 32 | OpenCodeInstruct | https://huggingface.co/datasets/nvidia/OpenCodeInstruct | **CC-BY-4.0, “ready for commercial/non-commercial use”**. 5M, unit tests + execution status | **ADOPT filtered** (execution-pass, quality-high, dedup, cap share). Best code-instruction licence/scale | T |
| 33 | The Stack v2 / StarCoderData | https://theworldofai.org/ai-ecosystem/technology-and-core-infrastructure/pre-training-datasets-code-math-and-science/ | **No single licence — gated Terms, per-file original licences, attribution + opt-out** | **ADAPT only continued pretraining**, permissive-file subset (MIT/Apache/BSD) with licence metadata; never ship corpus | T |
| 34 | Aya Dataset + Collection | https://huggingface.co/datasets/CohereLabs/aya_dataset | **Apache-2.0, any purpose.** Collection 513M/115 langs, **Hebrew 4.22M** in language split | **ADOPT Hebrew + multilingual slice, quality-filter heavily.** Human Aya core may have little Hebrew; Collection HE is templated/translated tasks | T |
| 35 | HeQ (+ HebNLI hold) | https://github.com/NNLP-IL/Hebrew-Resources/blob/master/corpora_and_data_resources.rst | HeQ **CC-BY-4.0**, 30,147 Qs; HebNLI listed CC-BY-4.0 in NNLP-IL resources but **HF card `license: other`** — conflict | **ADOPT HeQ** (Q/A + RAG eval; Wikipedia paragraphs CC-BY-SA, Geektime rights unclear — don't redistribute paragraphs wholesale); **HOLD HebNLI/HebrewSentiment** until written clarification | T/E |
| 36 | HH-RLHF + WildGuardMix + UltraFeedback | https://huggingface.co/datasets/Anthropic/hh-rlhf | HH-RLHF **MIT** ~170k prefs; WildGuardMix **ODC-BY-1.0 gated** (AI2 Responsible Use); UltraFeedback-binarized **MIT**, GPT-4 ratings, 61k train prefs | **ADOPT for DPO/safety.** Balance HH refusal-heaviness so poverty/policy discussion isn't over-refused; WildGuard for classifier/refusal SFT, keep harmful prompts out of general SFT | T |
| 37 | PKU-SafeRLHF / BeaverTails / Do-Not-Answer | https://www.edgepedia.org/beavertails | **CC-BY-NC-4.0 / CC-BY-NC-SA-4.0** data (code Apache) | **REJECT training; EVAL only.** Excellent taxonomies, wrong licence. Rebuild taxonomy with own/WildGuard data; don't paraphrase to evade | E |
| 38 | Wikipedia / Wiktionary EN+HE | https://creativecommons.org/2023/06/29/wikipedia-moves-to-cc-4-0-licenses/ | **CC-BY-SA-4.0**; images varied — exclude by default | **ADOPT as separate SA content pack + RAG; ADAPT training.** Per-article attribution/link; summaries/translations/chunked index are adaptations → SA. Keep code/weights separate | S/T |
| 39 | Wikidata + OpenAlex + World Bank | https://datacatalog.worldbank.org/public-licenses | Wikidata **CC0**; OpenAlex data **CC0** (API now usage-priced, snapshot free); World Bank default **CC-BY-4.0** (some datasets/microdata restricted) | **ADOPT — clean knowledge core.** Structured HE/EN facts, scholarly metadata, poverty/freedom indicators. CC0 ≠ accurate — verify facts | S/T |
| 40 | arXiv / Semantic Scholar / WHO / OSM / Gutenberg | http://www.who.int/copyright | arXiv metadata CC0, e-prints per-author (mostly distribution-only); S2 CC-BY-NC or ODC-BY per dataset; WHO **CC-BY-NC-SA-3.0-IGO**; OSM **ODbL-1.0**; Gutenberg mostly US-PD + PG trademark terms | **ADOPT** arXiv metadata + CC-BY/CC0 papers only, OSM as separate ODbL pack, PD Gutenberg stripped of PG header. **REJECT** S2/arXiv bulk full-text and WHO verbatim without per-item licence | S* |

### D. Simulation / causal / policy

| # | Name | URL | Licence | Verdict + why | Android fit |
|---|---|---|---|---|---|
| 41 | Mesa | https://github.com/mesa/mesa | **Apache-2.0**. ~4k★, active Dec 2026, Mesa 3.5/4-pre | **ADAPT — main ABM reference.** Copy concepts/API shape (Agent/Model/scheduler/spaces/data-collector/batch runs); prototype/validate on desktop | Python only: **reimplement minimal Mesa-like core in JS**; 1k–50k households feasible seeded |
| 42 | Agents.jl / NetLogo / Repast | https://github.com/JuliaDynamics/Agents.jl | Agents.jl **MIT**; NetLogo **GPL-2.0+** (manual CC-BY-SA, Models Library mostly CC0 per model); Repast **BSD-3** | **ADAPT concepts.** Agents.jl event-queue/spaces; NetLogo turtles/patches/BehaviorSpace UX; Repast statecharts. **Reject NetLogo/AgentScript (GPL-3) code** unless AIdealAI becomes GPL | Julia/JVM impractical; clean-room JS patches/agents/links |
| 43 | PolicyEngine / OpenFisca | https://github.com/PolicyEngine/policyengine.py | **AGPL-3.0** both; PolicyEngine very active, incl. `policyengine-il` country model in core repo family; microdata may be restricted | **ADAPT concepts, REJECT code/data embedding** unless AIdealAI adopts AGPL. Best reference: baseline-vs-reform, dated parameters, reform JSON, poverty/inequality/budget outputs; variables/formulas/entities separation | Python/pandas, huge rulesets. Simplified fictional tax/benefit rules in JS JSON |
| 44 | DoWhy + EconML (+ CausalML, SALib) | https://github.com/py-why/dowhy | DoWhy **MIT** ~8.4k★; EconML **MIT** (+BSD parts); CausalML Apache-2.0 despite GitHub NOASSERTION; SALib **MIT** | **ADAPT desktop-only.** DoWhy model→identify→estimate→refute; EconML heterogeneous effects (who benefits: cash vs food vs electricity); SALib Morris/Sobol sensitivity. Pick EconML+DoWhy, not all | Ship distilled DAG, effect tables + CIs, Morris/LHS in JS; not the estimators |
| 45 | Concordia + Generative Agents | https://github.com/google-deepmind/concordia/ | Both **Apache-2.0**; Concordia ~1.7–2k★ v2.4.0; Smallville ~22.4k★, last commit Aug 2024, OpenAI-key original | **ADAPT architecture, REJECT codebases as runtime.** Game Master grounds actions in state; memory stream/reflection/planning for a few named personas. Never let LLM invent aggregate numbers | Python+LLM API. JS Game Master owns resources/rules; Qwen proposes, engine clamps. **3–12 personas max** |
| 46 | AgentSociety / CAMEL | https://github.com/tsinghua-fib-lab/AgentSociety | AgentSociety **Apache-2.0 except `commercial` folder**; CAMEL **Apache-2.0** ~18k★ | **ADAPT concepts, REJECT runtime.** City-scale LLM agents, experiment replay/traces (AgentSociety); CAMEL is task/data-gen, not grounded social sim. Licence exception is a trap | Server/desktop (Ray/DuckDB); borrow experiment config + trace/replay |
| 47 | PySD + FaIR/DICE-lite | https://github.com/SDXorg/pysd | PySD **MIT**; FaIR **Apache-2.0**; MAGICC binary CC-BY but AR6 distribution **CC-BY-NC**; many DICE ports unlicensed, Nordhaus originals not automatically open | **ADAPT system-dynamics + climate equations.** Stocks/flows for food/water/energy/disease/budget; simplified emissions→temperature ensemble. **Reject MAGICC NC data, unlicensed DICE ports** | JS stock-flow Euler solver + distilled FaIR ensemble; discount rate/damage function explicit & editable |
| 48 | HiGHS-WASM / OR-Tools / PuLP | https://github.com/ERGO-Code/highs-js | HiGHS **MIT**; OR-Tools **Apache-2.0** ~14.4k★; PuLP **MIT** | **ADOPT HiGHS-WASM optionally; ADAPT OR-Tools concepts; REJECT PuLP on-device.** Allocate fixed budget across cash/food/water/health/electricity maximising principle-weighted welfare | WASM in browser/Node, single-threaded; test APK size, greedy fallback. CP-SAT too large v1 |
| 49 | WDI / FAO / OWID / WHO-GHO / IHME GBD / OSM | https://data.worldbank.org/summary-terms-of-use | WDI mostly **CC-BY-4.0**; FAO mostly CC-BY-4.0 + citation/no-endorsement; OWID own work CC-BY, **third-party data keeps provider licence**; WHO NC-SA + modification limits; GBD **non-commercial, no redistribution**; OSM **ODbL share-alike** | **ADOPT curated WDI/FAO offline subset with attribution manifest. REJECT GBD embedding; CAUTION WHO; OSM only separate attributed layer.** Do not launder GBD/WHO through OWID | Compressed JSON/SQLite ~30–60 indicators × countries × years; source/licence/URL/date per series |

*Also screened and rejected/pattern-only:* FLAME GPU 2 (AGPL/commercial dual since
2.0.0-rc.3, was MIT — version trap), AgentPy (BSD-3, unmaintained, “use Mesa”),
EUROMOD (EUPL source but EULA installer + restricted EU-SILC microdata),
LIAM2 (GPL-3) / MicSim (GPL-2+) dynamic-ageing concepts, SimPy/salabim (MIT)
discrete-event queue concepts for clinics/water/food distribution, MinerU
(Apache-2.0 + attribution + 100M MAU/$20M-mo threshold), EasyOCR (Apache code,
unclear weights, stale), Qwen2.5-VL split licence (3B research-only, 72B Qwen
License, 7B/32B Apache — superseded by Qwen3-VL), CulturaX/OSCAR/MADLAD-400
(no own licence / CC0-packaging-only / ODC-BY over Common Crawl text),
FLAN v2 (Apache recipe, component data licences vary), xP3 (Apache collection,
upstream licences, dated tasks), NuminaMath (Apache card, scraped competition
problems), CodeFeedback (Apache card, GPT-teacher provenance caveat).
“SocialSim” had no single canonical clearly-licensed project verified — reject
until exact repo/licence identified.


---

## DECISIONS 1 — UX features to add for a general AI (prioritised)

### P0 — must have to feel GPT/Claude-class, locally

1. **Chat core** (LibreChat/Jan/NextChat patterns): streaming, stop/regenerate,
   edit-and-branch, fork, message search, folders/projects, pinned chats,
   export/import Markdown/JSON, token/context meter, “what was sent to the model”
   inspector (big-AGI/DeepChat Tape). RTL Hebrew + English mixed-direction,
   code copy, tables, LaTeX/Mermaid.
2. **Model manager** (Jan/LM Studio/Ollama workflow): curated catalogue with size,
   RAM estimate, quant, context, languages, **licence badge shown before
   download**, resumable download, delete, “fits this device” traffic light,
   import GGUF/HF, per-model defaults, loaded-model indicator + eject.
3. **Principles/personas as first-class objects** (SillyTavern cards + LibreChat
   agents): editable principles, version history/diff, per-chat enable/disable,
   conflict warning, export/import JSON card, simulation worlds as cards with
   rules/actors/assumptions. Active principles visible in composer; never silently
   changed. This is AIdealAI's differentiator — more visible than a system-prompt box.
4. **File Q&A / library** (AnythingLLM workspaces + Docling schema):
   collections, share-sheet import, per-file on/off, citations to page/block,
   answer-mode toggle (files only / files+knowledge / files+web), OCR status,
   delete/re-index, offline EN/HE search with provenance.
   Android pipeline: PDF text layer → scanned/low-text pages rendered →
   Tesseract eng+heb and/or RapidOCR ONNX → page/block bboxes → chunk + cite
   `file.pdf p.12` → local index. P0 formats PDF/TXT/MD/DOCX/HTML/images/CSV/JSON;
   P1 PPTX/XLSX/EPUB/email via desktop Docling.
5. **Memory controls, stricter than incumbents:** opt-in per workspace, readable/
   editable/deletable memory list, “remember/forget this”, incognito chat that
   writes nothing, source+date per entry, export/wipe all. No hidden memory.
6. **Tools with approval** (LibreChat/DeepChat MCP): built-ins first —
   calculator, date/time, file search, opt-in web fetch/search, document
   conversion, OCR — permission toggles, visible tool-call cards, approve/deny
   for network/file/system actions, cited results. MCP client desktop first;
   curated local tools on Android before arbitrary MCP servers.
7. **Voice input:** push-to-talk dictation (whisper.cpp/sherpa-onnx), EN/HE/auto
   toggle, editable transcript before send. Read-aloud via system TTS initially.
8. **Locality indicator:** persistent Offline / Local-network / Cloud-model /
   Web-on badge + per-chat data-flow summary. Telemetry off by default
   (AnythingLLM/Chatbox/big-AGI defaults are anti-patterns).

### P1 — general-AI parity

9. **Artifacts/canvas** (LibreChat artifacts, Open WebUI workspace pattern):
   Markdown docs, sandboxed HTML/React preview, Mermaid/SVG, tables, code diff;
   versioned, selection “edit with AI”, export. Phone: bottom-sheet tabs
   Chat | Artifact | Sources, not squeezed desktop three-pane.
10. **Web search/research** (Khoj/LibreChat patterns): opt-in provider, query
    shown before sending, cited sources, deep-research plan→sources→synthesis,
    scheduled digests. Offline-library vs web answers clearly separated.
11. **Multi-model / multi-principle compare** (big-AGI Beam, Msty split chats):
    same prompt to 2–3 models, or same model under different principles;
    side-by-side desktop/tablet, stacked swipe phone, merge/synthesis.
    Directly serves policy simulation: same world, different principles.
12. **Vision:** image/screenshot/camera attach, Qwen3-VL-2B optional download,
    OCR + describe + chart/table reading; Tesseract/RapidOCR text-only fallback
    on low RAM.
13. **Agents/skills:** saved assistants = model + principles + tools + files +
    memory scope (LibreChat Agent Builder, Cherry assistants, DeepChat Skills),
    shareable JSON with licence/permission manifest. Subagents desktop/high-end
    only, with trace.
14. **Desktop companion:** local-network/file sync of library/principles/memory
    (no forced cloud), Docling conversion, Ollama/LM Studio/OpenAI-compatible
    endpoints, local API server toggle with token auth (Jan/Ollama pattern).

### P2 — later/gated

15. Sandboxed code execution (desktop first; Android only strict sandbox, no
    arbitrary shell/network). 16. Image generation, group/multi-agent chats,
    character marketplace (cost/moderation/licence risk, not core usefulness).
17. Multi-user/RBAC/SSO (only if AIdealAI becomes a team/server product).
18. Hebrew neural TTS / voice cloning (only clean voice licences + consent/
    watermark policy).

## DECISIONS 2 — Datasets safe to train on, and Hebrew strategy

### Safe core recipe (Qwen3 fine-tune, train-time only)

> **SFT:** filtered Tulu-3 and/or Dolci-Instruct-SFT (component-audited) +
> SmolTalk named Apache subsets + OASST2 + UltraChat-200k capped + Dolly-15k +
> Aya Hebrew slice.
> **Math/reasoning:** OpenMathInstruct-2 1M split + NuminaMath-1.5 filtered +
> OpenThoughts-114k *or* OpenR1-Math-220k, length-capped 2–4k tokens.
> **Code:** OpenCodeInstruct execution-pass filtered (+ CodeFeedback only with
> documented teacher caveat); The Stack v2 permissive subset only for continued
> pretraining.
> **Preference/safety:** UltraFeedback-binarized + HH-RLHF + WildGuardMix
> (classifier/refusal SFT).
> **Hebrew:** built, not found — see below. **Knowledge:** RAG packs, below.

Rules: Apache-2.0/MIT/CC-BY-4.0/ODC-BY/CC0 only, component-filtered; **no
non-commercial data in releasable weights at all**; SA data (Dolly, Wikipedia)
only small-scale SFT with notices or in the SA library pack, not bulk
pretraining, unless weights are released SA-compatible (weights-as-derivative
is legally unsettled — be conservative). Keep a **DATA_MANIFEST** in repo and
in-app About: dataset, revision SHA, licence, rows kept/dropped + filter rule,
teacher model, attribution text. That manifest is the credibility moat vs
frontier-lab opacity.

**Teacher trap:** an MIT/Apache card does not clean provenance if data was
generated by GPT-4/Claude/Llama (competing-model restrictions; Llama notices).
For *new* synthetic data use Apache/MIT teachers only: Qwen3 Apache variants
(verify exact checkpoint), DeepSeek-R1 (MIT), Mistral Apache models. Generate
AIdealAI principles/world-simulation data with Qwen3 + human editing and release
it Apache/CC-BY — a defensible original asset.

### Hebrew strategy (the hard part)

DictaLM evidence: Hebrew instruction data barely exists; DictaLM2 translated
100k OpenHermes + 120k UltraChat and UltraFeedback into Hebrew — **copy the
method, not their data choices** (OpenHermes is unlicensed).

1. Translate clean EN SFT → HE with Qwen3-class Apache/MIT model +
   back-translation/QA filter: Dolly, OASST, Aya-EN, Tulu-filtered,
   UltraFeedback prefs. Target 50–150k HE conversations, ~50/50 HE/EN SFT,
   code/math kept EN with HE explanation.
2. Native HE: HeQ, Aya Collection Hebrew (filter to instruction-like),
   Hebrew Wikipedia/Wiktionary Q/A generated from SA text (release generated set
   SA or keep separate), public texts only after licence check, human-written
   AIdealAI charter/simulations bilingual from day one.
3. Continued pretraining optional/desktop: Hebrew Wikipedia + FineWeb-2
   `heb_Hebr` / MADLAD Hebrew slice under ODC-BY + attribution; not OSCAR/
   CulturaX raw. Small Qwen3 is already multilingual — LoRA SFT likely beats
   risky CPT at Android size.
4. Eval HE separately: HeQ, AlephBench (CC-BY-4.0), own HE refusal/principles
   set; never train on eval splits. Hold HebNLI/HebrewSentiment (`license:
   other` on HF) until written clarification.

### Knowledge-library licensing

Separate packs, separate licences: `core/` CC0+CC-BY (Wikidata, OpenAlex,
World Bank) under app licence with attribution; `wiki/` CC-BY-SA-4.0 attributed
per article, adaptations (summaries/translations/RAG index) shared alike with
source+licence in-app and in repo; `maps/` ODbL-1.0 “© OpenStreetMap
contributors”, derived-database share-alike. RAG with citation beats training
on the library: safer, deletable, updatable. Ship GGUF + tokenizer + principles
+ SQLite/FTS5 packs + manifest/notices; **never ship training corpora or
harmful-prompt safety sets in the APK**. Offer fast/deep reasoning modes rather
than training only long R1 style (Android latency).

## DECISIONS 3 — Simulation upgrades

**Three-layer world engine (deterministic JS, `world.html`/Android):**

1. **Population ABM:** synthetic households/persons (age, sex, location type,
   income, assets, nutrition, health, schooling, water/electricity, employment),
   monthly/yearly steps, seeded RNG, scenario replay. Mesa-like Agent/Model/
   scheduler/data-collector, structure-of-arrays where speed needs it; yearly
   ageing (birth/schooling/work/illness/migration/death, LIAM2/MicSim concepts)
   calibrated to country age/sex totals. Discrete-event queues (SimPy/salabim
   concepts) for clinics, water points, food distribution, rationing.
2. **Stock-flow layer** (PySD-inspired): food stocks/prices, water, electricity
   capacity, clinic capacity, disease burden, government budget,
   emissions/temperature (FaIR/DICE-lite). JS Euler solver; XMILE-like JSON in.
3. **Persona layer** (Concordia/Generative-Agents pattern): 3–12 named
   households narrated by Qwen3 from engine state. LLM proposes actions/dialogue;
   deterministic Game Master validates costs/effects. Emotional intelligibility
   without fake statistics.

**Policy as structured intervention:** editable JSON (cash amount/targeting,
food subsidy, water investment, clinic staffing, connection subsidy, tax change,
start/duration/budget source; PolicyEngine/OpenFisca variables/formulas/
parameters/reforms separation, simplified fictional rules). Qwen translates user
language → schema, user confirms parsed intervention before running.

**Causal DAG + counterfactuals:** explicit DAG (policy → income/food/water/
health/education → hunger, mortality, opportunity, freedom/agency; confounders
baseline poverty, rurality, climate shock, prices, governance, conflict).
Always **baseline vs reform, same seed/population**, report differences.
DoWhy-style refutations: placebo policy, random common cause, subset stability,
negative-control outcome. EconML desktop studies supply heterogeneous-effect
priors by subgroup, labelled in-app as assumptions.

**Score against editable principles, with hard constraints** — dashboard, not
one opaque number: prevent cruelty (hunger prevalence/gap, child undernutrition
proxy, preventable mortality proxy, below-subsistence households, worst decile);
freedom/opportunity (bottom-40 growth, poverty headcount/gap, schooling,
water/electricity, bottom-quintile mobility, gender/rural gaps); equal worth
(Gini/Atkinson, maximin gain, distribution by income/region/sex);
cooperation/sustainability (cost per person lifted from poverty, budget balance,
emissions/temperature, depletion); freedom to disagree (assumptions, weights,
DAG visible/editable; show ranking flips under different weights/discount
rates). A policy increasing severe hunger/mortality for a subgroup triggers a
hard warning even if aggregate welfare rises.

**Uncertainty mandatory:** median + interval from Monte Carlo over effect sizes,
prices, climate shocks, take-up, leakage/corruption; Morris/SALib-style tornado
chart of driving assumptions. Overlapping intervals ⇒ say “not distinguishable
under current assumptions”, never declare a winner.

**Offline data pack:** WDI CC-BY subset (population, GDP/capita PPP, poverty,
Gini, undernourishment, stunting, life expectancy, under-5 mortality,
water/sanitation, electricity, schooling, unemployment) + FAO CC-BY subset
(food supply/dietary energy/prices where metadata confirms) + OWID only where
OWID-produced CC-BY (else upstream source/licence). Synthetic households
calibrated to aggregates, never claimed as real people. EN/HE labels; every
chart shows source + year + licence. Optional HiGHS-WASM budget optimiser
behind feature flag after APK-size test.

**PR sequence:** (1) `world-sim` JS kernel + tests; (2) policy schema +
principle dashboard + uncertainty/Morris; (3) WDI/FAO data pack +
`SOURCES.md` attribution manifest EN/HE; (4) DAG viewer/editor + refutations,
Qwen policy-text→schema + persona narration only; (5) optional HiGHS-WASM;
(6) desktop validation folder (not shipped): Mesa/DoWhy/EconML/SALib scripts
regenerating calibration parameters and comparing JS outputs.

## Licence traps (consolidated — encode in repo policy)

1. **Source-available ≠ open source:** Open WebUI branding clause (>50 users),
   LobeHub derivative clause, MinerU thresholds, Marker/Surya OpenRAIL-M caps,
   Dify-style Apache+conditions. A rebranded general AI is the restricted case.
2. **Copyleft cluster:** Khoj/SillyTavern/Cherry/PolicyEngine/OpenFisca/FLAME
   GPU 2 (AGPL-3.0), Chatbox/AnythingLLM-mobile/Piper-engine (GPL-3.0),
   NetLogo/LIAM2/MicSim (GPL). Pattern-only unless AIdealAI adopts that licence
   whole-app, including AGPL network source-offer.
3. **Split artefacts:** AnythingLLM MIT server ≠ desktop terms ≠ GPL mobile ≠
   telemetry default; Qwen2.5-VL size-split; Moondream v2 Apache ≠ v3 BSL/custom;
   Piper engine ≠ voices; app licence ≠ downloaded model licence (GPT4All/
   Ollama/Jan/LM Studio catalogues). Licence-check every artefact, pin revision.
4. **Collection ≠ components:** Tulu-3/Dolci/SmolTalk/FLAN/xP3 headline licence
   does not relicense subsets; No Robots CC-BY-NC, OpenHermes-100k unlicensed
   inside SmolTalk. Filter per-row by source; keep manifest.
5. **No licence = no rights:** OpenHermes-2.5, ShareGPT, HebNLI/HebrewSentiment
   `other`, unlicensed DICE ports, “license: other/none” HF datasets generally.
   Secondary sites claiming Apache/MIT do not create a grant.
6. **Non-commercial data:** Alpaca, PKU-SafeRLHF, BeaverTails, Do-Not-Answer,
   WHO CC-BY-NC-SA, MAGICC distribution CC-BY-NC, GBD non-commercial/no-
   redistribution. Eval/research only; do not paraphrase to evade.
7. **Share-alike data:** Wikipedia/Wiktionary CC-BY-SA, Dolly CC-BY-SA, OSM
   ODbL. Separate attributed packs; adaptations/indexes/derived databases
   inherit terms; do not merge into code/weights/core synthetic population.
8. **Upstream survives aggregation:** OWID CC-BY does not clear WHO/IHME/World
   Bank underlying data; OSCAR CC0 is packaging only; CulturaX/MADLAD web text
   rights remain with sites/Common Crawl terms; NuminaMath Apache covers
   compilation, not every scraped problem; The Stack per-file licences + opt-out.
9. **Teacher provenance:** GPT/Claude/Llama-generated data carries teacher terms
   regardless of dataset card (UltraChat, CodeFeedback, OpenMathInstruct-2
   Llama lineage). Prefer Apache/MIT teachers for new synthetic data.
10. **Licence changes:** Jan AGPL→Apache (May 2025), Marker GPL→Apache code
    (weights still capped), FLAME MIT→AGPL/commercial, Open WebUI BSD→branding
    clause, MinerU AGPL→Apache+terms. Old blog posts/forks mislead — read the
    LICENSE at the pinned version. GitHub detector NOASSERTION (Jan, LobeHub,
    CausalML) means read the file, not the badge.
11. **Stale permissive ≠ safe base:** GPT4All (Feb 2025), NextChat (Jul 2025),
    EasyOCR (2024), AgentPy (unmaintained), Khoj (maintenance). Adopt
    patterns/models, budget maintenance.
12. **Telemetry defaults:** AnythingLLM, Chatbox, big-AGI prebuilt images.
    AIdealAI defaults off, discloses every network call.

## Sources (selected; full URLs as checked Dec 2026)

Products/UX: https://github.com/open-webui/open-webui ·
https://pickopensource.com/project/open-webui ·
https://github.com/LibreChat-AI/LibreChat · https://github.com/janhq/jan ·
https://github.com/janhq/jan/blob/main/LICENSE ·
https://github.com/Mintplex-Labs/anything-llm · https://github.com/khoj-ai/khoj ·
https://github.com/nomic-ai/gpt4all · https://github.com/ollama/ollama ·
https://github.com/chatboxai/chatbox · https://github.com/ChatGPTNextWeb/NextChat ·
https://github.com/SillyTavern/SillyTavern · https://github.com/cherryhq/cherry-studio ·
https://github.com/ThinkInAIXYZ/deepchat · https://opensourcepicks.com/categories/ai-chat/ ·
https://aliteq.com/open-webui-vs-librechat-vs-anythingllm

Documents/multimodal: https://seekanddeploy.io/news/licences-across-the-rag-stack ·
https://agentscamp.com/tools/marker · https://github.com/Unstructured-IO/unstructured ·
https://github.com/tesseract-ocr/tesseract · https://github.com/RapidAI/RapidOCR ·
https://qwen3-vl.com/ · https://github.com/ggml-org/whisper.cpp

Datasets/knowledge: https://huggingface.co/datasets/allenai/tulu-3-sft-mixture ·
https://huggingface.co/datasets/allenai/Dolci-Instruct-SFT ·
https://bestaidatasets.com/dolci-instruct-sft-alternatives.html ·
https://huggingface.co/datasets/HuggingFaceTB/smoltalk ·
https://huggingface.co/datasets/teknium/OpenHermes-2.5 ·
https://huggingface.co/datasets/HuggingFaceH4/ultrachat_200k ·
https://huggingface.co/datasets/openai/gsm8k ·
https://huggingface.co/datasets/nvidia/OpenCodeInstruct ·
https://huggingface.co/datasets/CohereLabs/aya_dataset ·
https://github.com/NNLP-IL/Hebrew-Resources/blob/master/corpora_and_data_resources.rst ·
https://huggingface.co/datasets/Anthropic/hh-rlhf ·
https://huggingface.co/datasets/LibrAI/do-not-answer ·
https://creativecommons.org/2023/06/29/wikipedia-moves-to-cc-4-0-licenses/ ·
https://datacatalog.worldbank.org/public-licenses · http://www.who.int/copyright

Simulation/policy: https://github.com/mesa/mesa · https://mesa.readthedocs.io/stable/ ·
https://github.com/JuliaDynamics/Agents.jl · https://github.com/PolicyEngine/policyengine.py ·
https://github.com/PolicyEngine/policyengine-core · https://openfisca.org/doc/license.html ·
https://github.com/py-why/dowhy · https://github.com/py-why/EconML ·
https://github.com/SALib/SALib · https://github.com/google-deepmind/concordia/ ·
https://github.com/joonspk-research/generative_agents ·
https://github.com/tsinghua-fib-lab/AgentSociety · https://github.com/SDXorg/pysd ·
https://github.com/ERGO-Code/highs-js · https://data.worldbank.org/summary-terms-of-use ·
https://ourworldindata.org/faqs

*Method note:* three parallel research passes (products/documents/multimodal;
datasets/Hebrew/knowledge; simulation/causal/policy) with live search and
licence checks, cross-checked against primary LICENSE/dataset-card sources
where secondary sources conflicted (notably Jan Apache-2.0 vs stale AGPL
listings, Open WebUI branding clause, Marker Apache-code vs capped weights,
Tulu/Dolci/SmolTalk component licences, HebNLI card conflict). Star/download
figures are Dec 2026 snapshots from those passes and will move.

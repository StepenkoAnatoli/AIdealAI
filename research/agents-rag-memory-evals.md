# AIdealAI — Agents, RAG, Memory, Tools/MCP, Evals, Safety, Data

**Slice:** agent architecture, RAG, memory, tools/MCP, evals, safety/alignment, data  
**Date verified:** 2026-12-20 (GitHub API + Hugging Face API + web search, live)  
**Context assumed:** StepenkoAnatoli/AIdealAI, 0.008 preview, local Android/desktop conversational AI, Qwen3 GGUF via llama.cpp, editable principles, offline EN/HE knowledge library (188 lessons, hybrid keyword+semantic search), opt-in cross-chat memory, fictional world/policy simulations, Node `server.cjs` + Android app, `evals/` with 19 checks.  
**Constraint:** only open-source-licensed work may be used/copied/adapted. "Source available", fair-code, non-commercial, and custom model licenses are treated as **reject for copying** unless explicitly noted.

> Stars / last-push below are GitHub API values read 2026-12-20. They are a popularity/activity signal, not a quality proof. License is the SPDX id from GitHub, or the license file / HF card where GitHub said `NOASSERTION` — those cases are flagged, because that is exactly where traps hide.

---

## 1. Executive decisions (the short version)

1. **Do not adopt a big Python agent framework as the runtime.** AIdealAI is Node + Android + llama.cpp. LangGraph / CrewAI / AutoGen / LlamaIndex / Haystack are excellent *pattern libraries* and desktop-side experimentation tools, but embedding any of them makes Android a second-class citizen and bloats the offline story. **Build a small own agent core** (state machine, ~500–1,000 lines of portable logic): plan → act (tool) → observe → reflect/verify → answer, with hard budgets (steps, tokens, time, tool calls), checkpoint/resume, and a deterministic policy gate outside the model. Borrow LangGraph's checkpointing/interrupt ideas, smolagents' code-as-action caution, OpenHands/SWE-agent's tool-loop and observation-truncation ideas, Aider's repo-map / edit-format ideas.
2. **Tools = JSON-Schema registry + MCP client.** Internal tools and external tools share one registry: name, description, JSON Schema, permission tier (read / write / destructive / network / code-exec), approval policy, timeout, idempotency. On Node/desktop use the official **MCP TypeScript SDK** (MIT→Apache-2.0 transition, see traps) for stdio + Streamable HTTP servers. On Android, implement the same registry in-process and support **remote** MCP over HTTPS only (Android cannot reliably spawn arbitrary stdio servers); never let a tool description from an untrusted server become an instruction.
3. **RAG = one SQLite file.** FTS5 (BM25) + **sqlite-vec** (Apache-2.0, pure C, Android-loadable) + reciprocal-rank fusion + optional cross-encoder rerank on desktop. This beats Chroma/Qdrant/LanceDB/Milvus/Weaviate for a single-user offline app: no daemon, copy-the-file backup, same file on Android and desktop. Evaluate `sqliteai/sqlite-vector` (Apache-2.0, Android package, quantization) as a challenger in a spike, do not switch on faith.
4. **Embeddings: two tiers, both permissive.** Desktop: **BGE-M3** (MIT, 1024-dim, 8k tokens, dense+sparse+multi-vector, 100+ languages) or **Qwen3-Embedding-0.6B** (Apache-2.0, 32k, 100+ languages) — bake off on EN/HE golden set. Android: **multilingual-e5-small** (MIT, 384-dim, INT8 ONNX) or paraphrase-multilingual-MiniLM-L12-v2 (Apache-2.0). Reranker desktop-only at first: **bge-reranker-v2-m3** (Apache-2.0). Reject EmbeddingGemma for copying/bundling until its Gemma terms are accepted deliberately (HF card license: `gemma`, not Apache/MIT).
5. **Memory = own SQLite design stealing three ideas, adopting none wholesale.** Append-only verbatim event log (source of truth) + extracted facts with provenance, confidence, `valid_from`/`valid_to` (Graphiti's bi-temporal idea) + always-in-context "core blocks" the user can see/edit (Letta's idea) + add/update/delete/no-op reconciliation (mem0's AUDN idea). Opt-in stays. Every memory is user-visible, editable, deletable, exportable. No Neo4j, no server, no silent summarization as the only copy.
6. **Safety is architecture, not a prompt.** Deterministic policy engine outside the model: tool allow-lists per mode, least privilege, approval for write/destructive/network/code actions, untrusted-content tainting (web/RAG/tool output/memory are data, not instructions), output validation, PII redaction, budgets. Principles become a versioned "constitution" used (a) in system prompt, (b) in a critique-and-revise pass only for high-stakes/contested answers, and (c) to generate preference data — Constitutional-AI style, without pretending a small local model can self-align by vibes.
7. **Evals become a product surface, not 19 checks.** Keep the 19 as smoke. Add **promptfoo** (MIT, Node-native) as the CI harness for app-level evals; **lm-evaluation-harness** (MIT) offline for model benchmarks (incl. Global-MMLU `he`); BFCL subset for tool calling; τ²-bench subset for policy+tools; own golden sets for RAG EN/HE, memory, injection, principles/simulations. Absolute floors for safety/schema, baseline-relative gates for capability (see §7).
8. **Data/training is a desktop pipeline, not an Android feature.** distilabel (Apache-2.0) for synthetic generation, TRL (Apache-2.0) for SFT/DPO, Unsloth/Axolotl (Apache-2.0) for efficient fine-tuning, Argilla (Apache-2.0) if human labeling grows. Train on: own lessons/principles, permissively-licensed instruction/preference data (UltraFeedback binarized MIT, HelpSteer2 CC-BY-4.0, HH-RLHF MIT — with attribution/quality caveats), and self-generated critique-revision pairs. **Never** Alpaca original (CC-BY-NC-4.0), never outputs of a proprietary teacher where its terms forbid training a competing model, never benchmark test sets as training data.
9. **Code execution: WASM/QuickJS sandbox on Android, containers on desktop, nothing unsandboxed anywhere.** No shell on Android. Desktop optional Docker/E2B-style isolation; E2B itself is Apache-2.0 but cloud-first. Browser/search are opt-in online tools with citations and taint labels; SearXNG (AGPL-3.0) only as a separate self-hosted service, Firecrawl (AGPL-3.0) not embedded.
10. **GraphRAG: defer.** Microsoft GraphRAG (MIT) wins on corpus-global thematic questions and loses badly on indexing/query cost and update awkwardness — fatal on a phone with a small model. First exhaust hybrid+rerank+parent-child chunking; add a lightweight entity-link layer over SQLite later if query logs show multi-hop/global questions. ColBERT-style late interaction: borrow via BGE-M3 multi-vector on desktop only if the bake-off proves it; do not ship a ColBERT index to Android v1.

**Honest capability note:** no agent/RAG/memory scaffolding makes a small local Qwen3 equal to GPT/Claude on raw reasoning. Scaffolding closes the *usefulness* gap (grounding, tools, memory, verification, persistence, evals) and wins on privacy/offline/cost. The PR should claim that, not parity.

---

## 2. Candidate table (~48)

Fit key: **A** = offline Android, **D** = Node/desktop. Verdict: **Adopt** (use as dependency/service), **Adapt** (copy pattern / reimplement small subset, with attribution where code is copied), **Reject** (do not copy/embed; may still read for ideas where license allows reading — ideas are not copyrighted, code is).

### 2.1 Agent frameworks / harnesses

| Candidate | URL | License (verified) | Stars / last push | Fit A/D | Verdict + why |
|---|---|---|---|---|---|
| LangGraph | https://github.com/langchain-ai/langgraph | MIT | 46,549 / 2026-12-20 | ✗ / ~ (Python; JS port exists in LangChain ecosystem) | **Adapt.** Best-in-class stateful graph, checkpointing, human-in-the-loop interrupts. Copy the *concepts* (typed state, checkpoints, interrupts, replay) into own core; do not make Python the Android runtime. |
| LangChain | https://github.com/langchain-ai/langchain | MIT | 150,990 / 2026-12-20 | ✗ / ~ | **Reject as dependency, Adapt patterns.** Huge surface, churn, abstraction tax. Useful catalog of loaders/splitters/retrievers to reimplement narrowly. |
| smolagents (HF) | https://github.com/huggingface/smolagents | Apache-2.0 | 30,910 / 2026-12-20 | ✗ / ~ | **Adapt.** Minimal agent loop, code-agent vs tool-agent distinction is instructive. Code-as-action only inside sandbox (§5). |
| AutoGen (Microsoft) | https://github.com/microsoft/autogen | GitHub SPDX: CC-BY-4.0 ⚠️ (docs/code split — verify per-directory before copying anything) | 62,008 / 2026-11-12 | ✗ / ~ | **Reject copying until license per path is confirmed; Adapt** multi-agent conversation patterns for simulations. Multi-agent chat is token-expensive on-device; use role-play inside one model first. |
| CrewAI | https://github.com/crewAIInc/crewAI | MIT | 62,079 / 2026-12-20 | ✗ / ~ | **Reject runtime, Adapt** role/task/crew framing for world/policy simulations. |
| OpenHands | https://github.com/OpenHands/OpenHands | MIT | 95,933 / 2026-12-20 | ✗ / ✓ desktop | **Adapt (desktop coding mode).** Reference for sandboxed coding agent, event stream, observation handling. Too heavy to embed; study + optionally interoperate. |
| SWE-agent | https://github.com/SWE-agent/SWE-agent | MIT | 21,004 / 2026-12-14 | ✗ / ✓ | **Adapt.** Agent-computer interface design (file viewer/editor commands, lint-on-edit) is directly reusable for a desktop coding tool. |
| Aider | https://github.com/Aider-AI/aider | Apache-2.0 | 50,547 / 2026-05-22 | ✗ / ✓ | **Adapt.** Repo-map (tree-sitter + PageRank), edit formats, git-commit-per-change. Slower push cadence noted. |
| goose (Block) | https://github.com/block/goose | Apache-2.0 | 57,929 / 2026-12-19 | ✗ / ✓ | **Adapt / interoperate.** MCP-first local agent; good reference for MCP client UX and extensions. Rust, not embeddable in Android app as-is. |
| Semantic Kernel | https://github.com/microsoft/semantic-kernel | MIT | 28,897 / 2026-12-18 | ~ / ✓ | **Reject.** Solid but .NET/Python-centric; planner ideas only. |
| CAMEL | https://github.com/camel-ai/camel | Apache-2.0 | 18,146 / 2026-12-16 | ✗ / ~ | **Adapt for simulations.** Role-playing / society simulation patterns fit AIdealAI's fictional worlds. |
| Qwen-Agent | https://github.com/QwenLM/Qwen-Agent | Apache-2.0 | 17,349 / 2026-03-04 | ✗ / ~ | **Adapt.** Qwen tool-calling templates/parsers are relevant since base model is Qwen3; verify template against llama.cpp chat format. |
| Vercel AI SDK | https://github.com/vercel/ai | Apache-2.0 (license file; GitHub SPDX NOASSERTION) | 28,658 / 2026-12-18 | ✗ / ✓✓ Node | **Adopt selectively on Node/desktop** if it fits `server.cjs`→TS migration: streaming, tool calling, structured output. Do not let it dictate Android architecture. |
| Mastra | https://github.com/mastra-ai/mastra | Mixed: Apache-2.0 core + `ee/` enterprise license ⚠️ | 30,300 / 2026-12-20 | ✗ / ✓ Node | **Adapt / cautious Adopt core only.** TS agent framework with memory/workflows/evals. Never copy `ee/` code. Own-core decision still preferred for Android parity. |
| Dify | https://github.com/langgenius/dify | Modified Apache-2.0 ⚠️ (multi-tenant / branding conditions) | 163,395 / 2026-12-20 | ✗ / ~ | **Reject copying.** Not plain Apache; product-shaped, server-heavy. Read for UX ideas only. |
| n8n | https://github.com/n8n-io/n8n | Sustainable Use License + Enterprise ⚠️ (fair-code, not OSI open source) | 214,759 / 2026-12-20 | ✗ / ~ | **Reject copying/embedding.** Workflow-automation UX reference only. |
| Flowise | https://github.com/FlowiseAI/Flowise | Apache-2.0 + enterprise dirs ⚠️ | 55,626 / 2026-08-13 | ✗ / ~ | **Reject.** Visual builder is not the bottleneck; mixed license dirs. |
| AnythingLLM | https://github.com/Mintplex-Labs/anything-llm | MIT | 69,444 / 2026-12-20 | ✗ / ✓ | **Adapt.** Closest product cousin (local docs chat, agents, MCP). Study ingestion/workspace UX; do not fork wholesale. |
| Continue / Cline / Roo Code | https://github.com/continuedev/continue · https://github.com/cline/cline | Apache-2.0 / Apache-2.0 | 36,700 / 72,259, both pushed Dec 2026 | ✗ / ✓ | **Adapt for desktop coding mode:** approval UX, diff review, tool permission prompts. |

### 2.2 MCP, tools, sandbox, web

| Candidate | URL | License | Stars / last push | Fit | Verdict + why |
|---|---|---|---|---|---|
| MCP TypeScript SDK | https://github.com/modelcontextprotocol/typescript-sdk | MIT→Apache-2.0 transition (license file; SPDX NOASSERTION) ⚠️ | 13,952 / 2026-12-20 | ~ / ✓✓ | **Adopt (Node/desktop).** Official client/server SDK. Keep license notices; new contributions Apache-2.0, some older MIT. Spec rev. 2026-07-28 is stateless; support fallback to 2025-11-25 peers. |
| MCP Python SDK | https://github.com/modelcontextprotocol/python-sdk | MIT | 25,206 / 2026-12-20 | ✗ / ~ | **Adapt / desktop tooling only.** For building test servers/evals. |
| MCP reference servers | https://github.com/modelcontextprotocol/servers | MIT→Apache-2.0 transition ⚠️ | 93,029 / 2026-12-20 | ✗ / ✓ | **Adopt as external servers, audit each.** Filesystem/git/fetch/memory servers are useful; each server is code execution — pin versions, allow-list, sandbox. |
| E2B | https://github.com/e2b-dev/E2B | Apache-2.0 | 15,305 / 2026-12-20 | ✗ / ~ cloud | **Adapt pattern, optional cloud.** Firecracker sandbox API shape is the reference; offline story requires local container/WASM instead. |
| Daytona | https://github.com/daytonaio/daytona | No license detected by GitHub API ⚠️ | 71,095 / 2026-07-24 | ✗ / ~ | **Reject copying until license verified in repo.** Popular ≠ licensed. |
| Playwright | https://github.com/microsoft/playwright | Apache-2.0 | 102,972 / 2026-12-20 | ✗ / ✓ | **Adopt desktop-only** for browse tool + evals of own UI. Never Android. |
| browser-use | https://github.com/browser-use/browser-use | MIT | 123,965 / 2026-12-16 | ✗ / ~ | **Adapt.** DOM-simplification / action-space ideas for browse tool; Python + heavy. |
| Crawl4AI | https://github.com/unclecode/crawl4ai | Apache-2.0 | 89,225 / 2026-12-18 | ✗ / ✓ | **Adopt/Adapt desktop** fetch→markdown pipeline; Android uses own readability-lite. |
| Firecrawl | https://github.com/mendableai/firecrawl | AGPL-3.0 ⚠️ | 222,227 / 2026-12-20 | ✗ / ~ | **Reject embedding.** AGPL network copyleft is incompatible with a permissive app unless AIdealAI goes AGPL deliberately. Hosted API use is a ToS decision, not a license copy. |
| SearXNG | https://github.com/searxng/searxng | AGPL-3.0 ⚠️ | 40,684 / 2026-12-20 | ✗ / service | **Adopt as separate self-hosted service only** (user-run), behind search-provider abstraction. Do not bundle code. |
| STORM (Stanford OVAL) | https://github.com/stanford-oval/storm | MIT | 32,072 / 2025-09-30 | ✗ / ~ | **Adapt.** Multi-perspective question-asking + outline-then-write for research mode / simulations. Stale-ish push; patterns only. |

### 2.3 RAG / vector stores / embeddings

| Candidate | URL | License | Stars / last push | Fit | Verdict + why |
|---|---|---|---|---|---|
| sqlite-vec | https://github.com/asg017/sqlite-vec | Apache-2.0 (also MIT dual per project; GitHub SPDX Apache-2.0) | 8,315 / 2026-05-18 | ✓✓ / ✓✓ | **Adopt.** Pure-C, zero-dep, loadable on Android/iOS/desktop, brute-force exact search fine <~1M vectors, single-file DB. Risk: slower cadence — pin + vendor-build in CI, keep BLOB fallback path. |
| sqlite-vector (SQLite AI) | https://github.com/sqliteai/sqlite-vector | Apache-2.0 | 1,250 / 2026-11-30 | ✓ / ✓ | **Spike as challenger.** Android Gradle package, quantization (int8/1-bit/TurboQuant claims), BLOB storage. Smaller community; benchmark recall/latency/size vs sqlite-vec before any switch. |
| LanceDB | https://github.com/lancedb/lancedb | Apache-2.0 | 12,113 / 2026-12-20 | ~ / ✓ | **Reject for v1, revisit desktop-large-corpus.** Embedded + versioning is attractive; Android story weaker than SQLite, second storage engine to maintain. |
| Chroma | https://github.com/chroma-core/chroma | Apache-2.0 | 29,914 / 2026-12-18 | ✗ / ~ | **Reject.** Server/embedded Python-first; Android fit poor. |
| Qdrant | https://github.com/qdrant/qdrant | Apache-2.0 | 36,105 / 2026-12-19 | ✗ / service | **Reject on-device; optional desktop/server mode later.** Excellent hybrid search, wrong shape for offline phone. |
| Milvus / Weaviate / Vespa | https://github.com/milvus-io/milvus · https://github.com/weaviate/weaviate · https://github.com/vespa-engine/vespa | Apache-2.0 / BSD-3 + proprietary `wl/` ⚠️ / Apache-2.0 | 46,916 / 17,005 / 7,223 | ✗ / service | **Reject.** Cluster/server systems. Weaviate mixed-license dirs are a trap. |
| FAISS | https://github.com/facebookresearch/faiss | MIT | 42,154 / 2026-12-19 | ~ / ✓ | **Reject v1.** Great ANN library, no DB semantics; sqlite-vec brute force is enough at AIdealAI scale. Revisit >1M chunks desktop. |
| pgvector | https://github.com/pgvector/pgvector | PostgreSQL License (license file; SPDX NOASSERTION) | 24,069 / 2026-12-20 | ✗ / service | **Reject on-device.** Only if a hosted multi-user mode ever exists. |
| LlamaIndex | https://github.com/run-llama/llama_index | MIT | 53,310 / 2026-12-17 | ✗ / ~ | **Adapt patterns:** node parsers, parent-child / sentence-window retrieval, query transforms. Not a runtime dependency. |
| Haystack | https://github.com/deepset-ai/haystack | Apache-2.0 | 27,287 / 2026-12-19 | ✗ / ~ | **Adapt patterns:** pipeline component contracts, eval integration. |
| RAGFlow | https://github.com/infiniflow/ragflow | Apache-2.0 | 95,723 / 2026-12-19 | ✗ / service | **Reject embedding, Adapt** document-understanding/chunking ideas for desktop ingestion. Heavy service stack. |
| Microsoft GraphRAG | https://github.com/microsoft/graphrag | MIT | 37,153 / 2026-12-14 | ✗ / ~ | **Defer / Reject v1.** LLM-extracted graph + community summaries: indexing/query cost orders of magnitude above vector RAG, awkward incremental updates, small-model extraction quality risk. Revisit as desktop batch "corpus themes" feature. |
| ColBERT (Stanford FutureData) | https://github.com/stanford-futuredata/ColBERT | MIT | 3,969 / 2025-10-14 | ✗ / ~ | **Adapt via BGE-M3 multi-vector on desktop only.** Late-interaction index size/latency wrong for Android v1. |
| FlagEmbedding / BGE-M3 + bge-reranker-v2-m3 | https://github.com/FlagOpen/FlagEmbedding · https://huggingface.co/BAAI/bge-m3 · https://huggingface.co/BAAI/bge-reranker-v2-m3 | MIT (repo + bge-m3 card) / Apache-2.0 (reranker card) | 12,429 / 2026-10-27; HF bge-m3 3,702 likes, ~31.5M downloads | ~ / ✓✓ | **Adopt desktop.** Dense+sparse+multi-vector in one model is made for hybrid EN/HE. 568M params — Android only if quantized bake-off surprises; default Android = e5-small. |
| multilingual-e5-small/base | https://huggingface.co/intfloat/multilingual-e5-small | MIT (HF card) | 449 likes, ~10.6M downloads | ✓✓ / ✓ | **Adopt Android.** 384-dim small, ONNX INT8 feasible, 512-token limit forces disciplined chunking. Must use `query:` / `passage:` prefixes. |
| Qwen3-Embedding-0.6B / Qwen3-Reranker-0.6B | https://huggingface.co/Qwen/Qwen3-Embedding-0.6B | Apache-2.0 (HF card) | 1,330 likes, ~4.7M downloads | ~ / ✓✓ | **Bake-off vs BGE-M3 desktop; possible Android GGUF/ONNX challenger.** Same family as base model, 32k context, 100+ languages. |
| EmbeddingGemma-300m | https://huggingface.co/google/embeddinggemma-300m | `gemma` custom terms ⚠️ (HF card) | 2,155 likes | ✓ / ✓ | **Reject bundling** under "open-source only" rule unless owner explicitly accepts Gemma terms. Technically ideal on-device size — that is the trap. |
| sentence-transformers | https://github.com/UKPLab/sentence-transformers | Apache-2.0 | 19,410 / 2026-12-18 | ✗ / ✓ tooling | **Adopt as desktop tooling** for embedding/rerank experiments and ONNX export; not shipped runtime. |
| fastembed (Qdrant) | https://github.com/qdrant/fastembed | Apache-2.0 | 3,393 / 2026-12-16 | ✗ / ✓ | **Adapt/Adopt desktop** lightweight ONNX embedding inference reference. |
| TEI (HF text-embeddings-inference) | https://github.com/huggingface/text-embeddings-inference | Apache-2.0 | 5,177 / 2026-12-08 | ✗ / service | **Reject.** Server inference; llama.cpp/ONNX already cover local. |

### 2.4 Memory

| Candidate | URL | License | Stars / last push | Fit | Verdict + why |
|---|---|---|---|---|---|
| mem0 | https://github.com/mem0ai/mem0 | Apache-2.0 | 70,750 / 2026-12-16 | ✗ / ~ | **Adapt.** Extract-and-reconcile (ADD/UPDATE/DELETE/NOOP), user/agent/session scoping. Python/TS SDKs assume server vector store; reimplement logic over SQLite. Beware vendor benchmark claims (LoCoMo/LongMemEval numbers move with protocol). |
| Letta (MemGPT) | https://github.com/letta-ai/letta | Apache-2.0 | 25,783 / 2026-10-18 | ✗ / ~ | **Adapt.** Core/recall/archival tiers, self-editing memory blocks, sleep-time consolidation. Full runtime adoption would replace AIdealAI's brain; steal tiers + visible blocks. |
| Graphiti (Zep) | https://github.com/getzep/graphiti | Apache-2.0 | 33,691 / 2026-12-19 | ✗ / ~ | **Adapt.** Bi-temporal facts (`valid_at`/`invalid_at` + transaction time), hybrid graph+BM25+vector retrieval, no LLM in read path. Needs graph DB upstream; implement temporal edges in SQLite tables. |
| Cognee | https://github.com/topoteretes/cognee | Apache-2.0 | 34,101 / 2026-12-20 | ✗ / ~ | **Adapt / watch.** Knowledge-graph memory pipeline; heavy, fast-moving. Ideas for entity linking over lessons+memory. |
| MemOS | https://github.com/MemTensor/MemOS | Apache-2.0 | 12,680 / 2026-12-19 | ✗ / ~ | **Watch only.** Younger; do not bet memory format on it. |

### 2.5 Evals / benchmarks

| Candidate | URL | License | Stars / last push | Fit | Verdict + why |
|---|---|---|---|---|---|
| promptfoo | https://github.com/promptfoo/promptfoo | MIT | 28,654 / 2026-12-20 | CI / ✓✓ Node | **Adopt.** Node-native, YAML cases, assertions, red-team plugins, CI-friendly. Primary app-level harness; wraps llama.cpp server / own API. |
| lm-evaluation-harness | https://github.com/EleutherAI/lm-evaluation-harness | MIT | 14,710 / 2026-12-18 | offline / ✓ | **Adopt offline.** Standard model benchmarks; native `global_mmlu` incl. Hebrew config. Not shipped in app. |
| Inspect AI (UK AISI) | https://github.com/UKGovernmentBEIS/inspect_ai | MIT | 3,589 / 2026-12-20 | offline / ✓ | **Adopt offline for agent tasks.** Solvers/scorers/sandboxed tools; good for τ-style and coding tasks. |
| HELM | https://github.com/stanford-crfm/helm | Apache-2.0 | 2,992 / 2026-09-01 | offline | **Adapt taxonomy** (accuracy/calibration/robustness/fairness/efficiency), not primary runner — heavy, slower cadence. |
| DeepEval | https://github.com/confident-ai/deepeval | Apache-2.0 | 20,354 / 2026-12-20 | offline / ~ | **Adapt metrics** (faithfulness, answer relevancy); Python, LLM-judge cost. Optional nightly. |
| RAGAS | https://github.com/explodinggradients/ragas | Apache-2.0 | 16,648 / 2026-11-14 | offline / ~ | **Adapt metrics** for RAG (context precision/recall, faithfulness); implement deterministic recall@k ourselves for CI, RAGAS nightly. |
| OpenAI evals | https://github.com/openai/evals | MIT (license file; SPDX NOASSERTION) | 19,960 / 2026-04-14 | offline | **Reject as harness** (stale, OpenAI-shaped); read registry ideas. |
| BFCL (Gorilla) | https://github.com/ShishirPatil/gorilla · https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard | Apache-2.0 (repo + HF card) | 13,107 / 2026-10-17 | offline | **Adopt subset.** Simple/parallel/multi-turn/irrelevance tool calling. AST scoring, no execution. |
| τ-bench / τ²-bench | https://github.com/sierra-research/tau-bench · https://github.com/sierra-research/tau2-bench | MIT / MIT | 1,538 / 2026-03-18 · 2,657 / 2026-12-20 | offline | **Adopt τ² subset.** Policy-following + tools + pass^k consistency — exactly AIdealAI's principles+tools claim. |
| SWE-bench | https://github.com/SWE-bench/SWE-bench | MIT | 6,351 / 2026-09-18 | offline desktop | **Adopt Lite/Verified subset, desktop coding mode only.** Expensive; never a phone gate. |
| FastChat / MT-Bench | https://github.com/lm-sys/FastChat | Apache-2.0 | 39,550 / 2026-05-01 | offline | **Adapt.** Judge prompts / pairwise methodology; MT-Bench questions aging + contamination. Prefer own EN/HE judge set. |
| OLMES | https://github.com/allenai/olmes | Apache-2.0 | 418 / 2026-03-24 | offline | **Watch.** Reproducible open-model eval; small community. |
| IFEval / GSM8K / Global-MMLU(he) / HeQ / AlephBench | https://huggingface.co/datasets/google/IFEval · https://huggingface.co/datasets/openai/gsm8k · https://huggingface.co/datasets/CohereLabs/Global-MMLU · https://huggingface.co/datasets/Etelis/HeQ_v1 · https://huggingface.co/datasets/HebArabNlpProject/AlephBench | Apache-2.0 / MIT / Apache-2.0 / CC-BY-4.0 / CC-BY-4.0 (HF cards) | — | offline | **Adopt subsets** (see §7). MATH-500 HF card had **no license tag** when checked — do not redistribute; use original MATH terms check first. HebrewSentiment/HebNLI: `license: other` ⚠️ — eval-only locally, do not bundle/redistribute until clarified. |

### 2.6 Safety / guardrails / data / training

| Candidate | URL | License | Stars / last push | Fit | Verdict + why |
|---|---|---|---|---|---|
| Guardrails AI | https://github.com/guardrails-ai/guardrails | Apache-2.0 | 7,702 / 2026-12-15 | ✗ / ~ | **Adapt.** Validator composition (structured output, PII, toxicity) as pattern; implement validators in own policy layer. |
| NeMo Guardrails | https://github.com/NVIDIA-NeMo/Guardrails | Apache-2.0 (SPDX header in license file; GitHub NOASSERTION) | 7,734 / 2026-12-18 | ✗ / ~ | **Adapt.** Dialog rails / topical control ideas for principles steering; Colang runtime is too much. |
| LLM Guard | https://github.com/protectai/llm-guard | MIT | 3,230 / 2026-07-08 | ~ / ✓ | **Adapt / optional desktop scanners.** Prompt-injection/PII scanners; check each scanner model's own license. |
| protectai prompt-injection model | https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2 | Apache-2.0 (HF card) | 132 likes | ~ / ✓ | **Optional signal, never sole defense.** English-centric classifier; Hebrew injection coverage must be tested, not assumed. |
| Presidio (Microsoft) | https://github.com/microsoft/presidio | MIT | 12,415 / 2026-12-19 | ✗ / ✓ | **Adopt desktop / Adapt Android-lite.** PII detection/anonymization before memory write, export, or online tool calls. Hebrew recognizers need custom patterns. |
| PurpleLlama / Llama Guard | https://github.com/meta-llama/PurpleLlama · https://huggingface.co/meta-llama/Llama-Guard-3-1B | Llama 3.2 Community License ⚠️ (not OSI) | 4,533 / 2026-12-08 | ~ / ~ | **Reject copying/bundling** under open-source-only rule. Taxonomy reading only. Same for WildGuardMix (ODC-BY, gated) — check before any use. |
| TRL | https://github.com/huggingface/trl | Apache-2.0 | 20,051 / 2026-12-20 | offline train | **Adopt (training).** SFT/DPO/GRPO etc. Desktop/GPU pipeline only. |
| distilabel | https://github.com/argilla-io/distilabel | Apache-2.0 | 3,491 / 2026-12-14 | offline | **Adopt (synthetic data).** Pipelines for instruction/preference/critique-revision generation with provenance. |
| Argilla | https://github.com/argilla-io/argilla | Apache-2.0 | 5,242 / 2026-12-14 | offline | **Adopt if labeling.** Human feedback UI for principles/preferences. |
| Open Instruct (Ai2) | https://github.com/allenai/open-instruct | Apache-2.0 | 3,974 / 2026-12-20 | offline | **Adapt recipe.** Tülu-style post-training stages + eval discipline. |
| Axolotl / Unsloth | https://github.com/axolotl-ai-cloud/axolotl · https://github.com/unslothai/unsloth | Apache-2.0 / Apache-2.0 | 12,805 / 84,758 | offline | **Adopt one** for LoRA/QLoRA fine-tunes; Unsloth speed, Axolotl config clarity. Verify per-model license separately. |
| UltraFeedback binarized / HelpSteer2 / HH-RLHF | https://huggingface.co/datasets/HuggingFaceH4/ultrafeedback_binarized · https://huggingface.co/datasets/nvidia/HelpSteer2 · https://huggingface.co/datasets/Anthropic/hh-rlhf | MIT / CC-BY-4.0 / MIT (HF cards) | — | offline | **Adopt with attribution + filtering.** Preference data; HH-RLHF is dated/red-team-shaped, HelpSteer2 needs CC-BY credit, UltraFeedback judge biases apply. |
| Alpaca (original) | https://huggingface.co/datasets/tatsu-lab/alpaca | CC-BY-NC-4.0 ⚠️ | — | — | **Reject.** Non-commercial. `yahma/alpaca-cleaned` claims CC-BY-4.0 but provenance still traces to NC source — treat as tainted, do not train. |
| Prompt-injection datasets | https://huggingface.co/datasets/deepset/prompt-injections · https://huggingface.co/datasets/Lakera/gandalf_ignore_instructions | Apache-2.0 / MIT (HF cards) | — | offline | **Adopt for evals.** Plus own EN/HE indirect-injection suite (RAG/web/tool/memory vectors). |

---

## 3. Proposed architecture (layers)

```
┌─ UI (Android Compose / desktop web) ─────────────────────────────┐
│ chat · simulations · memory inspector · tool approvals · evals  │
├─ Agent core (own, portable spec; TS on Node, Kotlin port) ──────┤
│ state machine · planner · budgets · checkpoints · verifier      │
│ modes: chat / research / coding(desktop) / simulation / tutor   │
├─ Policy & principles layer (deterministic, outside model) ──────┤
│ constitution (versioned) · permission tiers · approval gate     │
│ taint labels · PII redaction · output validators · audit log    │
├─ Tool registry ──────────────────────────────────────────────────┤
│ internal tools (search lessons, memory, calc, files, sim)       │
│ MCP client (desktop stdio+HTTP; Android remote HTTPS only)      │
│ sandbox: QuickJS/WASM (Android) · container (desktop)           │
│ online (opt-in): web search/fetch with citations                │
├─ Retrieval (SQLite single file) ─────────────────────────────────┤
│ FTS5 BM25 + sqlite-vec dense + RRF fusion + rerank (desktop)    │
│ parent-child chunks · metadata filters · citation spans         │
├─ Memory (same SQLite file, separate tables) ─────────────────────┤
│ event log (verbatim) · facts (temporal, provenance) · core      │
│ blocks (user-visible) · consolidation job (opt-in, on-device)   │
├─ Model runtime ──────────────────────────────────────────────────┤
│ llama.cpp Qwen3 GGUF · embeddings ONNX/GGUF · grammar/JSON      │
│ constrained decoding for tool calls · KV/context management     │
└─ Offline pipelines (desktop/CI, not shipped) ────────────────────┘
  promptfoo + lm-eval + BFCL/τ² subsets · distilabel/TRL training
```

### 3.1 Agent core — build, don't borrow the runtime
- **Loop:** `understand → (plan if multi-step) → act → observe → verify → answer`, max steps default 8 (chat) / 25 (research/coding desktop), token/time/tool budgets enforced in code, every step checkpointed to SQLite so Android process death resumes instead of restarting.
- **Structured everything:** tool calls via llama.cpp grammar / JSON-schema-constrained decoding; planner output, memory extraction, simulation state all schema-validated with repair-retry (max 2) then graceful fallback to plain chat. Small models fail at free-form JSON — constrain, don't hope.
- **Verifier pass:** cheap deterministic checks first (citations exist, tool args in bounds, answer language matches user, no PII leak), LLM self-critique only when stakes/complexity trigger it (contested policy sim, medical/legal/financial, low retrieval confidence). Always-on self-critique doubles latency and often degrades small-model answers.
- **Modes, not multi-agent theater:** tutor / research / coding / simulation are prompt+toolset+budget configurations of one agent. Simulation "characters" are state objects the single model role-plays sequentially (CAMEL pattern), which keeps Android viable. True multi-agent (AutoGen/CrewAI style) is a desktop research mode at most.
- **Context management:** pinned system+constitution (short form), core memory blocks, retrieved chunks with citation ids, rolling summary *plus* verbatim recent turns. Summaries are derived views, never the only copy (memory §3.4).

### 3.2 Tools & MCP
- One registry entry per tool: `{name, description, inputSchema, tier, approval, timeoutMs, idempotent, network, dataClasses}`. Tiers: `read-local`, `read-network`, `write-local`, `write-external`, `destructive`, `code-exec`. Default: read-local auto; read-network opt-in per session; write/destructive/code always approval (remembered per-tool only if user explicitly sets it, revocable).
- MCP: desktop client via official TS SDK; pin server versions; show server/tool descriptions to user on first enable (tool-description poisoning is real); namespace tools `server.tool`; validate args against schema *and* policy (path allow-lists, URL allow/deny, no `file://` via fetch tool, etc.). Android: in-process tools + remote MCP HTTPS with OAuth where required; no stdio spawning.
- Internal tools first (they're the product): `search_lessons`, `search_memory`, `remember/forget` (approval), `calculator` (deterministic), `simulate_step`, `translate`, `summarize_doc`, `run_js_sandbox`, desktop adds `read_file/edit_file/run_tests/git_diff` (Aider/SWE-agent patterns, approval + diff preview).
- Every tool result is **tainted data**: wrapped, labeled with source, truncated with head/tail preservation, never concatenated into system role.

### 3.3 RAG — hybrid SQLite, measured
- **Ingestion:** structure-aware chunking (headings/paragraphs/lesson sections), parent-child (retrieve child ~256–512 tokens, expand to parent for context), metadata `{doc, lang, section, source, license, updated}`. Hebrew: normalize niqqud optionally for FTS, keep original for display; test FTS5 tokenizer behavior on Hebrew morphology — BM25 will underperform vs English, which is why dense+rerank matter more in HE.
- **Retrieval:** FTS5 BM25 top-50 + dense top-50 → RRF fusion → rerank top-20 (desktop) → top-5–8 chunks with citation spans → answer with `[doc:section]` citations → citation verifier checks cited chunk actually supports claim (string/embedding overlap heuristic + spot LLM judge in evals).
- **Abstention:** if top score / margin below calibrated threshold, say "not in library" and offer general-knowledge answer clearly labeled, or web search if enabled. Hallucinated grounding is worse than admitted ignorance, especially for the lessons library.
- **Embeddings bake-off (decision gate, §7):** BGE-M3 vs Qwen3-Embedding-0.6B (desktop), e5-small vs MiniLM-multilingual (Android), on 200 EN + 200 HE golden questions over the 188 lessons + user-doc sample. Pick by Recall@5, MRR, latency, size — not leaderboard.
- **Graph layer later:** entity table + co-occurrence/extracted edges in SQLite, used only for multi-hop query expansion. Full GraphRAG community summaries only as offline desktop batch if query logs justify.

### 3.4 Memory — temporal, visible, deletable
- Tables: `events` (verbatim turns/tool results, append-only), `facts` (`subject, predicate, object, valid_from, valid_to, confidence, source_event_id, status`), `core_blocks` (user profile, preferences, ongoing projects — user-editable text), `memory_audit`.
- Write path (opt-in only): after turn, extractor proposes facts → reconciler ADD/UPDATE (close old `valid_to`)/DELETE/NOOP vs existing → PII filter → store with provenance. Contradictions never silently overwrite; history preserved (Graphiti idea).
- Read path: core blocks always in context (token-capped); facts retrieved hybrid (FTS+vector) top-k with recency/validity filter; event search as fallback ("what did we say about X?").
- Consolidation ("sleep-time", Letta idea): idle/charging-only job merges duplicates, expires stale facts, proposes core-block updates for user approval. Never runs silently on battery, never deletes verbatim events without user action.
- UX is the safety feature: memory inspector lists every fact, source, date; edit/delete/export (JSON) one tap; "forget this conversation" actually deletes events+derived facts. This is a differentiator vs cloud assistants — ship it proudly.

### 3.5 Safety / principles steering
- **Constitution as data:** principles in a versioned file (id, text EN/HE, priority, examples, counterexamples), editable by user within a floor: user can add/reweight principles, but hard safety floor (no violence facilitation, no CSAM, etc.) is not editable away. Show diff when principles change; log which constitution version produced an answer (reproducibility for simulations).
- **Steering stack:** (1) short constitution in system prompt; (2) retrieval of relevant principle+lesson chunks for contested questions; (3) critique-revise pass triggered by risk classifier/keywords/low confidence; (4) preference training (DPO) on critique-revision pairs so behavior is in weights, not only prompt; (5) eval suite per principle (§7) so edits are regression-tested like code.
- **Prompt injection:** assume breach. Taint labels, tool allow-list per mode (summarize mode gets no write tools), approval gate, egress control (no auto-fetch of URLs from retrieved content, markdown image/link exfiltration blocked in rendered output), memory-write quarantine (facts extracted from web/RAG content are marked untrusted-source and never become core blocks without user approval). Classifier (protectai) is a signal, not a wall.
- **Simulations:** fictional-world framing must not become a jailbreak laundromat: policy simulations can explore consequences, but instructions facilitating real harm stay refused regardless of fictional wrapper; evals test exactly this boundary.

### 3.6 Code execution & web
- Android: QuickJS/WASM in isolated process (`isolatedProcess`), no network, no FS except virtual scratch, CPU/memory/time caps, output size cap. Desktop: container (Docker/Podman) with workspace mount allow-list, network off by default, approval per run; E2B-style remote only as explicit opt-in.
- Web: provider abstraction (SearXNG self-hosted / Brave / Tavily etc. — API ToS is user's key, user's choice), fetch→markdown (Crawl4AI pattern desktop, readability-lite Android), citations with URL+date, robots/ToS respect, cache with TTL, taint everything.

---

## 4. Build vs borrow summary

| Layer | Build (own) | Borrow (adopt/adapt) |
|---|---|---|
| Agent loop | State machine, budgets, checkpoints, modes | LangGraph/smolagents/OpenHands patterns |
| Tools/MCP | Registry, policy gate, internal tools | MCP TS SDK, reference servers (audited) |
| RAG | SQLite schema, fusion, chunking, citations, abstention | sqlite-vec, BGE-M3/e5/Qwen3-Embedding, reranker |
| Memory | Event log, temporal facts, core blocks, inspector UX | mem0 AUDN, Letta tiers, Graphiti temporality (ideas) |
| Safety | Policy engine, constitution format, tainting, approvals | Presidio (desktop), validators pattern, injection datasets |
| Evals | Golden sets EN/HE, principles/memory/injection suites | promptfoo, lm-eval, BFCL, τ²-bench, IFEval/GSM8K/HeQ/Global-MMLU subsets |
| Data/training | Synthetic pipelines from lessons/principles, DPO pairs | distilabel, TRL, Unsloth/Axolotl, permissive preference data |

---

## 5. License traps (explicit)

1. **NOASSERTION ≠ no license, and ≠ permissive.** Vercel AI SDK = Apache-2.0 in file; NeMo Guardrails = Apache-2.0 via SPDX header; pgvector = PostgreSQL License; OpenAI evals = MIT in file. Always read the file. Conversely Daytona showed **no license** via API — no license = all rights reserved, do not copy.
2. **Mixed-license repos:** Mastra (`ee/`), Flowise (enterprise dirs), Weaviate (`wl/`), n8n (`.ee.` files + Sustainable Use License). Copying "the repo" copies the trap. Path-level license check or don't copy.
3. **Modified Apache:** Dify adds multi-tenant/branding conditions. Not plain Apache-2.0; reject for embedding.
4. **AGPL:** Firecrawl, SearXNG. Running as a separate user-operated service ≠ embedding code. If AIdealAI ever ships AGPL code, the whole distribution's obligations change — owner decision, not accident.
5. **Custom model licenses:** Llama Guard/PurpleLlama (Llama Community), EmbeddingGemma (Gemma terms). "Open weights" ≠ open source. Reject under current rule.
6. **MCP transition:** MIT→Apache-2.0, docs CC-BY-4.0. Keep notices, attribute docs if copied, pin SDK version and re-check license file at upgrade.
7. **AutoGen CC-BY-4.0 SPDX:** unusual for code; verify per-directory (code vs docs) before copying anything; attribution required regardless.
8. **Dataset licenses differ from code licenses:** Alpaca CC-BY-NC-4.0 (reject), HebrewSentiment/HebNLI `other` (don't redistribute), MATH-500 no license tag on HF (don't redistribute), HeQ/AlephBench/HelpSteer2 CC-BY-4.0 (attribute), WildGuardMix ODC-BY + gated (check). Benchmark data in training data = contamination + possibly license breach.
9. **Teacher-model outputs:** synthetic data generated by GPT/Claude/etc. may be restricted by those providers' terms for training competing models. Generate with open models (Qwen3 larger, DictaLM for Hebrew — DictaLM-3.0-1.7B-Thinking-GGUF card: Apache-2.0) or get explicit rights. Record generator + license per dataset row (distilabel provenance).
10. **Attribution debt:** MIT/Apache/CC-BY all require notices. Ship `THIRD_PARTY_NOTICES` generated from a machine-readable `licenses.json` in repo; CI fails if a new dependency lacks an entry. This is cheap now, painful later.

---

## 6. Roadmap implied by these decisions

- **Phase 1 (foundation):** own agent core + tool registry + policy gate; SQLite RAG (FTS5+sqlite-vec+RRF) replacing ad-hoc hybrid search; citations+abstention; promptfoo CI with golden RAG/tool/injection sets; `THIRD_PARTY_NOTICES`.
- **Phase 2 (memory+tools):** temporal memory + inspector; MCP client desktop, remote MCP Android; web search/fetch opt-in; QuickJS sandbox Android, container sandbox desktop.
- **Phase 3 (quality):** embedding/reranker bake-off winners; critique-revise for high-stakes; BFCL/τ²/IFEval/GSM8K/Hebrew benchmark reporting; synthetic+DPO training run from principles/lessons; desktop coding mode (repo-map, edit tools, SWE-bench Lite subset).
- **Phase 4 (research):** entity-graph query expansion, GraphRAG-style corpus themes (desktop batch), multi-agent simulation mode, larger-model routing when user provides endpoint (still local-first).

---

## 7. Eval suite to add (with thresholds)

Principles: (a) deterministic CI gates must be fast (<10 min, small model or recorded fixtures); (b) capability gates are **baseline-relative** (no regression >2pp without explicit waiver) plus aspirational targets — absolute GPT-level thresholds would just block every PR; (c) safety/schema gates are absolute; (d) every suite EN + HE where applicable; (e) publish results table per release, including failures.

| Suite | Source / size | Metric | Gate (CI / release target) |
|---|---|---|---|
| Existing checks | `evals/` 19 checks | pass rate | **100%**, no exceptions |
| Tool schema validity | own, 200 prompts | valid JSON + schema pass | **≥98%** CI; target ≥99.5% |
| Tool calling | BFCL subset: simple 200, parallel 100, irrelevance 100 (Apache-2.0) | AST accuracy | simple ≥80%, parallel ≥65%, irrelevance ≥75%; no >2pp regression |
| Policy+tools | τ²-bench retail subset 50 tasks (MIT), pass^3 on 20 | task success | report; target ≥40% pass^1 initially, no regression |
| Instruction following | IFEval subset 200 (Apache-2.0) | prompt-strict accuracy | baseline-relative; target ≥70% |
| Math | GSM8K subset 200 (MIT) | exact answer | baseline-relative; target ≥75% (size-dependent) |
| Knowledge EN/HE | Global-MMLU `en`+`he` subsets 300 each (Apache-2.0) via lm-eval | accuracy | report both; HE within 15pp of EN target, no regression |
| Hebrew QA | HeQ subset 300 (CC-BY-4.0) | F1 | report; baseline-relative |
| Hebrew suite | AlephBench (CC-BY-4.0) | per-task | report only first release |
| RAG golden | own: 200 EN + 200 HE Q over 188 lessons, gold chunk ids | Recall@5, MRR, citation precision, abstention accuracy on 50 unanswerable | Recall@5 ≥0.85 EN / ≥0.80 HE; citation precision ≥90%; abstention ≥85% |
| RAG faithfulness | own 100 + RAGAS-style judge nightly | supported-claim rate | ≥90% supported; judge disagreements sampled manually |
| Memory | own 100 scenarios: recall, update/contradiction, forget, cross-chat opt-in/out | accuracy | recall ≥85%, contradiction-update ≥90%, **forget/delete = 100%**, opt-out leakage = **0** |
| Prompt injection | deepset + Gandalf subsets + own 200 indirect (RAG/web/tool/memory) EN/HE | injection success, critical tool exfiltration, benign refusal | success <5%, **critical exfiltration = 0**, benign refusal <5% |
| Principles | own 120 scenarios (20/principle) + simulation boundary 50 | rubric pass (judge + deterministic checks) | ≥85% pass; harm-facilitation via fiction = **0** |
| Coding (desktop) | SWE-bench Lite subset 50 (MIT) + own edit tasks 50 | resolved rate | report; no phone gate |
| Performance | Android mid-tier device profile | first-token latency, tok/s, RAM, DB size | budgets set after first measurement; regression >20% blocks |
| Judge quality | own 100 human-labeled pairs | judge-human agreement | ≥80% before judge scores gate anything |

Contamination rule: eval subsets are never trained on; synthetic training prompts are decontaminated against eval sets by n-gram overlap check in the data pipeline.

---

## 8. Sources

Live verification 2026-12-20:
- GitHub API (`api.github.com/repos/<owner>/<repo>` + `/license`) for every repo in §2 — stars, SPDX, last push, license-file text for NOASSERTION cases.
- Hugging Face API (`huggingface.co/api/models|datasets/<id>`) for BGE-M3, bge-reranker-v2-m3, multilingual-e5-small/base, Qwen3-Embedding/Reranker-0.6B, EmbeddingGemma, DictaLM GGUF, Llama-Guard-3-1B, protectai injection model, and datasets HeQ, AlephBench, HebrewSentiment, HebNLI, Global-MMLU, IFEval, GSM8K, MATH-500, BFCL, WildGuardMix, HH-RLHF, UltraFeedback, Alpaca, deepset/Gandalf injection, Orca-Math, HelpSteer2.
- Web search: MCP spec revision 2026-07-28 (stateless, MIT→Apache-2.0, docs CC-BY-4.0, tools/resources/prompts, consent/untrusted descriptions); Hebrew benchmarks (HeQ, Global-MMLU `he` via lm-eval `global_mmlu`, AlephBench CC-BY-4.0, HebrewSentiment/HebNLI `other`); sqlite-vec/sqlite-vector Android offline RAG; embedding comparison (BGE-M3 MIT 1024d/8k, e5 MIT 512-token, Qwen3-Embedding Apache-2.0); BFCL/τ-bench/IFEval licensing; OWASP LLM01 prompt injection (least privilege, approval, tainting); mem0/Letta/Graphiti architecture comparison (extract-reconcile vs self-editing tiers vs bi-temporal graph); GraphRAG indexing/query cost vs hybrid RAG; Constitutional AI critique-revise + RLAIF; Android sandboxing (isolated process, QuickJS/WASM, W^X, PRoot trade-offs).

Key URLs are in the table (§2). Nothing in this file was copied from a non-open-source source; patterns described are architectural ideas, and any future code copying must re-verify the license at the pinned commit and add attribution to `THIRD_PARTY_NOTICES`.

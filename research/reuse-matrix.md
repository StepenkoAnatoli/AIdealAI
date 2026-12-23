# Owner-project reuse matrix for Aidal (business assistant)

Checked 2026-12-22 via GitHub public API (rate-limited after initial listing),
`git ls-remote` head commits, shallow clones read as plain text, and raw
README/LICENSE fetches. No code was executed. Private/inaccessible repos are
marked as such; nothing private was copied. Licence = repo-level licence as
published; ownership alone does not clear third-party rights inside a repo
(cached research, fixtures, upstream code) — verify per-file before copying.

Cost = rough implementation effort to adapt into Aidal. Benefit = expected
value for a Hebrew/English AI business employee.

| Repo | Head commit | Licence | Useful capability | Relevant files / PRs | Commercial restrictions | Verdict | Cost | Benefit |
|---|---|---|---|---|---|---|---|---|
| Agent | 2fd216045563caedc9e9ee589cb43647e3dcb77e | none published | Task contracts, explicit acceptance criteria, evidence-graded bounded tasks, spend/attempt limits; agent research KB (routing, memory, evals, security); local chat agent app | PR #4 "Grade bounded local agent tasks against explicit evidence"; docs/core/00-INDEX.md … 10-operations-pathA.md; app/ (agent.py, tools.py, storage.py, providers.py) | No licence = all rights reserved publicly; owner can relicense own code, but research docs cite third parties | Independently implement contracts/grading; reuse research conclusions with attribution check | Medium | **High** — task contract + evidence grading is the core of trustworthy business automation |
| Holdshort | 31e877544c78ca773ff29dd72a9df48cde845336 | MIT **scoped to named planning docs only** (LICENSE explicitly excludes usable product code and historical versions) | Model-routing policy, 5 eligibility checks, independent review evidence pinned to SHA, sandboxed calibration grader, credential scan, dispatch accounting/budget rules | PR #282 review evidence vs pinned SHA; PR #188 grok grader; PR #193 Gate 3 contracts + Gate 1 credential scan; docs/ROUTER_SURVEY.md, DISPATCH_ACCOUNTING.md, ACCEPTANCE_PACKET_b7e4827.md | Code not MIT-licensed per scope note; docs named in LICENSE are MIT | Independently implement routing/eligibility/grader ideas; reuse MIT-scoped docs | Medium | **High** — cheap-task routing + verification = cost-per-successful-task control |
| Fetchproof | 74b9885278fd05e63593b1149d6a713c2047d86c | **PolyForm Shield 1.0.0**; cached third-party pages under research/raw/ NOT licensed | Primary-source research CLI/MCP, provenance, evidence freshness, stale/missing evidence flags in commercial worksheets, price/claim verification | PR #443 "Flag missing or stale evidence in commercial research worksheets"; docs/assets/research-overview.svg workflow | PolyForm Shield forbids use that competes with licensor's product; owner is licensor so he can dual-license own code, but cached third-party research stays owners' property | Independently implement provenance/freshness checks; do NOT copy cached research; owner may relicense own code into Aidal explicitly | Medium | **High** — evidence layer prevents fabricated prices/claims in customer/business answers |
| ChatHai | inaccessible (404 public) | unknown | Per brief: customer-service workflows, Hebrew business conversations, reply validation, approved responses, anti-fabrication (appointments/prices), human escalation (PRs #51,#52) | not publicly readable | unknown; may contain private/customer material | **Owner must grant access / confirm**; independently implement described patterns meanwhile; never import actual customer conversations | Unknown | **Potentially highest** for customer service, but unverifiable publicly |
| 1Town2Hearts | inaccessible (404 public) | unknown | Per brief: persistent memory, durable task queues, agent coordination, handoffs, work recovery, budget enforcement (PRs #6,#7,#8) | not publicly readable | unknown | Owner access needed; independently implement durable queue/memory patterns | Unknown | High if as described — durability/recovery for business tasks |
| AI-Quality-Discipline | af92f8d7ffec964bc8c457badcb651bf3e3aa812 | MIT | Portable quality framework: quality receipts, deterministic validators, paired evaluations measuring skill activation/gains across arms | PR #26 "Measure skill activation and paired gains across three arms"; core/, skills/, adapters/, tests/, BRAIN.md | MIT, attribution | **Reuse** validators/receipt format; adapt paired-eval method for Aidal benchmark | Low–Medium | **High** — paired evals prove/disprove capability gains vs v7-C |
| automation-samples | fccf9007055764fcc4ec6a41b177643d2b71b5b7 | MIT | Supplier price-list cleanup (CSV/Excel, currencies, duplicates, rejects with reasons, control totals, Hebrew-safe Excel CSV); API-to-CSV with retries/skips report; testable draft client scopes | PR #1 client scopes; csv-cleanup/clean.py + tests; api-to-csv/lib.mjs, export.mjs + tests; REPORT.md format | MIT, attribution; sample data synthetic | **Reuse directly** as deterministic business tools + simulator task templates | Low | **High** — immediate real business tasks (purchasing/inventory) with verifiable outputs |
| tallybook | inaccessible (404 public; note: API initially 403 rate-limit, ls-remote failed) | unknown | Per brief: financial CSV processing, negative values, duplicate detection, transaction reconciliation (PRs #2,#3) | not publicly readable | unknown; financial data sensitivity | Owner access needed; independently implement reconciliation/duplicate logic | Unknown | High for accounting module if as described |
| Ideal-Umbrella | 7fc0970e625a0156901888acb216d9cbc6ffaf7e | MIT | Token/context overhead reduction: hooks, usage analysis, continuity rules for Claude/Codex | config/, hooks/, scripts/, gpt/ | MIT | Reuse ideas for Aidal context budgeting; code targets other agents | Low | Medium — cost control for long business conversations |
| KashMula | inaccessible | unknown | unknown publicly | — | unknown | Owner access needed | Unknown | Unknown |
| MoonAliza | 623132907b560f3fb42f11d69b054a7618288c7a | none published | Windows desktop assistant: local/API models, reviewed edits, trusted workspaces, approved tools, repo URL reading, conversation privacy | HANDOFF.md, docs/superpowers/plans/, 0.8 dev source | No licence; large repo, third-party deps | Independently implement reviewed-edit/approval UX patterns; do not copy code without licence | High | Medium — desktop execution layer reference |
| WindowRunner | b50ff36756ccf00e6554f7d020d43627b3feadc8 | Apache-2.0 | Local-first Windows agent, own API key, approval before every write/command, offline mock mode | README features; TypeScript source | Apache-2.0, attribution/NOTICE | **Reuse** approval-gate design/code where fitting | Medium | Medium–High — safe computer-operation layer |
| Break-Test-Skill | fc04a302113f7ac5d95dca839e3e7ce3106628d5 | none published | Evidence-first reliability skill: isolate→baseline→probe→reproduce→fix→verify→report, isolated worktrees | SKILL.md, QUICKSTART.md | No licence | Independently implement workflow for Aidal self-testing | Low | Medium — regression discipline for simulator/tools |
| SkillsMDs | bcbfed91fca5e8e00e03a9ec31a3899fc7673ce1 | Apache-2.0 | Owner's skill prompts collection (Python) | repo contents (README empty at HEAD fetch) | Apache-2.0; individual prompts may embed third-party text | Reuse selectively after per-file check | Low | Low–Medium |
| Skills | inaccessible | unknown | unknown publicly | — | unknown | Owner access needed | Unknown | Unknown |
| machinelearningmachine | 05474a5237fb00bda7e5da87510e900643b79c77 | MIT | Inter-agent message bus, 4 topologies, dashboard, loopback binding | FastAPI/WebSocket source, SECURITY.md | MIT | Reuse bus patterns if multi-agent needed; not ML | Medium | Low–Medium — only if Aidal splits into agents |
| pc-capability-check | eeade98c7fb4aa12eec21f05a368d2ce0e63f72a | MIT | Hardware report + local LLM inference/fine-tune suitability estimate, JSON output, no deps | pc_capability_check.py | MIT | **Reuse** for deployment sizing (which Aidal tier a business PC can run) | Low | Medium — practical sales/deployment tool |
| Chatul-Growth-Engine | inaccessible (404) | unknown | Per name: growth/marketing engine | — | unknown | Owner access needed | Unknown | Unknown, possibly Medium for marketing module |
| SMarketing | inaccessible (404) | unknown | Per name: marketing | — | unknown | Owner access needed | Unknown | Unknown |
| VideoStar | 2c8c6440ee63ea67013daed69b6571d8d24a18e8 | none published | Video production pipeline, blind judging of versions, per-frame telemetry checks, re-render only changed shots | versions/V40, versions/README.md | No licence | Reject for core; blind-judge idea independently implementable | High | Low — marketing video later, not business ops core |
| PiggleXO | 8fb436c05d624bd75886dad37bbe99e56c74fe1b | none published | Business investigation: ranked offer test — $149 bilingual customer-support reply pack, CSV cleanup fallback, economics/experiment design, $350 loss ceiling | investigation/2026-11-13/ (offer.md, sample.md, experiment.md, economics.md, sources.md) | No licence; contains owner's business strategy | Reuse as **product strategy input** (owner's own), not code; validate demand before building | Low | **High strategically** — tells Aidal what to sell first: bilingual support replies |
| agent-teacher | inaccessible | unknown | unknown publicly | — | unknown | Owner access needed | Unknown | Unknown |
| Claude-Koken-buffer | 2275ca925130ef16b7a705c7870fc5809d16160c | none published | Git-backed local-first message bus, reviewable file messages, protocol contract; no executable code yet | README protocol spec | No licence | Independently implement handoff/message format if needed | Medium | Medium — durable handoffs/audit trail |
| awesome-agent-skills / awesome-mcp-servers (+punkpeye) | awesome-mcp-servers 280218b4bba97a49facf929f8012dec5e30384b6 | MIT / none / MIT resp. | Curated skill/MCP catalogues | README lists | Lists MIT where stated; linked projects keep own licences | Reference only; verify each linked licence before use | Low | Low–Medium — tool discovery |
| awesome-ai-model-routing | (in public list) | Apache-2.0 | Curated model-routing approaches | README | Apache-2.0 list; linked work own licences | Reference for router design | Low | Medium |
| blog, Smart-VibeCodeAS, rea, saasify, ollamafork, opencode, HighTrance | various | mixed/none/MIT | Blog; teaching; reverse-engineering agents; API monetization; Ollama fork; coding agent fork; music generation | — | Forks retain upstream licences | Reject for Aidal core (opencode/ollamafork are other models' engines — reference only, never Aidal's brain) | — | Low |

## Top 10 reuse candidates (ranked)

1. **automation-samples (MIT)** — reuse now: supplier price-list cleanup +
   API-to-CSV as deterministic tools and simulator tasks; Hebrew-safe output,
   rejects-with-reasons, control totals.
2. **Agent PR #4 pattern** — task contracts + acceptance criteria + evidence
   grading + spend/attempt limits (independently implement; no licence).
3. **AI-Quality-Discipline (MIT)** — quality receipts, deterministic
   validators, paired three-arm evaluation for the v7-C vs v8 benchmark.
4. **Holdshort patterns** — eligibility checks, routing, independent review
   pinned to exact revision, credential scan, dispatch accounting
   (implement independently; only named docs are MIT).
5. **Fetchproof patterns** — provenance + evidence-freshness gate for prices
   and claims (implement independently; PolyForm Shield + unlicensed cached
   research must not be copied).
6. **PiggleXO investigation** — product strategy: bilingual customer-support
   reply pack first, CSV cleanup fallback; shapes v8 data/eval priorities.
7. **WindowRunner (Apache-2.0)** — approval-before-write/command execution
   layer for computer operation.
8. **pc-capability-check (MIT)** — deployment sizing for customer PCs.
9. **Ideal-Umbrella (MIT)** — context/token budgeting for long business
   conversations.
10. **Break-Test-Skill workflow** — reproduce-before-fix reliability loop
    for Aidal's tools/simulator (implement independently; no licence).

## Blocked on owner access (potentially important)

ChatHai (Hebrew customer service), 1Town2Hearts (durable queues/memory),
tallybook (reconciliation), KashMula, Skills, Chatul-Growth-Engine,
SMarketing, agent-teacher are not publicly readable. If the owner grants
access, re-check licence, exact head, and data sensitivity before any reuse;
never import real customer/financial data into training.

## Required tests before reuse lands in Aidal

- Licence file + per-file provenance check recorded in DATA_MANIFEST.md /
  NOTICE; owner relicensing decision recorded for no-licence/PolyForm code.
- Unit tests ported or rewritten for reused tools (csv-cleanup, api-to-csv).
- Paired eval: v7-C raw vs +retrieval vs +tools vs full system.
- Anti-fabrication tests: no invented prices, bookings, or completed actions.
- Hebrew/English business task set kept separate from training templates.

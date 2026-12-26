# Wider search: anything useful for Aidal

**Updated 26 December 2026:** the models below are comparisons and candidates. Aidal keeps its own
weights, English comes first, and the app that some notes mention was removed. See the top of
[PLAN.md](PLAN.md).

Date of the search: 21 December 2026. The [first screen](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/README.md) covered models and assistant software,
and [`screened.csv`](screened.csv) covered business jobs. This one covers what both missed:
Hebrew, Israeli public data, dated rules, simulation, learning, phones, search, memory,
approval, tests, crisis help, voice, privacy and upkeep, plus small young business projects.

[`screened-wide.csv`](screened-wide.csv) holds **7,392 entries**: 7,265 GitHub repositories, 91
Hugging Face models and 36 datasets. 6,623 of them are new to this repository. With the two
earlier lists, **14,745 different entries** have been screened. 49 more repositories were cloned
for their licence and README. Nothing was run and no code was copied.

## The ten most useful finds

Ordered by what they would change for Aidal. The order is our judgment.

| # | Find | Licence | What it changes |
| --- | --- | --- | --- |
| 1 | [multilingual-reranker-small](https://huggingface.co/Horizon-Labs/multilingual-reranker-small), 141M parameters | Apache-2.0 | Re-sorts search results, lists Hebrew, and runs in Node through transformers.js. Its authors say that a reranker helps most after a weak first search, which is what Aidal's word search is |
| 2 | [EmbeddingGemma 2, text part](https://huggingface.co/litert-community/embeddinggemma-2-text-270m-litert-lm), 270M parameters | Apache-2.0 | A phone-ready search model for 100+ languages. A rival to e5-small, the current phone candidate. Its page does not name Hebrew |
| 3 | [heocr](https://github.com/HeOCR/heocr) | Apache-2.0 | Offline Hebrew reading of scans, photos and PDFs, with numbers read twice and doubts flagged. It checks GitHub for updates once a day unless switched off. Strongest new candidate for invoices |
| 4 | [prompt-injection-guard-small](https://huggingface.co/Horizon-Labs/prompt-injection-guard-small), 141M | Apache-2.0 | Finds hidden orders in mail and files. Says it was trained only on openly licensed data. Hebrew is not listed |
| 5 | [dictabert-ner-ONNX](https://huggingface.co/onnx-community/dictabert-ner-ONNX) | CC-BY-4.0 | Finds Hebrew names, in a format Node can run. It fills part of the gap that the privacy models leave. |
| 6 | [lemma](https://github.com/lemma/lemma) | Apache-2.0 | Business rules with start dates and an explanation for each answer. The pattern our dated Israeli rules need |
| 7 | [sumit-mcp](https://github.com/Digitizers/sumit-mcp) | MIT | An Israeli billing link where a charge needs opt-in, a second confirmation and a cap. A good approval pattern |
| 8 | [datacity-businessgate](https://github.com/hasadna/datacity-businessgate) | MIT | A guided Hebrew chat for opening a small business in Be'er Sheva. The question flow is reusable, but some of its data files date from 2020 |
| 9 | [whatif](https://github.com/AnzoBenjamin/whatif) | MIT | Compares two futures with the same chance events, so the difference comes from the decision and not from luck. Fits the business simulator, and is a good way to show uncertainty |
| 10 | [docx](https://github.com/dolanmiu/docx) | MIT | Writes Word files from JavaScript, for quotes and letters. Right-to-left output needs the extra Word settings described in [GROWTH.md](GROWTH.md), and a test |

## Hebrew

| Find | Licence | Note |
| --- | --- | --- |
| [neodictabert-bilingual-embed](https://huggingface.co/dicta-il/neodictabert-bilingual-embed) | CC-BY-4.0 | Hebrew and English search model. Loading it runs code from its page, so review that first |
| [gte-multilingual-reranker-base](https://huggingface.co/Alibaba-NLP/gte-multilingual-reranker-base) | Apache-2.0 | 306M, lists Hebrew. Compare with find 1 |
| [paddleocr-hebrew](https://github.com/RivoksLab/paddleocr-hebrew) | Apache-2.0 | Made for receipts, menus and invoices. Its page says the training data was not fully recorded |
| [parakeet-tdt-0.6b-v3-he](https://huggingface.co/thewh1teagle/parakeet-tdt-0.6b-v3-he) | CC-BY-4.0 | Hebrew speech to text. Its page reports 6.1% word errors on one test set, and says English words come out in Hebrew letters |
| [zipformer2-66m-streaming-he](https://huggingface.co/ivrit-ai/zipformer2-66m-streaming-he) | CC-BY-4.0 | 66M, live Hebrew speech. A phone candidate |
| [fiNERweb](https://huggingface.co/datasets/whoisjones/fiNERweb) | MIT | 16,205 Hebrew examples for finding names |
| [hebrew-acronyms](https://huggingface.co/datasets/aiterra/hebrew-acronyms) | MIT | 414 acronyms with their meaning, such as מע״מ |
| [RTranslator](https://github.com/niedev/RTranslator) | Apache-2.0 | Offline speech translation on Android, with Hebrew listed |
| [argos-translate](https://github.com/argosopentech/argos-translate) | MIT | Offline translation on a computer, with Hebrew listed |

**Hebrew reading tests disagree.** Two makers published tests in November and December 2026.
[Rivok](https://rivoklabs.com/research/hebrew-ocr-benchmark) reports 1.0% wrong characters for its
Tesseract model on 9 pages, says seven of them were written for its own model page, and does not
include heocr. [HeOCR](https://heocr.org/en/benchmarks.html) reports 6.3% for itself and 18.6% for
"Rivok Full" on 68 modern pages. That is probably the same model, though we did not confirm it. We
saw no invoice test on either page. So we need our own 30 invoices, as planned.

## Israeli public data and rules

| Find | Licence | Note |
| --- | --- | --- |
| [israel-statistics-mcp](https://github.com/reuvenaor/israel-statistics-mcp) | MIT | Official price indexes, for linking a rent or a price |
| [il-eli-mcp](https://github.com/matematicsolutions/il-eli-mcp) | Apache-2.0 | Israeli laws from the Knesset's own service. It says the licence of its court judgments is not documented, so leave those out |
| [security-compliance guides](https://github.com/skills-il/security-compliance) | MIT | Privacy law and online shop rules, with sources |
| [accounting guides](https://github.com/skills-il/accounting) | MIT | Bank matching, expense types and a first-employee checklist |
| [jewish-date](https://github.com/Shmulik-Kravitz/jewish-date) | MIT | Small Hebrew calendar library, to avoid reminders on holidays |

## Safety, tools and upkeep

| Find | Licence | Note |
| --- | --- | --- |
| [open-multi-agent](https://github.com/open-multi-agent/open-multi-agent) | MIT | TypeScript. Stored approvals and a record of each run. Pattern for the approval screen |
| [nono](https://github.com/nolabs-ai/nono) | Apache-2.0 | Runs each tool in its own locked box. On Windows it needs WSL2 |
| [agent-scan](https://github.com/snyk/agent-scan) | Apache-2.0 | Checks add-on tools for hidden orders before we allow one |
| [contextgem](https://github.com/shcherbak-ai/contextgem) | Apache-2.0 | Pulls facts from contracts and points to the source line. Pattern |
| [harvey-labs](https://github.com/harveyai/harvey-labs) | MIT | Tests for legal office work. English, and heavy |
| [silero-vad](https://github.com/snakers4/silero-vad) | MIT | Detects when someone speaks |
| [node-ical](https://github.com/jens-maus/node-ical) | Apache-2.0 | Reads calendar files in Node |
| [cdxgen](https://github.com/cdxgen/cdxgen) | Apache-2.0 | Lists every component and licence in the app, for a sellable product |

## Learning and simulation

| Find | Licence | Note |
| --- | --- | --- |
| [project-nomad](https://github.com/Crosstalk-Solutions/project-nomad) | Apache-2.0 | Offline Wikipedia, books and lessons with a local assistant. Pattern. Each content pack has its own licence |
| [concordia](https://github.com/google-deepmind/concordia) | Apache-2.0 | People simulated by a language model. Could play practice customers. Not evidence of what real ones do |
| [dowhy](https://github.com/py-why/dowhy) | MIT | Tests whether a claimed cause holds. Useful for asking whether a price change, and not the season, moved sales |

## Traps found

- **heb_rivok** (Tesseract model): the code is Apache-2.0 but the model files are CC-BY-SA-4.0, and
  versions 2.0 and 2.1 are NC. Check [2.2](https://huggingface.co/Rivok/tesseract-heb-rivok) for commercial use under share-alike terms. The heocr models are Apache-2.0, though part
  of their training lines are CC-BY-SA-4.0. Ask a lawyer before selling with either.
- **Non-commercial:** [Dicta's word list](https://huggingface.co/datasets/dicta-il/wordlist) is
  CC-BY-NC-4.0. Do not copy it.
- **AGPL:** [policyengine-il](https://github.com/PolicyEngine/policyengine-il) models Israel's
  taxes and benefits. Use it as a separate check, not inside the app.
- **openai/privacy-filter** (Apache-2.0) says that it may do worse on text that is not in Latin
  letters. Do not trust it for Hebrew without a test.
- **chrono**, the common JavaScript date reader, has no Hebrew. Dates like "ביום חמישי הבא" need
  our own small reader.

## Limits

- On 23 December 2026 the policy-related searches were taken out, because Aidal is now a business
  product. 333 entries left the list, 4 of them by hand. The rest is as collected on 21 December.
- Stars and downloads show popularity, not quality. This script requested just the first 100 results per GitHub query.
- Some searches bring noise. "RTL" also means a kind of chip design, so many entries under
  `hebrew` have nothing to do with Hebrew.
- Licences in the list are the tags on each page. The licence files of the 49 repositories were
  read. The model pages were read, but not every training source behind them.
- All quality figures here are the authors' own.

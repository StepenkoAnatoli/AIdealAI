# Business assistant research · December 2026

Question: what would make Aidal a useful assistant for a very small business in Israel,
and which open projects and models can help? The ranked answer is in [`PLAN.md`](PLAN.md).
This page records what was screened, what was read closely, and what to avoid. A second,
wider search for anything else Aidal could use is in [`FINDS.md`](FINDS.md). A third, on
customers, prices, grants, rules and running Aidal as a product, is in [`GROWTH.md`](GROWTH.md).

**Updated 26 December 2026** for the model-only, English-first repository. The top of [`PLAN.md`](PLAN.md)
says what changed. This research stays in its pull request as a reference.

Start with [business priorities and CPU pilot](OPERATIONS.md) and [source corrections](CHECKS.md). These three scans contain 20,398 distinct URLs. Screening is not permission to ship.

## What was screened

[`screened.csv`](screened.csv) holds **5,298 entries**, collected on 2026-12-21: 5,168 GitHub
repositories, 105 Hugging Face models and 25 Hugging Face datasets. 5,163 of them were not in
the [first screen](https://github.com/StepenkoAnatoli/Aidal/blob/1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b/research/README.md).

| Licence class | Count | What it means here |
| --- | ---: | --- |
| `permissive` | 3,228 | Check each file, attribution, upstream data, models, dependencies and redistribution terms before use |
| `copyleft` | 806 | Commercial use can be possible with obligations such as providing covered source. Includes MPL and EPL 2.0 |
| `restricted-or-unknown` | 1,264 | Do not copy unless a person has read the licence and it allows it |

Entries per business job. One entry can count for several jobs.

| Job | All | Permissive | | Job | All | Permissive |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| Connections to other apps (MCP) | 549 | 405 | | Shop and stock | 282 | 129 |
| Numbers and forecasts | 412 | 278 | | Projects | 261 | 140 |
| Invoices | 404 | 237 | | Israel | 239 | 114 |
| Documents | 391 | 227 | | Support | 215 | 123 |
| Marketing | 389 | 261 | | WhatsApp | 185 | 123 |
| Automation | 370 | 250 | | Email | 144 | 87 |
| Customers | 332 | 173 | | Full business systems (ERP) | 100 | 30 |
| Safety | 325 | 246 | | Meetings | 92 | 69 |
| Money | 307 | 146 | | People and payroll | 73 | 28 |
| Assistants | 301 | 186 | | Calendar | 289 | 154 |

Limits:

- Screening read metadata only. 54 repositories were then cloned, and their licence file and
  README read. Nothing from them was run, and no code was copied.
- Stars show popularity, not quality. Our scripts kept at most 100 results each, most stars
  first, so good small projects can be missing.
- Licences in the CSV are the tags GitHub and Hugging Face report. They are a lead, not proof.
- The Hugging Face part is small, because it came from Hub searches written down by hand in
  [`huggingface.txt`](huggingface.txt).

To repeat it: `screen_business.py`, `screen_business.py wide` and `screen_business.py product`
need the signed-in `gh` command and take a few minutes each. Then `build_csv.py` writes the three
CSV files (it reads the first screen from the Git history) and prints the counts. A new run gives new numbers.

## Shortlist

Licence files were read at the commit shown, on 2026-12-21. "Adapt" means take the design or a
small part with its notice. "Pattern" means learn from it and copy nothing.

### Israel

| Project | Licence | Commit | Use |
| --- | --- | --- | --- |
| [adircpa/israel-tax-data](https://github.com/adircpa/israel-tax-data) | CC-BY-4.0 | `ce30830` | **Adopt as data.** 2026 tax figures from an accountancy firm, with a schema and an update date. Needs visible credit |
| [aiterra-il/israel-tax](https://github.com/aiterra-il/israel-tax) | MIT | `9c49f93` | **Adapt.** VAT, self-employed tax and salary calculators in plain JavaScript with no dependencies |
| [skills-il/tax-and-finance](https://github.com/skills-il/tax-and-finance) | MIT | `972f14a` | **Adapt.** Step-by-step guides with sources, such as payment reminders and VAT reports |
| [amit4uNO/israeli-claude-skills](https://github.com/amit4uNO/israeli-claude-skills) | MIT | `b65a8fa` | **Pattern.** 74 guides. 64 keep a source and fetch date per claim, by its own count |
| [danielrosehill/israel-expense-classification-codes](https://github.com/danielrosehill/israel-expense-classification-codes) | MIT | `d4d3a64` | **Adopt as data.** 363 Form 6111 codes, tax year 2023 |
| [renanbazinin/invoice-extractor](https://github.com/renanbazinin/invoice-extractor) | MIT | `6907bfa` | **Test first.** Reads Hebrew and English invoices on the computer with no language model. Marks each field verified, proposed or needs review |
| [shachafemanoel/taxai-portfolio](https://github.com/shachafemanoel/taxai-portfolio) | MIT | `b340e41` | **Adapt the check** that runs after the model: totals, VAT rate, business number |
| [refaelcodes/israeli-invoice-extractor](https://github.com/refaelcodes/israeli-invoice-extractor) | MIT | `40e41af` | **Test data.** 24 made-up Hebrew documents |
| [algotouch/mcp-greeninvoice](https://github.com/algotouch/mcp-greeninvoice) | MIT | `2a66dd6` | **Pattern.** Unofficial link to the Green Invoice (morning) API |
| [billos-dev/billos](https://github.com/billos-dev/billos) | MIT | `f523913` | **Pattern.** An invoicing service with a test mode where nothing reaches the tax authority |
| [DavidOsherdiagnostica/data-gov-il-mcp](https://github.com/DavidOsherdiagnostica/data-gov-il-mcp) | MIT | `9e7d0a9` | **Later.** Israeli open government data |

### General

| Project | Licence | Commit | Use |
| --- | --- | --- | --- |
| [n8n-io/nod](https://github.com/n8n-io/nod) | Apache-2.0 | `aeac55f` | **Pattern.** The server checks every action against the user's request and rules, outside the prompt |
| [trycompai/crm](https://github.com/trycompai/crm) | MIT | `c9473b8` | **Pattern.** Every fact about a customer keeps its evidence. Weak evidence becomes a suggestion |
| [emcie-co/parlant](https://github.com/emcie-co/parlant) | Apache-2.0 | `81f79b7` | **Later.** Rules for an assistant that talks to customers |
| [TKasperczyk/thunderbird-mcp](https://github.com/TKasperczyk/thunderbird-mcp) | MIT | `7aa2573` | **Test.** Mail and calendar on the computer. Sending needs review by default |
| [vas3k/TaxHacker](https://github.com/vas3k/TaxHacker) | MIT | `97f8a59` | **Pattern.** Receipts to a table. The authors call it early |
| [bhimrazy/receipt-ocr](https://github.com/bhimrazy/receipt-ocr) | MIT | `46cf4eb` | **Pattern** for the output format |
| [silverstein/minutes](https://github.com/silverstein/minutes) | MIT | `b87bcd8` | **Pattern.** Local meeting notes saved as plain files. Hebrew quality untested |
| [gristlabs/grist-core](https://github.com/gristlabs/grist-core) | Apache-2.0 | `5fecfbc` | **Later.** A local spreadsheet with a database behind it |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | MIT | `90606af` | **Pattern.** Marketing checklists. Its tool list includes paid partners |
| [david-lev/pywa](https://github.com/david-lev/pywa) | MIT | `86feea9` | **Later.** Uses WhatsApp's official Cloud API. See the rule in PLAN.md |

### Models and test data

Read on their Hugging Face pages. None was run.

| Item | Licence | Hebrew listed? | Use |
| --- | --- | --- | --- |
| [dicta-il/dictabert-ner](https://huggingface.co/dicta-il/dictabert-ner) | CC-BY-4.0 | Yes | Test for finding names before text leaves the computer |
| [gliner2-privacy-filter-PII-multi](https://huggingface.co/fastino/gliner2-privacy-filter-PII-multi) | Apache-2.0 | No | Test in Hebrew before trusting it |
| [deberta-v3-base-prompt-injection-v2](https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2) | Apache-2.0 | No, English only | An extra signal at most |
| [zai-org/GLM-OCR](https://huggingface.co/zai-org/GLM-OCR) | MIT | No | Do not assume it reads Hebrew |
| [amazon/chronos-2](https://huggingface.co/amazon/chronos-2) | Apache-2.0 | Not relevant | Sales forecasts, only if it beats a simple average |
| [granite-timeseries-ttm-r3](https://huggingface.co/ibm-granite/granite-timeseries-ttm-r3) | Apache-2.0 | Not relevant | The same, at 1.4 million parameters |
| [InvoiceBenchmark](https://huggingface.co/datasets/jngb-labs/InvoiceBenchmark) | MIT | No | 200 made-up English invoices for arithmetic tests |

## Traps found

- **Out-of-date rules inside good projects.** At the commit read, one guide in
  `israeli-claude-skills` still calls ₪10,000 the current limit for allocation numbers. Another
  guide in the same repository has the right figure, ₪5,000 since 1 June 2026. Rules need a
  start date and a source, not just a value.
- **A figure can go stale the day it is published.** `israel-tax-data`, dated 18 August 2026, says
  ₪418 is the binding convalescence day rate until an extension order. A law firm reports that
  the order, with ₪451.50, [came out that same day](https://www.shibolet.com/?p=27077).
  `aiterra-il/israel-tax`, reviewed in October, has the new rate. Two sources should be compared
  before a figure is used, and a gap should be shown to the user.
- **One repository, several licences.** `kaminskypavel/lean-israeli-law` is Apache-2.0 code
  around CC-BY-SA-4.0 law text. `fastrepl/anarlog` is MIT with a separate enterprise licence.
- **Non-commercial items that look useful.**
  [CRMArenaPro](https://huggingface.co/datasets/Salesforce/CRMArenaPro) is CC-BY-NC-4.0.
  [hebrew-ocr-android](https://huggingface.co/cyttic/hebrew-ocr-android) is tagged
  CC-BY-NC-SA-4.0 while its page text says MIT. Copy neither.
- **Unofficial WhatsApp libraries.** `wwebjs/whatsapp-web.js` says in its own README that
  WhatsApp does not allow bots or unofficial clients and that you may be blocked.
- **Bank scrapers.** `eshaham/israeli-bank-scrapers` (MIT, `1e564fc`) works by signing in with
  the owner's bank username and password. Importing a file the bank exports avoids that.

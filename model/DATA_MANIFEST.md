# Aidal training data manifest

Every source trained on, with licence. Rule: commercial-use licences only.

| Source | Licence | What we take | Filter |
| --- | --- | --- | --- |
| AIdealAI knowledge library (`knowledge/`) | per-source, recorded in `knowledge/sources.json` | 2,039 passages | as published |
| FineWeb-Edu sample-10BT slice (`fetch-fineweb.py`) | ODC-BY (attribution) | 4,000 English educational docs, int_score>=3 | 200-1500 tokens/doc |
| Hand-written dialogues (`build-corpus.cjs`) | ours | principles/name/knowledge Q&A, EN | repeated x40 |
| OpenAssistant/oasst2 | Apache-2.0 | human instruction replies | English, rank 0, Q 10-300 chars, A 20-800 chars |
| HuggingFaceTB/smoltalk `smol-magpie-ultra` | Apache-2.0 (this subset; other subsets have their own licences and are not used) | synthetic instruction pairs, 1 of 6 shards | Q 10-300 chars, A 20-800 chars, cap 30,000 |

Not used, deliberately: TinyStories (CDLA-Sharing share-alike on the data, GPT-4-generated V2, and children's stories are off-mission for a general assistant), SmolTalk `all` (mixed subset licences), Tulu-3 mixture
(contains non-commercial subsets; would need per-source filtering), OpenHermes
(no licence), Alpaca/ShareGPT (non-commercial / proprietary-teacher output),
GPT/Claude outputs (terms restrict training competing models).

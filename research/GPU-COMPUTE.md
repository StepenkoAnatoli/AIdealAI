# Where to train Aidal: free GPUs now, cheapest strong GPUs later

Researched 2026-12-21. Every price and limit below was read on the provider's own
page that day (a few pages came as stored copies from 2026-12-20, marked). Prices
change quickly: check the page again before paying. Nothing here was signed up for,
bought or applied to.

## The picks

- **Now: keep free Google Colab, and add Modal Starter ($30 of credit a month).**
  Colab already trains Aidal (v2 to v6 runs, `model/Aidal.ipynb`) and its terms set no
  non-commercial limit. Modal covers runs that outgrow a free Colab session: one call
  can run up to 24 hours, its terms allow business use, and you keep the outputs.
- **Later: Vast.ai H100 from a verified datacenter host ($1.79/h), or RunPod Secure
  Cloud H100 PCIe ($2.89/h) when reliability and data security matter more.**
- **Avoid Kaggle for the model you plan to sell.** Its terms limit use to "your own
  internal, personal, non-commercial use". Fine for throwaway experiments only.

## What Aidal needs today (from PR #19, branch `research/model-ab`)

| Run | Parameters | Steps | Time | Source |
|---|---:|---:|---|---|
| v2 to v6 (done) | 12,575,680 | 5,000 to 12,000 + SFT | ~20 min per 5,000 steps, free Colab T4 | `model/README.md` |
| v7-C (planned) | 12,575,680 | 24,000 + 1,500 SFT | ~102 min projected on T4 | `model/README.md` |
| Option A 512×8 | 30,344,704 | matched v6 exposure | ~4.9 h projected on T4 | `model/README.md` |
| Option B 512×12 | 43,980,800 | matched v6 exposure | ~10.1 h projected on T4 | `model/README.md` |

Training state needs 16 bytes per parameter (192 to 671 MiB), so GPU memory is not the
limit: any 15 GB T4 fits these. Time and session cutoffs are the limit.

Measured T4 speed (my arithmetic from the v2 GPU run): 5,000 steps × 16 × 256 =
20.5M tokens in about 1,200 s, at 6 × 12.58M × 20.5M ≈ 1.55e15 FLOPs, so about
**1.3 TFLOP/s effective**. `model/README.md` says CUDA runs FP32 because autocast in
`train.py` is CPU-only. Turning on mixed precision on CUDA (FP16 on T4, BF16 on
L4/A100/H100) should speed this up a lot. That is untested.

## Free now

| Option | GPU | Free amount | Session limit | Card / phone | Selling the model? | Source |
|---|---|---|---|---|---|---|
| **Google Colab free** | Not published ("vary over time") | Not published | "at most 12 hours"; idle timeout, length not given | Google account | Terms (Last modified Aug 13, 2026) set no non-commercial limit; they forbid reselling access to Colab | research.google.com/colaboratory/faq.html, research.google.com/colaboratory/tos_v6.html |
| **Modal Starter** | T4 to B200 | "$30 / month free credits", 1 TiB egress | max 24 h per call; default 300 s | Card for the credit **unconfirmed** | Business use, "solely for Customer's internal business"; "Output shall be considered Customer Data" (Terms, effective May 2026) | modal.com/pricing (stored 12-21), modal.com/legal/terms |
| Kaggle | P100, or 2× T4 (4 CPU, 29 GB RAM) | "30 hours" a week | 12 h per session (9 h TPU), 60 min idle; Save & Run All keeps going with the browser closed; 20 GB saved disk | Phone check **unconfirmed** | **No**: "personal, non-commercial use" | kaggle.com/docs/notebooks, kaggle.com/docs/efficient-gpu-usage, kaggle.com/terms |
| Lightning AI free | Single GPUs, up to 2 at once | Monthly credit **unconfirmed** | Restart every 4 h | "No credit card"; phone asked | **Unconfirmed** | lightning.ai/pricing (stored 12-21) |
| Hugging Face ZeroGPU | Half RTX Pro 6000 | 5 min a day (free) | 60 s per call | HF account | Built for demos, not training | huggingface.co/docs/hub/spaces-zerogpu (stored 12-20) |
| SageMaker Studio Lab | – | 4 h a day | – | – | "No longer open to new customers" | docs.aws.amazon.com/sagemaker/latest/dg/studio-lab-overview.html (stored 12-16) |
| Google Cloud $300 trial | **No GPUs** during the trial | – | – | Card | – | docs.cloud.google.com/free/docs/free-cloud-features |

Not confirmed: which GPU Colab free gives now, Colab compute units per hour per GPU,
Kaggle's phone check, whether Modal needs a card for the credit, Lightning's free
hours, GPUs on the Azure and Oracle trials. Paid Colab: Pay As You Go $9.99 for 100
compute units, Pro $9.99/month, Pro+ $49.99/month (colab.research.google.com/signup).

### Grants and credits (need an application)

| Program | What you get | Main condition | Source |
|---|---|---|---|
| Google TPU Research Cloud | Free Cloud TPU quota (PyTorch supported) | Results must be shared publicly (papers, code or blog). Clashes with keeping Aidal closed. | sites.research.google/trc/about |
| Nebius Builder | $25 AI Cloud + $25 Token Factory | Open to everyone | dev.nebius.com/builders |
| RunPod Starter | $1,000 for 1 year | Raised under $1M, company email, live website, LinkedIn | runpod.io/startup-credits |
| Vast.ai Startup | Up to $2,500 | Startups moving work to Vast | vast.ai/article/vast-ai-startup-program |
| Google for Startups (Start) | $2,000 for 12 months | Working MVP, founded within 24 months, domain email | cloud.google.com/startup/pre-funded (stored 10-27) |
| AWS Activate Founders | $1,000 (up to $5,000) | Self-funded, pre-Series B | aws.amazon.com/startups/credits |
| Microsoft for Startups | $200 or $1,000 + $4,000 (its pages disagree) | Private company with its own software product | learn.microsoft.com/en-us/startups/application |
| NVIDIA Inception | Membership, partner credits (no amount) | Incorporated company, website, pitch deck | nvidia.com/en-eu/startups/faq |
| Israel Innovation Authority: National Supercomputer vouchers (Nebius) | B200 or HGX B300 at 30% off market for companies | Registered Israeli company; minimum 16 GPUs for 1 to 6 months. Window shown as Dec 10, 2026 to Jan 7, 2027 (the page also shows Dec 10; check the Hebrew page) | innovationisrael.org.il/en/calls_for_proposal/usage-vourchers-nebius |
| IIA Tnufa (Ideation) | Up to NIS 200,000, 80% of budget, repaid by royalties | Entrepreneurs and new Israeli startups; whether it pays for cloud compute is unconfirmed | innovationisrael.org.il/en/programs/ideation-tnufa-incentive-program |

None of the non-Israeli programs lists eligible countries, so Israel eligibility is
unconfirmed for them. Most need a registered company and a website.

## Strongest GPUs, per GPU-hour (USD, read 2026-12-21)

| Provider | H100 on-demand | H100 spot / interruptible | B200 on-demand | Other | Storage / egress | Source |
|---|---:|---:|---:|---|---|---|
| **Vast.ai** (verified hosts) | SXM **$1.79** (US host, 98.5% reliability); PCIe $2.36 | bids from $0.45 (Czechia), $1.60 US | $7.07 (bid $6.25) | H200 $3.57; B300 from $7.22; A100 80GB from $0.40 | Per host, billed while stopped; bandwidth per byte at host rate | vast.ai/pricing + live offers |
| **RunPod** Secure Cloud | PCIe **$2.89**; SXM $4.39 | none | $8.99 | B300 $9.29; H200 $5.29; A100 SXM $2.19 | $0.10/GB-mo running, $0.20 stopped; egress free | runpod.io/pricing |
| Hyperbolic | SXM from $3.19 | – | **from $5.99** | H200 from $3.99 | not stated | hyperbolic.ai/marketplace |
| Thunder Compute | SXM $3.20 | – | – | A100 80GB $1.09 | $0.219/GB-mo; egress $0 | thundercompute.com/pricing (stored 12-20) |
| Prime Intellect | $3.50 | – | – | B300 $6.64 | not stated | primeintellect.ai/compute (stored 12-20) |
| Together AI | $3.99 (reserved $3.45 to $3.69) | – | $9.29 | – | – | together.ai/pricing (stored 12-20) |
| Modal | SXM $4.29 | – | $7.49 | B300 $8.99; H200 $4.99; T4 $0.54; L4 $0.74 | $0.09/GiB-mo (1 TiB free); egress $0.04/GiB after 1 TiB | modal.com/pricing |
| Nebius | $4.50 | preemptible from $0.79 | $8.50 (from $0.99 preemptible) | B300 $9.50 | $0.08/GiB-mo; egress free | nebius.com/prices |
| Lambda | $4.59 | – | $7.69 | B300 $9.50 | "no egress fees" | lambda.com/pricing |
| Verda (ex-DataCrunch) | $5.62 | $2.81 | $10.44 (spot $5.22) | – | $0.20/GiB-mo; egress free | verda.com/pricing |
| AWS Capacity Blocks | $5.97 | – | $14.21 | – | – | aws.amazon.com/ec2/capacityblocks/pricing |
| Google Cloud (8-GPU machines) | $11.06 | Spot $6.59, Flex-start $4.79 | Flex-start $8.06, Spot $5.45 | – | – | cloud.google.com/products/compute/pricing/accelerator-optimized |
| CoreWeave | $8.07 (8-GPU node) | – | $14.38 | GB200 $13.77 | object $0.015 to $0.06/GB-mo; egress free | coreweave.com/pricing |

Not confirmed: RunPod Community Cloud prices, SF Compute (needs login), AWS p5
on-demand and Spot, Azure ND H100 v5, Lambda 1× vs 8×, the Google Cloud region, and
whether Verda's price includes tax. Vast.ai's H100 detail page said "No current
offers" while its live feed listed them, so availability moves by the hour.

**B200 or H100?** At these prices a B200 is only cheaper per run if it trains Aidal
more than 3.3× faster than the $1.79 Vast H100 (2.1× versus RunPod's $2.89). Measure
both on a short run before choosing.

### Risks with marketplace hosts (from the providers' own docs)

- Vast.ai hosts range from home rigs to Tier-4 datacenters; new machines start at 60%
  reliability. Filter for verified datacenter hosts and high reliability.
- Vast.ai bid instances stop when someone outbids you or rents on-demand ("will stop
  your instance and kill its processes"). Save checkpoints often; `model/vast_v7.sh`
  already resumes.
- Vast.ai: a stopped instance can stay stuck "scheduling" if its GPUs were rented out,
  and storage is billed while stopped. At a $0 balance instances stop, and with no
  saved card data is scheduled for deletion.
- Vast.ai's FAQ does not say hosts cannot see your data; for security "similar to
  large cloud providers" it says to rent only from vetted datacenter partners.
- RunPod: Secure Cloud runs in certified data centers and is the one it recommends for
  sensitive data. At a $0 balance, pods without a network volume are deleted.

Copy checkpoints off any rented machine before destroying it.

## Rough cost of one real Aidal run

Training compute ≈ 6 × parameters × tokens. GPU speeds below are **assumptions** until
measured: T4 at the measured 1.3 TFLOP/s; H100 at 150 to 300 TFLOP/s effective with
BF16 (not yet enabled on CUDA in `train.py`).

| Run | Compute | Where | Time | Cost |
|---|---:|---|---|---|
| v7-C, 12.6M params | – | Colab free T4 | ~1.7 h (repo projection) | $0 |
| v7-C, 12.6M params | – | Modal T4 at $0.54/h | ~1.7 h | ~$0.92 + CPU and RAM (CLOUD.md budgets an $8 margin on L4) |
| Option B, 44M params | – | Modal T4 | ~10.1 h | ~$5.45 + CPU and RAM, inside the $30 |
| 125M params on 2.5B tokens (20 per parameter) | 1.9e18 FLOPs | T4 | ~400 h | not practical free |
| same | | 1 H100, Vast $1.79 | 1.7 to 3.5 h | ~$3 to $6 |
| same | | 1 H100, RunPod $2.89 | 1.7 to 3.5 h | ~$5 to $10 |
| 1B params on 20B tokens | 1.2e20 FLOPs | H100s, Vast $1.79 | 111 to 222 GPU-hours (14 to 28 h on 8) | ~$200 to $400 |
| same | | RunPod $2.89 | same | ~$320 to $640 |
| same | | Lambda $4.59 | same | ~$510 to $1,020 |

Data is the harder limit for the larger rows: 2.5B to 20B tokens of commercial-use
English text is far more than today's 90 MB v6 corpus (`research/OWN-MODEL.md` says
the same).

## First steps on the free pick

1. Run v7-C on free Colab with `model/Aidal.ipynb`, as the repo already describes.
2. Open a Modal Starter account yourself, check whether it asks for a card, and set
   the spend limit to $0 as `model/CLOUD.md` says. Then `python model/modal_v7.py`
   for any run longer than a Colab session.
3. Next code change worth testing: mixed precision on CUDA in `model/train.py`, then
   measure steps per second on a T4 before and after.
4. Once Aidal has a registered company and a website, apply for RunPod ($1,000), Vast
   ($2,500), Google Start ($2,000) and AWS Founders ($1,000). The Israel supercomputer
   voucher fits only a much larger run (minimum 16 GPUs).

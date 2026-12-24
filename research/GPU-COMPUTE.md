# Training Aidal on a founder budget

Reviewed 21 December 2026. Provider rates are USD snapshots. Actual charges depend on account, location, tax and availability.

**Default to CPU for business automation and Modal Starter for bounded training.** Keep Colab as a compatible fallback. No paid run or automatic rollover is authorized. Never use Kaggle for this commercial project.

## Can Colibri remove training costs?

[JustVugg/colibri](https://github.com/JustVugg/colibri) is an Apache-2.0 inference engine. It keeps frequently used experts near the processor and streams others from storage for supported mixture-of-experts families. The README lists 23 GB on disk for one 35B example. This still requires memory, disk and bandwidth. Its example speeds are hardware-specific.

Aidal's own dense transformer has no experts to swap. Colibri supplies neither its backward pass nor its optimizer. A supported third-party model would require separate weight rights and would be a different model. Do not swap in a base model or redesign Aidal around this engine. Revisit only after measuring a real deployment bottleneck.

## Existing training targets

From [PR #19](https://github.com/StepenkoAnatoli/Aidal/pull/19). Times are projections on T4, not guaranteed bookings.

| Run | Parameters | Steps | Time | Source |
|---|---:|---:|---|---|
| v2 to v6 (done) | 12,575,680 | 5,000 to 12,000 + SFT | ~20 min per 5,000 steps, free Colab T4 | `model/README.md` |
| v7-C (planned) | 12,575,680 | 24,000 + 1,500 SFT | ~102 min projected on T4 | `model/README.md` |
| Option A 512×8 | 30,344,704 | matched v6 exposure | ~4.9 h projected on T4 | `model/README.md` |
| Option B 512×12 | 43,980,800 | matched v6 exposure | ~10.1 h projected on T4 | `model/README.md` |

## Conditions and costs


Separate rights in the service, training corpus, checkpoints and final distribution.

### Free offers and limits

| Source | Finding |
|---|---|
| [Colab FAQ](https://research.google.com/colaboratory/faq.html), [terms](https://research.google.com/colaboratory/tos_v6.html) | Free sessions at most 12 hours with variable capacity, GPU type and inactivity limits. The 13 August 2026 text bars service resale. I found no general noncommercial-only clause. [Paid signup](https://colab.research.google.com/signup) did not give me a verifiable Israeli checkout for $9.99/100 units, $9.99 Pro or $49.99 Pro+. No reliable conversion from units to hours. |
| [Modal](https://modal.com/pricing), [terms](https://modal.com/legal/terms), [budgets](https://modal.com/docs/guide/budgets) | $30/month Starter compute credits. The May 2026 terms permit internal business use. The input/output clause is in the AI Tools context. It does not expressly settle title to externally sold, self-trained checkpoints. Do not resell access. Verify workspace spend limit **$0 after credits**, remaining applicable credit, usage budget and storage. A timeout alone is insufficient. [Function timeout](https://modal.com/docs/guide/timeouts) defaults to 300 seconds and supports up to 24 hours. PR #19's 10,800 seconds is three hours. Card requirements may vary. |
| [Kaggle terms](https://www.kaggle.com/terms/en/20250622), [GPU docs](https://www.kaggle.com/docs/efficient-gpu-usage) | Personal noncommercial restriction. Exclude Kaggle from Aidal training, evaluation and preparatory work. Even disposable business R&D can be commercial. This restriction concerns service use and does not by itself determine ownership. Treat 30 hours/week as variable. The [notebook page](https://kaggle.com/docs/notebooks) did not let me independently confirm the complete P100 / dual T4, 4 CPU, 29 GB, 12/9 hour, 60-minute idle, 20 GB persistence or phone-check bundle. |
| [Lightning](https://lightning.ai/pricing) | Free CPU Studio, four-hour restarts. No dependable monthly GPU allowance or 80-hour entitlement verified. Phone, concurrency and card checks should be confirmed at signup. |
| [ZeroGPU](https://huggingface.co/docs/hub/spaces-zerogpu) | Half RTX Pro 6000 default, five free minutes/day. 60 seconds is a default. The docs show a 120-second override. Verified email and accounts older than 30 days in good standing can host two free Spaces. Better suited to demos. |
| [AWS Studio Lab](https://docs.aws.amazon.com/sagemaker/latest/dg/studio-lab-overview.html), [Google trial](https://docs.cloud.google.com/free/docs/free-cloud-features) | Studio Lab closed to new customers. Do not plan around a legacy four-hour quota. Google's $300 trial excludes GPU use until upgrading. Azure and Oracle trial GPU access remains unverified. |

### Credits and grants

- [Google TRC](https://sites.research.google/trc/about) asks for public research results. Publication can be compatible with proprietary weights. Agree on deliverables first.
- [Nebius Builder](https://dev.nebius.com/builders) separates $25 AI Cloud and $25 Token Factory. Only the former is a candidate for general GPU compute. Verify eligibility and quota before budgeting.
- [RunPod](https://runpod.io/startup-credits) advertises $1,000 for a year for qualifying early startups under $1M raised with business email, website and LinkedIn. [Vast](https://vast.ai/article/vast-ai-startup-program) advertises **up to** $2,500. Neither is automatic.
- [Google Start](https://cloud.google.com/startup/pre-funded) advertises up to $2,000 for 12 months. Check age, prior credits, product, domain, business model and venture funding intentions. [AWS Activate](https://aws.amazon.com/startups/credits) lists $1,000 and potential higher awards up to $5,000 subject to program path. Check paid-tier account, under-ten-year age, funding and prior credits.
- [Microsoft](https://learn.microsoft.com/en-us/startups/application) and [standard benefits](https://learn.microsoft.com/en-us/startups/standard-benefits/unlock-more-benefits) describe different entry routes and milestones. The no-referral route starts at $200 and can reach $5,000 after verification and qualifying activity. Avoid counting both offers. Check pay-as-you-go conversion. [NVIDIA Inception](https://perspectives.nvidia.com/nvidia-inception/faq/inception-eligibility-before-revenue-funding-or-deployment) membership requires a qualifying startup. Budget zero until a partner offer is granted.
- [Israeli Hebrew voucher call](https://innovationisrael.org.il/kol_kore/vouchers-nebius-rd-labs/) resolves the date to **7 January 2027, noon**. For registered Israeli companies, 30% discount, one to six months, minimum allocation of 16 B200 or equivalent 72 PF/s, or 16 HGX B300 under the expanded offering. Too large for the current model. [Tnufa](https://innovationisrael.org.il/programs/מסלול-תנופה/) accepts individual Israeli founders. The next deadline is 11 January 2027 at noon. Up to 80% of an approved budget, maximum ₪200,000 grant. Confirm compute eligibility, royalties and transfer restrictions before applying.

### Paid GPU price check

USD per GPU-hour unless stated. H means H100 and B means B200. Rates are advertised or explicitly marked unresolved. Compare the total bill for the minimum purchasable machine.

| Provider | Rate and correction |
|---|---|
| [Vast](https://vast.ai/pricing) | **Unverified offers** for H SXM 1.79, PCIe 2.36, bids 0.45/1.60, B 7.07 or 6.25 bid, H200 3.57, B300 7.22 and A100 0.40. Do not anchor the recommendation to these. [Verified](https://docs.vast.ai/guides/instances/choosing/find-and-rent) and datacenter are different properties. 98.5% alone proves neither. [Billing](https://docs.vast.ai/guides/reference/faq/billing) includes host-specific storage even while stopped and bandwidth. |
| [RunPod](https://runpod.io/pricing) | H PCIe 2.89, SXM 4.39, B 8.99, B300 9.29, H200 5.29, A100 SXM 2.19. Disk 0.10/GB-month running, 0.20 idle. This page alone does not establish universal free egress or absence of spot options. [Network volumes](https://docs.runpod.io/storage/network-volumes) have separate retention and billing. |
| [Hyperbolic](https://hyperbolic.ai/marketplace) | Starting H SXM 3.19, B 5.99, H200 3.99. Confirm supply, storage and transfer. |
| [Thunder Compute](https://www.thundercompute.com/pricing) | H 3.20, A100 80 GB 1.09. First 100 GB included, then 0.219/GB-month. Listed egress free. |
| [Prime Intellect](https://primeintellect.ai/compute) | H 3.50 and B300 6.64 are advertised cluster figures. Single-card availability unconfirmed. |
| [Together](https://together.ai/pricing) | H 3.99 and B 9.29 on demand. Missing preemptible H 2.00 and B 4.65. Reserved H 3.69 for 3–30 days, 3.45 for 31–90, contact for 91+. |
| [Modal](https://modal.com/pricing) | H 4.29, B 7.49, B300 8.99, H200 4.99, T4 0.54, L4 0.7416. Add CPU and RAM. Volumes 0.09/GiB-month and outbound 0.04/GiB after respective 1 TiB allowances on Starter. |
| [Nebius](https://nebius.com/prices) | H 4.50, B 8.50, B300 9.50, preemptible H/B from 0.79/0.99. Shared filesystem 0.08/GiB-month. Network egress free excludes standard object storage, listed at 0.0147/GiB-month plus 0.015/GiB egress. |
| [Lambda](https://lambda.com/pricing) | The 4.59 H, 7.69 B and 9.50 B300 row is for eight GPUs. **Single H SXM 4.89, H PCIe 3.79, B 7.99** plus applicable tax. Eight H GPUs cost 36.72 per wall-clock hour. Check transfer policy for the chosen product. |
| [Verda](https://verda.com/pricing) | H 5.62, spot 2.81. B 10.44, spot 5.22. Listed storage 0.20/GiB-month, free egress. Tax inclusion unconfirmed. |
| [AWS](https://aws.amazon.com/ec2/capacityblocks/pricing) | H 5.97 and B 14.21 in the cited capacity blocks. Time-bound prepaid reservations, region and size specific. Ordinary EC2 on-demand and spot rates unresolved. |
| [Google Cloud](https://cloud.google.com/products/compute/pricing/accelerator-optimized) | Iowa us-central1 eight-GPU configurations. H 11.06, spot 6.59, Flex-start 4.79. B Flex-start 8.06 and spot 5.45. Divide node totals only for comparison. |
| [CoreWeave](https://coreweave.com/pricing) | H 8.07 and B 14.38 on eight-GPU nodes, GB200 13.77 on four. Object storage 0.015–0.06/GB-month with listed free egress. Check contract minimum. |

SF Compute, RunPod Community, Azure ND H100 v5 and an actual Israeli invoice remain unresolved. Rates above cannot establish the cheapest available host today.

### Run estimates and missing controls

- 5,000 × 16 × 256 = 20.48M tokens. At 12.58M parameters over 1,200 seconds, 6NT implies about 1.29 TFLOP/s. The 192–671 MiB range approximates parameter-related state at 16 bytes each. Activations, attention, logits, optimizer temporaries and the CUDA runtime also consume memory. Verify peak usage at the intended batch size. T4 FP16 and L4 BF16 speedups need measurements and stability tests.
- The projected 1.7, 4.9 and 10.1 hours are estimates. At $0.54/h the first and last cost $0.92 and $5.45 for GPU alone. For an L4 with four cores and 32 GiB, $0.7416 + 4 × $0.04716 + 32 × $0.007992 ≈ **$1.19/h or $3.56 for three hours** before extra usage. A 10.1-hour run will exceed a three-hour call. Restore optimizer, scheduler, data position and RNG as well as weights. Test resume and copy checkpoints off-host.
- 125M × 2.5B × 6 = 1.875×10¹⁸ FLOPs. At assumed 150–300 effective TFLOP/s, 1.74–3.47 hours, or roughly $5–10 at RunPod PCIe's price. At 1.3 TFLOP/s about 401 hours. 1B × 20B × 6 = 1.2×10²⁰, or 111–222 GPU-hours. At Lambda single SXM, about **$543–1,087**. RunPod about $321–642. Vast's $199–398 is hypothetical. Eight-way 14–28 hours assumes near-perfect scaling and working distributed training, neither demonstrated.
- B200 at $5.99 needs 3.35× throughput versus a hypothetical $1.79 H100 or 2.07× versus $2.89 before other costs. Include setup, interruptions, validation, failed runs, storage, exit traffic, exchange fees and applicable tax. Compare cost per million useful tokens at equal validation quality. Protect private client data by keeping it off rented hosts. Verify project rights to the training corpus before scaling.

**Ranked next steps**

1. Use remaining Modal credits with the $0 net spend limit verified. Measure end-to-end tokens, peak memory, checkpoint recovery and actual credit burn.
2. Benchmark on the same seed, data and validation set before increasing parameter count. Require a commercially usable corpus and better Hebrew results.
3. If funding is needed, prioritize Tnufa eligibility and small startup credits. Defer paid rentals and the 16-GPU voucher. Obtain fresh all-in quotes before any purchase.


---
title: Training large models
subject: 0613/deep-learning
order: 1
levels: [7, 8]
sources: [d2l, wikipedia-en, python-docs]
further_reading: [arxiv]
---
# Training large models

A modern language model is trained by the same gradient descent as a two-layer network, but at a scale where memory, numerical precision, communication between thousands of chips and the choice of how to spend a fixed compute budget dominate the engineering. This graduate lesson assumes the artificial-intelligence lessons on neural networks and transformers. It covers optimisers, normalisation, mixed-precision arithmetic, data and model parallelism, scaling laws, and quantisation for running models on phones, using the GGUF models that Aidal's Android app downloads as a running example, and ends with open problems and how research in the area is done.

## The budget: compute and memory

For a dense transformer with N parameters trained on D tokens, a forward pass costs about 2N floating-point operations (FLOPs) per token and the backward pass about twice that, so training costs

`C ≈ 6 N D` FLOPs.

Memory is the harder limit. Per parameter, training with Adam in mixed precision stores a 16-bit weight (2 bytes), a 16-bit gradient (2), a 32-bit master copy of the weight (4) and Adam's two 32-bit moment estimates (4 + 4): **16 bytes per parameter**, before counting **activations**, the intermediate values saved in the forward pass for use in the backward pass. Activations grow with batch size, sequence length and depth, and often exceed the weights. Every technique below either cuts one of these terms or spreads it across devices.

## Optimisers

**Stochastic gradient descent** goes back to Robbins and Monro (1951). With learning rate η and minibatch gradient g, it updates θ ← θ − ηg. **Momentum** keeps a running average of past gradients and steps along it, which smooths noise and speeds travel along shallow valleys.

**Adam** (Kingma and Ba, "Adam: A Method for Stochastic Optimization", 2014) keeps exponential averages of the gradient, m, and of its elementwise square, v, with decay rates β₁ (typically 0.9) and β₂ (typically 0.95 to 0.999):

`m ← β₁m + (1 − β₁)g`, `v ← β₂v + (1 − β₂)g²`
`m̂ = m / (1 − β₁ᵗ)`, `v̂ = v / (1 − β₂ᵗ)` (bias correction at step t)
`θ ← θ − η · m̂ / (√v̂ + ε)`

Dividing by √v̂ gives each parameter its own step size, so badly scaled parameters train together. Loshchilov and Hutter ("Decoupled Weight Decay Regularization", 2017) showed that adding an L2 penalty to the loss interacts badly with this rescaling, and proposed **AdamW**, which subtracts ηλθ directly. AdamW is the default for transformers.

Three practices matter as much as the optimiser. A **warm-up** of a few hundred to a few thousand steps with a rising learning rate avoids early divergence while Adam's estimates are poor; the rate then **decays**, often along a cosine curve. **Gradient clipping** rescales the gradient when its norm exceeds a threshold, guarding against rare huge gradients. And **batch size** trades parallelism for efficiency: Goyal and colleagues ("Accurate, Large Minibatch SGD: Training ImageNet in 1 Hour", 2017) scaled the learning rate linearly with batch size up to a point beyond which larger batches stop helping. Curvature-aware optimisers such as Shampoo (Gupta, Koren and Singer, 2018) are an active research area.

## Normalisation and residual paths

Deep stacks train only if activations and gradients keep a stable scale. **Batch normalisation** (Ioffe and Szegedy, 2015) standardises each feature over the batch, but depends on batch statistics, which is awkward for sequences and small batches. **Layer normalisation** (Ba, Kiros and Hinton, 2016) standardises over the features of each token instead. **RMSNorm** (Zhang and Sennrich, "Root Mean Square Layer Normalization", 2019) drops the mean subtraction and divides by the root mean square only: `y = g · x / √(mean(x²) + ε)`. It is cheaper and works as well; Qwen3 and most current language models use it.

Where the normalisation sits matters. The original transformer normalised after adding the residual (**post-norm**); most large models now normalise the input of each sub-layer (**pre-norm**, `x + F(norm(x))`), which keeps an unnormalised residual path from input to output and trains more stably at depth, at some cost in final quality according to some studies.

## Mixed precision

| Format | Bits (sign, exponent, mantissa) | Largest value | Machine epsilon |
|---|---|---|---|
| FP32 | 1, 8, 23 | about 3.4 × 10³⁸ | about 10⁻⁷ |
| FP16 | 1, 5, 10 | 65,504 | about 10⁻³ |
| BF16 | 1, 8, 7 | about 3.4 × 10³⁸ | about 8 × 10⁻³ |
| FP8 E4M3 / E5M2 | 1, 4, 3 / 1, 5, 2 | 448 / 57,344 | coarse |

16-bit arithmetic halves memory traffic and runs several times faster on modern accelerators. Micikevicius and colleagues ("Mixed Precision Training", 2017) made it work with two tricks. **FP32 master weights**: an update much smaller than the weight vanishes in FP16 rounding, so updates are accumulated in 32 bits and rounded for the next forward pass. **Loss scaling**: small gradients underflow to zero in FP16, so the loss is multiplied by a large factor before backpropagation and the gradients divided by it afterwards, with the factor lowered automatically when an overflow appears. **BF16** keeps FP32's exponent range, so it rarely needs loss scaling, and is now the usual choice for large models. Training in FP8 is in production at some labs but still needs careful per-tensor scaling.

## Data and model parallelism

**Data parallelism** gives every device a full copy of the model and a different slice of the batch; after the backward pass, gradients are averaged with an **all-reduce**. The ring algorithm makes each of k devices send about 2(k − 1)/k times the gradient size per step, almost independent of k. Its limit is that every device must hold the whole 16 bytes per parameter. **ZeRO** (Rajbhandari and colleagues, "ZeRO: Memory Optimizations Toward Training Trillion Parameter Models", 2019) removes the redundancy by sharding optimiser state (stage 1), gradients (stage 2) and the weights themselves (stage 3) across devices, gathering each layer's weights just before it is needed. PyTorch's fully sharded data parallel (FSDP) implements the same idea.

**Tensor parallelism** splits individual weight matrices across devices. Megatron-LM (Shoeybi and colleagues, 2019) split the transformer's attention heads and feed-forward matrices so that each block needs only two all-reduces in the forward pass; because these sit on the critical path, tensor parallelism is kept within a node with very fast links.

**Pipeline parallelism** places consecutive layers on different devices and streams **micro-batches** through them (GPipe, Huang and colleagues, 2018). Devices sit idle while the pipeline fills and drains; with p stages and m micro-batches, the idle **bubble** is a fraction (p − 1) / (m + p − 1) of the time, so many micro-batches are needed.

Large runs combine all three (**3D parallelism**), plus **sequence or context parallelism** for very long inputs. Two memory savers complete the toolkit: **activation checkpointing** (Chen and colleagues, "Training Deep Nets with Sublinear Memory Cost", 2016) stores only some activations and recomputes the rest in the backward pass, trading about a third more compute for much less memory; and **FlashAttention** (Dao and colleagues, 2022) computes exact attention in tiles that fit in fast on-chip memory, never storing the full attention matrix.

## Scaling laws

Kaplan and colleagues ("Scaling Laws for Neural Language Models", 2020) found that test loss falls as a smooth power law in parameters, data and compute over many orders of magnitude, with small exponents, while shape details such as depth versus width matter little. Their fits suggested spending extra compute mostly on bigger models. Hoffmann and colleagues ("Training Compute-Optimal Large Language Models", 2022) trained over 400 models and concluded instead that parameters and tokens should grow in equal proportion; their 70-billion-parameter **Chinchilla**, trained on 1.4 trillion tokens with the compute budget of the 280-billion-parameter Gopher, outperformed it. The rule of thumb that followed is about **20 tokens per parameter** for compute-optimal training.

Compute-optimal is not deployment-optimal. A model that will answer millions of queries should be smaller and trained far longer, since inference cost scales with N. Qwen3's announcement reports about 36 trillion pretraining tokens, more than 20,000 tokens per parameter for the 1.7-billion-parameter model, a thousand times the Chinchilla ratio. Open debates include whether good text will run out, how repeated and synthetic data change the laws, and whether abilities appear suddenly with scale (Wei and colleagues, "Emergent Abilities of Large Language Models", 2022) or only appear sudden because of the metric chosen (Schaeffer and colleagues, "Are Emergent Abilities of Large Language Models a Mirage?", 2023).

## Quantisation for phones

Inference on a phone is limited by memory size and memory bandwidth: generating each token reads every weight once. **Post-training quantisation** stores weights in few bits after training; **quantisation-aware training** simulates the rounding during training so the model learns to tolerate it.

The simplest scheme, round-to-nearest with **block scales**, stores 32 weights as small integers plus one 16-bit scale. Plain 8-bit blocks (`Q8_0` in GGUF) cost 8.5 bits per weight and lose almost nothing; plain 4-bit blocks cost 4.5. Below 8 bits, three refinements matter. **Outliers**: Dettmers and colleagues ("LLM.int8()", 2022) found a few activation features with huge magnitude in large models and kept them in 16 bits. **Error compensation**: GPTQ (Frantar and colleagues, "GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers", 2022) quantises weights one at a time and adjusts the remaining ones to cancel the error, using second-order information from calibration data. **Activation awareness**: AWQ (Lin and colleagues, 2023) protects the small fraction of weight channels that see large activations. llama.cpp's "k-quant" types, such as `Q4_K_M`, use two-level block scales and keep sensitive tensors at higher precision, and it can use an importance matrix computed from sample text.

Aidal's Android app runs four such models; its [model table](https://github.com/StepenkoAnatoli/Aidal/blob/main/android/README.md) lists Qwen3 0.6B (397 MB), Qwen3 1.7B (1.11 GB), Qwen3 4B Instruct 2507 (2.50 GB) and Qwen3 8B (5.03 GB), all as `Q4_K_M` GGUF files. Dividing file size by parameter count gives about 5.3, 5.2, 5.0 and 4.9 bits per weight: "4-bit" models carry noticeable overhead, proportionally more for small models, probably partly because their embedding and output tables, which such files tend to keep at higher precision, are a larger share of the weights. Small models also lose more quality per bit removed, which is one reason the app offers several sizes.

## Worked examples

**Example 1: three Adam steps.** One parameter θ = 1, η = 0.001, β₁ = 0.9, β₂ = 0.999, ε = 10⁻⁸. Gradients arrive as 0.5, −0.1, 0.4.
- Step 1: m = 0.1 × 0.5 = 0.05; v = 0.001 × 0.25 = 0.00025. Bias-corrected m̂ = 0.05 / 0.1 = 0.5 and v̂ = 0.00025 / 0.001 = 0.25, so the step is 0.001 × 0.5 / 0.5 = 0.001 and θ = 0.999. The first step has size η whatever the gradient's scale.
- Step 2: m = 0.9 × 0.05 − 0.01 = 0.035; v = 0.999 × 0.00025 + 0.001 × 0.01 = 0.00025975. m̂ = 0.035 / 0.19 ≈ 0.1842, v̂ = 0.00025975 / 0.001999 ≈ 0.1299, step ≈ 0.001 × 0.1842 / 0.3605 ≈ 0.000511, θ ≈ 0.998489. The sign flip shrank the step instead of reversing it.
- Step 3: m = 0.0715, v ≈ 0.00041949, m̂ ≈ 0.2638, v̂ ≈ 0.1400, step ≈ 0.000705, θ ≈ 0.997784.

**Example 2: budgeting a 1.7-billion-parameter run.** N = 1,720,574,976 (Qwen3 1.7B).
- Adam in mixed precision: 16 × N ≈ 27.5 GB before activations, more than many single accelerators hold. ZeRO stage 3 over 8 devices: about 3.44 GB each.
- Chinchilla-optimal data: 20N ≈ 34.4 billion tokens. Compute: 6 × N × 20N ≈ 3.55 × 10²⁰ FLOPs. A device sustaining 3 × 10¹⁴ FLOP/s would need about 1.18 million seconds, roughly 329 hours or 13.7 days.
- Training on 36 trillion tokens instead costs about 3.7 × 10²³ FLOPs, about 14,300 device-days at the same rate, which is why such runs use thousands of chips.
- Data-parallel all-reduce of BF16 gradients (2N ≈ 3.44 GB) over 8 devices: each sends 2 × 7/8 × 3.44 ≈ 6.0 GB per step.
- A 4-stage pipeline with 16 micro-batches idles 3/19 ≈ 15.8 percent of the time.

**Example 3: why FP16 needs master weights and loss scaling.** In Python with NumPy:

```python
import numpy as np
print(np.float16(1.0) + np.float16(0.0004))   # 1.0: the update is lost
print(np.float32(1.0) + np.float32(0.0004))   # 1.0004
print(np.float16(1e-8))                        # 0.0: gradient underflows
print(np.float16(3e-5) * np.float16(1024))     # about 0.0307: scaled, it survives
```

FP16 has 10 mantissa bits, so near 1.0 its spacing is 2⁻¹⁰ ≈ 0.000977 and any change below half of that rounds away; an FP32 master copy keeps it. Its smallest positive (subnormal) value is 2⁻²⁴ ≈ 6 × 10⁻⁸, so a gradient of 10⁻⁸ becomes zero unless the loss is first scaled up.

**Example 4: block quantisation error.** This sketch quantises 32,000 weights drawn like a trained layer's, in blocks of 32 with one 16-bit scale each, using simplified symmetric versions of the block idea:

```python
import numpy as np

rng = np.random.default_rng(0)
w = rng.normal(0, 0.02, size=32 * 1000).astype(np.float32)   # 1,000 blocks of 32 weights

def quantise(w, bits):
    blocks = w.reshape(-1, 32)
    qmax = 2 ** (bits - 1) - 1                               # 127 for 8 bits, 7 for 4 bits
    scale = np.abs(blocks).max(axis=1, keepdims=True) / qmax  # one scale per block
    scale = scale.astype(np.float16).astype(np.float32)       # stored as 16-bit
    q = np.clip(np.round(blocks / scale), -qmax - 1, qmax)    # small integers
    return (q * scale).reshape(-1)                            # dequantised weights

for bits in [8, 4, 3]:
    err = quantise(w, bits) - w
    rel = np.sqrt(np.mean(err ** 2)) / np.sqrt(np.mean(w ** 2))
    print(f"{bits}-bit: {(32 * bits + 16) / 32:.2f} bits per weight, "
          f"relative RMS error = {rel:.3f}")
```

Output: 8-bit, 8.50 bits per weight, relative error 0.005; 4-bit, 4.50 bits, 0.098; 3-bit, 3.50 bits, 0.228. Each bit removed roughly doubles the error, which is why methods such as GPTQ and AWQ matter most at 4 bits and below. Real weights have heavier tails, which makes plain rounding worse.

## Open problems and research practice

- **Instability**: loss spikes in large runs are poorly understood; fixes (normalising queries and keys, lower β₂, restarting from a checkpoint) are empirical.
- **Hyperparameter transfer**: parameterisations that keep the best learning rate fixed as width grows (Yang and colleagues, "Tensor Programs V", 2022) allow tuning on small proxies; how far this extends is open.
- **Data**: filtering, deduplication, mixing and synthetic data now matter as much as architecture, yet pretraining data are rarely published.
- **Low precision**: stable training in FP8 or below, and quantising below 4 bits without retraining.
- **Evaluation and cost**: benchmark contamination, the gap between loss and useful ability, and energy use.

Typical doctoral work trains families of small models (tens to hundreds of millions of parameters) on open corpora, varies one factor at a time with several seeds, fits scaling curves and checks whether an effect holds as size grows. Good questions come from a trick everyone uses but nobody explains, or a result that may not survive at another scale.

## Common mistakes

- Budgeting memory for weights only, forgetting gradients, optimiser state and activations.
- Using an L2 penalty in the loss with Adam and calling it weight decay; AdamW decouples the two.
- Treating Chinchilla's 20 tokens per parameter as optimal for deployment rather than for a fixed training budget.
- Reading "4-bit" as exactly 0.5 bytes per weight; block scales and higher-precision tensors add more.

## Key terms

- **AdamW**: Adam with weight decay applied directly to the weights rather than through the loss.
- **RMSNorm**: normalisation by the root mean square of a token's features.
- **Mixed precision**: computing in 16 (or 8) bits while keeping sensitive quantities in 32 bits.
- **All-reduce**: a collective operation that sums or averages a tensor across devices.
- **ZeRO / FSDP**: sharding optimiser state, gradients and weights across data-parallel devices.
- **Scaling law**: an empirical power law relating loss to parameters, data or compute.
- **Post-training quantisation**: reducing weight precision after training, without retraining.

## Check yourself

1. Why does the first Adam step have size about η regardless of the gradient's magnitude?
Answer: After bias correction m̂ = g and v̂ = g², so the step is η · g / |g| = η in magnitude.

2. How many bytes per parameter does mixed-precision Adam training need for weights, gradients and optimiser state, and how does ZeRO stage 3 change that?
Answer: About 16; ZeRO stage 3 divides all of it by the number of data-parallel devices, at the cost of gathering weights layer by layer.

3. Why is BF16 usually preferred to FP16 for training large models?
Answer: It has FP32's 8-bit exponent and range, so gradients rarely underflow or overflow and loss scaling is usually unnecessary.

4. With 8 pipeline stages and 24 micro-batches, what fraction of time is bubble?
Answer: (8 − 1) / (24 + 8 − 1) = 7/31 ≈ 22.6 percent.

5. A team has a compute budget of 6 × 10²² FLOPs. Using C ≈ 6ND and D = 20N, roughly what model size is compute-optimal?
Answer: 6 × 20 × N² = 6 × 10²², so N² = 5 × 10²⁰ and N ≈ 2.2 × 10¹⁰, about 22 billion parameters on about 450 billion tokens.

6. Qwen3 4B Instruct 2507 has about 4.02 billion parameters and its `Q4_K_M` file is 2.50 GB. How many bits per weight is that?
Answer: 2.50 × 10⁹ × 8 / 4.02 × 10⁹ ≈ 4.97 bits per weight.

## Sources and further reading

- [arXiv preprints](https://arxiv.org): "Decoupled Weight Decay Regularization" (Loshchilov and Hutter, 2017); "Mixed Precision Training" (Micikevicius and others, 2017); "ZeRO: Memory Optimizations Toward Training Trillion Parameter Models" (Rajbhandari and others, 2019); "Scaling Laws for Neural Language Models" (Kaplan and others, 2020); "Training Compute-Optimal Large Language Models" (Hoffmann and others, 2022); "GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers" (Frantar and others, 2022); "AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration" (Lin and others, 2023).
- [Dive into Deep Learning](https://d2l.ai): the chapters on optimisation algorithms, normalisation and multi-GPU training.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Bfloat16 floating-point format", "Half-precision floating-point format" and "Stochastic gradient descent".
- [Python documentation](https://docs.python.org/3/): the `struct` module (format `e` packs a half-precision number) and the `float.hex` method, for inspecting floating-point bits by hand.

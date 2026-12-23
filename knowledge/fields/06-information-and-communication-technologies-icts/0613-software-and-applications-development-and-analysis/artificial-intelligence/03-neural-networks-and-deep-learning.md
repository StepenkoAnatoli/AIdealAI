---
title: Neural networks and deep learning
subject: 0613/artificial-intelligence
order: 3
levels: [6, 7]
sources: [d2l, arxiv]
further_reading: [udl, deeplearningbook, mit-ocw]
---
# Neural networks and deep learning

Neural networks are the models behind nearly every recent advance in AI: image recognition, speech recognition, translation and language models such as the Qwen3 models Aidal runs. "Deep learning" simply means using neural networks with many layers. This lesson builds a network from a single artificial neuron, explains activation functions, derives backpropagation (the algorithm that trains networks) and works a full forward and backward pass by hand. It then covers the two classic specialised designs, convolutional networks for images and recurrent networks for sequences, and the practical tricks that make deep networks trainable. It assumes the ideas of lesson 2: parameters, loss and gradient descent.

## The artificial neuron

An artificial neuron is loosely inspired by a brain cell, but it is really just a small formula. It takes inputs x₁, …, xₙ, multiplies each by a **weight** wᵢ, adds a **bias** b, and passes the total through an **activation function** f:

`z = w₁x₁ + w₂x₂ + … + wₙxₙ + b`  (the pre-activation)
`h = f(z)`  (the output, or activation)

The weights say how much each input matters; the bias shifts the threshold. Rosenblatt's perceptron (1958) used a step function for f: output 1 if z > 0, else 0. A single neuron of this kind draws a straight line (in higher dimensions, a flat plane) through the input space and labels the two sides. That is why it cannot learn XOR, whose "true" cases (0,1) and (1,0) cannot be separated from the "false" cases (0,0) and (1,1) by one straight line. Two layers of neurons solve XOR easily, which is the first hint that depth matters.

In vector form, a whole layer of neurons is computed at once: `h = f(W x + b)`, where W is a matrix with one row of weights per neuron. Almost all of a neural network's work is such matrix multiplications, which is why graphics processors (GPUs), built for fast matrix arithmetic, transformed the field.

## Layers and networks

A **multilayer perceptron** (MLP, also called a fully connected or dense network) stacks layers:

- the **input layer** is just the data (for instance the 784 pixel values of a 28 × 28 image of a handwritten digit);
- one or more **hidden layers** of neurons each compute `f(W h + b)` from the layer before;
- the **output layer** produces the prediction, for instance 10 scores, one per digit.

Counting parameters is a useful skill. A layer that maps n inputs to m outputs has an m × n weight matrix plus m biases, so n·m + m parameters. A 784 → 128 → 10 network has 784 × 128 + 128 = 100,480 parameters in the first layer and 128 × 10 + 10 = 1,290 in the second, 101,770 in total. A small language model has around a billion or more.

Why do layers help? Each layer re-describes its input in more useful terms: in an image network, early layers respond to edges, middle layers to parts (an eye, a wheel), late layers to whole objects. The **universal approximation theorem** (proved in versions around 1989 to 1991) says that a network with just one hidden layer and enough neurons can approximate any continuous function on a bounded region as closely as you like. But "enough" may be astronomically many; deep networks usually represent the same functions with far fewer neurons, and they train better in practice.

Without a nonlinear activation, depth would be useless: a stack of linear layers W₂(W₁x) equals a single linear layer (W₂W₁)x. The activation function is what lets a deep network represent curved, complicated relationships.

## Activation functions

| Function | Formula | Output range | Notes |
|---|---|---|---|
| Step | 1 if z > 0 else 0 | {0, 1} | Original perceptron; derivative is zero almost everywhere, so gradient descent cannot use it |
| Sigmoid | σ(z) = 1 / (1 + e^(−z)) | (0, 1) | Smooth; σ(0) = 0.5; its derivative σ(z)(1 − σ(z)) is at most 0.25 |
| Tanh | (e^z − e^(−z)) / (e^z + e^(−z)) | (−1, 1) | Like sigmoid but centred on 0 |
| ReLU | max(0, z) | [0, ∞) | Simple and fast; derivative 1 for z > 0, 0 for z < 0 |
| GELU, SiLU (Swish) | z · Φ(z), z · σ(z) | about (−0.3, ∞) | Smooth versions of ReLU used in transformers; Qwen3 uses SiLU |
| Softmax | e^(zᵢ) / Σⱼ e^(zⱼ) | (0, 1), sums to 1 | Used on the output layer to turn scores into class probabilities |

ReLU became the default for hidden layers in the 2010s because it is cheap and its gradient does not shrink for positive inputs. Its weakness is "dead" neurons: if z stays negative, the gradient is zero and the neuron stops learning. You will see one switch off in the worked example below.

## Training: backpropagation

To train a network with gradient descent we need the gradient of the loss with respect to every weight, possibly billions of them. **Backpropagation** computes all of them efficiently using the **chain rule** of calculus.

The chain rule says that if L depends on ŷ, which depends on z, which depends on w, then

`∂L/∂w = (∂L/∂ŷ) · (∂ŷ/∂z) · (∂z/∂w)`

Think of the network as a **computational graph**: each node is a simple operation (multiply, add, ReLU), and the loss sits at the end. Training a network on one batch has two passes:

1. **Forward pass**: feed the input through the network, computing and storing every intermediate value (each z and h), and finally the loss.
2. **Backward pass**: start with ∂L/∂ŷ at the output and move backwards through the graph. At each node, multiply the incoming gradient by that node's local derivative and pass the result on. Each weight's gradient is the gradient arriving at its neuron's z multiplied by the input that the weight multiplied.

Because each intermediate gradient is computed once and reused for everything earlier in the network, the backward pass costs only about as much as a couple of forward passes, however many weights there are. That efficiency is why backpropagation made multilayer networks practical. It was popularised for neural networks by Rumelhart, Hinton and Williams in 1986. Modern libraries (PyTorch, JAX, TensorFlow) do it automatically; this is called **automatic differentiation**.

**Vanishing and exploding gradients.** In a deep network the backward pass multiplies many local derivatives together. If they are mostly smaller than 1, the gradient shrinks towards zero in early layers, which then barely learn. With sigmoid the local derivative is at most 0.25, and 0.25 multiplied by itself 10 times is about 0.00000095. If the factors are mostly larger than 1, gradients explode instead. ReLU, careful initialisation, normalisation and residual connections (see below) were the key fixes.

## Convolutional neural networks (CNNs)

A dense layer connecting every pixel of a 28 × 28 image to 100 neurons needs 784 × 100 + 100 = 78,500 parameters and ignores the fact that nearby pixels belong together. **Convolutional** layers use two ideas instead:

- **Local connections**: each output looks only at a small patch of the input, for example 3 × 3 pixels.
- **Weight sharing**: the same small grid of weights, called a **kernel** or **filter**, is slid across the whole image. A filter that detects a vertical edge in one corner detects it everywhere.

A layer of 16 filters of size 3 × 3 on a one-channel image has only 16 × (9 + 1) = 160 parameters. Each filter produces a **feature map** showing where its pattern occurs.

Key settings:
- **Stride** s: how many pixels the filter moves at each step.
- **Padding** p: extra border (usually zeros) added around the input.
- Output size along one dimension: `(n + 2p − k) / s + 1`, rounded down, for input size n and kernel size k. A 32-pixel-wide input with k = 3, p = 1, s = 1 stays 32 wide; with k = 3, p = 0, s = 2 it becomes 15 wide.
- **Pooling** (for example 2 × 2 max pooling, keeping the largest value in each block) shrinks feature maps and makes the network less sensitive to small shifts.

(Strictly, deep learning libraries compute cross-correlation, which is convolution without flipping the kernel; the name stuck.)

A typical CNN alternates convolution, activation and pooling layers, then ends with dense layers for classification. Yann LeCun's group applied this design to handwritten zip codes in 1989 (later refined as LeNet-5), and AlexNet's win in the 2012 ImageNet competition started the deep learning boom.

## Recurrent neural networks (RNNs)

Text, speech and sensor readings are **sequences**, of varying length. A **recurrent** network processes a sequence one step at a time, keeping a **hidden state** hₜ that acts as memory:

`hₜ = tanh(W_h hₜ₋₁ + W_x xₜ + b)`

The same weights are used at every time step, so the network can handle any length. To train it, the network is "unrolled" over time into one long graph and backpropagation is applied through it, called **backpropagation through time**.

Plain RNNs suffer badly from vanishing gradients, because a long sequence means a long chain of multiplications; they struggle to connect a word to something said 50 words earlier. The **long short-term memory** (LSTM) network (Hochreiter and Schmidhuber, 1997) adds a separate cell state and **gates**, small sigmoid layers that decide what to forget, what to store and what to output. Gradients can flow along the cell state with little shrinking. The **gated recurrent unit** (GRU, 2014) is a simpler variant.

RNNs and LSTMs powered translation and speech recognition in the mid-2010s. Since 2017 transformers (lesson 4) have largely replaced them for language, because attention links any two positions directly and trains on all positions in parallel.

## Making deep networks train well

Several techniques, mostly from 2014 to 2016, made very deep networks reliable:

- **Good initialisation**: start weights at random values scaled to the layer size, so signals neither die out nor blow up.
- **Adaptive optimisers**: Adam (2014) adjusts the step size for each parameter from running averages of its gradients.
- **Normalisation layers**: batch normalisation (2015) and layer normalisation rescale activations to a stable range. Many current language models, Qwen3 included, use a variant called RMSNorm.
- **Residual connections** (ResNet, 2015): each block computes `x + F(x)` rather than `F(x)`, so information and gradients can skip around blocks. This allowed networks with over a hundred layers.
- **Dropout** (2014): randomly switch off units during training to reduce overfitting.

## Worked examples

**Example 1: a forward and backward pass by hand.**

A tiny network has 2 inputs, 2 hidden ReLU neurons and 1 linear output. The loss is L = ½(ŷ − y)².

Weights: hidden neuron 1 has weights (0.5, 0.25), hidden neuron 2 has (−0.5, 0.5), both biases 0. Output weights v = (1.0, −1.0), output bias c = 0.5. Input x = (1, 2), target y = 2.

*Forward pass.*
1. z₁ = 0.5 × 1 + 0.25 × 2 + 0 = 1.0, so h₁ = ReLU(1.0) = 1.0.
2. z₂ = −0.5 × 1 + 0.5 × 2 + 0 = 0.5, so h₂ = ReLU(0.5) = 0.5.
3. ŷ = 1.0 × 1.0 + (−1.0) × 0.5 + 0.5 = 1.0.
4. L = ½(1.0 − 2)² = 0.5.

*Backward pass.*
1. ∂L/∂ŷ = ŷ − y = −1.
2. Output layer: ∂L/∂v₁ = −1 × h₁ = −1; ∂L/∂v₂ = −1 × h₂ = −0.5; ∂L/∂c = −1.
3. Into the hidden outputs: ∂L/∂h₁ = −1 × v₁ = −1; ∂L/∂h₂ = −1 × v₂ = +1.
4. Through ReLU: both z values are positive, so the ReLU derivative is 1. ∂L/∂z₁ = −1 and ∂L/∂z₂ = +1.
5. Hidden weights (gradient at z times the input): neuron 1: (−1 × 1, −1 × 2) = (−1, −2); neuron 2: (1 × 1, 1 × 2) = (1, 2). Biases: −1 and +1.

A numerical check (nudge the weight 0.25 by 0.000001 and see how much L changes) gives about −2.0 for that weight, matching the backward pass.

*Update with learning rate η = 0.1* (new = old − 0.1 × gradient):
- neuron 1 weights: (0.5 + 0.1, 0.25 + 0.2) = (0.6, 0.45), bias 0.1;
- neuron 2 weights: (−0.5 − 0.1, 0.5 − 0.2) = (−0.6, 0.3), bias −0.1;
- v = (1.0 + 0.1, −1.0 + 0.05) = (1.1, −0.95), c = 0.5 + 0.1 = 0.6.

*New forward pass.* z₁ = 0.6 + 0.9 + 0.1 = 1.6, h₁ = 1.6. z₂ = −0.6 + 0.6 − 0.1 = −0.1, so h₂ = 0: neuron 2 has switched off. ŷ = 1.1 × 1.6 + 0.6 = 2.36. L = ½(0.36)² = 0.0648.

The loss fell from 0.5 to about 0.065 in one step. The prediction overshot the target slightly (2.36 instead of 2), a sign that the learning rate is on the large side. Neuron 2 now has zero gradient for this input, a small example of a "dead" ReLU. (All numbers verified in Python.)

**Example 2: a convolution.**

A 4 × 4 grey image is dark on the left and bright in the last column; every row is (0, 0, 0, 9). Apply the 3 × 3 vertical-edge filter whose every row is (−1, 0, 1), with stride 1 and no padding.

1. Output size: (4 + 0 − 3)/1 + 1 = 2, so the output is 2 × 2.
2. Top-left position covers columns 1 to 3, values (0, 0, 0) in each row: each row gives −1×0 + 0×0 + 1×0 = 0; total 0.
3. Top-right position covers columns 2 to 4, values (0, 0, 9): each row gives −0 + 0 + 9 = 9; three rows give 27.
4. The bottom row of the output is the same, because every image row is identical.

Output: [[0, 27], [0, 27]]. The filter responds strongly exactly where dark meets bright, and not at all in the flat region.

## Common mistakes

- Forgetting the nonlinearity: stacked linear layers collapse into one linear layer.
- Using a step function with gradient descent; its gradient is zero, so nothing learns.
- Getting the chain rule order wrong, or forgetting to multiply by the ReLU derivative (0 or 1) on the way back.
- Applying softmax and then a loss function that applies softmax again (a common library bug).
- Counting parameters without the biases.
- Assuming more layers always help. Without residual connections and normalisation, very deep networks can train worse than shallow ones.

## Key terms

- **Neuron (unit)**: computes a weighted sum of inputs plus a bias, then applies an activation function.
- **Activation function**: the nonlinear function applied to a neuron's pre-activation, such as ReLU or sigmoid.
- **Hidden layer**: a layer between input and output.
- **Backpropagation**: computing all loss gradients by applying the chain rule backwards through the network.
- **Vanishing gradient**: gradients shrinking towards zero as they flow back through many layers or time steps.
- **Convolution (in CNNs)**: sliding a small shared filter over the input to produce a feature map.
- **Stride / padding**: how far the filter moves each step / the border added around the input.
- **Pooling**: shrinking a feature map by summarising small blocks, for example taking their maximum.
- **Recurrent network**: a network that processes a sequence step by step while keeping a hidden state.
- **LSTM**: a recurrent network with gates and a cell state that eases learning long-range dependencies.
- **Residual connection**: adding a block's input to its output, x + F(x), to ease training of deep networks.

## Check yourself

1. Why can a single perceptron not learn XOR?
Answer: It separates classes with one straight line (or plane), and XOR's true and false points cannot be separated by a single line.

2. How many parameters does a dense layer from 100 inputs to 20 outputs have?
Answer: 100 × 20 weights + 20 biases = 2,020.

3. Why does a deep network need nonlinear activation functions?
Answer: Without them, any stack of linear layers equals one linear layer, so depth would add no power.

4. In Example 1, what would ∂L/∂z₂ have been if z₂ had been negative?
Answer: 0, because the ReLU derivative is 0 for negative inputs, so no gradient reaches neuron 2's weights.

5. A 28 × 28 image goes through a 5 × 5 convolution with stride 1 and no padding. What is the output size?
Answer: (28 − 5)/1 + 1 = 24, so 24 × 24.

6. Give two reasons CNNs need far fewer parameters than dense networks for images.
Answer: Local connections (each output sees only a small patch) and weight sharing (the same filter is reused at every position).

7. What problem do LSTM gates address?
Answer: Vanishing gradients in plain RNNs, which make it hard to learn links between distant steps in a sequence.

8. What does a residual connection compute, and why does it help?
Answer: x + F(x); it lets information and gradients flow directly around a block, making very deep networks trainable.

## Sources and further reading

- [Dive into Deep Learning](https://d2l.ai): chapters on multilayer perceptrons, backpropagation, convolutional networks, recurrent networks and modern CNNs, with code.
- [Simon Prince, Understanding Deep Learning](https://udlbook.github.io/udlbook/): clear figures on shallow and deep networks, gradients, initialisation and residual networks.
- [Goodfellow, Bengio and Courville, Deep Learning](https://www.deeplearningbook.org): part II covers feedforward networks, regularisation, optimisation, CNNs and RNNs in depth.
- [MIT OpenCourseWare](https://ocw.mit.edu): introductory machine learning and deep learning courses with lecture notes and exercises.
- [arXiv preprints](https://arxiv.org): original papers such as "Deep Residual Learning for Image Recognition" (He and others, 2015) and "Adam: A Method for Stochastic Optimization" (Kingma and Ba, 2014).

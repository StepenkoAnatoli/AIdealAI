---
title: Quantum computing
subject: 0613/quantum-computing
order: 1
levels: [6, 7]
sources: [arxiv, wikipedia-en, python-docs]
further_reading: [mit-ocw, feynman-lectures]
---
# Quantum computing

A quantum computer processes information using the rules of quantum mechanics: superposition, interference and entanglement. For a few carefully chosen problems, such as factoring large numbers and simulating molecules, quantum algorithms are believed to be dramatically faster than anything an ordinary computer can do. For most everyday tasks they offer no advantage at all. This lesson explains qubits, quantum gates and circuits, measurement and entanglement, outlines the two most famous algorithms (Shor's and Grover's), and describes, carefully and with dates, where the hardware stands. Some linear algebra (vectors, matrices, complex numbers) helps, but each step is explained.

## From bits to qubits

A classical bit is either 0 or 1. A **qubit** has two basis states, written |0⟩ and |1⟩ (read "ket 0" and "ket 1"), but its general state is a **superposition**:

```
|ψ⟩ = α|0⟩ + β|1⟩
```

where α and β are complex numbers called **amplitudes**, with |α|² + |β|² = 1. It is convenient to write the state as a column vector (α, β).

Superposition does *not* mean the qubit is secretly 0 or 1 and we just don't know which. Nor does it mean a qubit stores two numbers you can read out. The amplitudes govern the probabilities of what you will see when you measure, and, crucially, amplitudes can be negative or complex, so they can **cancel** each other. That cancellation, **interference**, is the resource quantum algorithms exploit.

With n qubits the state is a superposition of all 2ⁿ bit strings, so it needs 2ⁿ amplitudes to describe: 2 for one qubit, 1,024 for ten, and for 300 qubits more amplitudes than there are atoms in the observable universe (often estimated at about 10⁸⁰). This exponential description size is why simulating a large quantum system on a classical computer is so hard, the observation that led Richard Feynman, in a talk given in 1981 and published in 1982, to propose building computers out of quantum systems.

## Measurement

**Measuring** a qubit in state α|0⟩ + β|1⟩ gives 0 with probability |α|² and 1 with probability |β|² (the **Born rule**). Afterwards the qubit is left in the state matching the result: the superposition is gone. Measuring n qubits gives one n-bit string, with probability equal to the squared magnitude of its amplitude.

This is the central constraint of quantum computing. Although the state holds 2ⁿ amplitudes, one run produces only n classical bits, and you cannot copy an unknown quantum state to measure it many times (the **no-cloning theorem**). A naive approach of "try every input in superposition, then read the answer" fails: measuring returns one random input's result. A useful quantum algorithm must arrange interference so that wrong answers cancel and right answers reinforce **before** measurement.

## Gates and circuits

Quantum computations are built from **gates**, each a reversible operation on one or a few qubits. Mathematically a gate is a **unitary** matrix: it preserves the total probability of 1. Common single-qubit gates:

| Gate | Matrix (rows) | Effect |
|---|---|---|
| X (NOT) | [0 1], [1 0] | swaps \|0⟩ and \|1⟩ |
| Z | [1 0], [0 −1] | flips the sign of the \|1⟩ amplitude |
| H (Hadamard) | [1 1], [1 −1], all divided by √2 | \|0⟩ → (\|0⟩ + \|1⟩)/√2, \|1⟩ → (\|0⟩ − \|1⟩)/√2 |

The Hadamard gate creates an equal superposition from |0⟩. Applying it twice returns |0⟩ exactly: the two paths to |1⟩ have amplitudes +½ and −½ and cancel, while the paths to |0⟩ add to 1. That is interference in its simplest form.

The most important two-qubit gate is **CNOT** (controlled-NOT): it flips the second (target) qubit if the first (control) qubit is 1, and does nothing otherwise. On basis states: |00⟩ → |00⟩, |01⟩ → |01⟩, |10⟩ → |11⟩, |11⟩ → |10⟩.

A **quantum circuit** is a sequence of gates applied to a register of qubits, ending with measurements. Just as classical circuits can be built from NAND gates alone, a small **universal gate set** (for example H, CNOT and a gate called T) can approximate any quantum computation to any desired accuracy.

Because every gate is reversible, classical steps inside a quantum algorithm (such as arithmetic) must also be done reversibly, which costs extra qubits.

## Entanglement

Start with |00⟩, apply H to the first qubit to get (|00⟩ + |10⟩)/√2, then CNOT. The result is

```
(|00⟩ + |11⟩)/√2
```

a **Bell state**. Measuring gives 00 or 11, each with probability ½, never 01 or 10. The two qubits are **entangled**: their joint state cannot be written as "a state for qubit 1" combined with "a state for qubit 2". Measuring one instantly tells you what a measurement of the other will show, however far apart they are.

Entanglement does not allow faster-than-light messages: each person, looking only at their own qubit, sees a fair random coin, and the correlation only appears when results are compared over an ordinary channel. Experiments testing **Bell inequalities**, recognised by the 2022 Nobel Prize in Physics (Aspect, Clauser and Zeilinger), confirm that these correlations are stronger than any classical "hidden plan" could produce.

For computing, entanglement is what lets the 2ⁿ amplitudes of n qubits behave as one joint object. A computation that never creates much entanglement can usually be simulated efficiently on a classical computer, so entanglement is necessary (though not sufficient) for quantum speed-ups.

## Algorithms: Shor and Grover in outline

**Shor's algorithm** (Peter Shor, 1994) factors an n-bit integer in time polynomial in n. The best known classical method, the general number field sieve, takes time that grows faster than any polynomial in n (sub-exponential). The outline:

1. Factoring N reduces, by classical number theory, to finding the **period** r of the function f(x) = aˣ mod N for a randomly chosen a.
2. A quantum register is put into a superposition over many values of x, and f(x) is computed reversibly into a second register.
3. The **quantum Fourier transform** makes the amplitudes interfere so that measurement yields, with good probability, information about 1/r.
4. Classical post-processing (continued fractions) recovers r, and then a greatest-common-divisor computation usually reveals a factor of N.

The security of the widely used RSA encryption, and of elliptic-curve cryptography (which Shor's ideas also break), rests on such problems being hard. That is why governments and companies are moving to **post-quantum cryptography**: new classical algorithms believed to resist quantum attacks. In August 2024 the US National Institute of Standards and Technology (NIST) published its first three post-quantum standards, FIPS 203, 204 and 205.

**Grover's algorithm** (Lov Grover, 1996) searches an unstructured list of N items for a marked one, given an "oracle" that recognises it, using about (π/4)√N oracle calls instead of the roughly N/2 expected classically. Each round flips the sign of the marked item's amplitude and then reflects all amplitudes about their average, steadily moving probability onto the marked item. Too many rounds overshoot (worked example 2). The speed-up is only quadratic, and it is provably optimal for unstructured search, so Grover's algorithm does not make NP-complete problems easy. For symmetric cryptography such as AES, its practical effect is roughly to halve the security level in bits, which is why longer keys (for example 256-bit) are recommended.

Other promising applications include simulating molecules and materials, Feynman's original motivation. For many proposed uses, including optimisation and machine learning, whether there is a practical speed-up is still actively researched and disputed.

## The state of the hardware (as of late 2025)

Written in December 2026, this section covers milestones up to late 2025; the field moves quickly, so check recent sources.

Building qubits is hard because quantum states are fragile: tiny interactions with the environment cause **decoherence**, and every gate has a small error rate. Several physical approaches compete, with different trade-offs in speed, error rates and connectivity: **superconducting circuits** cooled close to absolute zero (Google, IBM and others), **trapped ions** held by electromagnetic fields (for example Quantinuum and IonQ), **neutral atoms** held by laser beams, **photons**, and **spins in silicon**. Microsoft has pursued "topological" qubits; its 2025 claims about them have been disputed by other physicists.

Selected milestones:

- **2001**: a team at IBM factored 15 = 3 × 5 using Shor's algorithm on a 7-qubit nuclear magnetic resonance device, a proof of principle.
- **2019**: Google reported that its 53-qubit Sycamore processor performed a random-sampling task in about 200 seconds that it estimated would take a supercomputer 10,000 years. IBM argued a classical computer could do it in days, and later classical methods narrowed the gap further.
- **2023**: IBM announced Condor, a processor with 1,121 superconducting qubits, while shifting its emphasis towards lower error rates rather than raw qubit count.
- **December 2024**: Google announced its 105-qubit Willow chip and reported quantum error correction "below threshold": making the error-correcting code larger made the stored logical qubit *more* reliable, a long-sought milestone. Critics noted that the logical error rate (about 0.14% per cycle) remained far above what large algorithms need, and that the demonstration covered storing information rather than full logical computation.
- **May 2025**: a revised estimate by Craig Gidney (Google) suggested that factoring a 2048-bit RSA number might need fewer than one million noisy physical qubits running for under a week, assuming error rates of 0.1%, down from about 20 million qubits in a 2019 estimate. No existing machine is anywhere near this.

The key idea for scaling is **quantum error correction**: encoding one reliable **logical qubit** in many physical qubits (often hundreds to thousands, depending on the error rate) and continually detecting and correcting errors without measuring the encoded information directly. Today's devices, with tens to a thousand or so noisy physical qubits, are often called **NISQ** (noisy intermediate-scale quantum) machines, a term coined by John Preskill in 2018. Claims of "quantum advantage" on such devices have so far involved specialised tasks without direct practical use, and several have been matched by improved classical algorithms. Most researchers expect cryptographically relevant machines to need many more years of progress, but published timelines vary widely, and none can be stated with confidence.

## Worked examples

Examples 1 and 2 use NumPy to simulate tiny quantum states on an ordinary computer; each extra qubit doubles the state vector's size.

**Example 1: superposition, interference and a Bell state.**

```python
import numpy as np

ket0 = np.array([1, 0], dtype=complex)
H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
I = np.eye(2)
CNOT = np.array([[1, 0, 0, 0],      # basis order |00>, |01>, |10>, |11>
                 [0, 1, 0, 0],      # first qubit is the control
                 [0, 0, 0, 1],
                 [0, 0, 1, 0]])

def probs(state, n):
    return {format(i, f"0{n}b"): round(float(abs(a) ** 2), 3)
            for i, a in enumerate(state) if abs(a) > 1e-9}

plus = H @ ket0
print("H|0>:", probs(plus, 1))
print("H H|0>:", probs(H @ plus, 1))           # interference brings back |0>

state = np.kron(ket0, ket0)                   # |00>
state = np.kron(H, I) @ state                 # superpose the first qubit
state = CNOT @ state                          # entangle
print("Bell state:", probs(state, 2))

rng = np.random.default_rng(seed=1)
samples = rng.choice(4, size=1000, p=np.abs(state) ** 2)
counts = {format(k, "02b"): int(np.sum(samples == k)) for k in range(4)}
print("1000 measurements:", counts)
```

Output (with NumPy 2.x; the last line's counts may differ slightly with other versions, but 01 and 10 never appear):

```
H|0>: {'0': 0.5, '1': 0.5}
H H|0>: {'0': 1.0}
Bell state: {'00': 0.5, '11': 0.5}
1000 measurements: {'00': 507, '01': 0, '10': 0, '11': 493}
```

H|0⟩ has amplitudes (1/√2, 1/√2), so probabilities ½ each. Applying H again gives amplitude (1/√2)(1/√2) + (1/√2)(1/√2) = 1 for |0⟩ and (1/√2)(1/√2) − (1/√2)(1/√2) = 0 for |1⟩. `np.kron` combines single-qubit states and gates into two-qubit ones (the **tensor product**). After H on the first qubit the state is (|00⟩ + |10⟩)/√2, and CNOT turns |10⟩ into |11⟩. The simulated measurements split roughly evenly between 00 and 11.

**Example 2: Grover's search over 8 items.**

```python
import numpy as np

n = 3                      # 3 qubits: N = 8 possible items
N = 2 ** n
marked = 5                 # the item the oracle recognises (binary 101)

state = np.full(N, 1 / np.sqrt(N))           # Hadamards on |000>: equal superposition
oracle = np.eye(N)
oracle[marked, marked] = -1                  # flip the sign of the marked item
s = state.copy()
diffusion = 2 * np.outer(s, s) - np.eye(N)   # "inversion about the mean"

for step in range(1, 4):
    state = diffusion @ (oracle @ state)
    print(step, round(float(state[marked] ** 2), 4))
```

Output:

```
1 0.7812
2 0.9453
3 0.3301
```

Initially each item has probability 1/8 = 0.125. Theory: let θ be the angle with sin θ = 1/√8, so θ ≈ 0.3614 radians; after k rounds the marked item's probability is sin²((2k + 1)θ). That gives sin²(3θ) = 0.78125, sin²(5θ) ≈ 0.9453 and sin²(7θ) ≈ 0.3301, matching the simulation. The best number of rounds is about (π/4)√8 ≈ 2.2, so 2 rounds; a third overshoots and probability drops. A classical search needs on average about 4 or 5 checks for 8 items; the advantage becomes significant only for very large N.

**Example 3: the arithmetic behind Shor's algorithm, for N = 15.** Take a = 7. Compute powers of 7 modulo 15, multiplying by 7 each time: 7¹ = 7; 7² = 49 ≡ 4; 7³ ≡ 4 × 7 = 28 ≡ 13; 7⁴ ≡ 13 × 7 = 91 ≡ 1 (all mod 15). So the period is r = 4. Since r is even, compute 7^(r/2) = 7² = 49. Then gcd(49 − 1, 15) = gcd(48, 15) = 3 and gcd(49 + 1, 15) = gcd(50, 15) = 5, and indeed 15 = 3 × 5. The only step a quantum computer speeds up is finding r; for a 2048-bit N the powers cycle with a period far too large to find by listing them.

## Common mistakes

- Saying a qubit "is 0 and 1 at the same time" and so a quantum computer "tries every answer at once". Measurement returns only one outcome; the power comes from interference.
- Believing quantum computers will be faster at everything. Speed-ups are known only for particular problem structures.
- Thinking Grover's algorithm solves NP-complete problems in polynomial time. It gives only a square-root speed-up.
- Thinking entanglement can send messages faster than light.
- Comparing machines by physical qubit count alone. Error rates, connectivity and the number of logical qubits matter more.
- Treating company announcements as settled facts. Look for peer-reviewed papers and independent responses.

## Key terms

- **qubit**: a two-level quantum system, the basic unit of quantum information.
- **superposition**: a state that is a weighted combination of basis states.
- **amplitude**: the complex weight of a basis state; its squared magnitude is a probability.
- **interference**: amplitudes adding or cancelling.
- **measurement**: reading a qubit, which gives a random classical result and ends the superposition.
- **unitary gate**: a reversible operation on qubits that preserves total probability.
- **Hadamard gate**: turns |0⟩ into an equal superposition.
- **CNOT**: flips a target qubit when the control qubit is 1.
- **entanglement**: a joint state of several qubits that cannot be split into separate states.
- **Bell state**: a maximally entangled two-qubit state such as (|00⟩ + |11⟩)/√2.
- **no-cloning theorem**: an unknown quantum state cannot be copied.
- **decoherence**: loss of quantum behaviour through interaction with the environment.
- **logical qubit**: a reliable qubit encoded in many physical qubits by error correction.
- **NISQ**: noisy intermediate-scale quantum, today's devices without full error correction.
- **post-quantum cryptography**: classical encryption designed to resist quantum attacks.

## Check yourself

1. A qubit is in state 0.6|0⟩ + 0.8|1⟩. What are the measurement probabilities?
Answer: 0.36 for 0 and 0.64 for 1, which add to 1.

2. How many amplitudes describe a general state of 20 qubits?
Answer: 2²⁰ = 1,048,576.

3. Why does applying H twice to |0⟩ give |0⟩ with certainty?
Answer: the two contributions to |1⟩ have opposite signs and cancel, while those to |0⟩ add up to 1: interference.

4. In the Bell state (|00⟩ + |11⟩)/√2, the first qubit is measured and gives 1. What will the second give?
Answer: 1, with certainty.

5. Roughly how many oracle calls does Grover's algorithm need for a list of one million items?
Answer: about (π/4) × √1,000,000 ≈ 785, compared with about 500,000 on average classically.

6. Which part of Shor's algorithm needs the quantum computer, and which parts are classical?
Answer: finding the period r of aˣ mod N needs the quantum computer (via the quantum Fourier transform); choosing a, recovering r from the measurement and the gcd steps are classical.

7. What did Google's Willow announcement in December 2024 demonstrate, and what did it not?
Answer: it showed error correction below threshold, with larger codes giving more reliable stored logical qubits; it did not show large, useful error-corrected computations, and the logical error rate was still far too high for algorithms such as Shor's.

8. Why are organisations adopting post-quantum cryptography before large quantum computers exist?
Answer: encrypted data recorded today could be decrypted later once such machines exist, and replacing cryptography across systems takes many years.

## Sources and further reading
- [arXiv preprints](https://arxiv.org): the quantum physics section (quant-ph), including Shor's paper "Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer", Grover's "A fast quantum mechanical algorithm for database search", Preskill's "Quantum Computing in the NISQ era and beyond" and Gidney's 2025 "How to factor 2048 bit RSA integers with less than a million noisy qubits".
- [MIT OpenCourseWare](https://ocw.mit.edu): courses on quantum computation and quantum information science.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Qubit", "Quantum logic gate", "Quantum entanglement", "Shor's algorithm", "Grover's algorithm", "Quantum error correction" and "Post-quantum cryptography".
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume III, on the basic ideas of quantum mechanics such as amplitudes and two-state systems.
- [Python documentation](https://docs.python.org/3/): the `cmath` module and the tutorial, for working with complex numbers when writing your own small simulations.

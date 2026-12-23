---
title: Eigenvalues and the singular value decomposition
subject: 0541/linear-algebra
order: 3
levels: [6, 7]
sources: [hefferon-linear-algebra, d2l, wikipedia-en, proofwiki]
further_reading: [mit-ocw]
---
# Eigenvalues and the singular value decomposition

A matrix can look like a tangle of numbers, yet most matrices hide a simple structure: a few special directions along which they only stretch. This lesson finds those directions. We revisit eigenvalues and eigenvectors, use them to diagonalise a matrix and compute its powers, meet the especially well-behaved symmetric matrices, and then reach the **singular value decomposition** (SVD), which works for every matrix, square or not. The SVD tells us how to approximate a large matrix by a much smaller one, which is the idea behind principal component analysis (PCA), image compression, recommender systems and LoRA, a widely used method for fine-tuning large language models cheaply.

## Eigenvalues and eigenvectors again

Recall from lesson 1: a non-zero vector `v` is an **eigenvector** of a square matrix `A` with **eigenvalue** `λ` if `Av = λv`. The eigenvalues are the roots of the **characteristic polynomial** `det(A - λI) = 0`, which for an `n × n` matrix has degree `n`. So an `n × n` matrix has `n` eigenvalues, counted with repetition, though some may be complex numbers.

Useful facts:

- The eigenvalues add up to the **trace** (sum of the diagonal) and multiply to the **determinant**.
- A matrix is invertible exactly when 0 is not an eigenvalue.
- For a triangular matrix the eigenvalues are just the diagonal entries.
- `A^k` has eigenvalues `λ^k` with the same eigenvectors; `A^(-1)` has eigenvalues `1/λ`.

For each eigenvalue, the eigenvectors (together with 0) form a subspace, the **eigenspace**, which is the kernel of `A - λI`. The number of times `λ` is a root of the characteristic polynomial is its **algebraic multiplicity**; the dimension of its eigenspace is its **geometric multiplicity**. The second is never larger than the first, and it can be smaller.

Not every real matrix has real eigenvalues. The rotation by 90°, `[[0, -1], [1, 0]]`, turns every non-zero vector to a new direction, and indeed its characteristic polynomial `λ^2 + 1` has roots `±i`. Complex eigenvalues signal rotation.

## Diagonalisation

Suppose an `n × n` matrix `A` has `n` independent eigenvectors `v_1, ..., v_n` with eigenvalues `λ_1, ..., λ_n`. Put the eigenvectors as the columns of `P` and the eigenvalues on the diagonal of `D`. Then `AP = PD`, so

`A = P D P^(-1)`

This is **diagonalisation**. In the basis of eigenvectors the map is pure stretching, as we saw at the end of lesson 2. Its great use is computing powers:

`A^k = P D^k P^(-1)`

and `D^k` just raises each diagonal entry to the power `k`. This turns a thousand matrix multiplications into one.

**When does it work?** A matrix is diagonalisable exactly when every eigenvalue's geometric multiplicity equals its algebraic multiplicity, that is, when there are enough eigenvectors to make a basis. A sufficient condition is that the `n` eigenvalues are all different. The classic failure is the **shear** `[[1, 1], [0, 1]]`: its only eigenvalue is 1 (twice), but its eigenvectors are only the multiples of `(1, 0)`, a single line. There is no eigenbasis, so it cannot be diagonalised. (The general replacement, the Jordan form, is beyond this lesson.)

**Long-run behaviour.** If `x_(k+1) = A x_k`, write the starting vector in the eigenbasis, `x_0 = c_1 v_1 + ... + c_n v_n`. Then

`x_k = c_1 λ_1^k v_1 + ... + c_n λ_n^k v_n`

As `k` grows, the term with the largest `|λ|` dominates. The Fibonacci numbers follow `(F_(k+1), F_k) = [[1, 1], [1, 0]] (F_k, F_(k-1))`; that matrix has eigenvalues `(1 + sqrt 5)/2 ≈ 1.618` (the golden ratio) and `(1 - sqrt 5)/2 ≈ -0.618`. So Fibonacci numbers grow by a factor approaching 1.618 each step. The same reasoning explains Markov chains settling to a steady state (eigenvalue 1) and why the **power method**, which simply multiplies a vector by `A` again and again, finds the dominant eigenvector. Ranking web pages by links was originally built on such a dominant eigenvector.

## Symmetric matrices and the spectral theorem

A matrix is **symmetric** if `A^T = A`. Symmetric matrices appear everywhere: covariance matrices, the Hessian matrices of second derivatives used in optimisation, and the matrix `A^T A` for any `A`. They behave beautifully, as the **spectral theorem** states:

A real symmetric matrix has only real eigenvalues, and it has an orthonormal basis of eigenvectors. So it can be written

`A = Q Λ Q^T`

with `Q` orthogonal (its columns are orthonormal eigenvectors) and `Λ` diagonal.

Because `Q^(-1) = Q^T`, no messy inverse is needed. Eigenvectors for different eigenvalues are automatically perpendicular. Geometrically, a symmetric matrix stretches space along perpendicular axes, turning a circle into an ellipse whose axes are the eigenvectors and whose semi-axis lengths are the absolute values of the eigenvalues.

Equivalently, `A = λ_1 q_1 q_1^T + ... + λ_n q_n q_n^T`, a sum of simple rank-1 pieces, each a projection onto one eigenvector scaled by its eigenvalue.

A symmetric matrix is **positive definite** if `x^T A x > 0` for every non-zero `x`, which happens exactly when all its eigenvalues are positive (and **positive semidefinite** if they are all at least 0). Covariance matrices are always positive semidefinite. In optimisation, a positive definite Hessian at a critical point means a local minimum: the function curves upward in every direction.

## The singular value decomposition

Eigenvectors require a square matrix, and even then they may fail to exist or be non-orthogonal. The **singular value decomposition** removes all these limits. Every real `m × n` matrix `A` can be written

`A = U Σ V^T`

where `U` (`m × m`) and `V` (`n × n`) are orthogonal and `Σ` is `m × n` and zero except for the non-negative **singular values** `σ_1 ≥ σ_2 ≥ ... ≥ 0` on its diagonal. The columns `u_i` of `U` and `v_i` of `V` are the **left** and **right singular vectors**.

**Geometric meaning.** Every linear map is: rotate or reflect (`V^T`), stretch along the axes by the singular values (`Σ`), rotate or reflect again (`U`). The unit circle always maps to an ellipse whose semi-axes have lengths `σ_1, σ_2, ...`. The relations `A v_i = σ_i u_i` say that the right singular vectors are perpendicular inputs that map to perpendicular outputs.

**How to find it.** Since `A^T A = V Σ^T Σ V^T`, the right singular vectors are the eigenvectors of the symmetric matrix `A^T A`, and the singular values are the square roots of its eigenvalues. Then `u_i = A v_i / σ_i` for each non-zero `σ_i`. (Software uses cleverer and more accurate algorithms, but this is the idea.)

What the SVD reveals:

- The **rank** of `A` is the number of non-zero singular values.
- `σ_1` is the largest factor by which `A` can stretch a vector, the **operator norm** `‖A‖_2`.
- The ratio `σ_1 / σ_n` is the **condition number**, which measures how much errors can be amplified when solving `Ax = b`.
- For a symmetric positive semidefinite matrix, the SVD and the eigendecomposition coincide.

## Low-rank approximation

Writing out the matrix product gives the SVD as a sum of rank-1 layers:

`A = σ_1 u_1 v_1^T + σ_2 u_2 v_2^T + ... + σ_r u_r v_r^T`

ordered from most to least important. Keep only the first `k` terms and call the result `A_k`. The **Eckart-Young theorem** (1936) says that `A_k` is the **best possible rank-`k` approximation** to `A`, whether error is measured by the operator norm or by the Frobenius norm (the square root of the sum of squared entries). The errors are exactly

`‖A - A_k‖_2 = σ_(k+1)` and `‖A - A_k‖_F = sqrt(σ_(k+1)^2 + ... + σ_r^2)`

Since `‖A‖_F^2 = σ_1^2 + ... + σ_r^2`, the fraction of the "energy" kept by `A_k` is `(σ_1^2 + ... + σ_k^2) / (σ_1^2 + ... + σ_r^2)`.

Why this matters: an `m × n` matrix has `mn` numbers, but `A_k` needs only `k(m + n + 1)` (the `k` singular values and vectors). For a 1000 × 1000 greyscale image and `k = 50`, that is about 100,000 numbers instead of 1,000,000. Real data matrices often have singular values that fall off quickly, so a small `k` captures most of the structure and throws away mostly noise. Recommender systems use this: the ratings matrix of users by films is approximated by a low-rank product of "user taste" and "film profile" factors.

## PCA and why LoRA works

**Principal component analysis.** Put `N` data points, each with `d` features, as the rows of a matrix and subtract the mean of each column (centring). The **covariance matrix** is `C = X^T X / (N - 1)`, symmetric and positive semidefinite. Its eigenvectors, called **principal components**, are the perpendicular directions of greatest variance, and each eigenvalue is the variance of the data along its component. Projecting onto the first few components gives the most faithful low-dimensional picture of the data. Equivalently, the principal components are the right singular vectors of the centred `X`, and in practice PCA is computed with the SVD. PCA is used to visualise high-dimensional data, compress features and remove noise.

**LoRA.** Large language models contain weight matrices with millions of entries each. Fine-tuning a model for a new task normally changes every one of them, which is expensive to train and to store. **LoRA** (Low-Rank Adaptation), introduced by Edward Hu and colleagues at Microsoft in 2021, keeps the original weight matrix `W` (size `d × k`) frozen and learns only a correction of low rank:

`W' = W + ΔW`, with `ΔW = B A`, `B` of size `d × r`, `A` of size `r × k`, and `r` small (often 4 to 64).

The update `BA` has rank at most `r`, and it needs only `r(d + k)` trainable numbers instead of `dk`. The authors reported that, for GPT-3 with 175 billion parameters, LoRA cut the number of trainable parameters by about 10,000 times compared with full fine-tuning, while matching its quality on the tasks they tested.

Why should such a drastic restriction work? The SVD gives the intuition. A pre-trained model already contains most of what it needs; adapting it to a task seems to require changes along only a few important directions. If the ideal update `ΔW` has singular values that drop off quickly, then by Eckart-Young a rank-`r` matrix captures almost all of it. The LoRA paper studied the learned updates and found evidence for this low "intrinsic rank". It is an empirical finding rather than a theorem: for tasks far from what the model learned in pre-training, a larger rank may be needed. Practical details from the paper: `B` starts at zero, so training begins from exactly the original model, and after training `BA` can be added into `W`, so the adapted model runs as fast as the original.

## Worked examples

**Example 1: powers by diagonalisation.** Compute `A^10` for `A = [[2, 1], [1, 2]]`.

1. Characteristic polynomial: `(2 - λ)^2 - 1 = λ^2 - 4λ + 3 = (λ - 3)(λ - 1)`. Eigenvalues 3 and 1 (sum 4 = trace, product 3 = determinant).
2. Eigenvectors: `(1, 1)` for 3, `(1, -1)` for 1. They are perpendicular, as the spectral theorem promises. Normalised, `Q = (1/sqrt 2) [[1, 1], [1, -1]]`.
3. `A^10 = Q diag(3^10, 1^10) Q^T`. Multiplying out gives entries `(3^10 + 1)/2` on the diagonal and `(3^10 - 1)/2` off it.
4. `3^10 = 59049`, so `A^10 = [[29525, 29524], [29524, 29525]]`.

**Example 2: an SVD by hand.** Find the SVD of `A = [[3, 0], [4, 5]]` and its best rank-1 approximation.

1. `A^T A = [[25, 20], [20, 25]]`, with eigenvalues `45` (eigenvector `(1, 1)/sqrt 2`) and `5` (eigenvector `(1, -1)/sqrt 2`).
2. Singular values: `σ_1 = sqrt 45 = 3 sqrt 5 ≈ 6.708` and `σ_2 = sqrt 5 ≈ 2.236`. Check: `σ_1 σ_2 = 15 = |det A|`.
3. `u_1 = A v_1 / σ_1 = (3, 9)/sqrt 2 / sqrt 45 = (1, 3)/sqrt 10`, and `u_2 = A v_2 / σ_2 = (3, -1)/sqrt 10`.
4. Rank-1 approximation: `A_1 = σ_1 u_1 v_1^T = 3 sqrt 5 × (1, 3)(1, 1)^T / sqrt 20 = 1.5 × [[1, 1], [3, 3]] = [[1.5, 1.5], [4.5, 4.5]]`.
5. Error: `A - A_1 = [[1.5, -1.5], [-0.5, 0.5]]`, whose Frobenius norm is `sqrt(2.25 + 2.25 + 0.25 + 0.25) = sqrt 5 = σ_2`, as Eckart-Young predicts. `A_1` keeps `45/50 = 90%` of the energy.

**Example 3: PCA on five points.** Data: `(1, 2), (2, 3), (3, 5), (4, 4), (5, 6)`.

1. Mean `(3, 4)`. Centred points: `(-2, -2), (-1, -1), (0, 1), (1, 0), (2, 2)`.
2. Covariance (dividing by `N - 1 = 4`): variance of x `= 10/4 = 2.5`, variance of y `= 10/4 = 2.5`, covariance `= 9/4 = 2.25`. So `C = [[2.5, 2.25], [2.25, 2.5]]`.
3. Eigenvalues `2.5 ± 2.25`, that is `4.75` and `0.25`, with eigenvectors `(1, 1)/sqrt 2` and `(1, -1)/sqrt 2`.
4. The first principal component, along the diagonal, explains `4.75 / 5 = 95%` of the variance. Projecting each point onto it gives the one-dimensional scores `-2.83, -1.41, 0.71, 0.71, 2.83`, whose variance is indeed `19/4 = 4.75`.

**Example 4: counting LoRA parameters.** A weight matrix is 4096 × 4096 and LoRA uses rank `r = 8`.

1. Full fine-tuning trains `4096 × 4096 = 16,777,216` numbers.
2. LoRA trains `B` (4096 × 8) and `A` (8 × 4096): `8 × (4096 + 4096) = 65,536` numbers.
3. Ratio: `65,536 / 16,777,216 ≈ 0.39%`, a 256-fold saving for this one matrix.

## Common mistakes

- Assuming every square matrix is diagonalisable. The shear `[[1, 1], [0, 1]]` is not.
- Thinking repeated eigenvalues prevent diagonalisation. The identity matrix has eigenvalue 1 repeated and is already diagonal; what matters is having enough eigenvectors.
- Confusing eigenvalues with singular values. They agree only for symmetric positive semidefinite matrices; for `[[3, 0], [4, 5]]` the eigenvalues are 3 and 5 but the singular values are about 6.708 and 2.236.
- Forgetting to centre data before PCA, which makes the first component point at the mean instead of along the spread.
- Using PCA on features with very different units without standardising them; the feature with the largest numbers dominates.
- Believing a low-rank approximation is exact. It discards the smaller singular values; the error is exactly what they measure.
- Treating LoRA's low-rank assumption as guaranteed. It is well supported in practice but not a theorem.

## Key terms

- **Characteristic polynomial**: `det(A - λI)`, whose roots are the eigenvalues.
- **Eigenspace**: all eigenvectors for one eigenvalue, plus the zero vector.
- **Diagonalisation**: writing `A = P D P^(-1)` with `D` diagonal.
- **Spectral theorem**: a real symmetric matrix equals `Q Λ Q^T` with `Q` orthogonal and real `Λ`.
- **Positive definite**: symmetric with `x^T A x > 0` for all non-zero `x`; all eigenvalues positive.
- **Singular value decomposition**: `A = U Σ V^T` with orthogonal `U, V` and non-negative diagonal `Σ`.
- **Singular values**: the square roots of the eigenvalues of `A^T A`.
- **Condition number**: `σ_max / σ_min`, a measure of sensitivity to errors.
- **Eckart-Young theorem**: truncating the SVD gives the best low-rank approximation.
- **Principal component**: a direction of greatest remaining variance in data; an eigenvector of the covariance matrix.
- **LoRA**: fine-tuning by learning a low-rank update `BA` to frozen weights.

## Check yourself

1. A 3 × 3 matrix has eigenvalues 2, 2 and 5. What are its trace and determinant?
Answer: Trace `2 + 2 + 5 = 9`; determinant `2 × 2 × 5 = 20`.

2. Is `[[5, 0], [0, 5]]` diagonalisable? Is `[[5, 1], [0, 5]]`?
Answer: The first is already diagonal. The second has eigenvalue 5 twice but only one line of eigenvectors, so it is not diagonalisable.

3. Why are the eigenvectors of a covariance matrix perpendicular?
Answer: A covariance matrix is symmetric, and the spectral theorem gives symmetric matrices an orthonormal basis of eigenvectors.

4. A matrix has singular values 10, 3, 1 and 0. What is its rank, and what is the error (in the operator norm) of its best rank-2 approximation?
Answer: Rank 3 (three non-zero singular values). The error is `σ_3 = 1`.

5. What fraction of the energy does the best rank-1 approximation keep if the singular values are 4, 2 and 1?
Answer: `16 / (16 + 4 + 1) = 16/21 ≈ 76%`.

6. How many trainable numbers does LoRA with rank 16 need for a 1024 × 4096 weight matrix?
Answer: `16 × (1024 + 4096) = 81,920`, compared with `4,194,304` for full fine-tuning (about 2%).

7. Why does LoRA start with `B = 0`?
Answer: So that `BA = 0` at the start and the adapted model begins exactly equal to the pre-trained one; training then moves it only as far as the task requires.

## Sources and further reading
- [Jim Hefferon, Linear Algebra](https://hefferon.net/linearalgebra): the chapter on similarity, diagonalisability and eigenvalues, including the Jordan form for those who want more.
- [MIT OpenCourseWare](https://ocw.mit.edu): course 18.06 lectures on diagonalisation, symmetric matrices and the SVD, and course 18.065 on matrix methods in data analysis and machine learning.
- [Dive into Deep Learning](https://d2l.ai): the mathematics appendix on eigendecompositions, and chapters on fine-tuning pretrained models.
- [English Wikipedia](https://en.wikipedia.org): articles "Singular value decomposition", "Low-rank approximation", "Principal component analysis" and "Spectral theorem".
- [ProofWiki](https://proofwiki.org): proofs that symmetric matrices have real eigenvalues and orthogonal eigenvectors.

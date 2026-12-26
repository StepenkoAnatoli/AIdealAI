---
title: Vector spaces and linear maps
subject: 0541/linear-algebra
order: 2
levels: [6]
sources: [hefferon-linear-algebra, proofwiki, wikipedia-en, d2l]
further_reading: [mit-ocw]
---
# Vector spaces and linear maps

The first lesson treated vectors as lists of numbers and matrices as grids. This lesson steps back and asks what those objects have in common with polynomials, functions and signals, all of which can also be added and scaled. The answer is the idea of a **vector space**. We define span, linear independence, basis and dimension; study linear maps and the rank-nullity theorem, which counts how much a map keeps and how much it destroys; see how the same map looks different in different coordinates; and finally add geometry back in with inner products, orthogonality and the Gram-Schmidt process. These ideas are the grammar behind least squares, signal processing and the embeddings used in machine learning.

## Vector spaces and subspaces

A **vector space** (over the real numbers) is a set `V` of objects, called vectors, together with an addition and a scalar multiplication that behave the way you expect: addition is commutative and associative, there is a zero vector `0` with `v + 0 = v`, every `v` has a negative `-v`, and scaling distributes over addition, so `c(u + v) = cu + cv` and `(c + d)v = cv + dv`. Also `1v = v` and `c(dv) = (cd)v`. That is the whole definition: eight or so rules, all familiar from ordinary arithmetic.

What makes the definition powerful is how many things satisfy it:

| Space | Its "vectors" | Dimension |
|---|---|---|
| `R^n` | lists of `n` real numbers | `n` |
| `P_2` | polynomials `a + bx + cx^2` | 3 |
| `M_{2×2}` | 2 × 2 matrices | 4 |
| `C[0, 1]` | continuous functions on `[0, 1]` | infinite |

Anything you prove about vector spaces in general holds for all of these at once.

A **subspace** is a subset `W` of `V` that is itself a vector space under the same operations. To check, you need only three things: `W` contains `0`, `W` is closed under addition (if `u, w` are in `W` then so is `u + w`), and `W` is closed under scaling. In `R^3`, the subspaces are exactly `{0}`, lines through the origin, planes through the origin, and `R^3` itself. A plane that misses the origin, such as `z = 1`, is not a subspace: it does not contain `0`, and adding two of its points gives `z = 2`.

## Span, independence, basis and dimension

The **span** of vectors `v_1, ..., v_k` is the set of all their linear combinations `c_1 v_1 + ... + c_k v_k`. A span is always a subspace. We say the vectors **span** `V` if their span is all of `V`.

The vectors are **linearly independent** if the only way to make the zero vector is the trivial way:

`c_1 v_1 + ... + c_k v_k = 0` only when `c_1 = ... = c_k = 0`.

Otherwise they are **dependent**, which means at least one of them is a combination of the others and so adds nothing new to the span. In practice you test independence by putting the vectors as columns of a matrix and row reducing: they are independent exactly when every column gets a pivot, that is, when the rank equals the number of vectors.

A **basis** of `V` is a list of vectors that is both independent and spanning. It is a minimal spanning set and, equivalently, a maximal independent set. Its key property: every vector in `V` can be written as a combination of basis vectors in **exactly one** way. Those unique coefficients are the vector's **coordinates** in that basis.

The **standard basis** of `R^3` is `e_1 = (1, 0, 0)`, `e_2 = (0, 1, 0)`, `e_3 = (0, 0, 1)`. For `P_2` a natural basis is `1, x, x^2`, so the polynomial `4 - x + 7x^2` has coordinates `(4, -1, 7)`.

A central theorem says that **every basis of a given space has the same number of vectors**. That number is the **dimension**. Consequences worth remembering for an `n`-dimensional space:

- More than `n` vectors must be dependent.
- Fewer than `n` vectors cannot span.
- Exactly `n` vectors are independent if and only if they span, so you only need to check one of the two.

## Linear maps

A function `T : V → W` between vector spaces is **linear** if

`T(u + v) = T(u) + T(v)` and `T(cv) = c T(v)` for all vectors and scalars.

Linear maps preserve the structure of the space: straight lines through the origin go to straight lines (or to a point), and the origin stays put, since `T(0) = 0`. Examples:

- Any `m × n` matrix `A`, via `x ↦ Ax`.
- Rotation of the plane about the origin, or reflection in a line through it.
- Differentiation `D` on polynomials: `D(p + q) = p' + q'` and `D(cp) = c p'`.

Translation `x ↦ x + (1, 0)` is **not** linear, because it moves the origin. The function `x ↦ x^2` on the real line is not linear either.

Once you choose bases, **every linear map between finite-dimensional spaces is a matrix**. The recipe: apply `T` to each basis vector of `V`, write the result in coordinates of the basis of `W`, and use these as the columns. For differentiation on `P_2` with basis `1, x, x^2`: `D(1) = 0`, `D(x) = 1`, `D(x^2) = 2x`, so

```
D = | 0  1  0 |
    | 0  0  2 |
    | 0  0  0 |
```

Check on `4 - x + 7x^2`: `D(4, -1, 7) = (-1, 14, 0)`, which is `-1 + 14x`, the correct derivative. Composing maps corresponds to multiplying their matrices.

## Kernel, image and the rank-nullity theorem

Two subspaces come with every linear map `T : V → W`:

- The **kernel** (or null space) `ker T` is everything sent to zero: `{v : T(v) = 0}`. It is a subspace of `V`.
- The **image** (or range) `im T` is everything that gets hit: `{T(v) : v in V}`. It is a subspace of `W`.

Their dimensions are the **nullity** and the **rank**. For a matrix, the image is the column space, so the rank is the number of independent columns, the same rank as in lesson 1.

The **rank-nullity theorem** says that for `V` of finite dimension

`dim V = rank T + nullity T`

In words: each input dimension either survives into the output or gets crushed to zero, and none is lost from the count. For differentiation on `P_2`, the kernel is the constant polynomials (dimension 1) and the image is polynomials of degree at most 1 (dimension 2); indeed `3 = 2 + 1`.

The theorem has quick but strong consequences:

- `T` is **one-to-one** exactly when the kernel is `{0}`, because `T(u) = T(v)` means `T(u - v) = 0`.
- For a square matrix, one-to-one, onto, invertible, rank `n`, kernel `{0}` and non-zero determinant are all the same condition.

## Change of basis

A vector is not the same thing as its list of coordinates; coordinates depend on the basis. Take the basis `b_1 = (1, 1)`, `b_2 = (1, -1)` of `R^2`. The vector `(5, 1)` equals `3 b_1 + 2 b_2`, so its coordinates in this basis are `(3, 2)`, not `(5, 1)`.

Put the new basis vectors as the columns of a matrix `P`. Then

`x = P [x]_B` and `[x]_B = P^(-1) x`

where `[x]_B` is the coordinate list in the new basis. If a linear map has matrix `A` in standard coordinates, its matrix in the new basis is

`A_B = P^(-1) A P`

Read this right to left: convert new coordinates to standard ones (`P`), apply the map (`A`), convert back (`P^(-1)`). Matrices related this way are called **similar**; they describe the same map and share rank, determinant, trace and eigenvalues.

The point of changing basis is to make a map simple. The matrix `A = [[3, 1], [1, 3]]` looks mixed up in standard coordinates, but `A b_1 = (4, 4) = 4 b_1` and `A b_2 = (2, -2) = 2 b_2`. In the basis `b_1, b_2` the map just stretches by 4 along one axis and by 2 along the other, so `A_B = [[4, 0], [0, 2]]`. Choosing a basis of eigenvectors like this is **diagonalisation**, the subject of the next lesson.

## Inner products, length and orthogonality

So far nothing has had a length or an angle. An **inner product** adds geometry. On `R^n` it is the dot product `<u, v> = u · v = Σ u_i v_i`. In general, an inner product is any rule that is symmetric, linear in each slot, and **positive definite**: `<v, v> > 0` whenever `v ≠ 0`. For functions on `[0, 1]`, `<f, g> = ∫ f(x) g(x) dx` (integral from 0 to 1) is an inner product, which lets us speak of "the angle between two functions"; this is the basis of Fourier series.

From an inner product we get length `|v| = sqrt(<v, v>)` and the **Cauchy-Schwarz inequality**

`|<u, v>| ≤ |u| |v|`

which guarantees that `cos θ = <u, v> / (|u| |v|)` lies between -1 and 1, so angles make sense in any dimension.

Vectors are **orthogonal** when `<u, v> = 0`. An **orthonormal** set consists of mutually orthogonal unit vectors. Orthonormal bases are wonderfully convenient: if `q_1, ..., q_n` is one, the coordinates of any `v` are simply `<v, q_i>`, with no equations to solve. A square matrix `Q` with orthonormal columns satisfies `Q^T Q = I`, so `Q^(-1) = Q^T`; such **orthogonal matrices** are exactly the rotations and reflections, which preserve lengths and angles.

**Projection.** The closest point to `b` on the line spanned by `a` is

`proj_a(b) = (<a, b> / <a, a>) a`

and the leftover `b - proj_a(b)` is orthogonal to `a`. Projecting onto a larger subspace is the heart of **least squares**: when `Ax = b` has no solution (more equations than unknowns, as with noisy data), the best compromise solves the **normal equations** `A^T A x = A^T b`, which project `b` onto the column space of `A`. Fitting a straight line to data points is exactly this.

## The Gram-Schmidt process

Given any basis, **Gram-Schmidt** builds an orthonormal basis of the same span, one vector at a time:

1. Normalise the first vector: `q_1 = v_1 / |v_1|`.
2. Take the next vector and subtract its components along all the `q`'s found so far: `w_k = v_k - <v_k, q_1> q_1 - ... - <v_k, q_{k-1}> q_{k-1}`.
3. Normalise: `q_k = w_k / |w_k|`. Repeat.

At each step, `w_k` is what is genuinely new in `v_k`. If some `w_k` comes out zero, then `v_k` was dependent on the earlier vectors.

Recording the coefficients used along the way gives the factorisation `A = QR`, where `Q` has orthonormal columns and `R` is upper triangular. Software solves least-squares problems with QR rather than with the normal equations, because it is more accurate in floating-point arithmetic.

## Worked examples

**Example 1: testing independence.** Are `v_1 = (1, 2, 1)`, `v_2 = (2, 1, 0)`, `v_3 = (1, -1, -1)` a basis of `R^3`?

1. Look for a relation. Try `v_2 - v_1 = (1, -1, -1)`, which is exactly `v_3`.
2. So `v_1 - v_2 + v_3 = 0` is a non-trivial combination giving zero: the vectors are dependent.
3. Their span has dimension 2 (`v_1` and `v_2` are not multiples of each other), so it is a plane through the origin, not all of `R^3`. They are not a basis. (Row reduction of the matrix with these columns confirms rank 2.)

**Example 2: rank-nullity.** Let `A = [[1, 2, 3], [2, 4, 6], [1, 1, 1]]`, a map from `R^3` to `R^3`.

1. Row 2 is twice row 1; rows 1 and 3 are not multiples. So the rank is 2.
2. Rank-nullity predicts nullity `3 - 2 = 1`.
3. Solve `Ax = 0`: from `x + 2y + 3z = 0` and `x + y + z = 0`, subtracting gives `y + 2z = 0`, so `y = -2z`, and then `x = -y - z = z`.
4. The kernel is spanned by `(1, -2, 1)`. Check: `1 - 4 + 3 = 0` and `1 - 2 + 1 = 0`. One dimension, as predicted.

**Example 3: Gram-Schmidt.** Orthonormalise `v_1 = (1, 1, 0)` and `v_2 = (1, 0, 1)`.

1. `|v_1| = sqrt 2`, so `q_1 = (1, 1, 0) / sqrt 2`.
2. `<v_2, q_1> = 1 / sqrt 2`, so the component along `q_1` is `(1/sqrt 2) q_1 = (1/2, 1/2, 0)`.
3. `w_2 = (1, 0, 1) - (1/2, 1/2, 0) = (1/2, -1/2, 1)`. Check orthogonality: `w_2 · v_1 = 1/2 - 1/2 + 0 = 0`.
4. `|w_2| = sqrt(1/4 + 1/4 + 1) = sqrt(3/2)`, so `q_2 = (1, -1, 2) / sqrt 6`.

**Example 4: coordinates and projection.** (a) Find the coordinates of `(5, 1)` in the basis `(1, 1), (1, -1)`. Solve `a + b = 5`, `a - b = 1`: `a = 3`, `b = 2`. (b) Project `b = (3, 1, 2)` onto the line through `a = (1, 1, 0)`: `<a, b> = 4`, `<a, a> = 2`, so the projection is `2a = (2, 2, 0)`. The error `(1, -1, 2)` has dot product `1 - 1 + 0 = 0` with `a`, as it must. The distance from `b` to the line is `|(1, -1, 2)| = sqrt 6 ≈ 2.449`.

## Common mistakes

- Calling any plane or line a subspace. It must pass through the origin.
- Thinking a basis is unique. A space has infinitely many bases; only the number of vectors in them is fixed.
- Confusing a vector with its coordinates. `(3, 2)` in one basis and `(5, 1)` in another can be the same vector.
- Writing the change-of-basis formula backwards. With new basis vectors as the columns of `P`, the new matrix is `P^(-1) A P`.
- Assuming a map is linear because its formula looks simple. `x ↦ x + 1` and `x ↦ |x|` are not linear.
- Forgetting to normalise in Gram-Schmidt, or subtracting projections onto the original `v`'s instead of onto the orthonormal `q`'s already built.
- Mixing up rank-nullity's dimensions: it uses the dimension of the domain, not of the target space.

## Key terms

- **Vector space**: a set with addition and scalar multiplication obeying the usual rules.
- **Subspace**: a subset containing 0 and closed under addition and scaling.
- **Span**: the set of all linear combinations of given vectors.
- **Linearly independent**: no vector in the list is a combination of the others.
- **Basis**: an independent spanning list; gives every vector unique coordinates.
- **Dimension**: the number of vectors in any basis.
- **Linear map**: a function with `T(u + v) = T(u) + T(v)` and `T(cv) = cT(v)`.
- **Kernel**: all vectors a map sends to zero; its dimension is the nullity.
- **Image**: all outputs of a map; its dimension is the rank.
- **Rank-nullity theorem**: `dim V = rank + nullity`.
- **Similar matrices**: `B = P^(-1) A P`; the same map in different bases.
- **Inner product**: a symmetric, bilinear, positive definite pairing that gives lengths and angles.
- **Orthonormal basis**: a basis of mutually orthogonal unit vectors.
- **Gram-Schmidt process**: a procedure that turns any basis into an orthonormal one with the same span.

## Check yourself

1. Is the set of vectors `(x, y, z)` with `x + y + z = 0` a subspace of `R^3`? What is its dimension?
Answer: Yes: it contains 0 and is closed under addition and scaling. It is a plane through the origin, so its dimension is 2 (for example, basis `(1, -1, 0)` and `(1, 0, -1)`).

2. Can four vectors in `R^3` be linearly independent?
Answer: No. In a 3-dimensional space any four vectors are dependent.

3. A linear map from `R^6` to `R^4` has rank 4. What is its nullity, and is it onto?
Answer: Nullity `6 - 4 = 2`. Rank 4 equals the dimension of the target, so it is onto.

4. What is the matrix of differentiation on `P_2`, and what is its kernel?
Answer: `[[0, 1, 0], [0, 0, 2], [0, 0, 0]]` in the basis `1, x, x^2`; its kernel is the constant polynomials.

5. If `Q` is a square matrix with orthonormal columns, what is `Q^(-1)`?
Answer: `Q^T`, because `Q^T Q = I`.

6. Apply one Gram-Schmidt step to `v_1 = (3, 4)` and `v_2 = (1, 0)`.
Answer: `q_1 = (0.6, 0.8)`. `<v_2, q_1> = 0.6`, so `w_2 = (1, 0) - 0.6(0.6, 0.8) = (0.64, -0.48)`, with length 0.8, giving `q_2 = (0.8, -0.6)`.

7. Why does `[[3, 1], [1, 3]]` have the same determinant as `[[4, 0], [0, 2]]`?
Answer: They are similar (the second is the first written in the basis `(1, 1), (1, -1)`), and similar matrices share determinants: both equal 8.

## Sources and further reading
- [Jim Hefferon, Linear Algebra](https://hefferon.net/linearalgebra): chapters on vector spaces, maps between spaces, and orthogonal projection, with worked answers to exercises.
- [MIT OpenCourseWare](https://ocw.mit.edu): course 18.06 Linear Algebra, especially the lectures on the four fundamental subspaces, projections and Gram-Schmidt.
- [ProofWiki](https://proofwiki.org): proofs of the rank-nullity theorem, the Cauchy-Schwarz inequality and the invariance of dimension.
- [English Wikipedia](https://en.wikipedia.org): articles "Vector space", "Rank-nullity theorem", "Change of basis" and "Gram-Schmidt process".
- [Dive into Deep Learning](https://d2l.ai): the appendix on linear algebra for deep learning, which links these ideas to embeddings and network layers.

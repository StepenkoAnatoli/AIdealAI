---
title: Vectors and matrices
subject: 0541/linear-algebra
order: 1
levels: [6]
sources: [hefferon-linear-algebra, wikipedia-en, proofwiki]
further_reading: [mit-ocw]
---
# Vectors and matrices

Linear algebra is the mathematics of lists of numbers and the transformations that act on them. It began with solving many equations at once, and it has become one of the most used branches of mathematics: computer graphics, engineering, economics, statistics, quantum physics, search engines and nearly every part of machine learning run on it. This lesson introduces vectors, matrices and their operations, solves systems of linear equations by elimination, explains what a determinant measures, introduces eigenvalues and eigenvectors, and shows why these ideas are the working language of modern AI.

## Vectors

A **vector** is an ordered list of numbers, such as `u = (3, 4)` or `v = (1, 2, 2)`. You can picture a vector in two or three dimensions as an arrow from the origin to a point, with a length and a direction. But vectors need not be geometric: a list of a house's area, number of rooms and age is also a vector, in a space with as many dimensions as there are entries. The set of all vectors with `n` real entries is written `R^n`.

Two operations are basic:

- **Addition**, entry by entry: `(1, 2) + (3, -1) = (4, 1)`. Geometrically, put the arrows head to tail.
- **Scalar multiplication**, multiplying every entry by a number: `3(1, 2) = (3, 6)`. This stretches the arrow; a negative number also reverses it.

A **linear combination** of vectors is any sum of scalar multiples, like `2u - 5v`. The set of all linear combinations of some vectors is their **span**. Two arrows in the plane that do not point along the same line span the whole plane: any point can be reached as `a u + b v`.

The **length** (or norm) of `u = (u_1, ..., u_n)` is `|u| = sqrt(u_1^2 + ... + u_n^2)`, which is Pythagoras' theorem in `n` dimensions. So `|(3, 4)| = 5` and `|(1, 2, 2)| = sqrt(9) = 3`.

The **dot product** multiplies matching entries and adds:

`u · v = u_1 v_1 + u_2 v_2 + ... + u_n v_n`

It connects algebra to geometry through the angle `θ` between the vectors:

`u · v = |u| |v| cos θ`

So the dot product is positive when vectors point roughly the same way, zero when they are at right angles (**orthogonal**), and negative when they point roughly opposite ways. For `u = (1, 2, 2)` and `v = (2, 0, 1)`: `u · v = 2 + 0 + 2 = 4`, `|u| = 3`, `|v| = sqrt 5 ≈ 2.236`, so `cos θ = 4 / (3 sqrt 5) ≈ 0.596` and `θ ≈ 53.4°`.

## Matrices and their operations

A **matrix** is a rectangular grid of numbers. A matrix with `m` rows and `n` columns is an `m × n` matrix. We write the entry in row `i`, column `j` as `a_ij`.

```
A = | 1  2 |        B = | 0  1 |
    | 3  4 |            | 1  0 |
```

Matrices of the same size add entry by entry, and multiplying by a scalar multiplies every entry.

**Matrix multiplication** is the important operation. If `A` is `m × n` and `B` is `n × p`, the product `AB` is `m × p`, and its entry in row `i`, column `j` is the dot product of row `i` of `A` with column `j` of `B`. The inner sizes must match. For the matrices above:

```
AB = | 1·0+2·1  1·1+2·0 |  =  | 2  1 |
     | 3·0+4·1  3·1+4·0 |     | 4  3 |

BA = | 0  1 | | 1 2 |  =  | 3  4 |
     | 1  0 | | 3 4 |     | 1  2 |
```

So `AB ≠ BA`: **matrix multiplication is not commutative**. Order matters, just as "rotate then reflect" can differ from "reflect then rotate". Multiplication is, however, associative: `(AB)C = A(BC)`.

A matrix times a vector gives a vector. This is the most important way to think about a matrix: **an `m × n` matrix is a function that takes vectors in `R^n` to vectors in `R^m`**, and it does so linearly, meaning `A(u + v) = Au + Av` and `A(cu) = c Au`. For example, `R = [[0, -1], [1, 0]]` rotates every vector in the plane by 90° anticlockwise: `R(1, 0) = (0, 1)`. Multiplying two matrices corresponds to doing one transformation after the other.

Some special matrices:

- The **identity** `I` has 1s on the diagonal and 0s elsewhere. `IA = AI = A`, just like multiplying by 1.
- The **transpose** `A^T` swaps rows and columns.
- The **inverse** `A^(-1)`, if it exists, satisfies `A A^(-1) = A^(-1) A = I`. It undoes the transformation. For a 2 × 2 matrix `[[a, b], [c, d]]`, the inverse is `(1 / (ad - bc)) [[d, -b], [-c, a]]`, provided `ad - bc ≠ 0`. For `A` above, `ad - bc = 4 - 6 = -2`, so `A^(-1) = [[-2, 1], [1.5, -0.5]]`.

## Systems of linear equations

A **linear equation** has variables only to the first power, with no products of variables. A system of them, such as

```
 x +  y +  z = 6
2x -  y +  z = 3
 x + 2y -  z = 2
```

can be written compactly as `Ax = b`, where `A` is the matrix of coefficients, `x = (x, y, z)` and `b = (6, 3, 2)`.

The standard method is **Gaussian elimination**. We use three row operations, none of which changes the set of solutions:

1. Swap two equations.
2. Multiply an equation by a non-zero number.
3. Add a multiple of one equation to another.

The aim is to reach **echelon form**, a staircase shape where each equation has fewer variables than the one above. Then we solve from the bottom up (**back-substitution**). The worked examples below carry this out for the system above; its solution is `x = 1, y = 2, z = 3`.

Every linear system has exactly one of three outcomes:

- **One solution** (as above): the planes meet at a single point.
- **No solution** (inconsistent): elimination produces an impossible line like `0 = 5`. For instance `x + y = 1` and `x + y = 3` describe parallel lines.
- **Infinitely many solutions**: elimination leaves fewer independent equations than unknowns, so some variables are free. For instance `x + y = 1` and `2x + 2y = 2` are the same line.

There is never "exactly two" solutions, because if two different points satisfy a linear system, every point on the line through them does too.

Related ideas: a set of vectors is **linearly independent** if none of them is a linear combination of the others. The **rank** of a matrix is the number of linearly independent rows (equivalently, columns). The matrix `[[1, 2], [2, 4]]` has rank 1, because the second row is twice the first.

## Determinants

The **determinant** is a single number computed from a square matrix. For a 2 × 2 matrix

`det [[a, b], [c, d]] = ad - bc`

For a 3 × 3 matrix, expand along the first row (**cofactor expansion**):

`det A = a_11 (a_22 a_33 - a_23 a_32) - a_12 (a_21 a_33 - a_23 a_31) + a_13 (a_21 a_32 - a_22 a_31)`

Note the alternating signs `+ - +`.

What does it mean? **The absolute value of the determinant is the factor by which the transformation scales area (in 2D) or volume (in 3D)**, and its sign tells whether it flips orientation (like a mirror). The rotation matrix `R` above has determinant 1: rotations keep areas the same. A matrix that doubles every length in the plane, `2I`, has determinant 4, because areas grow by a factor of 4.

The key fact: **a square matrix is invertible exactly when its determinant is not zero.** A determinant of 0 means the transformation squashes space into a lower dimension (a plane onto a line, say), losing information that cannot be recovered. Then `Ax = b` has either no solution or infinitely many. A non-zero determinant guarantees exactly one solution for every `b`.

Useful properties: `det(AB) = det(A) det(B)`, `det(A^T) = det(A)`, swapping two rows flips the sign, and a matrix with a row of zeros or two equal rows has determinant 0.

## Eigenvalues and eigenvectors

Most vectors change direction when a matrix acts on them. Special vectors keep their direction and are only stretched or shrunk. A non-zero vector `v` is an **eigenvector** of `A` with **eigenvalue** `λ` (lambda) if

`A v = λ v`

The words come from German "eigen", meaning "own": these are the matrix's own special directions.

For example, `A = [[3, 0], [0, 2]]` stretches the x-direction by 3 and the y-direction by 2. So `(1, 0)` is an eigenvector with eigenvalue 3 and `(0, 1)` is one with eigenvalue 2. But `(1, 1)` goes to `(3, 2)`, which points in a different direction, so it is not an eigenvector.

**How to find them.** Rewrite `Av = λv` as `(A - λI) v = 0`. A non-zero solution `v` exists only if `A - λI` squashes space, that is

`det(A - λI) = 0`

This is the **characteristic equation**, a polynomial in `λ`. Solve it for the eigenvalues, then for each eigenvalue solve `(A - λI) v = 0` for the eigenvectors. Two handy checks for a 2 × 2 matrix: the eigenvalues add up to the **trace** (sum of the diagonal) and multiply to the determinant.

Why they matter:

- **Repeated application.** If `v` is an eigenvector, `A^k v = λ^k v`. So eigenvalues tell you what happens when a process repeats: population models, Markov chains and the stability of systems all depend on whether eigenvalues are bigger or smaller than 1 in size.
- **Simplifying.** In the coordinate system of its eigenvectors, many matrices act as simple stretching along axes (this is **diagonalisation**).
- **Data.** Symmetric matrices, such as a dataset's covariance matrix, always have real eigenvalues and perpendicular eigenvectors. The eigenvectors with the largest eigenvalues point in the directions where the data varies most. This is the idea behind principal component analysis (PCA).

## Why linear algebra matters for AI

Machine learning is, to a large extent, linear algebra done at enormous scale.

- **Data are vectors and matrices.** A greyscale image of 28 × 28 pixels is a vector with 784 entries. A dataset of a thousand such images is a 1000 × 784 matrix. A colour photo is a stack of matrices.
- **Embeddings.** Language models represent each word or token as a vector with hundreds or thousands of entries. Words used in similar ways end up with vectors pointing in similar directions, measured by **cosine similarity**, `(u · v) / (|u| |v|)`, which is just `cos θ`. A value near 1 means "similar meaning"; near 0 means unrelated.
- **Neural network layers.** A basic layer takes an input vector `x`, computes `z = W x + b` with a weight matrix `W` and bias vector `b`, then applies a simple non-linear function to each entry. A common choice is ReLU, which replaces negatives by 0. Without the non-linear step, stacking layers would just multiply matrices and collapse into one linear map; with it, networks can model complex patterns.
- **Training** adjusts the entries of the `W` matrices using derivatives (gradient descent), and the gradients themselves are computed with matrix operations.
- **Hardware.** Graphics processing units (GPUs) and similar chips are used for AI largely because they multiply large matrices very fast, in parallel.
- **Compression and dimension reduction.** PCA and the related singular value decomposition use eigenvectors to keep the most informative directions of data and discard the rest.

## Worked examples

**Example 1: Gaussian elimination.** Solve the system from earlier.

```
 x +  y +  z = 6    (R1)
2x -  y +  z = 3    (R2)
 x + 2y -  z = 2    (R3)
```

1. Remove `x` from R2: R2 - 2·R1 gives `-3y - z = -9`.
2. Remove `x` from R3: R3 - R1 gives `y - 2z = -4`.
3. From the new R3, `y = 2z - 4`. Substitute into `-3y - z = -9`: `-3(2z - 4) - z = -9`, so `-7z + 12 = -9`, so `z = 3`.
4. Back-substitute: `y = 2(3) - 4 = 2`, and from R1, `x = 6 - 2 - 3 = 1`.
5. Check in R3: `1 + 4 - 3 = 2`. Correct. Solution `(x, y, z) = (1, 2, 3)`. (The coefficient matrix has determinant 7, not 0, confirming there is exactly one solution.)

**Example 2: a 3 × 3 determinant.** Find `det A` for `A = [[2, 0, 1], [1, 3, 2], [1, 1, 4]]`.

1. First term: `2 × (3·4 - 2·1) = 2 × 10 = 20`.
2. Second term: `-0 × (anything) = 0`.
3. Third term: `+1 × (1·1 - 3·1) = -2`.
4. Total: `20 + 0 - 2 = 18`. The matrix is invertible and scales volumes by 18.

**Example 3: eigenvalues and eigenvectors.** Find them for `A = [[4, 1], [2, 3]]`.

1. `det(A - λI) = (4 - λ)(3 - λ) - 1·2 = λ^2 - 7λ + 10 = (λ - 5)(λ - 2)`.
2. Eigenvalues: `λ = 5` and `λ = 2`. Check: `5 + 2 = 7` (the trace `4 + 3`) and `5 × 2 = 10` (the determinant `12 - 2`).
3. For `λ = 5`: `A - 5I = [[-1, 1], [2, -2]]`, so `-x + y = 0`, giving `v = (1, 1)`. Check: `A(1, 1) = (5, 5) = 5(1, 1)`.
4. For `λ = 2`: `A - 2I = [[2, 1], [2, 1]]`, so `2x + y = 0`, giving `v = (1, -2)`. Check: `A(1, -2) = (2, -4) = 2(1, -2)`.

**Example 4: one neural network layer.** With `W = [[1, -1, 0], [2, 0, 1]]`, `x = (3, 1, 2)` and `b = (0.5, -10)`, compute `ReLU(Wx + b)`.

1. `Wx = (1·3 - 1·1 + 0·2, 2·3 + 0·1 + 1·2) = (2, 8)`.
2. Add the bias: `(2.5, -2)`.
3. ReLU turns negatives into 0: output `(2.5, 0)`.

## Common mistakes

- Assuming `AB = BA`. Matrix multiplication usually depends on order.
- Multiplying matrices entry by entry. The product uses rows of the first times columns of the second.
- Multiplying matrices whose inner sizes do not match (a 2 × 3 times a 2 × 3 is undefined).
- Dividing by a matrix. There is no division; multiply by an inverse, and only if it exists (determinant not 0).
- Thinking the zero vector can be an eigenvector. Eigenvectors must be non-zero, although an eigenvalue can be 0.
- Forgetting the alternating signs in cofactor expansion.
- Concluding "no solution" whenever the determinant is 0. A zero determinant means no solution or infinitely many; you must check which.

## Key terms

- **Vector**: an ordered list of numbers; geometrically, an arrow with length and direction.
- **Dot product**: `u · v = Σ u_i v_i = |u||v| cos θ`; zero exactly when the vectors are orthogonal.
- **Linear combination**: a sum of scalar multiples of vectors.
- **Matrix**: a rectangular array of numbers, representing a linear transformation.
- **Identity matrix**: the matrix `I` with 1s on the diagonal, which leaves every vector unchanged.
- **Inverse matrix**: `A^(-1)` with `A A^(-1) = I`; exists only when `det A ≠ 0`.
- **Gaussian elimination**: solving a linear system by row operations to echelon form, then back-substitution.
- **Rank**: the number of linearly independent rows or columns of a matrix.
- **Determinant**: a number giving the signed area or volume scaling factor of a square matrix.
- **Eigenvector and eigenvalue**: a non-zero `v` and number `λ` with `Av = λv`.
- **Cosine similarity**: `(u · v)/(|u||v|)`, used to compare embeddings in AI.

## Check yourself

1. Find the angle between `(1, 0)` and `(1, 1)`.
Answer: `cos θ = 1 / (1 × sqrt 2) ≈ 0.707`, so `θ = 45°`.

2. Are `(2, -1, 3)` and `(1, 5, 1)` orthogonal?
Answer: Yes. The dot product is `2 - 5 + 3 = 0`.

3. If `A` is 3 × 2 and `B` is 2 × 4, what size is `AB`? Is `BA` defined?
Answer: `AB` is 3 × 4. `BA` would need 4 = 3, so it is not defined.

4. Solve `[[1, 2], [3, 4]] (x, y) = (5, 6)` using the inverse.
Answer: `A^(-1) = [[-2, 1], [1.5, -0.5]]`, so `(x, y) = (-2·5 + 1·6, 1.5·5 - 0.5·6) = (-4, 4.5)`.

5. Without calculating, what is `det [[1, 2], [2, 4]]`, and what does it tell you?
Answer: 0, because the second row is twice the first. The matrix squashes the plane onto a line and has no inverse.

6. A 2 × 2 matrix has trace 6 and determinant 8. What are its eigenvalues?
Answer: They solve `λ^2 - 6λ + 8 = 0`, so `λ = 2` and `λ = 4`.

7. Compute the cosine similarity of `(1, 2, 0)` and `(2, 3, 1)`.
Answer: Dot product 8; lengths `sqrt 5` and `sqrt 14`; similarity `8 / sqrt 70 ≈ 0.956`, very similar directions.

8. Why does a neural network need a non-linear function between layers?
Answer: Without it, two layers `W_2(W_1 x)` equal a single matrix `(W_2 W_1) x`, so any depth would be no more powerful than one linear map.

## Sources and further reading
- [Jim Hefferon, Linear Algebra](https://hefferon.net/linearalgebra): a free textbook covering linear systems, vector spaces, maps, determinants and eigenvalues, with exercises and answers.
- [MIT OpenCourseWare](https://ocw.mit.edu): the linear algebra course 18.06 with full lecture videos and problem sets.
- [English Wikipedia](https://en.wikipedia.org): articles "Matrix multiplication", "Gaussian elimination", "Determinant", "Eigenvalues and eigenvectors" and "Principal component analysis".
- [ProofWiki](https://proofwiki.org): proofs such as the product rule for determinants and the invertibility criterion.

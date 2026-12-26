---
title: Optimisation
subject: 0541/optimisation
order: 1
levels: [6, 7]
sources: [d2l, wikipedia-en, proofwiki]
further_reading: [mit-ocw]
---
# Optimisation

Optimisation is the mathematics of making the best choice: the cheapest route, the strongest design for a given weight, the investment mix with the least risk for a given return, or the neural network weights with the smallest prediction error. In each case we have a quantity to minimise or maximise, called the **objective**, some **variables** we control, and often **constraints** that limit them. This lesson covers unconstrained minimisation with calculus, gradient descent (the method that trains almost every modern AI model), convexity (the property that makes optimisation easy), Lagrange multipliers for equality constraints, and linear programming with the simplex method.

## Unconstrained minimisation with calculus

Start with a smooth function `f(x)` of one variable. At an interior minimum or maximum, the tangent is flat, so `f'(x) = 0`. Points where this holds are **critical points** (or stationary points). They are candidates, not guarantees: `f(x) = x^3` has `f'(0) = 0` but no minimum or maximum there. The **second derivative test** sorts them: if `f''(x) > 0` the curve bends upward and the point is a local minimum; if `f''(x) < 0` it is a local maximum; if `f''(x) = 0` the test says nothing.

For a function of several variables `f(x_1, ..., x_n)`, the role of the derivative is played by the **gradient**

`∇f = (∂f/∂x_1, ..., ∂f/∂x_n)`

a vector that points in the direction of steepest increase, with length equal to the rate of increase in that direction. Critical points are where `∇f = 0`. The second derivatives form the symmetric **Hessian matrix** `H`, with entries `∂^2 f / ∂x_i ∂x_j`. At a critical point:

- If `H` is positive definite (all eigenvalues positive), the point is a local minimum: the function curves up in every direction.
- If `H` is negative definite (all eigenvalues negative), it is a local maximum.
- If `H` has both positive and negative eigenvalues, it is a **saddle point**, like the middle of a horse's saddle or a mountain pass: a minimum along some directions and a maximum along others.

For example, `f(x, y) = x^2 + xy + y^2 - 3x` has gradient `(2x + y - 3, x + 2y)`. Setting both to zero gives `x = 2, y = -1`, where `f = -3`. The Hessian is `[[2, 1], [1, 2]]` with eigenvalues 1 and 3, both positive, so this is a minimum.

A **local** minimum is lower than everything nearby; a **global** minimum is lower than everything anywhere. A function can have many local minima, and calculus alone only finds candidates. On a closed, bounded region, a continuous function always attains a global minimum and maximum (the extreme value theorem), and these lie either at critical points or on the boundary.

## Gradient descent

For most real problems you cannot solve `∇f = 0` by algebra; there may be millions of variables. Instead, walk downhill. **Gradient descent** repeats

`x_(k+1) = x_k - η ∇f(x_k)`

where `η` (eta) is the **step size**, called the **learning rate** in machine learning. Since the gradient points uphill, stepping against it goes downhill, at least for small enough `η`.

The step size is crucial:

- Too small, and progress is painfully slow.
- Too large, and the method overshoots the valley floor, bouncing from side to side and possibly diverging.

For a quadratic bowl whose steepest curvature is `L` (the largest eigenvalue of the Hessian), gradient descent converges exactly when `0 < η < 2/L`.

Long thin valleys are a further problem. If the Hessian's largest and smallest eigenvalues are very different (a large **condition number**, as in numerical analysis), the step size must be small to stay stable in the steep direction, so progress along the shallow direction is slow, and the path zigzags. Remedies include:

- **Momentum**: keep a running average of past steps, so zigzags cancel and steady progress accumulates, like a ball rolling downhill.
- **Adaptive methods** such as Adam (introduced in 2014), which give each variable its own effective step size based on the history of its gradients. Adam is a common default for training neural networks.
- **Newton's method**, which uses the Hessian: `x_(k+1) = x_k - H^(-1) ∇f(x_k)`. It jumps straight to the minimum of a quadratic and converges quadratically near a minimum, but forming and inverting `H` is too expensive for millions of variables.

**Stochastic gradient descent (SGD).** In machine learning the objective is an average of a loss over many training examples. Computing the exact gradient means going through all of them. SGD instead estimates the gradient from a small random **mini-batch** at each step. The estimate is noisy but cheap and, on average, correct, and the noise can even help escape poor regions. Essentially every large neural network is trained this way.

## Convexity

A set is **convex** if the straight segment between any two of its points stays inside it: a disc or a triangle is convex, a crescent is not. A function `f` is **convex** if its graph never rises above the chord between two of its points:

`f(t x + (1 - t) y) ≤ t f(x) + (1 - t) f(y)` for all `x, y` and all `t` between 0 and 1.

Intuitively, a convex function is bowl-shaped. For a twice-differentiable function, convexity means `f''(x) ≥ 0` in one variable, or a positive semidefinite Hessian everywhere in several.

Examples of convex functions: `x^2`, `e^x`, `|x|`, any linear function, any norm, and the maximum or sum of convex functions. Non-convex examples: `x^3`, `sin x`, `-x^2`, and the loss functions of neural networks.

Why convexity is the dividing line in optimisation:

- **Every local minimum of a convex function is a global minimum.** There are no false valleys to get stuck in.
- If `f` is **strictly convex**, the minimum (if one exists) is unique.
- For a differentiable convex function, `∇f(x) = 0` is not only necessary but sufficient for a global minimum.
- Gradient descent and other methods come with guarantees of convergence and speed.

Least-squares fitting, logistic regression, support vector machines and linear programming are all convex problems, solvable reliably even at large scale. Training a deep neural network is non-convex, so there are no such guarantees; it works far better in practice than the theory alone would promise, and understanding why is an active research area.

## Lagrange multipliers

Often we optimise subject to a constraint: maximise the area of a field with a fixed length of fence, or minimise cost while producing a fixed amount. Suppose we want to optimise `f(x, y)` subject to `g(x, y) = c`.

Picture the level curves of `f` and the constraint curve `g = c`. As you move along the constraint, `f` changes unless the constraint curve is tangent to a level curve of `f`. At the optimum, the curves touch, which means their gradients are parallel:

`∇f = λ ∇g`, together with `g(x, y) = c`.

The number `λ` is the **Lagrange multiplier**. A neat way to remember this is to form the **Lagrangian** `L(x, y, λ) = f(x, y) - λ(g(x, y) - c)` and set all its partial derivatives to zero. The same works in any number of variables and with several constraints, one multiplier each.

The multiplier has a meaning: `λ` is the rate at which the optimal value changes as the constraint level `c` changes. In economics it is a **shadow price**: if the constraint is a budget, `λ` tells you how much the best achievable objective would improve per extra unit of budget.

**Inequality constraints** (such as `g(x) ≤ c`) are handled by the **Karush-Kuhn-Tucker (KKT) conditions**, a generalisation in which each multiplier must be non-negative and must be zero whenever its constraint is not tight (**complementary slackness**). Intuitively, a constraint that is not pressing on the solution has no price. The KKT conditions underlie much of modern optimisation software and the theory of support vector machines.

## Linear programming

A **linear program** (LP) optimises a linear objective subject to linear inequality constraints. A typical small example:

Maximise `3x + 5y` subject to `x + y ≤ 4`, `x + 3y ≤ 6`, `x ≥ 0`, `y ≥ 0`.

Think of `x` and `y` as amounts of two products, the objective as profit, and the constraints as limited machine hours and materials. LPs model production planning, transport and logistics, diet planning, scheduling and network flows, and they are among the most used mathematical tools in industry.

**The geometry.** Each inequality cuts the plane in half; together they leave a convex polygon (in higher dimensions, a **polytope**), the **feasible region**. The objective's level sets are parallel straight lines. Sliding a line in the direction of increasing profit, the last point it touches is a corner. This gives the fundamental fact:

**If a linear program has an optimal solution, then one occurs at a vertex of the feasible region.**

So, in principle, we could list all vertices and check each. In the example the vertices are `(0, 0)`, `(4, 0)`, `(0, 2)` and `(3, 1)`, with objective values 0, 12, 10 and 14. The maximum is 14 at `(3, 1)`. An LP can also be **infeasible** (no point satisfies every constraint) or **unbounded** (the objective can grow forever).

## The simplex idea

With many variables and constraints, the number of vertices is astronomically large, so listing them is hopeless. The **simplex method**, devised by George Dantzig in 1947, walks along the edges of the polytope instead:

1. Start at a vertex (often the origin).
2. Look at the edges leaving it. If none improves the objective, stop: because the problem is convex, a vertex with no improving edge is a global optimum.
3. Otherwise move along an improving edge to the next vertex, and repeat.

Algebraically, each vertex corresponds to a choice of which constraints are tight, and moving to a neighbour swaps one constraint in and one out (a **pivot**), very like a step of Gaussian elimination.

In practice the simplex method usually needs a number of steps only modestly larger than the number of constraints. Yet Klee and Minty showed in 1972 that, for specially built problems, a standard version visits exponentially many vertices. Polynomial-time methods were found later: the ellipsoid method (Khachiyan, 1979), which was mainly of theoretical importance, and interior-point methods (Karmarkar, 1984), which cut through the inside of the polytope and are competitive with simplex on large problems. Modern solvers use both.

**Duality.** Every LP has a partner, its **dual**, whose variables are prices on the constraints. For the example, the dual is: minimise `4u + 6v` subject to `u + v ≥ 3`, `u + 3v ≥ 5`, `u, v ≥ 0`. The strong duality theorem says that, when both have optimal solutions, their optimal values are equal. Here the dual optimum is `u = 2, v = 1`, giving `4(2) + 6(1) = 14`, the same as the primal. The dual values are the shadow prices: one extra unit of the first resource would raise the profit by 2, one extra unit of the second by 1.

## Worked examples

**Example 1: gradient descent and the step size.** Minimise `f(x, y) = (x - 1)^2 + 2(y + 2)^2`, whose minimum is clearly at `(1, -2)`, starting from `(0, 0)` where `f = 9`. The gradient is `(2(x - 1), 4(y + 2))`.

1. With `η = 0.1`: the first step is `(0, 0) - 0.1 × (-2, 8) = (0.2, -0.8)`, with `f = 3.52`.
2. Next: gradient `(-1.6, 4.8)`, so the new point is `(0.36, -1.28)`, with `f ≈ 1.446`.
3. Each step multiplies the distance from the minimum by 0.8 in `x` and by 0.6 in `y`. After 5 steps, `f ≈ 0.156`; after 20, `f ≈ 0.00013`.
4. The Hessian is `diag(2, 4)`, so `L = 4` and stability needs `η < 2/4 = 0.5`. With `η = 0.6`, the `y`-error is multiplied by `1 - 0.6 × 4 = -1.4` each step: the iterates jump from side to side ever more widely, and after 5 steps `f ≈ 231`.

**Example 2: Lagrange multipliers.** Find the point on the line `x + 2y = 5` closest to the origin, that is, minimise `x^2 + y^2` subject to `x + 2y = 5`.

1. `∇f = (2x, 2y)` and `∇g = (1, 2)`. Set `(2x, 2y) = λ(1, 2)`: so `x = λ/2` and `y = λ`, hence `y = 2x`.
2. Substitute into the constraint: `x + 4x = 5`, so `x = 1`, `y = 2`, `λ = 2`.
3. Minimum value `1 + 4 = 5`; distance `sqrt 5 ≈ 2.236`.
4. Check the meaning of `λ`: for a general right-hand side `c` the minimum is `c^2 / 5`, whose derivative at `c = 5` is `2c/5 = 2 = λ`.

**Example 3: the simplex walk.** Maximise `3x + 5y` subject to `x + y ≤ 4`, `x + 3y ≤ 6`, `x, y ≥ 0`.

1. Start at `(0, 0)`, value 0. Increasing `y` gains 5 per unit, the most, so move along the `y`-axis. The constraint `x + 3y ≤ 6` stops us first, at `y = 2` (the other constraint would allow `y = 4`). Now at `(0, 2)`, value 10.
2. From `(0, 2)`, move along the edge `x + 3y = 6`, where `y = 2 - x/3`. The objective becomes `3x + 5(2 - x/3) = 10 + (4/3)x`, which increases with `x`. Go until `x + y ≤ 4` becomes tight: `x + 2 - x/3 = 4`, so `x = 3`, `y = 1`. Value 14.
3. From `(3, 1)`, the edge toward `(4, 0)` follows `y = 4 - x`, with objective `3x + 5(4 - x) = 20 - 2x`, which decreases. Going back along the other edge also decreases. No improving edge: `(3, 1)` is optimal, value 14.

## Common mistakes

- Treating every critical point as a minimum. Check with the second derivative or Hessian; it may be a maximum or saddle.
- Forgetting the boundary. On a closed region, the global optimum may lie on the edge where the gradient is not zero.
- Choosing the learning rate without thought. Too large diverges; too small wastes time.
- Assuming gradient descent finds the global minimum of a non-convex function. It finds a nearby low point at best.
- In Lagrange problems, forgetting to use the constraint equation itself to pin down the solution.
- Searching inside the feasible region of a linear program for the optimum; it lies at a vertex (or along an edge or face of equally good points).

## Key terms

- **Objective function**: the quantity to minimise or maximise.
- **Critical point**: a point where the gradient is zero.
- **Gradient**: the vector of partial derivatives, pointing in the direction of steepest increase.
- **Hessian**: the matrix of second partial derivatives.
- **Saddle point**: a critical point that is a minimum in some directions and a maximum in others.
- **Gradient descent**: repeatedly stepping against the gradient.
- **Learning rate**: the step size in gradient descent.
- **Stochastic gradient descent**: gradient descent using gradient estimates from random mini-batches.
- **Convex function**: a function whose graph lies below its chords; every local minimum is global.
- **Lagrange multiplier**: the factor `λ` in `∇f = λ∇g`; the sensitivity of the optimum to the constraint.
- **KKT conditions**: optimality conditions for problems with inequality constraints.
- **Linear program**: optimising a linear objective subject to linear constraints.
- **Feasible region**: the set of points satisfying all constraints.
- **Simplex method**: solving a linear program by moving between neighbouring vertices.
- **Duality**: the pairing of an LP with a dual LP of constraint prices, with equal optimal values.

## Check yourself

1. Find and classify the critical point of `f(x) = x^2 - 6x + 11`.
Answer: `f'(x) = 2x - 6 = 0` at `x = 3`; `f''(x) = 2 > 0`, so it is a minimum, with `f(3) = 2`.

2. Classify the critical point of `f(x, y) = x^2 - y^2` at the origin.
Answer: The Hessian is `diag(2, -2)`, with one positive and one negative eigenvalue: a saddle point.

3. Gradient descent on `f(x) = 5x^2`: what learning rates converge?
Answer: `f''(x) = 10 = L`, so it converges for `0 < η < 2/10 = 0.2`.

4. Is `f(x) = |x| + x^2` convex? Why does it matter?
Answer: Yes, as a sum of convex functions. So its only local minimum, at `x = 0`, is the global minimum.

5. Use a Lagrange multiplier to maximise `xy` subject to `x + y = 10`.
Answer: `(y, x) = λ(1, 1)` gives `x = y`, so `x = y = 5` and the maximum is 25.

6. Why must the optimum of a linear program (if it exists) occur at a vertex?
Answer: The objective is linear, so on any segment inside the feasible region it changes steadily in one direction; you can always keep moving until you hit a boundary, and then along the boundary until you reach a corner, without making things worse.

7. In the example LP, the dual solution is `u = 2, v = 1`. What does `v = 1` tell a manager?
Answer: One more unit of the second resource (the constraint `x + 3y ≤ 6`) would raise the maximum profit by about 1, so it is not worth paying more than 1 for it.

## Sources and further reading
- [MIT OpenCourseWare](https://ocw.mit.edu): courses on multivariable calculus (Lagrange multipliers), optimisation methods and linear programming, with lecture notes and problem sets.
- [Dive into Deep Learning](https://d2l.ai): the chapter on optimisation algorithms, covering convexity, gradient descent, SGD, momentum and Adam with code.
- [English Wikipedia](https://en.wikipedia.org): articles "Gradient descent", "Convex function", "Lagrange multiplier", "Linear programming" and "Simplex algorithm".
- [ProofWiki](https://proofwiki.org): proofs that a local minimum of a convex function is global and of the extreme value theorem.

---
title: Curves, surfaces and manifolds
subject: 0541/differential-geometry
order: 1
levels: [6, 7]
sources: [wikipedia-en, proofwiki, light-and-matter, arxiv]
further_reading: [nlab]
---
# Curves, surfaces and manifolds

Differential geometry uses calculus to study shape: how sharply a road bends, why an orange peel cannot be pressed flat without tearing, and how the "straightest possible" path behaves on a curved space. This lesson starts with curves in space and their curvature and torsion, moves to surfaces and Gauss's famous discovery that a surface's curvature can be measured from inside it, then generalises to manifolds with a metric, the language Einstein used to describe gravity. It assumes multivariable calculus, linear algebra and the topology lesson.

## Curves and their curvature

A **curve** in space is a smooth map `r(t) = (x(t), y(t), z(t))`. Its velocity `r'(t)` points along the curve; we assume `r'(t)` is never zero (a **regular** curve). The **arc length** from `t = a` is `s(t) = ∫_a^t |r'(u)| du`. Because `ds/dt = |r'| > 0`, we can re-parametrise by arc length, so that the curve is traced at unit speed.

With unit speed, `T(s) = r'(s)` is the **unit tangent**. As we move along the curve, `T` turns; the rate at which it turns is the **curvature**

`κ(s) = |dT/ds|`.

A straight line has `κ = 0`. A circle of radius `R` has `κ = 1/R` everywhere: a tight circle bends sharply, a large one gently. At any point with `κ > 0`, the circle that best fits the curve (the **osculating circle**) has radius `1/κ`, the **radius of curvature**. Road and railway designers keep sideways acceleration `v²κ` changing gradually through bends.

For a curve with any parametrisation, a useful formula is

`κ = |r' × r''| / |r'|³`.

For a plane curve given as a graph `y = f(x)` this becomes `κ = |f''| / (1 + f'²)^(3/2)`. Notice that `κ` is not simply `|f''|`: the second derivative measures bending only where the graph is nearly flat.

## Torsion and the Frenet–Serret frame

When `κ > 0`, define the **principal normal** `N = (dT/ds)/κ`, which points towards the centre of the osculating circle, and the **binormal** `B = T × N`. The three vectors `T, N, B` form a moving orthonormal frame that rides along the curve. How this frame changes is described by the **Frenet–Serret formulas**, found independently by Jean Frédéric Frenet (1847) and Joseph Alfred Serret (1851):

- `dT/ds = κ N`
- `dN/ds = -κ T + τ B`
- `dB/ds = -τ N`

The new quantity `τ` is the **torsion**. It measures how fast the curve twists out of its osculating plane (the plane of `T` and `N`). A plane curve has `τ = 0`. In a general parametrisation,

`τ = (r' × r'') · r''' / |r' × r''|²`.

The **fundamental theorem of space curves** says that if you prescribe any smooth `κ(s) > 0` and `τ(s)`, there is a curve with exactly these, and it is unique up to a rigid motion (a rotation plus a translation). So curvature and torsion are a complete description of a curve's shape. The skew-symmetric pattern of coefficients reflects the fact that the frame stays orthonormal as it rotates.

## Surfaces and the first fundamental form

A **parametrised surface** is a smooth map `r(u, v)` from a region of the plane into `R³`, with `r_u` and `r_v` linearly independent so that they span a tangent plane at each point. The unit normal is `n = (r_u × r_v)/|r_u × r_v|`.

How do we measure lengths on the surface? A small step `(du, dv)` in the parameters moves us by `r_u du + r_v dv`, whose squared length is

`ds² = E du² + 2F du dv + G dv²`, where `E = r_u · r_u`, `F = r_u · r_v`, `G = r_v · r_v`.

This quadratic form is the **first fundamental form**, or **metric**. From it alone we get the length of any curve on the surface, angles between curves, and area (`dA = √(EG - F²) du dv`). It is what an ant living on the surface could measure with a tape measure, never leaving the surface.

Example: on a sphere of radius `R`, with `u` the angle from the north pole and `v` the longitude, `E = R²`, `F = 0`, `G = R² sin² u`. The `sin² u` says that circles of latitude shrink towards the poles, which is why lines of longitude meet there.

Two surfaces with the same `E, F, G` (in suitable coordinates) are **locally isometric**: one can be bent into the other without stretching. A flat sheet of paper and a cylinder are locally isometric (roll the paper up), even though they look different in space. The metric is **intrinsic**; how the surface sits in space is **extrinsic**.

## The second fundamental form and principal curvatures

Extrinsic bending is measured by how the normal `n` tilts as we move. The **second fundamental form** has coefficients `L = r_uu · n`, `M = r_uv · n`, `N = r_vv · n`. In any tangent direction, the **normal curvature** is the curvature of the slice of the surface by the plane containing that direction and `n`. As the direction turns, the normal curvature takes a maximum `k₁` and a minimum `k₂`, the **principal curvatures**, in perpendicular directions (they are the eigenvalues of a symmetric linear map called the **shape operator**, so the spectral theorem guarantees this).

From them we form:

- the **Gaussian curvature** `K = k₁ k₂ = (LN - M²)/(EG - F²)`;
- the **mean curvature** `H = (k₁ + k₂)/2`.

| Surface | `k₁`, `k₂` | `K` | Shape near a point |
|---|---|---|---|
| Sphere of radius `R` | `1/R`, `1/R` | `1/R²` | bowl (both bend the same way) |
| Cylinder of radius `R` | `1/R`, `0` | `0` | bends one way only |
| Plane | `0`, `0` | `0` | flat |
| Saddle `z = x² - y²` at the origin | `2`, `-2` | `-4` | bends up one way, down the other |

For a graph `z = f(x, y)` there is a handy formula: `K = (f_xx f_yy - f_xy²)/(1 + f_x² + f_y²)²`. The numerator is the Hessian determinant from the second-derivative test, so `K > 0` at a local maximum or minimum and `K < 0` at a saddle point.

Surfaces with `H = 0` everywhere are **minimal surfaces**, the shapes of soap films, which minimise area; the catenoid and helicoid are classical examples.

## Gauss's Theorema Egregium and the Gauss–Bonnet theorem

The definition of `K` uses the normal vector, an extrinsic object. In 1827 Carl Friedrich Gauss proved, in his paper on curved surfaces, a result he called the **Theorema Egregium** ("remarkable theorem"): **Gaussian curvature depends only on the first fundamental form.** In coordinates with `F = 0` one explicit version is

`K = -1/(2√(EG)) [ ∂/∂u ( G_u / √(EG) ) + ∂/∂v ( E_v / √(EG) ) ]`.

So the ant can measure `K` without ever seeing the surrounding space, for example by checking how the circumference of small circles falls short of `2πr`. Consequences:

- **No perfect flat map of the Earth.** A sphere has `K = 1/R²`, a plane has `K = 0`; since an isometry would preserve `K`, every flat map distorts some distances. Map projections only choose which distortion to accept.
- **The pizza trick.** A slice of pizza starts with `K = 0`. If you curve it sideways (bending it into a trough), it cannot also droop along its length without stretching, because that would make `K` non-zero. So it stays stiff.
- A cylinder (`K = 0`) can be unrolled flat; a sphere cannot.

Mean curvature is *not* intrinsic: a flat sheet (`H = 0`) and a cylinder (`H = 1/(2R)`) are isometric.

**Gauss–Bonnet.** For a geodesic triangle (sides that are "straight" on the surface) with angles `α, β, γ`, Gauss showed `α + β + γ = π + ∫∫ K dA`. Positive curvature makes angle sums exceed 180°, negative curvature makes them fall short. Pierre Ossian Bonnet extended this in 1848, and the global version for a closed surface `S` reads

`∫∫_S K dA = 2π χ(S)`,

where `χ` is the Euler characteristic from the topology lesson. Check: a sphere has `∫∫ K dA = (1/R²)(4πR²) = 4π = 2π × 2`, and `χ(sphere) = 2`. A torus has regions of positive and negative curvature that exactly cancel, matching `χ(torus) = 0`. However you dent a sphere, the total curvature stays `4π`: a local, analytic quantity is pinned down by global topology.

## Manifolds, tangent spaces and metrics

Bernhard Riemann's 1854 lecture "On the hypotheses which lie at the foundations of geometry" took the decisive step: forget the surrounding space and study `n`-dimensional spaces with an intrinsic way of measuring length.

A **smooth manifold** of dimension `n` is a topological manifold with an atlas of charts whose overlap maps (from one chart's coordinates to another's) are infinitely differentiable. On it we can do calculus by working in charts and checking that the answers do not depend on the chart.

The **tangent space** `T_pM` at a point `p` is an `n`-dimensional vector space of velocities: each tangent vector is the velocity `γ'(0)` of a smooth curve through `p`, two curves giving the same vector when they agree to first order in a chart. Algebraically, a tangent vector can also be defined as a directional-derivative operator on functions. In coordinates `x¹, ..., xⁿ`, the vectors `∂/∂x¹, ..., ∂/∂xⁿ` form a basis.

A **Riemannian metric** `g` assigns to every point an inner product on `T_pM`, varying smoothly. In coordinates, `ds² = g_ij dxⁱ dxʲ` (summing over repeated indices), with `g_ij` a symmetric positive-definite matrix at each point: exactly the first fundamental form, in any dimension. From `g` we get:

- **Lengths** of curves, `L = ∫ √(g_ij ẋⁱ ẋʲ) dt`, and hence distance.
- **Geodesics**, curves that are locally shortest. They satisfy `ẍᵏ + Γᵏ_ij ẋⁱ ẋʲ = 0`, where the **Christoffel symbols** `Γᵏ_ij = ½ gᵏˡ (∂_i g_jl + ∂_j g_il - ∂_l g_ij)` are built from first derivatives of the metric. On a sphere the geodesics are great circles, which is why long-haul flights follow curved-looking routes on flat maps.
- **Curvature**, through the **Riemann curvature tensor**, which measures how a vector changes when carried around a small loop (parallel transport). In dimension `n` it has `n²(n² - 1)/12` independent components: 1 for surfaces (just `K`), 6 in dimension 3, 20 in dimension 4. Contracting it gives the **Ricci tensor** and the **scalar curvature**.

A striking model is the **hyperbolic plane**: the upper half-plane `y > 0` with metric `ds² = (dx² + dy²)/y²`. Its curvature is `-1` at every point, its geodesics are vertical lines and semicircles meeting the `x`-axis at right angles, and triangle angle sums are always less than `π`. It realises the non-Euclidean geometry in which the parallel postulate fails.

Every Riemannian manifold can be placed isometrically inside some Euclidean space `R^N` (John Nash's embedding theorem, 1950s), but the intrinsic viewpoint is usually far cleaner.

## From geometry to general relativity

Einstein's general relativity (1915) is Riemann's geometry with one change: the metric of spacetime is **Lorentzian**, with signature `(-, +, +, +)`, so it is not positive-definite. Spacetime is a 4-dimensional manifold, and

- the metric `g_μν` plays the role of the gravitational field;
- bodies in free fall, feeling no forces but gravity, follow **timelike geodesics**; light follows **null geodesics** (`ds² = 0`);
- matter and energy curve spacetime according to the **Einstein field equations** `G_μν + Λ g_μν = (8πG/c⁴) T_μν`, where `G_μν` is the Einstein tensor built from the Ricci tensor and scalar curvature, `T_μν` describes matter and energy, and `Λ` is the cosmological constant.

"Gravity is not a force but curvature" is then a precise statement: in flat spacetime geodesics are straight lines; near a star they bend, so planets orbit and starlight is deflected. Tidal effects, such as the stretching of a falling body, are the Riemann tensor at work (**geodesic deviation**). The theory is used every day: satellite navigation clocks run fast relative to ground clocks, by about 38 microseconds per day once the effects of weaker gravity and orbital speed are combined, and the system corrects for it.

At research level, curvature tools have also solved purely mathematical problems: Richard Hamilton's Ricci flow (1982), which evolves a metric to smooth out its curvature, was the method Grigori Perelman used to prove the Poincaré conjecture.

## Worked examples

**Example 1: curvature and torsion of a helix.** Let `r(t) = (a cos t, a sin t, bt)` with `a > 0`.

1. `r' = (-a sin t, a cos t, b)`, so `|r'| = √(a² + b²)`.
2. `r'' = (-a cos t, -a sin t, 0)` and `r''' = (a sin t, -a cos t, 0)`.
3. `r' × r'' = (ab sin t, -ab cos t, a²)`, with length `a√(a² + b²)`.
4. `κ = a√(a² + b²) / (a² + b²)^(3/2) = a/(a² + b²)`.
5. `(r' × r'') · r''' = a²b sin² t + a²b cos² t = a²b`, so `τ = a²b / (a²(a² + b²)) = b/(a² + b²)`.
6. Checks: with `b = 0` the helix is a circle of radius `a`, giving `κ = 1/a` and `τ = 0`, as it should. Both are constant, as expected for a curve that looks the same at every point.

**Example 2: curvature of the sphere from the metric alone.** Use `E = R²`, `F = 0`, `G = R² sin² u`.

1. `√(EG) = R² sin u` (for `0 < u < π`).
2. `G_u = 2R² sin u cos u`, so `G_u / √(EG) = 2 cos u`, whose `u`-derivative is `-2 sin u`.
3. `E_v = 0`, so the second term vanishes.
4. `K = -1/(2R² sin u) × (-2 sin u) = 1/R²`.

We never used the normal vector: this is the Theorema Egregium in action, and it agrees with `k₁ k₂ = (1/R)(1/R)`.

**Example 3: a triangle with three right angles.** On a sphere of radius `R`, take the triangle bounded by the equator and two meridians 90° apart (one-eighth of the sphere).

1. Each angle is `π/2`, so the angle sum is `3π/2`.
2. The area is `4πR²/8 = πR²/2`.
3. Gauss–Bonnet predicts angle sum `= π + K × area = π + (1/R²)(πR²/2) = 3π/2`. It matches.
4. The angle excess `π/2` measures the curvature enclosed.

## Common mistakes

- Using `|f''|` as the curvature of a graph. The correct formula divides by `(1 + f'²)^(3/2)`.
- Forgetting to normalise: `|dT/dt|` is not the curvature unless the curve has unit speed.
- Thinking mean curvature is intrinsic. Only Gaussian curvature survives bending (Theorema Egregium).
- Assuming `K = 0` means flat in appearance. A cylinder and a cone have `K = 0` away from the cone's tip, though they look curved.
- Treating coordinates as geometry. Spherical coordinates break down at the poles, but the sphere is smooth there.
- Reading "gravity is curvature" as "space is curved like a rubber sheet". It is spacetime, including time, whose metric is curved, and the rubber-sheet picture misleads.

## Key terms

- **Curvature `κ`**: rate of turning of the unit tangent per unit arc length.
- **Torsion `τ`**: rate at which a curve twists out of its osculating plane.
- **Frenet–Serret frame**: the orthonormal frame `T, N, B` moving along a curve.
- **First fundamental form (metric)**: the quadratic form `E du² + 2F du dv + G dv²` giving lengths on a surface.
- **Principal curvatures**: the largest and smallest normal curvatures at a point.
- **Gaussian curvature `K`**: the product of the principal curvatures.
- **Theorema Egregium**: Gauss's theorem that `K` depends only on the metric.
- **Gauss–Bonnet theorem**: total curvature of a closed surface equals `2π` times its Euler characteristic.
- **Smooth manifold**: a space covered by charts with smooth overlap maps.
- **Tangent space**: the vector space of velocities of curves through a point.
- **Riemannian metric**: a smoothly varying inner product on tangent spaces.
- **Geodesic**: a locally length-minimising curve, the analogue of a straight line.
- **Lorentzian metric**: a metric of signature `(-, +, +, +)`, used for spacetime.

## Check yourself

1. What is the curvature of a circle of radius 5?
Answer: `1/5`.

2. Why does a plane curve have zero torsion?
Answer: Its tangent and normal stay in the plane, so the binormal is constant and `dB/ds = -τN = 0`.

3. A cone has `K = 0` away from its tip. What does that tell you about making one from paper?
Answer: It is locally isometric to a plane, so it can be made from a flat sheet without stretching, which is why paper cones are easy to make.

4. At the bottom of a bowl-shaped surface `z = x² + y²`, what is `K`?
Answer: `f_xx = f_yy = 2`, `f_xy = 0` and the gradient is zero, so `K = 4`.

5. Can a surface shaped like a doughnut have positive Gaussian curvature everywhere?
Answer: No. By Gauss–Bonnet its total curvature is `2π χ = 0`, so `K` must be negative somewhere if it is positive somewhere.

6. How many independent components does the Riemann tensor have in dimension 3?
Answer: `9 × 8 / 12 = 6`.

7. In general relativity, what path does a freely falling particle follow?
Answer: A timelike geodesic of the spacetime metric.

## Sources and further reading
- [English Wikipedia](https://en.wikipedia.org): "Frenet–Serret formulas", "Gaussian curvature", "Theorema Egregium", "Gauss–Bonnet theorem", "Riemannian manifold" and "Einstein field equations".
- [ProofWiki](https://proofwiki.org): proofs of the Theorema Egregium and related results on curves and surfaces.
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the relativity material, for a physicist's view of curved spacetime.
- [arXiv preprints](https://arxiv.org): "Curvature of surfaces in euclidean 3-space: philosophical analysis of Gauss' Theorema Egregium" (arXiv:1402.1018) and "The geometry of manifolds and the perception of space" (arXiv:1605.00890); check each paper's licence before reuse.
- [nLab](https://ncatlab.org): pages on Riemannian manifolds, connections and curvature for a more abstract treatment (link only).

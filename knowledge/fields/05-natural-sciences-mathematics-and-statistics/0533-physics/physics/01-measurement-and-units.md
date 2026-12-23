---
title: Measurement and Units
subject: 0533/physics
order: 1
levels: [2, 3]
sources: [light-and-matter, wikipedia-en]
further_reading: [nist-codata, openstax-university-physics]
---
# Measurement and Units

Physics is the science of things that can be measured, so every physics idea eventually becomes a number with a unit. This lesson explains the International System of Units (SI) and how it is now built on fixed constants of nature, the metric prefixes, how to convert between units, how to report a measurement honestly with significant figures and an uncertainty, and how to use dimensional analysis to catch mistakes before they cost you marks or money. These skills are used in every later lesson, so it pays to get them solid now.

## Quantities, numbers and units

A physical quantity is anything you can measure: a length, a time, a mass, a temperature. Writing it down always needs two parts, a number and a unit. "The table is 1.5" means nothing; "the table is 1.5 m long" is information. The unit tells you which standard the number is being compared with: 1.5 m means "one and a half times the length of one metre".

Treat the unit as part of the algebra. If a car travels 120 km in 2 h, its average speed is 120 km / 2 h = 60 km/h. The units divide just like the numbers do. This habit, carrying units through every line of a calculation, is the single best way to avoid errors.

Some quantities are **base quantities**, chosen as independent starting points. Every other quantity is a **derived quantity** built from them by multiplying and dividing. Speed is length divided by time; force is mass times length divided by time squared.

## The SI and its defining constants

The International System of Units (SI) has seven base units. Since 20 May 2019 every one of them is defined by fixing the exact numerical value of a constant of nature. Earlier, the kilogram was defined by a particular metal cylinder kept near Paris, which could gain or lose atoms; now nobody needs that cylinder, and in principle any well-equipped laboratory anywhere can realise the units.

| Base quantity | Unit | Symbol | Defined by fixing |
|---|---|---|---|
| time | second | s | caesium-133 hyperfine frequency, ΔνCs = 9 192 631 770 Hz |
| length | metre | m | speed of light, c = 299 792 458 m/s |
| mass | kilogram | kg | Planck constant, h = 6.626 070 15 × 10⁻³⁴ J s |
| electric current | ampere | A | elementary charge, e = 1.602 176 634 × 10⁻¹⁹ C |
| temperature | kelvin | K | Boltzmann constant, k = 1.380 649 × 10⁻²³ J/K |
| amount of substance | mole | mol | Avogadro constant, N_A = 6.022 140 76 × 10²³ per mol |
| luminous intensity | candela | cd | luminous efficacy K_cd = 683 lm/W at 540 × 10¹² Hz |

These values are exact by definition: they have no uncertainty at all. The logic runs backwards from what you might expect. We do not measure the speed of light in metres per second any more; instead, the metre is defined as the distance light travels in vacuum in 1/299 792 458 of a second. The second, in turn, is defined by counting 9 192 631 770 oscillations of the radiation from a particular transition in caesium-133 atoms, which is what atomic clocks do.

Other constants that you will meet, such as the gravitational constant G = 6.674 30 × 10⁻¹¹ N m² kg⁻² (CODATA 2022 value), are still measured and do carry an uncertainty. A useful rule: the seven defining constants are exact, almost everything else is measured.

Derived units with special names include the newton (N = kg m s⁻²) for force, the joule (J = N m) for energy, the watt (W = J/s) for power, the pascal (Pa = N/m²) for pressure, the coulomb (C = A s) for charge, the volt (V = J/C) and the hertz (Hz = s⁻¹) for frequency.

## Prefixes and scientific notation

Physics deals with sizes from atomic nuclei (about 10⁻¹⁵ m) to the observable universe (about 10²⁶ m). Scientific notation writes a number as a value between 1 and 10 times a power of ten: 0.000 52 m = 5.2 × 10⁻⁴ m. SI prefixes attach those powers of ten to unit names.

| Prefix | Symbol | Factor | Prefix | Symbol | Factor |
|---|---|---|---|---|---|
| kilo | k | 10³ | milli | m | 10⁻³ |
| mega | M | 10⁶ | micro | µ | 10⁻⁶ |
| giga | G | 10⁹ | nano | n | 10⁻⁹ |
| tera | T | 10¹² | pico | p | 10⁻¹² |
| peta | P | 10¹⁵ | femto | f | 10⁻¹⁵ |

The list runs further in both directions: in 2022 the General Conference on Weights and Measures added ronna (10²⁷), quetta (10³⁰), ronto (10⁻²⁷) and quecto (10⁻³⁰). Note that capital M (mega) and small m (milli) differ by a factor of 10⁹, so the case of a symbol matters. Also note the odd one out: the base unit of mass, the kilogram, already contains a prefix, so a thousandth of a kilogram is a gram, not a "millikilogram".

## Converting units

The safest method is to multiply by a fraction equal to 1. Because 1 km = 1000 m, the fraction (1000 m / 1 km) equals 1, and multiplying by it changes the units without changing the quantity.

Example: convert 3.6 km to metres. 3.6 km × (1000 m / 1 km) = 3600 m. The "km" cancels top and bottom.

Squared and cubed units need the factor squared or cubed. One square metre is (100 cm)² = 10 000 cm², not 100 cm². One cubic metre is 10⁶ cm³, and since one litre is 1000 cm³, 1 m³ = 1000 L.

Some non-SI units are defined exactly in SI terms: the inch is exactly 2.54 cm, so a mile (5280 feet of 12 inches) is exactly 1609.344 m. Others, such as the electronvolt (1 eV = 1.602 176 634 × 10⁻¹⁹ J, exact because e is exact), are used where they are convenient.

## Significant figures

A measurement written as 2.30 m claims more than one written as 2.3 m: the final zero says you measured to the nearest centimetre. **Significant figures** are the digits that carry real information.

Rules for counting:

- All non-zero digits count: 4.25 has three.
- Zeros between non-zero digits count: 1.05 has three.
- Leading zeros never count; they only place the decimal point: 0.0052 has two.
- Trailing zeros after a decimal point count: 2.300 has four.
- Trailing zeros in a whole number such as 1500 are ambiguous. Scientific notation removes the doubt: 1.5 × 10³ has two, 1.500 × 10³ has four.

Rules for calculating:

- When multiplying or dividing, round the answer to the smallest number of significant figures among the inputs.
- When adding or subtracting, round to the least precise decimal place among the inputs: 12.1 + 0.035 = 12.135, which rounds to 12.1.
- Keep extra digits in the middle of a long calculation and round only at the end; rounding at every step lets errors build up.

Exact numbers, such as the 2 in "twice the radius" or a defined conversion like 1000 m per km, have unlimited significant figures and never limit the answer.

## Uncertainty, accuracy and precision

No measurement is perfect. The **uncertainty** is an honest estimate of the range in which the true value probably lies, written as 4.25 ± 0.05 cm. For a single reading on a scale, a common estimate is half the smallest division; for a digital meter, one unit in the last digit (or the maker's specification).

When a measurement is repeated, the readings scatter. Take the mean as the best value. A simple estimate of its uncertainty, often used in school labs, is half the range (largest minus smallest, divided by two). University courses use the standard deviation and the standard error of the mean, which do the same job more rigorously.

Two words are often confused:

- **Accuracy** is how close a result is to the true value.
- **Precision** is how close repeated results are to each other.

A stopwatch that a student always starts late gives precise but inaccurate times: the readings agree, but all are wrong in the same direction. This is a **systematic error**, and averaging does not remove it; only a better method or a calibration does. **Random errors** scatter readings both ways and do shrink when you average many readings.

Combining uncertainties, at the simple level used in school:

- Adding or subtracting quantities: add the absolute uncertainties.
- Multiplying or dividing: add the relative (fractional or percentage) uncertainties.
- Raising to a power n: multiply the relative uncertainty by n.

University courses add independent uncertainties "in quadrature" (the square root of the sum of squares), which gives a smaller and more realistic total, but the simple rule is a safe upper bound. Quote the final uncertainty to one or two significant figures, and round the value to the same decimal place.

## Dimensional analysis

Every quantity has **dimensions**: combinations of mass [M], length [L], time [T] and the other base quantities. Speed has dimensions [L T⁻¹]; acceleration [L T⁻²]; force [M L T⁻²]; energy [M L² T⁻²].

Two rules follow from the fact that you cannot compare apples with metres:

1. Both sides of a correct equation must have the same dimensions.
2. You can only add or subtract quantities with the same dimensions.

So if you derive "distance = velocity × time²", a quick check shows [L T⁻¹][T²] = [L T], not [L]; something is wrong. Dimensional analysis cannot detect a missing pure number such as ½ or 2π, but it catches a large share of algebra slips.

It can also predict how a result must depend on its inputs. Suppose a pendulum's period T depends only on its length L, the gravitational field g and maybe the mass m. Write T = L^a g^b m^c. Dimensions: [T] = [L]^a [L T⁻²]^b [M]^c. Matching powers of M gives c = 0; of T gives −2b = 1, so b = −½; of L gives a + b = 0, so a = ½. Therefore T is proportional to √(L/g), and the mass does not matter. The full theory supplies the missing factor: T = 2π√(L/g) for small swings.

## Worked examples

**Example 1: a speed conversion.** A car travels at 72 km/h. What is this in m/s?

1. Write the conversion factors as fractions equal to 1: (1000 m / 1 km) and (1 h / 3600 s).
2. Multiply: 72 km/h × 1000 m/km × 1 h/3600 s = 72 000 m / 3600 s.
3. Divide: 72 000 / 3600 = 20.
4. Answer: 20 m/s. A handy shortcut follows: divide km/h by 3.6 to get m/s.

**Example 2: an area with its uncertainty.** A card measures 4.25 ± 0.05 cm by 2.1 ± 0.05 cm. Find its area.

1. Area = 4.25 cm × 2.1 cm = 8.925 cm².
2. Relative uncertainties: 0.05/4.25 = 0.0118 (1.18 %) and 0.05/2.1 = 0.0238 (2.38 %).
3. For a product, add relative uncertainties: 0.0118 + 0.0238 = 0.0356, about 3.6 %.
4. Absolute uncertainty: 0.0356 × 8.925 cm² = 0.32 cm².
5. Report: area = 8.9 ± 0.3 cm². The width has only two significant figures, and the uncertainty confirms the answer is only good to the first decimal place.

**Example 3: averaging repeated readings.** Five timings of a pendulum's swing are 2.31 s, 2.28 s, 2.35 s, 2.30 s and 2.26 s.

1. Mean = (2.31 + 2.28 + 2.35 + 2.30 + 2.26) / 5 = 11.50 / 5 = 2.30 s.
2. Range = 2.35 − 2.26 = 0.09 s, so half the range is 0.045 s.
3. Report: 2.30 ± 0.05 s.
4. Compare with theory: a 1.00 m pendulum with g = 9.81 m/s² gives T = 2π√(1.00/9.81) = 2.006 s. The measured value is clearly different, so either the pendulum is not 1.00 m long or the student timed something other than one full swing. Uncertainty tells you when a disagreement is real.

**Example 4: checking an equation.** A student writes kinetic energy as E = m v. Check it.

1. Energy has dimensions [M L² T⁻²].
2. m v has dimensions [M][L T⁻¹] = [M L T⁻¹], which is momentum, not energy.
3. The correct formula, E = ½ m v², gives [M][L² T⁻²] = [M L² T⁻²], which matches.

## Common mistakes

- Writing a number without a unit, or mixing units (for example centimetres and metres) in one formula.
- Converting area or volume with the linear factor: 1 m² is 10 000 cm², not 100 cm².
- Confusing m (milli) with M (mega), or writing "Km" or "kgs" instead of km and kg.
- Copying every digit from a calculator: an answer of 8.925 cm² from inputs measured to two figures overstates the precision.
- Rounding at every intermediate step, which lets rounding errors grow.
- Thinking that averaging removes systematic errors; it only reduces random ones.
- Believing a dimensionally correct equation must be right: dimensional analysis cannot see missing factors like ½ or 2π.
- Thinking the SI constants such as c and h are still "measured" values with error bars; since 2019 they are exact by definition.

## Key terms

- **SI**: the International System of Units, with seven base units defined by fixed constants of nature.
- **Base unit**: one of the seven independent SI units (s, m, kg, A, K, mol, cd).
- **Derived unit**: a unit built from base units, such as the newton or the joule.
- **Defining constant**: a constant of nature, such as c or h, whose numerical value is fixed exactly to define the units.
- **Prefix**: a word or symbol that multiplies a unit by a power of ten, such as kilo (10³) or nano (10⁻⁹).
- **Significant figures**: the digits of a measured value that carry real information.
- **Uncertainty**: an estimate of the range within which the true value probably lies.
- **Accuracy**: closeness of a result to the true value.
- **Precision**: closeness of repeated results to one another.
- **Systematic error**: an error that shifts all readings the same way.
- **Random error**: an error that scatters readings unpredictably in both directions.
- **Dimensions**: the combination of base quantities (such as [M L T⁻²]) that a quantity is built from.

## Check yourself

1. Convert 25 m/s to km/h.
Answer: 25 × 3.6 = 90 km/h.

2. How many significant figures are in 0.004 070?
Answer: Four (4, 0, 7 and the final 0); the leading zeros do not count.

3. Since 2019, which constant defines the kilogram, and does it have an uncertainty?
Answer: The Planck constant, h = 6.626 070 15 × 10⁻³⁴ J s, which is exact by definition and has no uncertainty.

4. How many cubic centimetres are in 2.5 litres, and how many cubic metres?
Answer: 2500 cm³, which is 2.5 × 10⁻³ m³.

5. A length is 12.0 ± 0.1 cm and another is 8.0 ± 0.1 cm. What is their difference with its uncertainty?
Answer: 4.0 ± 0.2 cm; for a difference the absolute uncertainties add.

6. A radius is measured with a 2 % uncertainty. What is the percentage uncertainty in the area of the circle, A = πr², using the simple rule?
Answer: 4 %, because squaring doubles the relative uncertainty (π is exact).

7. Show that pressure × volume has the dimensions of energy.
Answer: Pressure is force per area, [M L T⁻²]/[L²] = [M L⁻¹ T⁻²]; times volume [L³] gives [M L² T⁻²], the dimensions of energy.

8. A set of readings all lie close together but well away from the true value. Are they accurate, precise, both or neither?
Answer: Precise but not accurate, which points to a systematic error.

## Sources and further reading
- [NIST CODATA fundamental physical constants](https://physics.nist.gov/cuu/Constants/): the official list of constants, including the seven exact SI defining constants and measured ones such as G.
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the opening chapters on scaling, units and order-of-magnitude estimates.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 1, chapter 1, on units, conversion, dimensional analysis, significant figures and uncertainty.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "International System of Units", "2019 revision of the SI" and "Metric prefix".

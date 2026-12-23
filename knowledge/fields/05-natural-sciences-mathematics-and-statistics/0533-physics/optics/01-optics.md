---
title: Optics
subject: 0533/optics
order: 1
levels: [3, 6]
sources: [light-and-matter, wikipedia-en]
further_reading: [openstax-university-physics, feynman-lectures]
---
# Optics

Optics is the study of how light is reflected, bent, focused, spread and filtered. It explains how we see, how glasses correct sight, how cameras and telescopes work, and how lasers and optical fibres carry most of the world's data. This lesson starts with **geometric optics**, which treats light as rays and describes ray diagrams in words, then turns to **wave optics** (diffraction and polarisation) and ends with lasers and fibres.

## Rays, reflection and refraction

When objects and openings are much larger than the wavelength of light (about 400 to 700 nm for visible light), light can be drawn as straight **rays**, and two rules decide almost everything:

- **Reflection**: the angle of reflection equals the angle of incidence, both measured from the **normal** (the line perpendicular to the surface).
- **Refraction** (Snell's law): n₁ sin θ₁ = n₂ sin θ₂, where n is the **refractive index**, the ratio of light's speed in vacuum to its speed in the material. Typical values are about 1.00 for air, 1.33 for water and 1.5 for glass.

Going from a higher to a lower index, light bends away from the normal, and beyond the **critical angle**, where sin θ_c = n₂/n₁, it is totally internally reflected. Because n depends slightly on wavelength (**dispersion**), different colours bend by different amounts, which is how prisms and raindrops split white light.

Sign convention: distances are positive for real objects and images, negative for virtual images; focal lengths are positive for converging elements and negative for diverging ones.

## Mirrors

A **plane mirror** forms an upright image the same size as the object and as far behind the mirror as the object is in front. The image is **virtual**: light only appears to come from behind the mirror.

A **concave mirror**, curved like the inside of a spoon, has a **focal point** halfway between the mirror and its centre of curvature, so f = R/2. Rays parallel to the axis reflect through the focal point. A **convex mirror** bulges outward; parallel rays reflect as if they came from a focal point behind it.

Mirrors and lenses obey the same equation, with object distance d_o and image distance d_i:

`1/f = 1/d_o + 1/d_i`, with magnification `m = −d_i / d_o`

**A ray diagram in words, for a concave mirror.** Put the object as an upright arrow on the axis, farther from the mirror than the centre of curvature. Draw three rays from the arrow's tip. The first runs parallel to the axis, hits the mirror and reflects through the focal point. The second goes through the focal point on its way in and reflects back parallel to the axis. The third passes through the centre of curvature, hits the mirror head-on and comes straight back. The three reflected rays meet at one point, in front of the mirror, below the axis, and closer to the mirror than the object: the image is real, inverted and smaller. Move the object inside the focal point and the reflected rays spread apart; extended backwards, they meet behind the mirror, giving an upright, enlarged virtual image. That is how a shaving or make-up mirror works.

Convex mirrors always give upright, smaller virtual images with a wide field of view.

## Lenses

A **converging (convex) lens** brings parallel rays to a real focus at distance f behind it. A **diverging (concave) lens** spreads them so that they seem to come from a focus at distance f in front of it. The same equation as for mirrors applies, with d_i positive for a real image on the far side of the lens. The **power** of a lens is P = 1/f with f in metres, measured in **dioptres** (D).

**A ray diagram in words, for a converging lens.** With the object beyond the focal point, draw three rays from its tip. One travels parallel to the axis and, after the lens, passes through the far focal point. One passes straight through the centre of the lens without bending (true for a thin lens). One passes through the near focal point and leaves the lens parallel to the axis. They meet on the far side, giving a real, inverted image that can be caught on a screen. If the object is placed inside the focal length, the rays diverge after the lens, and tracing them backwards they appear to come from a larger, upright, virtual image on the same side as the object. That is a magnifying glass.

A diverging lens always gives a virtual, upright, smaller image.

| Element and object position | Image |
|---|---|
| converging lens or concave mirror, object beyond 2f | real, inverted, smaller |
| same, object between f and 2f | real, inverted, larger |
| same, object inside f | virtual, upright, larger |
| diverging lens or convex mirror, any position | virtual, upright, smaller |

Real lenses have **aberrations**: rays through the edge focus at a slightly different point (spherical aberration), and dispersion gives coloured fringes (chromatic aberration). Camera lenses combine several elements to correct them.

## The eye and optical instruments

The **eye** focuses light onto the light-sensitive **retina**. The cornea, the curved clear front surface, does most of the bending, roughly two thirds of the eye's total power of about 60 dioptres. The flexible **lens** inside provides the rest and can change shape to focus on near or distant objects (**accommodation**). By convention a normal eye's **near point**, the closest distance it can focus comfortably, is taken as 25 cm; in practice it recedes with age.

Common focusing problems:

- **Myopia** (short sight): the eye focuses distant objects in front of the retina. A diverging lens corrects it.
- **Hyperopia** (long sight): near objects focus behind the retina. A converging lens corrects it.
- **Presbyopia**: with age the lens stiffens and near focus is lost; reading glasses help.

Optical instruments extend the eye:

- A **magnifying glass** lets an object be held closer than 25 cm while still being in focus. Its angular magnification is about 25 cm / f when the image is at infinity (relaxed eye), or 1 + 25 cm / f when the image is at the near point.
- A **camera** forms a real image on a sensor; its **f-number**, N = f/D (focal length over aperture diameter), sets how much light gets in.
- A **compound microscope** uses a short-focus objective to make a magnified real image, then an eyepiece acting as a magnifier. Its magnification is roughly (L/f_o) × (25 cm/f_e), where L is the distance between the objective's focal point and the image it forms (the tube length).
- A **refracting telescope** uses a long-focus objective to form a real image of a distant object, viewed through a short-focus eyepiece. Its angular magnification is f_o/f_e. Large research telescopes use mirrors instead.

## Diffraction and the limits of resolution

When light passes through an opening or past an edge, it spreads out: **diffraction**. It becomes important when the opening is not much larger than the wavelength.

For a single slit of width a, light spreads into a bright central band with dark bands where

`a sin θ = m λ` (m = 1, 2, 3, …)

So a narrower slit gives a wider pattern. Interference from many equally spaced slits, a **diffraction grating** with spacing d, gives sharp bright lines at d sin θ = mλ, and gratings are used in spectrometers to measure wavelengths precisely.

A circular opening, such as a lens or the pupil, produces a central bright spot surrounded by faint rings. This means even a perfect lens cannot focus a point to a point. Two point sources can just be told apart when the centre of one's pattern falls on the first dark ring of the other, the **Rayleigh criterion**:

`θ_min ≈ 1.22 λ / D`

where D is the diameter of the aperture and θ_min is in radians. This is why astronomers build large telescopes, and why light microscopes cannot see details much smaller than about half a wavelength.

## Polarisation

Light is a transverse electromagnetic wave: its electric field vibrates at right angles to its direction of travel. In **unpolarised** light, such as sunlight or light from a bulb, the direction of vibration changes randomly. In **linearly polarised** light, it stays in one plane.

A **polarising filter** transmits only the component of the field along its axis. Unpolarised light passing through one comes out polarised with half the intensity. If polarised light of intensity I₀ then meets a second filter at angle θ to its polarisation, the transmitted intensity follows **Malus's law**:

`I = I₀ cos² θ`

Crossed filters (θ = 90°) block the light completely.

Polarisation also arises naturally:

- **Reflection**: light reflected from water, glass or a road is partly polarised horizontally, and at one special angle, **Brewster's angle**, where tan θ_B = n₂/n₁, the reflected light is completely polarised. Polarised sunglasses have vertical transmission axes to cut this glare.
- **Scattering**: light scattered by air molecules is partly polarised, most strongly at 90° from the Sun.

## Lasers

A **laser** (light amplification by stimulated emission of radiation) produces light very different from a bulb's. Its principle rests on **stimulated emission**, an idea Einstein introduced in 1917: an atom in an excited state, struck by a photon of just the right energy, can emit a second photon identical to the first, with the same frequency, direction and phase.

Three ingredients make a laser:

1. A **gain medium** (a crystal, gas, dye or semiconductor) in which the right transitions occur.
2. **Pumping** (by light, an electric discharge or a current) to create a **population inversion**, more atoms in the upper state than the lower, so stimulated emission outweighs absorption.
3. An **optical cavity**, typically two mirrors, one partly transparent, so light bounces back and forth and is amplified on each pass before part of it leaves as the beam.

Laser light is **monochromatic** (a very narrow range of wavelengths), **coherent** (the waves stay in step), and highly **directional**, so it can be focused to a tiny spot. The first working laser, using a ruby crystal, was built by Theodore Maiman in 1960. Today lasers read barcodes, cut metal, correct eyesight and drive fibre-optic communication.

Laser safety matters: even a low-power beam, focused by the eye's lens onto the retina, can cause permanent damage. Never look into a laser beam or point one at people or aircraft, and follow the safety class and rules for any laser you use.

## Fibre optics

An **optical fibre** is a thin strand of very pure glass, with a central **core** surrounded by a **cladding** of slightly lower refractive index. Light entering the core at a shallow enough angle meets the core–cladding boundary beyond the critical angle and is totally internally reflected again and again, so it follows the fibre around gentle bends.

The range of angles a fibre accepts is described by its **numerical aperture**, NA = √(n_core² − n_cladding²); light from air is accepted within a half-angle θ where sin θ = NA. In **multimode** fibre the core is wide enough for light to take many paths of slightly different lengths, which smears out short pulses. **Single-mode** fibre has a core only a few wavelengths across, so light travels essentially along one path, allowing very high data rates over long distances.

Modern fibres are astonishingly clear: at 1550 nm, losses of about 0.2 dB per kilometre are typical, so about 1% of the light remains after 100 km. Charles Kao shared the 2009 Nobel Prize in Physics for his work showing that glass fibres could be made pure enough for communication.

## Worked examples

**Example 1: a concave mirror.** An object is 30 cm from a concave mirror of focal length 20 cm. Find the image.

1. 1/d_i = 1/f − 1/d_o = 1/20 − 1/30 = 3/60 − 2/60 = 1/60, so d_i = 60 cm.
2. m = −d_i/d_o = −60/30 = −2.
3. The image is real, inverted, twice the size, 60 cm in front of the mirror. Moving the object to 10 cm gives 1/d_i = 1/20 − 1/10 = −1/20, so d_i = −20 cm and m = +2: a virtual, upright, magnified image behind the mirror.

**Example 2: correcting vision.** (a) A short-sighted person can see clearly only up to 2.0 m. (b) A long-sighted person's near point is 1.0 m. What lenses, worn close to the eye, are needed?

1. (a) The lens must make very distant objects appear at 2.0 m: an object at infinity must give a virtual image at d_i = −2.0 m. So 1/f = 0 + 1/(−2.0), f = −2.0 m and P = −0.50 D, a diverging lens.
2. (b) An object at 0.25 m must give a virtual image at 1.0 m: 1/f = 1/0.25 + 1/(−1.0) = 4 − 1 = 3, so P = +3.0 D, a converging lens.

**Example 3: resolving power.** What is the smallest angle a telescope with a 10 cm aperture can resolve in green light (550 nm)?

1. θ_min = 1.22 λ/D = 1.22 × 550 × 10⁻⁹ / 0.10 = 6.7 × 10⁻⁶ rad.
2. In arcseconds: 6.71 × 10⁻⁶ × (180/π) × 3600 ≈ 1.4″.

**Example 4: a diffraction grating.** Yellow sodium light, 589 nm, falls on a grating with 600 lines per mm.

1. d = 1 mm / 600 = 1.667 × 10⁻⁶ m.
2. First order: sin θ = λ/d = 589 × 10⁻⁹ / 1.667 × 10⁻⁶ = 0.353, so θ = 20.7°.
3. Second order: sin θ = 0.707, θ = 45.0°. Third order would need sin θ = 1.06, impossible, so only two orders appear on each side.

**Example 5: polarisers and Brewster's angle.** (a) Unpolarised light of intensity I₀ passes through two polarisers whose axes are at 60°. (b) At what angle is light reflected from glass (n = 1.50) completely polarised?

1. (a) After the first: I₀/2. After the second: (I₀/2) cos² 60° = (I₀/2)(0.25) = I₀/8.
2. (b) tan θ_B = 1.50/1.00, so θ_B = 56.3° from the normal.

**Example 6: a fibre.** A fibre has a core of index 1.48 and cladding of 1.46.

1. Critical angle at the boundary: sin θ_c = 1.46/1.48 = 0.986, θ_c = 80.6°.
2. NA = √(1.48² − 1.46²) = √(2.1904 − 2.1316) = √0.0588 = 0.242.
3. Acceptance half-angle in air: θ = arcsin 0.242 = 14.0°.

## Common mistakes

- Measuring angles from the surface rather than from the normal.
- Forgetting sign conventions: a negative d_i means a virtual image, and a diverging lens has negative f.
- Thinking a plane mirror reverses left and right. It reverses front to back; left-right reversal is how we interpret it.
- Thinking a bigger magnification always shows more detail. Beyond the diffraction limit, extra magnification only enlarges the blur.
- Applying Malus's law to unpolarised light. A single ideal polariser always passes half of unpolarised light, whatever its angle.
- Thinking laser light is dangerous only at high power. Even small lasers can damage the retina.

## Key terms

- **Refractive index**: the ratio of the speed of light in vacuum to its speed in a material.
- **Focal length**: the distance from a mirror or lens to its focal point.
- **Real image**: an image formed where light rays actually meet; it can be projected on a screen.
- **Virtual image**: an image from which rays only appear to come.
- **Dioptre**: the unit of lens power, the reciprocal of focal length in metres.
- **Rayleigh criterion**: two points are just resolved when their angular separation is about 1.22λ/D.
- **Polarisation**: the direction in which a light wave's electric field vibrates.
- **Malus's law**: I = I₀ cos² θ for polarised light passing a polariser.
- **Brewster's angle**: the angle of incidence at which reflected light is completely polarised.
- **Stimulated emission**: emission of a photon identical to the one that triggers it.
- **Population inversion**: more atoms in an upper energy state than a lower one, needed for laser action.
- **Numerical aperture**: a measure of the range of angles a fibre or lens accepts.

## Check yourself

1. What is the power of a converging lens with focal length 50 mm?
Answer: P = 1/0.050 m = +20 D.

2. Where must an object be placed in front of a converging lens to get an upright, magnified image?
Answer: Inside the focal length; the image is then virtual.

3. A slit is made narrower. What happens to the diffraction pattern?
Answer: It spreads out more, since the first minimum is at sin θ = λ/a.

4. Why do larger telescopes show finer detail, even at the same magnification?
Answer: The diffraction limit θ_min ≈ 1.22λ/D shrinks as the aperture D grows.

5. Polarised light passes through a polariser whose axis is at 90° to its polarisation. What comes out? What if a third polariser at 45° is placed between them?
Answer: Nothing comes out with the two crossed. With a 45° polariser between them, some light passes: I₀ × cos² 45° × cos² 45° = I₀/4 of the polarised light.

6. What three things does a laser need?
Answer: A gain medium, pumping to make a population inversion, and an optical cavity to feed light back through the medium.

7. A fibre loses 0.2 dB per km. What fraction of the light remains after 50 km?
Answer: The loss is 10 dB, so one tenth of the light remains.

## Sources and further reading
- [Benjamin Crowell, Light and Matter (physics)](https://www.lightandmatter.com/lm/): the optics volume, on ray diagrams, mirrors, lenses and wave optics.
- [OpenStax, University Physics](https://openstax.org/details/books/university-physics-volume-1): Volume 3, chapters 1 to 4: the nature of light and polarisation, geometric optics and image formation, interference, and diffraction.
- [The Feynman Lectures on Physics (online edition)](https://www.feynmanlectures.caltech.edu): Volume I, chapters 26 to 33 on optics, from the principle of least time to polarisation (read online; link only).
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Ray tracing (physics)", "Angular resolution", "Laser" and "Optical fiber".

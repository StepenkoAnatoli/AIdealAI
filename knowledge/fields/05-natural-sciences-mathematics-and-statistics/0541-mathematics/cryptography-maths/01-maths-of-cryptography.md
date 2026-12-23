---
title: The mathematics of cryptography
subject: 0541/cryptography-maths
order: 1
levels: [6]
sources: [proofwiki, wikipedia-en, wikibooks]
further_reading: [mit-ocw, arxiv]
---
# The mathematics of cryptography

Every time you open a secure website or send an encrypted message, your device and a computer it has never met agree on secret keys over a network anyone could be listening to. That this is possible is a discovery of the 1970s, resting on number theory: some calculations are easy to do but, as far as anyone knows, extremely hard to undo. This lesson explains the mathematics behind it, with small numbers you can check by hand. It covers fast modular exponentiation, the RSA cryptosystem, the Diffie-Hellman key exchange and the discrete logarithm problem, and an outline of elliptic-curve cryptography. It assumes you know modular arithmetic, the gcd, and Fermat's little theorem; the number theory lesson covers those.

Real systems need many extra safeguards, so never use these toy versions to protect anything.

## One-way functions and public keys

In **symmetric** cryptography, one secret key both locks and unlocks a message. Ciphers such as AES are fast and believed very secure, but how do two strangers agree on a key without being overheard?

**Public-key** (asymmetric) cryptography solves this. Each person has two keys: a **public key**, which anyone may know, and a **private key**, kept secret. Anyone can encrypt a message with your public key, but only your private key decrypts it. Public-key methods are slower, so in practice they agree a symmetric key that then encrypts the data.

This rests on **trapdoor one-way functions**: easy to compute, hard to invert, but easy to invert with a secret (the trapdoor). Number theory supplies candidates:

| Easy direction | Hard direction (as far as we know) | Used in |
|---|---|---|
| Multiply two large primes `p × q = n` | Factor `n` back into `p` and `q` | RSA |
| Compute `g^x mod p` | Recover `x` from `g^x mod p` | Diffie-Hellman, DSA |
| Compute `k × P` on an elliptic curve | Recover `k` from `k × P` | Elliptic-curve cryptography |

"Hard" here means that every known method takes an impractical amount of time for numbers hundreds of digits long. Nobody has proved that faster methods cannot exist; the security rests on the fact that very many skilled people have tried and failed to find them.

**History in brief.**

- 1976: Whitfield Diffie and Martin Hellman publish the idea of public-key cryptography and their key-exchange method.
- 1977: Ron Rivest, Adi Shamir and Leonard Adleman publish RSA.
- 1985: Neal Koblitz and Victor Miller independently propose elliptic-curve cryptography.
- 1994: Peter Shor shows that a large enough quantum computer could factor and compute discrete logarithms efficiently.
- 1997: the British agency GCHQ reveals that Clifford Cocks and colleagues had found essentially the same ideas in the early 1970s.
- 2024: the US standards agency NIST publishes its first post-quantum cryptography standards.

## Fast modular exponentiation

These systems need powers `m^e mod n` with `e` hundreds of digits long. Multiplying `m` by itself `e` times is hopeless. Two ideas make it fast.

1. **Reduce as you go.** Since `(a × b) mod n = ((a mod n) × (b mod n)) mod n`, we never need numbers bigger than `n^2`.
2. **Square and multiply.** Write the exponent in binary and build the answer from repeated squares.

To compute `3^13 mod 23`: in binary `13 = 1101`, that is `8 + 4 + 1`. Square repeatedly, reducing modulo 23 each time:

| Power | Value mod 23 |
|---|---|
| `3^1` | 3 |
| `3^2` | 9 |
| `3^4` | `9^2 = 81 ≡ 12` |
| `3^8` | `12^2 = 144 ≡ 6` |

Then `3^13 = 3^8 × 3^4 × 3^1 ≡ 6 × 12 × 3 = 216 ≡ 9 (mod 23)`, since `216 = 9 × 23 + 9`.

An exponent with `k` binary digits needs at most about `2k` multiplications, so a 2048-bit exponent needs a few thousand.

## RSA: the mathematics

**Key generation.**

1. Choose two large distinct primes `p` and `q` (in practice each roughly 1024 bits or more) and compute `n = p × q`.
2. Compute `φ(n) = (p - 1)(q - 1)`, Euler's totient of `n`.
3. Choose an exponent `e` with `1 < e < φ(n)` and `gcd(e, φ(n)) = 1`. A common choice in practice is `e = 65537`.
4. Compute `d`, the inverse of `e` modulo `φ(n)`, so that `e × d ≡ 1 (mod φ(n))`, using the extended Euclidean algorithm.
5. The **public key** is `(n, e)`. The **private key** is `d` (and `p`, `q`, `φ(n)` are kept secret or destroyed).

**Encryption and decryption.** A message is first turned into a number `m` with `0 ≤ m < n`.

- Encrypt: `c = m^e mod n`.
- Decrypt: `m = c^d mod n`.

**Why decryption works.** Since `ed ≡ 1 (mod φ(n))`, we can write `ed = 1 + kφ(n)` for some integer `k`. If `gcd(m, n) = 1`, Euler's theorem gives `m^φ(n) ≡ 1 (mod n)`, so

`c^d = m^(ed) = m^(1 + kφ(n)) = m × (m^φ(n))^k ≡ m × 1^k = m (mod n)`.

The rare case where `m` shares a factor with `n` also works, which can be shown with the Chinese remainder theorem by checking the congruence modulo `p` and modulo `q` separately.

**Why it is believed secure.** An attacker knows `n` and `e`. Factoring `n` would give `φ(n)` and then `d`; conversely, knowing `d` lets you factor `n`, so finding the private key is as hard as factoring. The best known classical method, the general number field sieve, is far too slow for well-chosen 2048-bit moduli. The RSA challenge number RSA-250 (829 bits) was factored in 2020 only with a very large amount of computing time.

**Signatures.** RSA also works backwards: the owner signs with `s = m^d mod n` (in practice `m` is a hash), and anyone can check that `s^e mod n` equals `m`.

**Textbook RSA is not safe as it stands.** It is deterministic (the same message always gives the same ciphertext, so an eavesdropper can test guesses), among other weaknesses. Real systems add a randomised **padding** scheme such as OAEP.

## Discrete logarithms and Diffie-Hellman

Let `p` be a prime. Some number `g` is a **primitive root** modulo `p` (a **generator**) if its powers `g, g^2, ..., g^(p-1)` give every non-zero remainder modulo `p`. For example, 2 is a primitive root modulo 29: its order is 28.

Computing `y = g^x mod p` is easy by square and multiply. The reverse problem, given `g`, `p` and `y`, find `x`, is the **discrete logarithm problem**. Ordinary logarithms are easy because `g^x` grows smoothly; modulo `p` the values jump around with no visible pattern, and for large well-chosen primes the best known classical methods are far too slow.

**The Diffie-Hellman key exchange.** Alice and Bob agree publicly on a prime `p` and a generator `g`.

1. Alice picks a secret `a` and sends `A = g^a mod p`.
2. Bob picks a secret `b` and sends `B = g^b mod p`.
3. Alice computes `B^a mod p`; Bob computes `A^b mod p`.
4. Both equal `g^(ab) mod p`, their shared secret.

An eavesdropper sees `p`, `g`, `A` and `B`. To get the secret they seem to need `a` or `b`, which means solving a discrete logarithm. (Whether computing `g^(ab)` from `g^a` and `g^b` is truly as hard as the discrete logarithm is an open question in general; the assumption that it is hard is called the **Diffie-Hellman assumption**.)

Bare Diffie-Hellman does not prove that Alice is talking to Bob: an attacker in the middle could run separate exchanges with each, so real protocols add signatures or certificates. The same idea works in any group where exponentiation is easy but its reverse is hard, which leads to elliptic curves.

## Elliptic curves in outline

An **elliptic curve** (for cryptography) is the set of points `(x, y)` satisfying

`y^2 = x^3 + ax + b`,

where `4a^3 + 27b^2 ≠ 0` (this condition rules out cusps and self-crossings), together with one extra "point at infinity", written `O`. Despite the name, these curves are not ellipses (the name comes from a historical link to ellipse arc lengths).

**Adding points.** Over the real numbers there is a geometric rule. To add points `P` and `Q`, draw the line through them; it meets the curve at exactly one more point; reflect that point in the `x`-axis to get `P + Q`. To double `P`, use the tangent line at `P`. The point at infinity acts as zero: `P + O = P`, and the reflection of `P` in the `x`-axis is `-P`. With this rule the points form an **abelian group**. In coordinates, if `P = (x1, y1)` and `Q = (x2, y2)`:

- slope `λ = (y2 - y1)/(x2 - x1)` if `P ≠ Q`, or `λ = (3x1^2 + a)/(2y1)` if `P = Q`;
- `x3 = λ^2 - x1 - x2`;
- `y3 = λ(x1 - x3) - y1`;
- `P + Q = (x3, y3)`.

(If the line is vertical, as when `Q = -P`, the answer is `O`.)

**Over a finite field.** Cryptography uses the same formulas modulo a prime `p`, where dividing means multiplying by a modular inverse. The curve becomes a finite set of points, but still a group. **Hasse's theorem** says the number of points `N`, including `O`, satisfies `|N - (p + 1)| ≤ 2√p`, so it is close to `p`.

**The elliptic-curve discrete logarithm problem.** Given a point `P`, computing `kP = P + P + ... + P` (`k` times) is fast, using "double and add", the analogue of square and multiply. Recovering `k` from `P` and `kP` is believed to be very hard for good curves, even harder relative to key size than ordinary discrete logarithms, because the clever methods that speed up factoring and discrete logarithms modulo `p` do not seem to apply. So elliptic-curve keys are much shorter: in NIST's guidance, a 256-bit elliptic-curve key gives roughly the security of a 3072-bit RSA key. Elliptic-curve key exchange and signatures are now standard on the web, and Bitcoin uses elliptic-curve signatures.

## The quantum threat and what comes next

Shor's algorithm would let a large, reliable quantum computer factor numbers and solve discrete logarithms (ordinary and elliptic-curve) efficiently, breaking RSA, Diffie-Hellman and elliptic-curve cryptography. Such machines do not exist yet, and experts disagree about when or whether they will, but data recorded today could be decrypted later. So **post-quantum** methods, based on problems such as finding short vectors in high-dimensional lattices, are being adopted. In August 2024 NIST published its first three post-quantum standards (FIPS 203, 204 and 205). Symmetric ciphers like AES are much less affected; doubling key lengths is considered enough.

## Worked examples

**Example 1: RSA with small numbers.** Take `p = 17` and `q = 23`.

1. `n = 17 × 23 = 391` and `φ(n) = 16 × 22 = 352`.
2. Choose `e = 7`. Since 352 is `2^5 × 11`, `gcd(7, 352) = 1`.
3. Find `d` by the extended Euclidean algorithm: `352 = 50 × 7 + 2` and `7 = 3 × 2 + 1`. Back-substitute: `1 = 7 - 3 × 2 = 7 - 3 × (352 - 50 × 7) = 151 × 7 - 3 × 352`. So `d = 151`. Check: `7 × 151 = 1057 = 3 × 352 + 1`.
4. Public key `(391, 7)`, private key `d = 151`.
5. Encrypt `m = 100`. Since `7 = 4 + 2 + 1`: `100^2 = 10000 ≡ 225 (mod 391)` (because `25 × 391 = 9775`); `100^4 ≡ 225^2 = 50625 ≡ 186` (because `129 × 391 = 50439`). Then `100^7 ≡ 186 × 225 × 100`. First `186 × 225 = 41850 ≡ 13` (because `107 × 391 = 41837`), then `13 × 100 = 1300 ≡ 127` (because `3 × 391 = 1173`). So `c = 127`.
6. Decrypt: `127^151 mod 391 = 100`, the original message (checked by computer; by hand, use square and multiply with `151 = 128 + 16 + 4 + 2 + 1`).

**Example 2: decrypting faster with the Chinese remainder theorem.** The key owner knows `p` and `q`, so they can work modulo each prime separately with smaller exponents.

1. Modulo 17: reduce the exponent modulo `p - 1 = 16`: `151 = 9 × 16 + 7`, so use exponent 7. Also `127 ≡ 8 (mod 17)`. Then `8^7 mod 17 = 15`.
2. Modulo 23: reduce the exponent modulo 22: `151 = 6 × 22 + 19`, so use 19. Also `127 ≡ 12 (mod 23)`. Then `12^19 mod 23 = 8`.
3. Solve `m ≡ 15 (mod 17)` and `m ≡ 8 (mod 23)`. The numbers that are 8 more than a multiple of 23 are 8, 31, 54, 77, 100, ...; and `100 = 5 × 17 + 15`. So `m = 100`, as before.
4. Real RSA software uses this trick to speed up decryption.

**Example 3: Diffie-Hellman.** Public values `p = 29`, `g = 2`. Alice's secret is `a = 9`, Bob's is `b = 11`.

1. Alice sends `A = 2^9 = 512 ≡ 19 (mod 29)` (since `17 × 29 = 493`).
2. Bob sends `B = 2^11 = 2048 ≡ 18 (mod 29)` (since `70 × 29 = 2030`).
3. Alice computes `18^9 mod 29 = 27`. Bob computes `19^11 mod 29 = 27`.
4. Shared secret: 27, which equals `2^99 mod 29`. An eavesdropper could solve `2^x ≡ 19 (mod 29)` by trying all 28 exponents, which is why real primes have thousands of bits.

**Example 4: points on a small elliptic curve.** Take `y^2 = x^3 + 3x + 5` over the integers modulo 13. Here `4 × 27 + 27 × 25 = 783 ≡ 3 (mod 13)`, not 0, so the curve is valid.

1. Testing each `x` from 0 to 12 finds 8 points: `(1, 3), (1, 10), (4, 4), (4, 9), (11, 2), (11, 11), (12, 1), (12, 12)`. With `O` there are `N = 9` points. Hasse's bound holds: `|9 - 14| = 5 ≤ 2√13 ≈ 7.2`.
2. Double `P = (1, 3)`: `λ = (3 × 1^2 + 3) / (2 × 3) = 6/6 = 1`. Then `x3 = 1 - 1 - 1 = -1 ≡ 12` and `y3 = 1 × (1 - 12) - 3 = -14 ≡ 12`. So `2P = (12, 12)`. Check: `12^2 = 144 ≡ 1` and `12^3 + 36 + 5 = 1769 ≡ 1 (mod 13)`.
3. Continuing, `P` has order 9: its multiples run through all 8 points and then `9P = O`, so this small group is cyclic.

## Common mistakes

- Forgetting to reduce modulo `n` at every step, so numbers become enormous.
- Computing `d` as the inverse of `e` modulo `n` instead of modulo `φ(n)`.
- Choosing `e` that shares a factor with `φ(n)`, so that no `d` exists.
- Thinking RSA's security is proved. It rests on the belief that factoring is hard, which is supported by long experience, not by proof.
- Using textbook RSA or bare Diffie-Hellman in practice, without padding or authentication.
- Treating "elliptic curve" as meaning "ellipse".

## Key terms

- **Public-key cryptography**: encryption with a public key for locking and a private key for unlocking.
- **Trapdoor one-way function**: easy to compute, hard to invert without secret information.
- **Square and multiply**: fast exponentiation using the binary digits of the exponent.
- **RSA**: public key `(n, e)`, private key `d` with `ed ≡ 1 (mod φ(n))`; encrypt `m^e`, decrypt `c^d`, modulo `n`.
- **Euler's totient** `φ(n)`: for `n = pq`, equal to `(p - 1)(q - 1)`.
- **Primitive root**: a number whose powers give every non-zero remainder modulo a prime.
- **Discrete logarithm**: the exponent `x` in `g^x ≡ y (mod p)`.
- **Diffie-Hellman key exchange**: two parties derive `g^(ab)` from publicly exchanged `g^a` and `g^b`.
- **Elliptic curve**: points satisfying `y^2 = x^3 + ax + b`, plus a point at infinity, forming a group.
- **Hasse's theorem**: a curve over the integers modulo `p` has between `p + 1 - 2√p` and `p + 1 + 2√p` points.
- **Post-quantum cryptography**: methods designed to resist attack by quantum computers.

## Check yourself

1. Compute `5^6 mod 13` by squaring.
Answer: `5^2 = 25 ≡ 12`, `5^4 ≡ 12^2 = 144 ≡ 1`, so `5^6 = 5^4 × 5^2 ≡ 1 × 12 = 12 (mod 13)`.

2. In RSA with `p = 5` and `q = 11`, find `n` and `φ(n)`. Is `e = 3` allowed?
Answer: `n = 55` and `φ(n) = 4 × 10 = 40`. Yes, since `gcd(3, 40) = 1`.

3. Continuing question 2, find `d`.
Answer: `d = 27`, because `3 × 27 = 81 = 2 × 40 + 1`.

4. Continuing, encrypt `m = 2` and decrypt the result.
Answer: `c = 2^3 = 8`. Decrypting, `8^27 mod 55 = 2`.

5. Why would factoring `n` break RSA?
Answer: From `p` and `q` an attacker computes `φ(n) = (p - 1)(q - 1)` and then `d` as the inverse of `e`, exactly as the owner did.

6. With `p = 23`, `g = 5`, Alice's secret `a = 3` and Bob's secret `b = 2`, what is the shared Diffie-Hellman secret?
Answer: `A = 125 ≡ 10`, `B = 25 ≡ 2`; Alice computes `2^3 = 8`, Bob computes `10^2 = 100 ≡ 8`. The secret is 8.

7. Why are elliptic-curve keys shorter than RSA keys for the same security?
Answer: The best known attacks on the elliptic-curve discrete logarithm problem are much slower than the best attacks on factoring, so smaller numbers give the same protection.

## Sources and further reading
- [MIT OpenCourseWare](https://ocw.mit.edu): the number theory and RSA lectures of 6.042J Mathematics for Computer Science, and course 6.875 Cryptography for a deeper treatment.
- [ProofWiki](https://proofwiki.org): proofs of Euler's theorem and the Chinese remainder theorem, the facts that make RSA decryption work.
- [arXiv preprints](https://arxiv.org): the Cryptography and Security section (cs.CR) for current research, including post-quantum methods; check each paper's licence before reuse.
- [English Wikipedia](https://en.wikipedia.org): articles "RSA (cryptosystem)", "Diffie-Hellman key exchange", "Elliptic-curve cryptography" and "Post-quantum cryptography".
- [Wikibooks](https://en.wikibooks.org): the book "Cryptography" for broader background (check each chapter's quality).

---
title: Number theory
subject: 0541/number-theory
order: 1
levels: [3, 6]
sources: [proofwiki, wikipedia-en, wikibooks]
further_reading: [book-of-proof, mit-ocw]
---
# Number theory

Number theory is the study of the whole numbers: which numbers divide which, how numbers break into primes, and what patterns appear when we only care about remainders. It is one of the oldest parts of mathematics, going back to Euclid around 300 BC, and one of the most useful, because modern cryptography is built on it. This lesson covers divisibility, the greatest common divisor and Euclid's algorithm, prime numbers and the fundamental theorem of arithmetic, modular arithmetic, Fermat's little theorem and the Chinese remainder theorem, and ends with some famous problems that nobody has yet solved.

## Divisibility

We work with the **integers** `..., -2, -1, 0, 1, 2, ...`. An integer `a` **divides** an integer `b`, written `a | b`, if `b = a × k` for some integer `k`. For example `3 | 12` because `12 = 3 × 4`, but 5 does not divide 12. We also say `b` is a **multiple** of `a`, or `a` is a **divisor** (factor) of `b`. Every integer divides 0, since `0 = a × 0`.

Simple rules follow from the definition:

- If `a | b` and `b | c`, then `a | c` (divisibility is transitive).
- If `a | b` and `a | c`, then `a | (b + c)` and `a | (b - c)`, and more generally `a | (xb + yc)` for any integers `x` and `y`.

The second rule is the workhorse of the subject. For example, if `d` divides both 91 and 65, then it divides `91 - 65 = 26`.

**Division with remainder.** For any integer `b` and any positive integer `a` there are unique integers `q` (the quotient) and `r` (the remainder) with

`b = q × a + r` and `0 ≤ r < a`.

For example `47 = 6 × 7 + 5`, so dividing 47 by 7 leaves remainder 5. This fact, the **division algorithm**, underlies everything else in this lesson.

**Divisibility tests** come from the same ideas. A number is divisible by 9 exactly when the sum of its decimal digits is divisible by 9, because `10` leaves remainder 1 when divided by 9, so every power of 10 does too. The digits of 123456789 add up to 45, which is a multiple of 9, so 123456789 is a multiple of 9.

## Greatest common divisor and Euclid's algorithm

The **greatest common divisor** `gcd(a, b)` of two integers, not both zero, is the largest integer dividing both. For example `gcd(12, 18) = 6`. Two numbers are **coprime** (or relatively prime) if their gcd is 1, such as 8 and 15.

For small numbers you can list divisors, but that is hopeless for large ones. **Euclid's algorithm** is far faster. It uses one fact: if `b = q × a + r`, then `gcd(b, a) = gcd(a, r)`, because any common divisor of `b` and `a` also divides `r = b - qa`, and any common divisor of `a` and `r` also divides `b`. So we keep replacing the pair by a smaller pair until the remainder is 0. The last non-zero remainder is the gcd.

To find `gcd(252, 198)`:

| Step | Division | Remainder |
|---|---|---|
| 1 | `252 = 1 × 198 + 54` | 54 |
| 2 | `198 = 3 × 54 + 36` | 36 |
| 3 | `54 = 1 × 36 + 18` | 18 |
| 4 | `36 = 2 × 18 + 0` | 0 |

The last non-zero remainder is 18, so `gcd(252, 198) = 18`. The remainders shrink fast, so even numbers with hundreds of digits need few steps.

**Bézout's identity.** Running Euclid's algorithm backwards shows that the gcd can always be written as a combination of the two numbers: there are integers `x` and `y` with `gcd(a, b) = xa + yb`. From the table above:

- `18 = 54 - 36`
- `= 54 - (198 - 3 × 54) = 4 × 54 - 198`
- `= 4 × (252 - 198) - 198 = 4 × 252 - 5 × 198`.

Check: `1008 - 990 = 18`. This backwards process is called the **extended Euclidean algorithm**, and it is how computers find "modular inverses", which we meet below.

## Primes and the fundamental theorem of arithmetic

A **prime** is an integer greater than 1 whose only positive divisors are 1 and itself: 2, 3, 5, 7, 11, 13, ... An integer greater than 1 that is not prime is **composite**, such as `12 = 2 × 2 × 3`. The number 1 is neither prime nor composite; leaving it out keeps the main theorem below clean.

To test whether `n` is prime by hand, you only need to try divisors up to `√n`, because if `n = ab` with both factors bigger than `√n`, their product would exceed `n`. For 97, try 2, 3, 5 and 7: none divides it, so 97 is prime.

Two classical facts about primes:

- **There are infinitely many primes.** Euclid's proof: given any finite list of primes, multiply them and add 1. The result is not divisible by any prime in the list (it leaves remainder 1), yet it has some prime factor, so the list was incomplete.
- **Euclid's lemma.** If a prime `p` divides a product `ab`, then `p | a` or `p | b`. (This follows from Bézout: if `p` does not divide `a`, then `gcd(p, a) = 1`, so `1 = xp + ya`; multiply by `b` to get `b = xpb + yab`, and `p` divides both terms on the right.) The lemma fails for composites: `6 | 4 × 9` but 6 divides neither 4 nor 9.

**The fundamental theorem of arithmetic** says that every integer greater than 1 can be written as a product of primes, and this factorisation is unique apart from the order of the factors. For example `360 = 2^3 × 3^2 × 5`, and no other collection of primes multiplies to 360. Existence follows by strong induction (a number is either prime, or splits into two smaller factors that each factorise). Uniqueness follows from Euclid's lemma.

It also gives quick formulas. If `n = p1^a1 × p2^a2 × ... × pk^ak`, then `n` has `(a1 + 1)(a2 + 1)...(ak + 1)` positive divisors, since each divisor picks an exponent from 0 to `ai` for each prime. So 360 has `4 × 3 × 2 = 24` divisors.

**How common are primes?** They thin out, but slowly. There are 25 primes below 100, 168 below 1,000 and 78,498 below 1,000,000. The **prime number theorem**, proved in 1896 by Jacques Hadamard and Charles de la Vallée Poussin independently, says that the number of primes up to `x` is approximately `x / ln x`, in the sense that the ratio of the two tends to 1 as `x` grows.

## Modular arithmetic

Much of number theory only cares about remainders. We say `a` is **congruent to `b` modulo `n`**, written `a ≡ b (mod n)`, if `n | (a - b)`; equivalently, `a` and `b` leave the same remainder when divided by `n`. Clock arithmetic is arithmetic modulo 12: 5 hours after 9 o'clock is 2 o'clock, because `9 + 5 = 14 ≡ 2 (mod 12)`.

Congruences can be added, subtracted and multiplied like equations: if `a ≡ b` and `c ≡ d (mod n)`, then `a + c ≡ b + d` and `ac ≡ bd (mod n)`. That lets us reduce numbers as we go, which keeps calculations small.

*Example.* What is the last digit of `7^2026`? The last digit is the remainder modulo 10. The powers of 7 modulo 10 are 7, 9, 3, 1, and then repeat with period 4, since `7^4 ≡ 1`. Because `2026 = 4 × 506 + 2`, we get `7^2026 ≡ 7^2 ≡ 9 (mod 10)`. The last digit is 9.

**Division is the tricky part.** You cannot always divide modulo `n`. An **inverse** of `a` modulo `n` is a number `x` with `ax ≡ 1 (mod n)`. It exists exactly when `gcd(a, n) = 1`, and the extended Euclidean algorithm finds it. For example the inverse of 7 modulo 26 is 15, because `7 × 15 = 105 = 4 × 26 + 1`. But 4 has no inverse modulo 26, since every multiple of 4 is even and so cannot be 1 more than a multiple of 26.

When `n` is a prime `p`, every number not divisible by `p` has an inverse, so we can add, subtract, multiply and divide freely. The integers modulo a prime form a **field**, which is why primes are so important in algebra and cryptography.

## Fermat's little theorem and Euler's theorem

**Fermat's little theorem** (Pierre de Fermat stated it in 1640): if `p` is prime and `p` does not divide `a`, then

`a^(p-1) ≡ 1 (mod p)`.

An equivalent form, true for every integer `a`, is `a^p ≡ a (mod p)`. For example, with `p = 7` and `a = 3`, `3^6 = 729 = 104 × 7 + 1`, so `3^6 ≡ 1 (mod 7)`.

*Why it is true.* Multiply each of `1, 2, ..., p - 1` by `a` and reduce modulo `p`. The results are all different (if `ia ≡ ja` then, since `a` has an inverse, `i ≡ j`), and none is 0, so they are just `1, 2, ..., p - 1` in a new order. Multiplying them all together gives `a^(p-1) × (p-1)! ≡ (p-1)! (mod p)`, and cancelling `(p-1)!`, which is allowed because it is coprime to `p`, leaves `a^(p-1) ≡ 1`.

The theorem makes huge powers easy. To find `3^100 mod 7`: since `3^6 ≡ 1`, and `100 = 6 × 16 + 4`, we have `3^100 = (3^6)^16 × 3^4 ≡ 3^4 = 81 ≡ 4 (mod 7)`.

**Euler's theorem** generalises this to any modulus. Euler's totient `φ(n)` counts the numbers from 1 to `n` that are coprime to `n`; for a prime, `φ(p) = p - 1`, and for two different primes, `φ(pq) = (p - 1)(q - 1)`. Euler's theorem says that if `gcd(a, n) = 1`, then `a^φ(n) ≡ 1 (mod n)`. This is the key fact behind the RSA cryptosystem.

**The converse is false.** `2^340 ≡ 1 (mod 341)`, yet `341 = 11 × 31`. Some composites, the **Carmichael numbers**, pass the test for every base coprime to them; the smallest is `561 = 3 × 11 × 17`. Practical primality tests such as Miller-Rabin strengthen Fermat's idea to avoid this trap.

## The Chinese remainder theorem

An old puzzle, found in the Chinese text *Sunzi Suanjing* (usually dated to somewhere between the 3rd and 5th centuries AD), asks for a number that leaves remainder 2 when divided by 3, remainder 3 when divided by 5, and remainder 2 when divided by 7. The answer is 23, and the general result is named after it.

**Chinese remainder theorem.** If the moduli `n1, n2, ..., nk` are pairwise coprime, then the system

`x ≡ a1 (mod n1)`, `x ≡ a2 (mod n2)`, ..., `x ≡ ak (mod nk)`

always has a solution, and the solution is unique modulo the product `N = n1 × n2 × ... × nk`. For the puzzle, `N = 105`, so the solutions are `23, 128, 233, ...` and `23 - 105 = -82`, and so on.

The condition "pairwise coprime" matters. The system `x ≡ 0 (mod 2)` and `x ≡ 1 (mod 4)` has no solution, since the first says `x` is even and the second says it is odd.

So knowing a number modulo 3, 5 and 7 is the same as knowing it modulo 105. Computers use this to split big calculations into smaller ones, for example to speed up RSA decryption.

## Famous open problems

Number theory is full of questions a school student can understand but no one can answer. Stated carefully:

- **Goldbach's conjecture** (from a 1742 letter of Christian Goldbach to Euler): every even integer greater than 2 is the sum of two primes, such as `28 = 5 + 23`. It has been checked by computer for all even numbers up to `4 × 10^18`, but checking is not proof. The "weak" version, that every odd number greater than 5 is a sum of three primes, was proved by Harald Helfgott in 2013.
- **Twin prime conjecture:** there are infinitely many pairs of primes that differ by 2, like (11, 13) and (41, 43). In 2013 Yitang Zhang proved that there are infinitely many pairs of primes differing by at most 70 million; later collaborative work brought that bound down to 246. Getting it to 2 remains open.
- **The Riemann hypothesis** (Bernhard Riemann, 1859) is a statement about where the zeros of a function called the Riemann zeta function lie. If true, it would give very precise control of how the primes are spread out, sharpening the prime number theorem. It is one of the Clay Mathematics Institute's Millennium Prize Problems.

Some once-famous problems have been solved. **Fermat's last theorem**, that `x^n + y^n = z^n` has no solutions in positive integers when `n ≥ 3`, was stated by Fermat in the 17th century and finally proved by Andrew Wiles, with a key step completed with Richard Taylor, in work published in 1995.

## Worked examples

**Example 1: solving a linear congruence.** Solve `6x ≡ 5 (mod 23)`.

1. Since 23 is prime and does not divide 6, 6 has an inverse modulo 23. We need `y` with `6y ≡ 1 (mod 23)`.
2. Euclid: `23 = 3 × 6 + 5`, `6 = 1 × 5 + 1`. Backwards: `1 = 6 - 5 = 6 - (23 - 3 × 6) = 4 × 6 - 23`. So the inverse of 6 is 4. Check: `6 × 4 = 24 = 23 + 1`.
3. Multiply both sides by 4: `x ≡ 4 × 5 = 20 (mod 23)`.
4. Check: `6 × 20 = 120 = 5 × 23 + 5`, so `120 ≡ 5 (mod 23)`. Correct.

**Example 2: the Chinese remainder theorem by hand.** Find `x` with `x ≡ 2 (mod 3)`, `x ≡ 3 (mod 5)` and `x ≡ 2 (mod 7)`.

1. The numbers that are 2 more than a multiple of 7 are 2, 9, 16, 23, 30, ...
2. Of these, which leave remainder 3 modulo 5? `2 → 2`, `9 → 4`, `16 → 1`, `23 → 3`. So 23 works, and the solutions to the last two conditions are `23 + 35k`.
3. Check modulo 3: `23 = 7 × 3 + 2`, so `23 ≡ 2 (mod 3)`. It works with `k = 0`.
4. Answer: `x ≡ 23 (mod 105)`.

## Common mistakes

- Treating 1 as a prime. It is not, and the uniqueness of factorisation would fail if it were (`6 = 2 × 3 = 1 × 2 × 3`).
- Dividing both sides of a congruence by a number that is not coprime to the modulus. From `2x ≡ 2 (mod 6)` you cannot conclude `x ≡ 1`; `x = 4` also works.
- Using Fermat's little theorem with a composite modulus, or with `a` divisible by `p`.
- Believing that passing a Fermat test proves a number is prime (341 and 561 are counterexamples).
- Applying the Chinese remainder theorem when the moduli share a factor.
- Thinking `p1 × p2 × ... × pk + 1` from Euclid's proof is always prime. `2 × 3 × 5 × 7 × 11 × 13 + 1 = 30031 = 59 × 509`.

## Key terms

- **Divides**: `a | b` means `b = ak` for some integer `k`.
- **Greatest common divisor**: the largest integer dividing two given integers.
- **Euclid's algorithm**: repeated division with remainder to compute a gcd.
- **Bézout's identity**: `gcd(a, b) = xa + yb` for some integers `x`, `y`.
- **Prime**: an integer greater than 1 with no positive divisors except 1 and itself.
- **Fundamental theorem of arithmetic**: every integer above 1 factorises into primes in exactly one way, up to order.
- **Congruence**: `a ≡ b (mod n)` means `n` divides `a - b`.
- **Modular inverse**: `x` with `ax ≡ 1 (mod n)`; it exists exactly when `gcd(a, n) = 1`.
- **Euler's totient** `φ(n)`: the count of integers from 1 to `n` coprime to `n`.
- **Fermat's little theorem**: `a^(p-1) ≡ 1 (mod p)` for prime `p` not dividing `a`.
- **Chinese remainder theorem**: congruences with pairwise coprime moduli have a solution, unique modulo the product.

## Check yourself

1. Use Euclid's algorithm to find `gcd(84, 36)`.
Answer: `84 = 2 × 36 + 12` and `36 = 3 × 12 + 0`, so the gcd is 12.

2. Write 1001 as a product of primes.
Answer: `1001 = 7 × 11 × 13`.

3. How many positive divisors does 360 have?
Answer: `360 = 2^3 × 3^2 × 5`, so `(3 + 1)(2 + 1)(1 + 1) = 24`.

4. Solve `5x ≡ 3 (mod 7)`.
Answer: the inverse of 5 modulo 7 is 3 (since `15 ≡ 1`), so `x ≡ 9 ≡ 2 (mod 7)`. Check: `5 × 2 = 10 ≡ 3`.

5. Find the smallest positive `x` with `x ≡ 1 (mod 4)` and `x ≡ 2 (mod 5)`.
Answer: 17 (it is `4 × 4 + 1` and `3 × 5 + 2`); all solutions are `17 + 20k`.

6. Why does 4 have no inverse modulo 26?
Answer: `gcd(4, 26) = 2`, not 1; every multiple of 4 is even, so it can never be 1 more than a multiple of 26.

7. Is "every odd number is the sum of three primes" an open problem?
Answer: Not quite as stated. Helfgott's 2013 proof of the weak Goldbach conjecture covers every odd number greater than 5; the strong conjecture about even numbers is still open.

## Sources and further reading
- [ProofWiki](https://proofwiki.org): proofs of Euclid's lemma, the fundamental theorem of arithmetic, Fermat's little theorem and the Chinese remainder theorem.
- [Richard Hammack, Book of Proof](https://www.people.vcu.edu/~rhammack/BookOfProof/): chapters on divisibility, the division algorithm and congruence, with many exercises (read online; link only).
- [MIT OpenCourseWare](https://ocw.mit.edu): the number theory unit of 6.042J Mathematics for Computer Science, which connects these ideas to RSA.
- [English Wikipedia](https://en.wikipedia.org): articles "Euclidean algorithm", "Chinese remainder theorem", "Goldbach's conjecture" and "Twin prime".
- [Wikibooks](https://en.wikibooks.org): the book "Number Theory" for further worked exercises (check each chapter's quality).

---
title: Cryptography
subject: 0613/cryptography
order: 1
levels: [6]
sources: [wikibooks, python-docs, wikipedia-en]
further_reading: [mit-ocw]
---
# Cryptography

Cryptography is the mathematics of keeping communication secret and trustworthy when an adversary may be listening or interfering. It protects HTTPS pages, card payments, messaging apps and software updates. This lesson goes from historical ciphers and why they failed to the modern building blocks: symmetric encryption, hash functions and message authentication codes, public-key cryptography (RSA and Diffie–Hellman, worked with small numbers) and digital signatures. It ends with the most important practical rule: never design your own cryptography for real use. The Python was run with the standard library; the small-number examples are for learning only and offer no security.

## Classical ciphers and how they were broken

A **cipher** turns a **plaintext** into a **ciphertext** using a **key**. The best-known early example is the **Caesar cipher**, which Roman writers say Julius Caesar used: shift every letter a fixed number of places, wrapping from Z to A. With a shift of 3, MEET becomes PHHW. With only 25 useful keys, an attacker can try them all; this **brute-force** attack shows that the **key space**, the number of possible keys, must be enormous.

A **substitution cipher** replaces each letter according to any scrambled alphabet: 26! ≈ 4 × 10²⁶ keys, far too many to try. Yet **frequency analysis**, described by the Arab scholar al-Kindi in the 9th century, breaks it. In English, E is the commonest letter, followed by letters such as T and A; a substitution keeps these frequencies under different names, so matching common ciphertext letters to common plaintext letters solves it. A huge key space is necessary but not sufficient; the ciphertext must not leak the plaintext's patterns.

The **Vigenère cipher**, from the 16th century, used several Caesar shifts in turn, chosen by a keyword: with key LEMON, the first letter is shifted by L (11), the second by E (4), and so on. This flattens letter frequencies, and it was long called "the indecipherable cipher". But because the keyword repeats, the ciphertext splits into groups each under one Caesar shift. In the 19th century Charles Babbage and Friedrich Kasiski showed how to find the keyword length, after which each group falls to frequency analysis.

Only one cipher is perfectly unbreakable: the **one-time pad**, whose key is truly random, as long as the message, used once, and combined with it letter by letter (or bit by bit with XOR). Claude Shannon proved in 1949 that its ciphertext reveals nothing but the message length. The catch: both sides must share, in advance, as much secret key as they will ever send. Reuse is fatal: if two messages are XORed with the same key k, then (m1 ⊕ k) ⊕ (m2 ⊕ k) = m1 ⊕ m2, so an eavesdropper with both ciphertexts gets the two plaintexts combined with the key cancelled out, and language patterns then untangle them.

**Kerckhoffs's principle** (1883) still governs the field: a system should stay secure even if everything except the key is public. Public algorithms are attacked by experts for years, and the survivors earn trust.

## Symmetric encryption

In **symmetric** cryptography, both sides share one secret key. Modern ciphers work on bits and make the ciphertext look random to anyone without the key.

- A **block cipher** encrypts fixed-size blocks. The standard is **AES**, chosen by the US standards body NIST in 2001 after an open international competition won by the Belgian design Rijndael. AES uses 128-bit blocks and 128-, 192- or 256-bit keys. It replaced DES, whose 56-bit key had become small enough to brute-force.
- A **stream cipher**, such as ChaCha20, XORs the data with a pseudo-random **keystream** generated from the key, imitating a one-time pad.

A 128-bit key has 2¹²⁸ ≈ 3.4 × 10³⁸ possibilities; even at 10²⁴ guesses per second, trying half would take about 5 × 10⁶ years. For well-designed ciphers, the practical risks are mistakes in use, not brute force.

A block cipher is used in a **mode of operation**. The naive mode, ECB, encrypts each block independently, so identical plaintext blocks give identical ciphertext blocks and patterns show through. Good modes mix in a **nonce** ("number used once") so the same message encrypts differently each time. Modern systems use **authenticated encryption**, such as AES-GCM or ChaCha20-Poly1305, which also detects tampering; without it, an attacker may alter messages usefully without reading them.

Symmetric encryption is fast, but how do two strangers agree on a shared key in the first place? Public-key cryptography solves that.

## Hash functions and message authentication

A **cryptographic hash function** maps input of any length to a fixed-size **digest**; SHA-256 always gives 256 bits (64 hexadecimal characters). A good one has three properties:

- **Preimage resistance**: given a digest, finding an input that produces it is infeasible (one-way).
- **Second-preimage resistance**: given one input, finding another with the same digest is infeasible.
- **Collision resistance**: finding *any* two inputs with the same digest is infeasible.

Collisions must exist (infinitely many inputs, only 2²⁵⁶ outputs), but nobody should be able to find one. By the **birthday paradox**, a generic collision search needs only about 2^(n/2) tries for an n-bit hash, so digests are twice as long as the security level wanted. Hashes also show the **avalanche effect**: a tiny input change alters about half the output bits unpredictably. In Python, `hashlib.sha256(b"hello").hexdigest()` begins `2cf24dba5fb0`, while for `b"hellp"` it begins `fdd7585e08c4`; 131 of the 256 bits differ.

Practical collisions were found for MD5 in 2004 and SHA-1 in 2017, so neither should be used where collisions matter; SHA-2 (including SHA-256) and SHA-3 are current standards. Hashes check downloads and, with signatures, prove authorship. (Storing passwords needs a *slow*, salted hash instead.)

Anyone can compute a hash, so it does not prove who sent a message. A **message authentication code (MAC)** mixes in a shared secret key, so only key holders can produce a valid **tag**; **HMAC** builds one from a hash function. The receiver recomputes the tag, and a match shows the message came from a key holder unaltered.

## Public-key cryptography and RSA

In 1976 Whitfield Diffie and Martin Hellman published the idea of **public-key** (asymmetric) cryptography. Each person has a **key pair**: a **public key** given to anyone and a **private key** kept secret; what one does, only the other undoes. Anyone can encrypt to you with your public key, but only your private key decrypts. (Researchers at the British agency GCHQ had found similar ideas earlier, but their work stayed classified until 1997.)

Public-key systems rest on **trapdoor** problems, easy one way and hard to reverse without a secret. **RSA**, published in 1977 by Ron Rivest, Adi Shamir and Leonard Adleman, relies on multiplying two large primes being easy while factoring the product is believed extremely hard.

Setting up RSA:

1. Choose two large secret primes p and q, and compute n = p × q.
2. Compute φ(n) = (p − 1)(q − 1).
3. Choose a public exponent e with no common factor with φ(n); 65,537 is the usual choice.
4. Compute the private exponent d with e·d ≡ 1 (mod φ(n)), that is, e × d leaves remainder 1 when divided by φ(n); the extended Euclidean algorithm finds it quickly.
5. The public key is (n, e); the private key is d. The primes and φ(n) stay secret or are discarded.

To encrypt a message m (a number smaller than n): c = mᵉ mod n. To decrypt: m = cᵈ mod n. This works by a theorem of Euler: raising to e then d means raising to a power 1 more than a multiple of φ(n), which returns m. Anyone who could factor n could compute φ(n) and then d, so real RSA uses n of at least 2,048 bits (over 600 decimal digits).

Textbook RSA as shown here is insecure: the same message always gives the same ciphertext, and small messages can be attacked. Real systems add randomised **padding** (such as OAEP), and use public-key cryptography mainly to agree on or protect a symmetric key that then encrypts the data, called **hybrid encryption**.

## Diffie–Hellman key exchange

**Diffie–Hellman** lets two strangers agree on a shared secret over a channel everyone can read, using arithmetic **modulo** a large prime p with a public base g.

1. Alice and Bob publicly agree on p and g.
2. Alice picks a secret number a and sends A = gᵃ mod p. Bob picks a secret b and sends B = gᵇ mod p.
3. Alice computes Bᵃ mod p; Bob computes Aᵇ mod p. Both equal g^(ab) mod p, their shared secret.

An eavesdropper sees p, g, A and B, but needs a or b, which means solving the **discrete logarithm problem** (find a given gᵃ mod p), believed infeasible for large, well-chosen p. Modern systems mostly use the same idea on **elliptic curves** (ECDH), with much smaller keys.

Diffie–Hellman alone does not say *who* you agreed a key with: an attacker in the middle could run one exchange with Alice and another with Bob, relaying and reading everything. The defence is to **authenticate** the exchange with signatures and certificates. TLS, behind HTTPS, does both: a fresh Diffie–Hellman exchange per connection, signed with the server's certificate key. Because exchange keys are then discarded, stealing the server's long-term key later does not decrypt recorded past sessions (**forward secrecy**).

## Digital signatures

A **digital signature** is the public-key counterpart of a MAC: anyone can verify it, but only the private-key holder can create it. The signer hashes the message and applies a private-key operation to the digest; verifiers apply the public key and compare with their own hash. In RSA terms (without the padding real systems need), s = hᵈ mod n, and verification checks sᵉ mod n = h. Other common schemes are ECDSA and Ed25519.

A valid signature shows that the message is unchanged (**integrity**), that the private-key holder signed it (**authentication**), and that the signer cannot plausibly deny it (**non-repudiation**), which a shared-key MAC cannot offer.

Systems check signatures before installing updates, and a website's **certificate** is its public key signed by a **certificate authority** that browsers already trust, confirming that the key belongs to that domain. This system of signed certificates is a **public key infrastructure (PKI)**: signatures still need a trustworthy copy of the signer's public key, and certificates provide it.

## Why you never roll your own

A broken cryptosystem usually *looks* exactly like a working one: the ciphertext appears random either way, and failures show only when a skilled attacker finds them. Most real-world breaks come not from core algorithms but from how they are used:

- reusing a nonce or one-time key;
- using ECB mode, or encryption without authentication;
- generating keys with a predictable random number generator (in Python, use `secrets`, not `random`);
- comparing secrets in a way whose timing leaks information;
- **side channels**, where power use or error messages reveal secrets.

So the professional rule is: **do not design your own algorithms or protocols, and do not implement standard ones yourself for real use.** Use widely reviewed libraries and protocols (TLS for connections, established authenticated-encryption libraries, Argon2 or bcrypt for passwords), keep them updated and follow their defaults. Toy implementations like this lesson's are a fine way to *learn*, provided they never protect anything real.

Looking ahead, a large enough quantum computer running Shor's algorithm (1994) could break RSA and Diffie–Hellman, elliptic-curve forms included. No such machine exists today, but recorded traffic could be decrypted later, so systems are moving to **post-quantum** algorithms; NIST published its first such standards in 2024. Symmetric ciphers and hashes are much less affected.

## Worked examples

**Example 1: Caesar cipher and frequency analysis.**

```python
from collections import Counter

def caesar(text, shift):
    out = []
    for ch in text.upper():
        if ch.isalpha():
            out.append(chr((ord(ch) - 65 + shift) % 26 + 65))
        else:
            out.append(ch)
    return "".join(out)

plain = "MEET ME AT THE EAST GATE AT SEVEN THIS EVENING"
secret = caesar(plain, 3)
print(secret)

# Frequency analysis: assume the commonest letter stands for E
counts = Counter(ch for ch in secret if ch.isalpha())
top = counts.most_common(1)[0][0]
guess = (ord(top) - ord("E")) % 26
print(counts.most_common(3), "-> shift", guess)
print(caesar(secret, -guess))
```

Output:

```
PHHW PH DW WKH HDVW JDWH DW VHYHQ WKLV HYHQLQJ
[('H', 10), ('W', 7), ('D', 4)] -> shift 3
MEET ME AT THE EAST GATE AT SEVEN THIS EVENING
```

H appears 10 times in the ciphertext. Guessing that H stands for E gives a shift of H − E = 7 − 4 = 3, which decrypts the message. The plaintext has 10 Es, 7 Ts and 4 As, exactly the counts of H, W and D, because the cipher only renames letters. On a short text the commonest letter might not be E, and the attacker would try the next candidates.

**Example 2: RSA and a signature with small numbers.** Take p = 61 and q = 53.

- n = 61 × 53 = 3,233 and φ(n) = 60 × 52 = 3,120.
- e = 17, which shares no factor with 3,120 (3,120 = 2⁴ × 3 × 5 × 13).
- Find d with 17d ≡ 1 (mod 3,120). The Euclidean algorithm gives 3,120 = 17 × 183 + 9, 17 = 9 × 1 + 8, 9 = 8 × 1 + 1. Working back: 1 = 9 − 8 = 2 × 9 − 17 = 2 × 3,120 − 367 × 17. So d ≡ −367 ≡ 2,753. Check: 17 × 2,753 = 46,801 = 15 × 3,120 + 1.
- Encrypt m = 65: c = 65¹⁷ mod 3,233. By repeated squaring, 65² ≡ 992, 65⁴ ≡ 992² ≡ 1,232, 65⁸ ≡ 1,232² ≡ 1,547, 65¹⁶ ≡ 1,547² ≡ 789, and 65¹⁷ ≡ 789 × 65 = 51,285 ≡ 2,790 (all mod 3,233).

Decrypting, 2,790²⁷⁵³ mod 3,233 gives back 65. To sign m = 65, compute s = 65²⁷⁵³ mod 3,233 = 588; anyone can verify, since 588¹⁷ mod 3,233 = 65. All were checked in Python, where `pow(17, -1, 3120)` gives the modular inverse 2,753 and `pow(m, e, n)` does fast modular exponentiation. A 12-bit n like 3,233 can be factored instantly (try dividing by primes up to √3,233 ≈ 57), which is why real keys are thousands of bits long.

**Example 3: Diffie–Hellman with small numbers.** Public values p = 23 and g = 5. Alice's secret is a = 6, Bob's is b = 15.

- Alice sends A = 5⁶ mod 23. 5⁶ = 15,625 = 679 × 23 + 8, so A = 8.
- Bob sends B = 5¹⁵ mod 23 = 19.
- Alice computes 19⁶ mod 23 = 2; Bob computes 8¹⁵ mod 23 = 2. Shared secret: 2.

An eavesdropper sees 23, 5, 8 and 19; here they could find a = 6 by trying powers of 5, but with a prime of thousands of bits that is hopeless. (Python confirms: `pow(5, 6, 23)` is 8, `pow(5, 15, 23)` is 19, and `pow(19, 6, 23)` and `pow(8, 15, 23)` are both 2.)



## Common mistakes

- Thinking a secret algorithm is safer than a public, well-studied one, or that a large key space alone means security.
- Confusing hashing with encryption: a hash has no key and cannot be decrypted.
- Using MD5 or SHA-1 where collision resistance matters.
- Using ECB mode, reusing nonces, or encrypting without authentication.
- Using textbook RSA without padding.
- Generating keys with an ordinary random number generator.
- Trusting an unauthenticated Diffie–Hellman exchange.
- Implementing cryptography yourself for real systems.

## Key terms

- **Frequency analysis**: breaking a cipher by matching symbol frequencies to the language's.
- **One-time pad**: a cipher with a truly random, single-use key as long as the message; provably secure.
- **Authenticated encryption**: encryption that also detects tampering, such as AES-GCM.
- **Cryptographic hash**: a one-way, collision-resistant function giving a fixed-size digest.
- **MAC**: a tag computed with a shared key that proves integrity and origin; HMAC is the standard hash-based one.
- **Discrete logarithm problem**: finding a from gᵃ mod p; the hard problem behind Diffie–Hellman.
- **Digital signature**: a value only the private-key holder can create, which anyone can verify with the public key.
- **Forward secrecy**: past sessions stay secret even if long-term keys are later stolen.

## Check yourself

1. Why can a Caesar cipher be broken even without frequency analysis?
Answer: it has only 25 useful keys, so an attacker can try every shift.

2. A substitution cipher has about 4 × 10²⁶ keys. Why is it still weak?
Answer: it preserves letter frequencies and patterns, so frequency analysis recovers the key without trying keys one by one.

3. What does it mean that SHA-1 is "broken" for collisions?
Answer: two different inputs with the same SHA-1 digest can be found in practice, so an attacker could substitute one document for another.

4. What can a digital signature give that an HMAC cannot?
Answer: verification by anyone with the public key, and non-repudiation, since only the private-key holder could have signed; with an HMAC, every key holder can create tags.

5. Using Example 2's key (n = 3,233, e = 17, d = 2,753), what is 2,790²⁷⁵³ mod 3,233?
Answer: 65, because that is RSA decryption of the ciphertext 2,790.

6. With p = 23 and g = 5, if Alice's secret were a = 3, what would she send?
Answer: A = 5³ mod 23 = 125 mod 23 = 125 − 115 = 10.

7. Why does plain Diffie–Hellman need to be combined with signatures or certificates?
Answer: it does not authenticate the other side, so an attacker in the middle could run a separate exchange with each party and read everything.

## Sources and further reading
- [Wikibooks](https://en.wikibooks.org): the book "Cryptography", for classical ciphers, how they were broken, and modern symmetric and asymmetric ciphers.
- [Python documentation](https://docs.python.org/3/): the `hashlib`, `hmac` and `secrets` module pages, and the built-in `pow` function with three arguments.
- [MIT OpenCourseWare](https://ocw.mit.edu): course materials on cryptography and its number theory.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Frequency analysis", "One-time pad", "Advanced Encryption Standard", "SHA-2", "RSA (cryptosystem)", "Diffie–Hellman key exchange" and "Digital signature".

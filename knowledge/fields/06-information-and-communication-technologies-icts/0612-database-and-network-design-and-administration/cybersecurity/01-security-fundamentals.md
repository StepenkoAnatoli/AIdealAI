---
title: Security fundamentals
subject: 0612/cybersecurity
order: 1
levels: [3, 6]
sources: [wikipedia-en, mdn, python-docs, wikibooks]
further_reading: [mit-ocw]
---
# Security fundamentals

Cybersecurity is protecting computers, networks and data from harm, whether from criminals, mistakes or failing hardware. A reused password can expose a bank account, and one unpatched server can leak millions of records. This lesson covers the defender's basics: the CIA triad, the main threats, password storage, multi-factor authentication, encryption in everyday use, phishing, updates, least privilege and secure coding. It teaches how to protect systems, not how to break into them. The Python examples use only the standard library.

## Goals: the CIA triad and thinking about risk

Security is usually described by three goals, the **CIA triad**:

- **Confidentiality**: only authorised people can read the data. Medical records, messages and passwords must not leak.
- **Integrity**: data is not changed without permission, and changes can be detected. A bank balance or an exam grade must not be quietly altered.
- **Availability**: systems and data are there when needed. A hospital system that is down, or files locked by ransomware, fail this goal even if nothing is stolen.

Two more goals often join them: **authentication** (proving who someone is) and **non-repudiation** (being able to show that someone really did an action).

No system is perfectly secure, so security is about managing **risk**: a **threat** (someone or something that could cause harm) exploits a **vulnerability** (a weakness) to damage an **asset**. Risk grows with both the likelihood and the impact. **Threat modelling** asks four plain questions before building or securing anything: what are we protecting, who might attack it and why, how could they do it, and what will we do about each way? A family photo album and a payment system need very different levels of protection.

Good defences are layered (**defence in depth**): if a password is stolen, multi-factor authentication still stops the attacker, and monitoring notices the attempt.

## The main threats

- **Malware** is malicious software: **viruses** attach to other files, **worms** spread by themselves, **trojans** pretend to be useful, and **spyware** quietly collects information.
- **Ransomware** encrypts a victim's files and demands payment for the key. It has disrupted hospitals, councils and companies. The strongest defence is regular **backups** kept offline or otherwise out of the attacker's reach, so that systems can be restored without paying.
- **Phishing and social engineering** trick people rather than machines: a fake message persuades someone to reveal a password, open an attachment or send money. Many serious breaches begin this way.
- **Credential stuffing** uses usernames and passwords leaked from one website to try logging in to others. It works only because people reuse passwords.
- **Denial of service (DoS)** attacks flood a service with traffic so real users cannot reach it; when the traffic comes from many machines at once it is a **distributed** denial of service (DDoS).
- **Software vulnerabilities** are bugs that let an attacker make a program do something it should not. A **zero-day** is one that attackers know about before the maker has a fix.
- **Insider threats** come from people with legitimate access who misuse it, deliberately or by accident.

Most attacks are not aimed at anyone in particular: automated tools look for any machine with a known weakness or any account with a common password. Basic hygiene (good passwords, MFA, updates, backups) stops many of them.

## Passwords and how to store them

**For users**, the key rules are length and uniqueness: a long password is much harder to guess than a short complicated one, and a password used on one site only cannot be replayed elsewhere. Since nobody can remember dozens of these, the practical answer is a **password manager**, an app that generates and stores a different random password for every site behind one strong master password. Current guidance, such as the US standards body NIST's digital identity guidelines, favours length, checking new passwords against lists of known-breached ones, and *not* forcing regular changes, which mostly led people to predictable patterns like `Summer2024!` becoming `Autumn2024!`.

**For developers**, the rule is: never store passwords in a form that can be turned back into the password, neither as plain text nor encrypted (whoever gets the key gets every password). Store a **hash** instead. A cryptographic hash function turns any input into a fixed-size fingerprint, and is designed to be one-way: easy to compute, but infeasible to reverse. At login, the site hashes what the user typed and compares fingerprints.

Two extra measures make stored hashes much harder to attack if the database is stolen:

- A **salt** is a random value generated separately for each password and stored next to its hash. It makes identical passwords produce different hashes, so an attacker cannot crack everyone with the same common password at once, or use precomputed tables of hashes.
- A **slow hash** is deliberately expensive to compute, such as PBKDF2 with many iterations, bcrypt, scrypt or Argon2. Users log in rarely and do not notice a fraction of a second; an attacker trying billions of guesses is slowed by the same large factor. Ordinary fast hashes such as plain SHA-256 are the wrong tool here, because their speed helps the attacker.

## Multi-factor authentication

Authentication factors come in three kinds: something you **know** (a password or PIN), something you **have** (a phone, a hardware key) and something you **are** (a fingerprint or face). **Multi-factor authentication (MFA)** requires at least two different kinds, so a stolen password alone is not enough.

Common second factors, roughly from weakest to strongest:

| Method | How it works | Main weakness |
|---|---|---|
| SMS code | a code is texted to your phone | numbers can be hijacked by tricking the phone company; codes can be phished |
| Authenticator app (TOTP) | the app and the server share a secret and compute a new six-digit code from the current time, typically every 30 seconds | a convincing fake site can still ask for the code |
| Push approval | the app asks "Is this you?" | people approve prompts they did not expect, especially if flooded with them |
| Hardware security key or passkey | public-key cryptography tied to the real website's address | must not be lost (keep a backup method) |

Security keys and **passkeys** are **phishing-resistant**: the device checks which website is asking and will not answer a look-alike domain, so there is no code to be tricked into typing. Any MFA is far better than none. Store the recovery codes given at set-up safely.

## Encryption in practice

Encryption turns readable **plaintext** into unreadable **ciphertext** that only someone with the right key can reverse. The cryptography lesson in this collection explains how; here is where you meet it:

- **In transit**: HTTPS (HTTP over TLS) encrypts the connection between your browser and a website; Wi-Fi uses WPA2 or WPA3 over the radio link; SSH protects remote logins.
- **At rest**: full-disk encryption (built into modern phones and into operating systems such as Windows, macOS and Linux) means a lost or stolen device does not give away its data, provided it is locked.
- **End-to-end**: in end-to-end encrypted messaging, only the people talking hold the keys, so even the service carrying the messages cannot read them.

Encryption's strength rests entirely on the **keys**: a strong cipher whose key sits in a public file protects nothing. Keys must be random, stored carefully (in a secrets store, not in code) and replaced if exposed. Encryption alone also does not prove *who* you are talking to; that is the job of certificates and signatures.

## Recognising phishing

Phishing works by triggering urgency, fear, curiosity or greed so that the reader acts before thinking. Warning signs:

- pressure to act now ("your account will be closed today");
- a sender address or link whose domain is slightly wrong, such as an extra word, a different ending or a letter swapped for a look-alike;
- requests for passwords, codes or payment, which legitimate organisations do not make by email;
- unexpected attachments, especially documents that ask you to "enable content", or archive files;
- generic greetings, or a message that does not fit what you were expecting.

Targeted **spear phishing** may be well written and use real names, so the most reliable defence is a habit: **do not use the contact details in the message**. Type the website's address yourself or use a bookmark, or phone a number you already know, and always check requests to change bank details by a second channel. Organisations help by filtering email and making it easy and blame-free to report a suspicious message; someone who clicked and reports it quickly limits the damage.

## Updates, least privilege and secure coding

**Updates.** Most successful attacks use vulnerabilities that already have a fix, and attackers study published patches to learn what was broken. Turn on automatic updates for operating systems, browsers and apps; organisations keep an inventory of their software and patch critical issues quickly. Publicly known vulnerabilities are catalogued with **CVE** identifiers, which lets defenders check whether they are affected.

**Least privilege.** Every person and program should have only the access it needs to do its job, for only as long as it needs it. Use an ordinary account for daily work and an administrator account only when necessary; give a web application a database user that can read and write its own tables but not delete the database; remove access when someone changes role or leaves. Least privilege limits the **blast radius**: when something is compromised, as eventually something will be, the damage stays small.

**Secure coding.** Many vulnerabilities come from a few recurring mistakes, and the OWASP Top Ten, a regularly updated list from the Open Worldwide Application Security Project, is a common starting point for learning them. Core habits:

- **Treat all input as untrusted.** Validate it against what you expect (type, length, format) and reject the rest.
- **Keep data and code apart.** Use parameterised database queries (Example 3) so input can never become SQL; escape output that goes into web pages so input can never become script.
- **Never put secrets in source code.** Passwords and API keys in code end up in version history and shared repositories; load them from the environment or a secrets manager.
- **Use well-tested libraries** for authentication, cryptography and parsing rather than writing your own, and keep those dependencies updated.

## Worked examples

**Example 1: storing and checking a password properly.** This uses PBKDF2, a slow salted hash built into Python's `hashlib`.

```python
import hashlib, hmac, os

ITERATIONS = 600_000          # deliberately slow: costly for an attacker to guess

def hash_password(password):
    salt = os.urandom(16)     # a fresh random salt for every password
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return salt, digest

def check_password(password, salt, stored):
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return hmac.compare_digest(digest, stored)   # constant-time comparison

salt1, h1 = hash_password("correct horse battery staple")
salt2, h2 = hash_password("correct horse battery staple")
print("same password, same stored hash?", h1 == h2)
print("digest length in bytes:", len(h1))
print("right password accepted?", check_password("correct horse battery staple", salt1, h1))
print("wrong password accepted?", check_password("Correct horse battery staple", salt1, h1))
```

Output:

```
same password, same stored hash? False
digest length in bytes: 32
right password accepted? True
wrong password accepted? False
```

The same password hashed twice gives different results because each has its own salt, so a stolen database does not reveal who shares a password. The site stores the salt and the 32-byte digest, never the password; one changed capital letter makes the check fail. `hmac.compare_digest` compares in a time that does not depend on where the first difference is, so timing cannot leak information.

**Example 2: why length beats complexity.** Suppose an attacker who has stolen a database of *fast* (unsalted, unstretched) hashes can test 10 billion guesses per second; that is an illustrative figure, and the real rate depends on hardware and hash. Count the possibilities and divide:

| Password style | Possibilities | Bits (log₂) | Time to try them all |
|---|---|---|---|
| 8 random lowercase letters | 26⁸ ≈ 2.09 × 10¹¹ | 37.6 | about 21 seconds |
| 8 random characters from 94 printable ones | 94⁸ ≈ 6.10 × 10¹⁵ | 52.4 | about 7 days |
| 6 random words from a 7,776-word list | 7,776⁶ ≈ 2.21 × 10²³ | 77.5 | about 700,000 years |

Check: 26⁸ = 208,827,064,576, divided by 10¹⁰ per second, is about 20.9 seconds. For the third: 2.21 × 10²³ / 10¹⁰ = 2.21 × 10¹³ seconds, and a year has about 3.15 × 10⁷ seconds, giving about 7.0 × 10⁵ years. Six random words are both far stronger and easier to remember than eight random symbols. Two cautions: these figures assume truly *random* choices (a human-chosen phrase or a famous quotation is far weaker), and a slow salted hash such as Example 1's divides the attacker's speed by a factor of hundreds of thousands.

**Example 3: keeping data and code apart.** A program looks up a user by name. Gluing the name into the SQL text breaks on a perfectly ordinary input containing an apostrophe; a parameter does not:

```python
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE users (name TEXT)")
con.execute("INSERT INTO users VALUES ('Siobhan O''Brien')")
name = "Siobhan O'Brien"           # a perfectly normal name, typed by a user

# Wrong: pasting the input into the SQL text
try:
    con.execute("SELECT * FROM users WHERE name = '" + name + "'").fetchall()
except sqlite3.OperationalError as err:
    print("string-built query failed:", err)

# Right: a parameter is always treated as data, never as SQL
print(con.execute("SELECT * FROM users WHERE name = ?", (name,)).fetchall())
```

Output:

```
string-built query failed: near "Brien": syntax error
[("Siobhan O'Brien",)]
```

In the first query, the apostrophe ends the SQL string early and the rest of the name is read as SQL. Here that only causes an error, but input has become part of the program: the flaw behind **SQL injection**, where crafted input changes what a query does. With the `?` placeholder the database receives query and value separately, so no input can change the query's structure.

## Common mistakes

- Reusing one password across sites, so a breach anywhere exposes accounts everywhere.
- Storing passwords in plain text, with reversible encryption, or with a fast unsalted hash.
- Believing that MFA by text message or app code cannot be phished; only phishing-resistant methods resist look-alike sites.
- Trusting a message because it uses your name, a real logo or a padlock icon.
- Postponing updates indefinitely, or running devices that no longer get them.
- Doing everyday work with an administrator account.
- Keeping backups only on an always-connected drive, where ransomware can reach them, or never testing a restore.
- Committing passwords or API keys to source code.

## Key terms

- **CIA triad**: the security goals of confidentiality, integrity and availability.
- **Vulnerability**: a weakness that could be exploited to cause harm.
- **Defence in depth**: using several independent layers of protection.
- **Ransomware**: malware that encrypts data and demands payment to restore it.
- **Phishing**: deceptive messages designed to trick people into revealing information or taking harmful actions.
- **Hash function**: a one-way function mapping any input to a fixed-size fingerprint.
- **Salt**: a random per-password value combined with a password before hashing.
- **Multi-factor authentication (MFA)**: login requiring two or more different kinds of evidence.
- **Phishing-resistant authentication**: methods such as security keys and passkeys that will not respond to a look-alike site.
- **Least privilege**: giving each user or program only the access it needs.
- **Patch**: an update that fixes a bug or vulnerability.

## Check yourself

1. Ransomware encrypts a company's files but copies nothing. Which part of the CIA triad is mainly affected?
Answer: availability, because the data can no longer be used (integrity is also affected, since the files were changed).

2. Why should each password have its own salt?
Answer: so identical passwords produce different hashes, which stops an attacker cracking many accounts with one guess or using precomputed tables.

3. Why is plain SHA-256 a poor choice for storing passwords even though it is a secure hash?
Answer: it is designed to be fast, which lets an attacker test billions of guesses per second; password storage needs a deliberately slow function such as PBKDF2, bcrypt, scrypt or Argon2.

4. A colleague's password was stolen, but the attacker still could not log in. Name a likely reason.
Answer: the account had multi-factor authentication, so the attacker also needed a second factor such as a code or security key.

5. You get an urgent email from "your bank" with a link to confirm your details. What is the safe action?
Answer: do not use the link or contact details in the email; go to the bank's site by typing the address or using the official app, or phone a number you already know.

6. Using Example 2's assumptions, roughly how many bits does a password of 5 random words from a 7,776-word list have?
Answer: about 64.6 bits, since log₂ 7,776 ≈ 12.92 per word, times 5.

7. Give an example of applying least privilege to a web application's database account.
Answer: let it read and write only the tables it uses, without permission to drop tables, create users or access other databases.

## Sources and further reading
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Information security", "Phishing", "Multi-factor authentication", "Salt (cryptography)", "Principle of least privilege" and "SQL injection".
- [MDN Web Docs](https://developer.mozilla.org): the web security pages, covering HTTPS, cookies, the Content Security Policy and common web attacks and their defences.
- [Python documentation](https://docs.python.org/3/): the `hashlib`, `hmac` and `secrets` module pages, including key derivation with `pbkdf2_hmac`.
- [MIT OpenCourseWare](https://ocw.mit.edu): computer systems security course materials on threat models and privilege separation.
- [Wikibooks](https://en.wikibooks.org): the book "Cryptography", chapters on secure passwords and the role of cryptography in computer security.

# Release checklist for the app: notice, report button and privacy

**Aidal has no app now.** The Android app was removed on 23 December 2026, so nothing here is due yet.
This is for the next app, or any chat that Aidal answers in.

Sources were read on 21 December 2026. **This is a reading list with notes, not legal advice.** A
lawyer should check it before Aidal is sold or offered widely. API level, store testing, billing,
refunds and access rules are in [CHECKS.md](CHECKS.md).

| If the app... | Then read |
| --- | --- |
| is published on Google Play | Section 1 |
| is offered to people in the EU, or its output is used there | Section 2 |
| holds personal information about people in Israel | Section 3 |
| is only an APK on GitHub | Not section 1. Sections 2 and 3 can still apply |

Which stores and countries it will be offered in is for the owner to answer.

## 1. Google Play

- [ ] **A way to report a bad reply inside the app.** Google's
  [AI-generated content policy](https://support.google.com/googleplay/android-developer/answer/13985936)
  covers apps where chatting with an AI is a central feature. People must be able to report
  offensive content without leaving the app. The pages read give no exception for offline apps.
  Save the report while offline, ask before sending it, and make sure that it can reach the
  developer. Keeping it only on the phone is not enough.
- [ ] **Stop banned content.** The app must not generate what Play forbids. See Google's
  [explainer](https://support.google.com/googleplay/android-developer/answer/14094294).
- [ ] **Data safety form and privacy policy.** Nearly every app needs both, even one that collects
  nothing. Information that stays on the phone does not count as collected. Check every way out:
  model downloads, a desktop address the user types, backups, speech services and any added
  library. See [Data safety](https://support.google.com/googleplay/android-developer/answer/10787469).

## 2. European Union: the AI Act

Sources: the [consolidated Act, 27 July 2026](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng/pdf),
[Article 50](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-50), the Commission's
[guidelines](https://publications.europa.eu/resource/cellar/caabe0cd-de39-11f1-ba80-01aa75ed71a1.0006.01/DOC_1)
and its [questions and answers](https://digital-strategy.ec.europa.eu/en/faqs/transparency-obligations-under-article-50-ai-act).

- [ ] **Say it is an AI.** Tell people clearly in the app, at the latest at the first message. The
  guidelines say that terms and conditions alone, or a label like "assistant", are not enough.
  Suggested line: "You are talking to Aidal, an AI program. It can be wrong." In Hebrew:
  "השיחה היא עם Aidal, תוכנת בינה מלאכותית. היא עלולה לטעות." A native speaker should check it.
  This matters twice when Aidal answers a customer for the owner.
- [ ] **Mark generated content in a machine-readable way.** Article 50(2) covers generated text,
  sound, images and video, with exceptions. It has applied since 2 August 2026, and some older
  systems had until 2 December 2026. How this works for text in a small offline app, and which
  exceptions fit a quote or a letter, is **the main question for a lawyer**.
- [ ] **Check the rest of the Act if the purpose changes.** Deciding about jobs, credit or
  schooling for real people could make it high-risk. Aidal should not choose staff or decide who
  gets credit.
- [ ] **Look at the [GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng/) separately** if an
  owner keeps details of customers in the EU.

## 3. Israel: privacy law

Amendment 13 to the Privacy Protection Law has been in force since 14 August 2025. Source: the
[Privacy Protection Authority's guide](https://www.gov.il/BlobFolder/reports/guide_tikon13_professional/he/tikun%2013%20_170825.pdf),
in Hebrew.

- [ ] **Tell people when you ask for information**:
  [who holds it and how to reach them](https://www.gov.il/he/pages/duty_to_notify), whether they
  must give it, what happens if they refuse, what it is for, who receives it, and their rights to
  see and correct it.
- [ ] **Treat health, politics and religion as especially sensitive.** Chats and customer notes can
  contain them. Check security, how long they are kept, and
  [transfers abroad](https://www.gov.il/he/pages/information_transfer).
- [ ] **Keep files and chats on the owner's device.** The guide does not say how the law treats
  information that never reaches the developer. That is **a question for a lawyer**. Until it is
  answered, not collecting is the safest design. The business owner still has duties towards their
  own customers.

## 4. Before every release

- [ ] Write down the countries and stores this release is offered in.
- [ ] Run the honesty checks and have a person read the replies.
- [ ] Recheck the licences of every model and library on their own pages, and include the credits.
- [ ] Describe the app honestly. It is not an accountant or a lawyer.
- [ ] Open the links above again. Rules and dates change, and this page was read once.

## Not covered

Children's privacy, age ratings, other app stores, and every country not named.

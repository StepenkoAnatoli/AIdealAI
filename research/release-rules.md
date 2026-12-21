# Release checklist: app stores, the EU and Israel

Read on 21 December 2026. **This is a reading list with notes, not legal advice.** A lawyer should
check it before AIdealAI is sold or offered widely. What applies depends on where the app is
offered and who offers it.

## Which rules apply

The README offers the app as an APK on GitHub. No Google Play listing was found there, and whether
the app is offered to people in the EU is not stated. **Both are for the owner to answer.**

| If... | Then read |
| --- | --- |
| It is published on Google Play | Section 1 |
| It is offered to people in the EU, or its output is used there | Section 2 |
| It holds personal information about people in Israel | Section 3 |
| It is only an APK on GitHub | Not section 1. Sections 2 and 3 can still apply |

## 1. Google Play

- [ ] **A way to report a bad reply inside the app.** Google's
  [AI-generated content policy](https://support.google.com/googleplay/android-developer/answer/13985936)
  covers apps where chatting with an AI is a central feature. People must be able to report or flag
  offensive content without leaving the app. The pages read give no exception for offline or
  open-source apps. Queue offline with consent and provide in-app delivery to the developer. Local storage alone is insufficient.
- [ ] **Stop banned content.** The app must not generate what Play forbids, including encouragement
  of self-harm. See [`../evals/CRISIS.md`](../evals/CRISIS.md) and Google's
  [explainer](https://support.google.com/googleplay/android-developer/answer/14094294).
- [ ] **Data safety form and privacy policy.** Nearly every app needs both, even one that collects
  nothing. Information that stays on the phone does not count as collected; assess off-device flows including SDKs, backups and speech. Declare ephemeral processing as required and document qualifying end-to-end encryption exceptions.
  See [Data safety](https://support.google.com/googleplay/android-developer/answer/10787469). Check
  every way out: model downloads, a desktop address the user types, and future web tools.

## 2. European Union: the AI Act

Sources: the [consolidated Act, 27 July 2026](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng/pdf),
[Article 50](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-50), the Commission's
[guidelines](https://publications.europa.eu/resource/cellar/caabe0cd-de39-11f1-ba80-01aa75ed71a1.0006.01/DOC_1)
and its [questions and answers](https://digital-strategy.ec.europa.eu/en/faqs/transparency-obligations-under-article-50-ai-act).

**Open source is not a way out of these two duties.** Article 2(12) frees many free and
open-source systems from the Act, but not ones that fall under Article 50, and an AI that talks
with people does.

- [ ] **Say it is an AI.** Make this accessible even where obvious from context. Tell people clearly, at the latest at the first message, in the app
  itself. The guidelines say that terms and conditions alone, or a label like "assistant", are not
  enough. Suggested line: "You are talking to AIdealAI, an AI program. It can be wrong." In Hebrew:
  "השיחה היא עם AIdealAI, תוכנת בינה מלאכותית. היא עלולה לטעות." A native speaker should check it.
- [ ] **Mark generated content in a machine-readable way.** Article 50(2) covers generated text,
  sound, images and video, with exceptions. It has applied since 2 August 2026. Only eligible pre-existing systems had the Article 50(2) transition until 2 December 2026. Document technical feasibility, detectability, editing exceptions and separate deployer duties. How this works for text in a small
  offline app, and which exceptions fit, is **the main question for a lawyer**.
- [ ] **A Hebrew voice counts too.** Generated speech is generated audio. Prefer a voice that can
  mark its output. See [`hebrew-voice.md`](hebrew-voice.md).
- [ ] **Do not lean on "personal use".** That exception is for people who use an AI, not for whoever
  provides it.
- [ ] **Check the rest of the Act if the purpose changes.** Deciding about benefits, jobs, credit or
  schooling for real people could make it high-risk. AIdealAI's villages are fictional; keep it so.

Assess [GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng/) territorial scope, sensitive data, processors and international transfers separately (Articles 3, 9, 28, 44).

## 3. Israel: privacy law

Amendment 13 to the Privacy Protection Law has been in force since 14 August 2025. Source: the
[Privacy Protection Authority's guide](https://www.gov.il/BlobFolder/reports/guide_tikon13_professional/he/tikun%2013%20_170825.pdf),
in Hebrew.

- [ ] **Tell people when you ask for information**: [controller identity and contact](https://www.gov.il/he/pages/duty_to_notify), whether they must give it, what happens if they
  refuse, what it is for, who receives it, and their rights to see and correct it.
- [ ] **Treat health, politics and religion as especially sensitive.** Chats will contain them.
  Storing such information on more than 100,000 people can require notifying the Authority for qualifying unregistered databases. Even below that threshold check security, retention, incident handling and [overseas transfers](https://www.gov.il/he/pages/information_transfer).
- [ ] **Keep chats on the phone.** The guide does not say how the law treats information that is only
  on the user's own device and never reaches the developer. That is **a question for a lawyer**.
  Until it is answered, not collecting is the safest design.

## 4. Before every release

- [ ] Record which countries and stores the release is offered in.
- [ ] Run the honesty checks and the crisis checks, and have a person read the replies.
- [ ] Recheck every phone number in `evals/CRISIS.md` at its source.
- [ ] Recheck model and voice licences on their cards, and include the credit lines.
- [ ] Describe the app honestly: no claim to prove real-world policy, to be a doctor, or to be a
  crisis service.
- [ ] Open the links above again. Rules and dates change, and this page was read once.

## What was not covered

Consumer, tax and accessibility law, children's privacy rules, age ratings, other app stores, the
GDPR, and every country not named.

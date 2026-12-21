# Running and selling Aidal: customers, money, rules and tools

Date: 21 December 2026. This is the third search. It covers what it takes to run Aidal as a
product: finding customers, prices, grants, app design, access for people with disabilities,
privacy, support, app stores and links to office tools. Sources were read that day. Rankings and
advice are our judgment. This is not legal or tax advice.

[`screened-product.csv`](screened-product.csv) holds **8,501 entries**: 8,494 GitHub repositories
and 7 Hugging Face models. 5,149 have permissive licence tags and 8,014 are new to this
repository. With the earlier lists, **23,092 different entries** have been screened. 50 more
repositories were cloned for their licence and README. Nothing was run and no code was copied.

Building or training Aidal's own model is not covered here.

## Do these first

| # | Do | Why |
| --- | --- | --- |
| 1 | **Raise the app's target from API 35 to API 36** before any Google Play release | [Google Play](https://support.google.com/googleplay/android-developer/answer/11926878?hl=en) has asked for it on new apps and updates since 31 August 2026. Our [manifest](../../android/AndroidManifest.xml) says 35. Installing the APK directly is not affected by this store rule |
| 2 | **Decide on a licence for this repository** | It is public and has no licence file, so others [may view and fork it but not reuse it](https://choosealicense.com/no-permission/). That may be what the owner wants. It should be a decision, and it should come before outside contributions or a grant |
| 3 | **Watch five business owners use it** in Hebrew, one task each, before adding features | The cheapest way to find what stops people. Five is a common starting number, not a proof |
| 4 | **Write the one-page promise:** what stays on the computer, what never happens without approval | Owners in a [US survey of 1,047](https://www.simplybusiness.com/small-businesses-are-using-ai-but-theyre-not-letting-it-run-the-show-2026-outlook/) named accuracy (36%) and data security (34%) as the main barriers |
| 5 | **Ask the Innovation Authority about Tnufa** with the questions below | The next date on its page is 11 January 2027 |

One store rule already looks fine: Google Play refuses updates without
[16 KB memory page support](https://developer.android.com/guide/practices/page-sizes) from
1 February 2027. The build sets the needed linker flag, and the native library in the 0.002 APK
is aligned to 16,384 bytes. We checked only that alignment, not a device.

## Grants and support in Israel

| Programme | What the source says | Fits Aidal? |
| --- | --- | --- |
| [Tnufa](https://innovationisrael.org.il/programs/%d7%9e%d7%a1%d7%9c%d7%95%d7%9c-%d7%aa%d7%a0%d7%95%d7%a4%d7%94/), Innovation Authority | Up to 80% of an approved budget, at most ₪200,000 over 12 months. Open to people and young companies with up to ₪200,000 yearly income and ₪500,000 raised. Pays for a prototype, patents and early business work, not salaries. Paid after the expense. Repaid as 3% of income if it sells | Possibly. It funds new technology, so a plain app may not qualify |
| [Pre-Seed](https://innovationisrael.org.il/en/press_release/startup-fund-updates/), Innovation Authority | From 15 July 2026, up to 60% of a round and at most ₪2 million. Needs investors for the rest | Later |
| [Directive 4.56](https://www.gov.il/BlobFolder/policy/economy_dgi_instructions_04_56/he/instructions_4-56_4-56-130726.pdf), Ministry of Economy | 35% of a computing project, at most ₪350,000, for businesses in listed fields, mostly traditional industry, active two years with audited reports. Covers new software, including subscriptions | Not for us. It could pay part of a customer's cost. The dates of the 2026 round were not readable, so check them |

**Ask before applying:** Can funded code be published openly? The Authority's
[page on rights](https://innovationisrael.org.il/en/royalties-intellectual-property/) says moving
funded know-how abroad needs approval and a payment, and does not mention open source. This
repository is public, so get the answer in writing.

## Prices

| What | Price seen | Source |
| --- | --- | --- |
| Invoicing service (morning) | ₪29, ₪45, ₪74 or ₪129 a month before VAT, paid yearly | [Its price page](https://www.greeninvoice.co.il/pricing) |
| AI phone secretary | From ₪49 to about ₪549 a month | [Blog by a seller](https://blogs.timesofisrael.com/israels-₪49-ai-receptionist-boom/) |
| Business AI agent | ₪1,000 to ₪2,500 a month | [Same seller](https://blogs.timesofisrael.com/what-israeli-smbs-really-pay-for-automation/), so read it as a hint |

What the numbers warn about:

- **AI apps lose subscribers faster.** After a year, 21.1% of yearly subscribers to AI apps
  stayed, against 30.7% for other apps, in
  [RevenueCat's 2026 data](https://techcrunch.com/2026/03/10/ai-powered-apps-struggle-with-long-term-retention-new-report-shows/).
- **Few business apps earn much.** 1.6% of new ones reached $10,000 a month within two years, and
  the middle app turned 2.6% of downloads into payers within 35 days
  ([RevenueCat](https://www.revenuecat.com/state-of-subscription-apps-2026-business)). These are
  mobile subscription apps worldwide, not Israeli desktop tools.
- **Open source companies mix income.** In a
  [Linux Foundation survey of 225](https://www.linuxfoundation.org/hubfs/Research%20Reports/LFResearch_COSSReport_102926.pdf),
  support and services were the most common main income (38%). The middle company used two models.

**Suggestion:** keep a free local version, and test one paid plan on a few owners before building
any billing. Paid help with set-up is the easiest thing to sell first, because it needs no new
code and shows what people get stuck on.

**Taking payments:** [Polar](https://polar.sh/docs/merchant-of-record/supported-countries) lists
Israel for payouts. [Lemon Squeezy](https://docs.lemonsqueezy.com/help/getting-started/supported-countries)
takes no new sellers and closes on 31 March 2027, so do not start there. App store billing rules
and Israeli invoices for such sales were not checked.

## Finding the first customers

We found no solid study of what works in Israel, only sellers' own stories. So this is judgment:

1. Pick **one kind of business** and one job, such as "read my supplier invoices in Hebrew".
2. Start with owners you know and ask each for one introduction.
3. Ask one bookkeeper to try it. Bookkeepers see many small businesses and their paper.
4. Show a two-minute Hebrew video with made-up invoices.
5. Write down every reason someone stops using it. Read that list before planning the next version.

There is room to grow. According to the statistics bureau, nearly 40% of businesses expected to
use AI within six months, up from about 25% a year earlier. Yet about 76% of those not using it
said it is not relevant to them ([JNS](https://www.jns.org/news/israel-news/israel-sees-sharp-rise-in-workplace-ai-use-across-sectors)).
Show a finished job, not "AI".

Do not collect contact details from websites or send cold adverts. The advertising law in
[PLAN.md](PLAN.md) applies to us too.

## Rules when Aidal is sold

| Rule | What was read | What to do |
| --- | --- | --- |
| **Access for people with disabilities** | Public sites and apps must meet Israeli Standard 5568. Exempt dealers, and businesses under ₪120,000 average turnover, are exempt automatically. An app is also exempt if it links to an accessible mobile website with the same service. [Awards of up to ₪50,000](https://www.kolzchut.org.il/ru/Доступность_веб-сайтов_и_приложений_для_людей_с_ограниченными_возможностями) without proof of damage are possible ([exemptions](https://www.kolzchut.org.il/he/%D7%A4%D7%98%D7%95%D7%A8_%D7%9E%D7%97%D7%95%D7%91%D7%AA_%D7%94%D7%A0%D7%92%D7%A9%D7%94_%D7%9C%D7%90%D7%AA%D7%A8%D7%99_%D7%90%D7%99%D7%A0%D7%98%D7%A8%D7%A0%D7%98_%D7%95%D7%90%D7%A4%D7%9C%D7%99%D7%A7%D7%A6%D7%99%D7%95%D7%AA), updated 26.08.2026) | Do it anyway. Fixing it early is cheaper, and it helps older owners |
| **Cancelling** | 14 days to cancel an online purchase, for a fee of 5% or ₪100, whichever is lower ([Kol-Zchut](https://www.kolzchut.org.il/he/%D7%91%D7%99%D7%98%D7%95%D7%9C_%D7%A8%D7%9B%D7%99%D7%A9%D7%94_%D7%A9%D7%A0%D7%A2%D7%A9%D7%AA%D7%94_%D7%91%D7%90%D7%99%D7%A0%D7%98%D7%A8%D7%A0%D7%98_%D7%90%D7%95_%D7%91%D7%98%D7%9C%D7%A4%D7%95%D7%9F_%D7%95%D7%94%D7%97%D7%96%D7%A8%D7%AA_%D7%94%D7%9E%D7%95%D7%A6%D7%A8)). Stored digital information is an exception. Whether an app counts needs a lawyer | Offer a simple refund |
| **Subscriptions** | A customer who joined online must be able to cancel online, through a clear link on the home page. Charges stop within 3 business days ([Kol-Zchut](https://www.kolzchut.org.il/he/%D7%91%D7%99%D7%98%D7%95%D7%9C_%D7%A2%D7%A1%D7%A7%D7%94_%D7%9E%D7%AA%D7%9E%D7%A9%D7%9B%D7%AA), page from March 2025) | Build the cancel link before the pay button |
| **AI agents** | In July 2026 the Privacy Protection Authority [advised people](https://haifachamber.org.il/wp-content/uploads/2026/07/%D7%94%D7%9E%D7%9C%D7%A6%D7%95%D7%AA-%D7%9C%D7%94%D7%AA%D7%A0%D7%94%D7%9C%D7%95%D7%AA-%D7%94%D7%A6%D7%99%D7%91%D7%95%D7%A8-%D7%91%D7%A9%D7%99%D7%9E%D7%95%D7%A9-%D7%90%D7%99%D7%A9%D7%99-%D7%91%D7%A1%D7%95%D7%9B%D7%A0%D7%99-%D7%91%D7%99%D7%A0%D7%94-%D7%9E%D7%9C%D7%90%D7%9B%D7%95%D7%AA%D7%99%D7%AA.pdf) to give agents little data and few permissions, approve actions, keep a log and back up first | This matches the approval levels in PLAN.md. Say so on the product page. Add the back-up step |
| **The name** | One web search found Aida AI, AideAI, Aidly and Aido, and no product called Aidal. A law firm gives the 2026 trademark fee as [₪1,904 for the first class](https://dwo.co.il/how-much-does-it-cost-to-register-a-trademark-in-israel/) | Search the trademark register before paying for a logo. We did not |

## Tools worth using

Licence files were read at the commit shown.

| Project | Licence | Commit | Use |
| --- | --- | --- | --- |
| [readytoship](https://github.com/msr2604/readytoship) | Apache-2.0 | `edd000a` | **Test first.** Reads a finished APK offline and lists the store rules it breaks, with dates and sources |
| [negishon](https://github.com/NoyaAdivi/negishon) | MIT | `9f4f326` | **Test.** Checks a web page against Standard 5568 and explains fixes in Hebrew |
| [axe-core](https://github.com/dequelabs/axe-core) | MPL-2.0 | `a2d21d2` | **Adopt in our tests.** The usual access checker for web pages, which our screens are. Changes to its own files must stay open |
| [android-wcag-auditor](https://github.com/vivekpanchal/android-wcag-auditor) | Apache-2.0 | `7696b3a` | **Test.** Checks a running Android app without changing it |
| [claude-arabic-docs](https://github.com/muhmoosa/claude-arabic-docs) | MIT | `ff04eb5` | **Adapt.** Says Word ignores right-to-left settings unless one extra setting is in the file, and lists six fixes. Our Hebrew quotes will need this. Leave out its change of digits, which is for Arabic |
| [rtl-text-tools](https://github.com/homayounmmdy/rtl-text-tools) | MIT | `9a68760` | **Pattern.** Mixed Hebrew and English lines. Made for Persian first, and it installs packages we do not need |
| [Heebo](https://github.com/OdedEzer/heebo) | OFL-1.1 | `76c7d53` | **Adopt.** A clear Hebrew and Latin screen font that can ship inside the app |
| [asd-ste100-hebrew-skill](https://github.com/g4lb/asd-ste100-hebrew-skill) | MIT | `8875194` | **Pattern.** Rules for short, clear Hebrew. Good for our buttons and error texts |
| [driver.js](https://github.com/nilbuild/driver.js) | MIT | `7c442ae` | **Later.** A first-run tour with no other packages |
| [tabler-icons](https://github.com/tabler/tabler-icons) | MIT | `55b5bdf` | **Adopt as needed.** Copy single icons, not the whole set |
| [ACRA](https://github.com/ACRA/acra) | Apache-2.0 | `b36cd25` | **Later.** Crash reports that the user can see and choose to send |
| [iban-check](https://github.com/generaterandomiban/iban-check) | MIT | `0b4d51b` | **Adapt.** Finds a mistyped bank number on an invoice, offline. It cannot tell whose account it is |
| [CleverCSV](https://github.com/alan-turing-institute/CleverCSV) | MIT | `3ecb208` | **Pattern.** Reads messy bank files. Python, so learn the method |
| [field-service-pwa](https://github.com/chasebuilds/field-service-pwa) | MIT | `69361c7` | **Pattern.** Job, photos, signature and invoice on a phone with no server. Close to what a tradesperson needs |
| [mon-entreprise](https://github.com/betagouv/mon-entreprise) | MIT | `77a760c` | **Pattern.** France's official helper for business owners. Tax rules live as readable text with tests |
| [site-legal-kit](https://github.com/peleg-jpg/site-legal-kit) | MIT | `5341b46` | **Checklist** for our own website: cookies, privacy, access, terms and mail consent |
| [Screenshot-Studio](https://github.com/VitaliiDeveloper/Screenshot-Studio) | Apache-2.0 | `81feea7` | **Later.** Store pictures in each language from one file |
| [gitleaks](https://github.com/gitleaks/gitleaks) | MIT | `5f6ec56` | **Adopt.** Stops passwords and keys from reaching this public repository |

Models, read on their pages only:

| Model | Licence | Use |
| --- | --- | --- |
| [phishing-scam-detector-base](https://huggingface.co/Horizon-Labs/phishing-scam-detector-base) | Apache-2.0 | Lists Hebrew. An extra warning on a suspicious mail or message, never the only check: its page reports 11% false alarms on real texts in three languages, none of them Hebrew |
| [dictabert-sentiment](https://huggingface.co/dicta-il/dictabert-sentiment) | CC-BY-4.0 | Hebrew. Marks the tone of a customer comment, such as positive |
| [hebrew_punctuation](https://huggingface.co/verbit/hebrew_punctuation) | Apache-2.0 | Adds punctuation to dictated Hebrew. Last updated in 2024 |

## Traps found

- **Access widgets.** Many Israeli projects add a floating button to a site. A button does not
  repair the page beneath it, so test the page itself.
- **"Find customers" tools** such as
  [first-customer-finder](https://github.com/Kappaemme-git/codex-first-customer-finder-skill) (MIT)
  gather people who described a problem in public. Reading is one thing. Writing to them with an
  offer meets the advertising law.
- **Names hiders for other languages.** [rizzo-pii](https://github.com/Rizzo-AI-Academy/rizzo-pii)
  is made for Italian, and [pii-guard](https://github.com/watt-mind/pii-guard) reports results for
  German, English and Hungarian. Neither shows a Hebrew test.
- **`license: other`.** The language detector [glotlid](https://huggingface.co/cis-lmu/glotlid)
  carries this tag. Read its terms first, or simply count Hebrew letters.
- **Automatic checks find only part of the problems.** A person with a keyboard and a screen
  reader still has to try the app.

## Counts by topic

One entry can count for several topics.

| Topic | All | Permissive | | Topic | All | Permissive |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| Office tools | 1,329 | 915 | | Feedback | 421 | 231 |
| Trades (shops, clinics, builders) | 986 | 415 | | Languages | 416 | 267 |
| Planning | 691 | 377 | | Support | 415 | 241 |
| Access | 690 | 438 | | Customers | 414 | 259 |
| Design | 619 | 437 | | Release | 386 | 249 |
| Privacy | 560 | 321 | | Quality | 368 | 264 |
| Legal | 522 | 325 | | Measuring | 347 | 242 |
| Pricing | 469 | 250 | | Safety | 1 | 1 |

## Limits

- Searches return at most 100 results each and bring noise. "Subscription" also finds VPN lists.
- The CSV shows the licence tag on each page, which is a lead and not proof.
- Law and grant pages are summaries by public bodies, a rights site or law firms. We did not read
  the laws themselves. Rates and dates change.
- Prices and quality figures are the sellers' or authors' own.

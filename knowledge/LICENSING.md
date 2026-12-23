# Knowledge library: licences by group

The library's "open" class used to mix two kinds of licence. This page splits it (GPT's recommendation, accepted by the owner on 23 December 2026) and lists every source in [`sources.json`](sources.json) by what its licence allows. It is not legal advice, and the library is not approved for Aidal's training in any group ([POLICY.md](../POLICY.md)).

Counted from `sources.json` at commit 0f752c2, 23 December 2026: 110 sources. To count again:

```bash
python3 -c "import json; s=json.load(open('knowledge/sources.json'))['sources']; print(sum(x['class']=='open' and ('SA' in x['licence'] or 'GFDL' in x['licence']) for x in s), 'share-alike of', sum(x['class']=='open' for x in s), 'open')"
```

| Group | Sources | What it allows |
| --- | ---: | --- |
| open: permissive | 29 | Permissive: reuse with attribution where the licence asks for it, including commercially and in closed works. |
| open: share-alike | 27 | Share-alike (CC BY-SA, GFDL): commercial reuse and adaptation are allowed. Adapted text that is shared or distributed must carry the same licence (or one it names as compatible), with attribution and the licence's other conditions, so it cannot be distributed under all-rights-reserved terms. |
| mixed | 9 | Mixed: the licence differs by item, document or period. Check each item before use. |
| unverified | 5 | Unverified: the licence is not confirmed. Do not use until it is. |
| noncommercial | 23 | Noncommercial: never in a product that is sold. Reference only. |
| link-only | 17 | Link-only: no reuse licence (or one that bans it, ML training included). Link to them; copy nothing. |

## Open: permissive (29)

| Source | Licence |
| --- | --- |
| Adam Smith, The Wealth of Nations (1776) (`gutenberg-smith-wealth`) | public-domain-US |
| American Government (Lumen Learning, LibreTexts edition) (`lumen-american-government-libretexts`) | CC-BY-4.0 |
| CDC and ATSDR web content (`cdc-agency-materials`) | public-domain-US |
| David Ricardo, On the Principles of Political Economy and Taxation (1817) (`gutenberg-ricardo`) | public-domain-US |
| EUR-Lex (EU law) (`eur-lex`) | reuse allowed (Decision 2011/833/EU); CC-BY-4.0 editorial; CC0-1.0 metadata |
| FAOSTAT food and agriculture statistics (`faostat`) | CC-BY-4.0 with FAO terms |
| GitHub Docs (github/docs repository) (`github-docs`) | CC-BY-4.0 |
| Herodotus, Histories, volume 1 (tr. G. C. Macaulay) (`gutenberg-herodotus-1`) | public-domain-US |
| Maddison Project Database 2023 (`maddison-2023`) | CC-BY-4.0 |
| NASA media and information (`nasa`) | public-domain-US |
| NCI SEER Training Modules: Anatomy and Physiology (`nci-seer-anatomy`) | public-domain-US |
| Pat Morin, Open Data Structures (`open-data-structures`) | CC-BY-2.5-CA |
| Penn World Table 11.0 (`pwt-11`) | CC-BY-4.0 |
| Python documentation (`python-docs`) | PSF-2.0 (text); PSF-2.0 OR 0BSD (examples) |
| Software Carpentry, Version Control with Git (`swc-git-novice`) | CC-BY-4.0 |
| Tatoeba sentence pairs (`tatoeba`) | CC-BY-2.0-FR |
| Thomas Robert Malthus, An Essay on the Principle of Population (`gutenberg-malthus`) | public-domain-US |
| Thucydides, History of the Peloponnesian War (tr. Richard Crawley) (`gutenberg-thucydides`) | public-domain-US |
| United States Code (`us-code`) | public-domain-US |
| US Federal Acquisition Regulation (FAR, 48 CFR chapter 1) (`far-acquisition-gov`) | public-domain-US |
| US Geological Survey publications and data (`usgs`) | public-domain-US |
| US National Weather Service pages (`noaa-nws`) | public-domain-US |
| US OSHA construction safety standards, 29 CFR 1926 (`osha-1926`) | public-domain-US |
| Venkataraman, Essential Mechanics: Statics and Strength of Materials (`otl-essential-mechanics`) | CC-BY |
| WHO datasets (data.who.int) (`who-data`) | CC-BY-4.0 with WHO terms |
| Wikidata (`wikidata`) | CC0-1.0 |
| William James, The Principles of Psychology, volume 1 (1890) (`gutenberg-james-psychology-1`) | public-domain-US |
| William James, The Principles of Psychology, volume 2 (1890) (`gutenberg-james-psychology-2`) | public-domain-US |
| World Bank World Development Indicators (`world-bank-wdi`) | CC-BY-4.0 |

## Open: share-alike (27)

| Source | Licence |
| --- | --- |
| Benjamin Crowell, Light and Matter (physics) (`light-and-matter`) | CC-BY-SA-3.0-US |
| Berger et al., World History: Cultures, States, and Societies to 1500 (University of North Georgia Press) (`ung-world-history-to-1500`) | CC-BY-SA-4.0 |
| Boundless, Anatomy and Physiology (LibreTexts edition) (`boundless-anatomy-physiology`) | CC-BY-SA-4.0 |
| Boundless, Art History (LibreTexts edition) (`boundless-art-history`) | CC-BY-SA-4.0 |
| Boundless, Economics (LibreTexts edition) (`boundless-economics`) | CC-BY-SA-4.0 |
| Boundless, General Biology (LibreTexts edition) (`boundless-biology`) | CC-BY-SA-4.0 |
| Boundless, Sociology (LibreTexts edition) (`boundless-sociology`) | CC-BY-SA |
| Boundless, World History (Lumen Learning copy) (`boundless-world-history`) | CC-BY-SA-4.0 |
| Cultural Anthropology (Evans), LibreTexts (`cultural-anthropology-evans`) | CC-BY-SA-4.0 |
| Dive into Deep Learning (`d2l`) | CC-BY-SA-4.0 (text); modified MIT (code) |
| English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01) (`wikipedia-en`) | CC-BY-SA-4.0 OR GFDL |
| Hebrew Wikipedia (parquet, 2023-11-01) (`wikipedia-he`) | CC-BY-SA-4.0 OR GFDL |
| Jeffrey W. Schnick, Calculus-Based Physics (LibreTexts edition) (`schnick-calculus-based-physics`) | CC-BY-SA-2.5 |
| Jim Hefferon, Linear Algebra (`hefferon-linear-algebra`) | GFDL OR CC-BY-SA-2.5 |
| Martin, Neary, Rinaldo and Woodman, Introductory Physics: Building Models to Describe Our World (LibreTexts edition) (`martin-neary-introductory-physics`) | CC-BY-SA-4.0 |
| Matt Boelkins, Active Calculus (`active-calculus`) | CC-BY-SA-2.0 |
| MDN Web Docs (`mdn`) | CC-BY-SA-2.5-or-later (prose); CC0-1.0 or MIT (code) |
| Miller, Ranum, Elkner, Wentworth, Downey, Meyers and Mitchell, How to Think Like a Computer Scientist: Interactive Edition (Python 3) (`thinkcspy-interactive`) | GFDL-1.3-or-later |
| OpenIntro Statistics (`openintro-statistics`) | CC-BY-SA-3.0 |
| Perseus Digital Library texts (Greek and Latin classics with translations) (`perseus`) | CC-BY-SA-3.0-US |
| ProofWiki (`proofwiki`) | CC-BY-SA-3.0 OR GFDL |
| Simple English Wikipedia (parquet, 2023-11-01) (`wikipedia-simple`) | CC-BY-SA-4.0 OR GFDL |
| Swaroop C H, A Byte of Python (Python 3) (`byte-of-python`) | CC-BY-SA-4.0 |
| The American Yawp (Locke and Wright, eds.) (`american-yawp`) | CC-BY-SA-4.0 |
| Wikibooks (`wikibooks`) | CC-BY-SA-4.0 OR GFDL |
| Wikisource (`wikisource`) | CC-BY-SA-4.0 OR GFDL |
| Wiktionary (`wiktionary`) | CC-BY-SA-4.0 OR GFDL |

## Mixed (9)

| Source | Licence |
| --- | --- |
| arXiv preprints (`arxiv`) | per-paper |
| FAO publications (`fao-publications`) | CC-BY-4.0 (from July 2024); CC-BY-NC-SA-3.0-IGO (2018-2024) |
| Internet Archive (`internet-archive`) | per-item |
| Library of Congress collections (`library-of-congress`) | per-item |
| LibreTexts (`libretexts`) | per-page |
| MedlinePlus (`medlineplus`) | public-domain-US (NLM parts only) |
| NASA Technical Reports Server (`nasa-ntrs`) | per-document |
| Our World in Data (`owid`) | CC-BY-4.0 (OWID's own work); third-party data varies |
| Universal Dependencies 2.19 treebanks (`universal-dependencies`) | per-treebank |

## Unverified (5)

| Source | Licence |
| --- | --- |
| Abelson and Sussman, Structure and Interpretation of Computer Programs, 2nd ed. (`sicp`) | CC-BY-SA-4.0 (to confirm) |
| Boundless, Psychology (Lumen Learning catalogue) (`boundless-psychology`) | CC-BY-SA-4.0 |
| ILOSTAT labour statistics (`ilostat`) | unverified |
| PubChem (`pubchem`) | unverified |
| Seshat Global History Databank (`seshat`) | unverified |

## Noncommercial (23)

| Source | Licence |
| --- | --- |
| Allen Downey, Think Python 2e (`think-python-2e`) | CC-BY-NC-3.0 |
| Construction Contracting: Business and Legal Principles, 2e (`otl-construction-contracting`) | CC-BY-NC-SA-4.0 |
| Engineering Statics: Open and Interactive (`otl-engineering-statics`) | CC-BY-NC-SA |
| MIT OpenCourseWare (`mit-ocw`) | CC-BY-NC-SA-4.0 |
| Open Yale Courses (`yale-oyc`) | CC-BY-NC-SA-3.0 |
| OpenStax, American Government 3e (`openstax-american-government`) | CC-BY-NC-SA-4.0 |
| OpenStax, Anatomy and Physiology 2e (`openstax-anatomy`) | CC-BY-NC-SA-4.0 |
| OpenStax, Biology 2e (`openstax-biology`) | CC-BY-NC-SA-4.0 |
| OpenStax, Introduction to Anthropology (`openstax-anthropology`) | CC-BY-NC-SA-4.0 |
| OpenStax, Introduction to Political Science (`openstax-political-science`) | CC-BY-NC-SA-4.0 |
| OpenStax, Introduction to Sociology 3e (`openstax-sociology`) | CC-BY-NC-SA-4.0 |
| OpenStax, Principles of Economics 3e (`openstax-economics`) | CC-BY-NC-SA-4.0 |
| OpenStax, Principles of Macroeconomics 3e (`openstax-macro`) | CC-BY-NC-SA-4.0 |
| OpenStax, Principles of Microeconomics 3e (`openstax-micro`) | CC-BY-NC-SA-4.0 |
| OpenStax, Psychology 2e (`openstax-psychology`) | CC-BY-NC-SA-4.0 |
| OpenStax, U.S. History (`openstax-us-history`) | CC-BY-NC-SA-4.0 |
| OpenStax, University Physics (`openstax-university-physics`) | CC-BY-NC-SA-4.0 |
| OpenStax, World History, Volume 1: to 1500 (`openstax-world-history-1`) | CC-BY-NC-SA-4.0 |
| OpenStax, World History, Volume 2: from 1400 (`openstax-world-history-2`) | CC-BY-NC-SA-4.0 |
| R. Preston McAfee, Introduction to Economic Analysis (`otl-mcafee`) | CC-BY-NC-SA |
| Scott Chacon and Ben Straub, Pro Git (`pro-git`) | CC-BY-NC-SA-3.0 |
| Smarthistory (art history) (`smarthistory`) | CC-BY-NC-SA-4.0 |
| WHO publications (`who-publications`) | CC-BY-NC-SA-3.0-IGO (ICD-11: CC-BY-ND-3.0-IGO) |

## Link-only (17)

| Source | Licence |
| --- | --- |
| CORE Econ, The Economy (`core-econ`) | CC-BY-NC-ND-4.0 |
| FRED economic data (St. Louis Fed) (`fred`) | per-series; bans ML training |
| Goodfellow, Bengio and Courville, Deep Learning (`deeplearningbook`) | all-rights-reserved |
| IMF data and publications (`imf-data`) | attribution; bans bulk download and LLM training |
| International Code Council building codes (`icc-codes`) | all-rights-reserved; no LLM use |
| Internet Encyclopedia of Philosophy (`iep`) | all-rights-reserved |
| IPCC Sixth Assessment Report (`ipcc-ar6`) | all-rights-reserved |
| Kevin Murphy, Probabilistic Machine Learning (`murphy-pml`) | CC-BY-NC-ND |
| NIST CODATA fundamental physical constants (`nist-codata`) | US-SRD-copyright |
| nLab (`nlab`) | no-licence |
| Poole and Mackworth, Artificial Intelligence: Foundations of Computational Agents, 3e (`artint-3e`) | CC-BY-NC-ND-4.0 |
| Richard Hammack, Book of Proof (`book-of-proof`) | CC-BY-NC-ND-4.0 |
| Simon Prince, Understanding Deep Learning (`udl`) | CC-BY-NC-ND-4.0 (repository) |
| Stanford Encyclopedia of Philosophy (`sep`) | all-rights-reserved |
| StatPearls (NCBI Bookshelf) (`statpearls`) | CC-BY-NC-ND-4.0 |
| The Feynman Lectures on Physics (online edition) (`feynman-lectures`) | all-rights-reserved |
| Universal Declaration of Human Rights (OHCHR translations) (`udhr`) | reproduction with a link back; no open licence |

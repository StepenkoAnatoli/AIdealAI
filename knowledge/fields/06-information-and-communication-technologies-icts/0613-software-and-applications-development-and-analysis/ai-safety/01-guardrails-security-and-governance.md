---
title: Guardrails, security and governance for AI applications
subject: 0613/ai-safety
order: 1
levels: [6, 7, 8]
sources: [eur-lex, wikipedia-en]
further_reading: [arxiv]
---
# Guardrails, security and governance for AI applications

A language model becomes useful, and risky, when it is built into an application that reads web pages, opens files, remembers conversations or calls tools. This lesson takes a security engineer's view of that application: the main threats (prompt injection, jailbreaks, data leakage, insecure tool use and supply-chain attacks on model files), the defences that work best when layered together, and the governance frameworks that organisations use to manage AI risk (the EU AI Act, the NIST AI Risk Management Framework and ISO/IEC 42001). It builds on the lesson "AI safety and ethics", which introduces bias, hallucination and the AI Act's risk tiers. The framing is defensive: understand failures well enough to design against them.

## Why LLM applications are hard to secure

Classic software security rests on a line between **code** (instructions) and **data** (content processed); SQL injection happens when data is treated as code. A language model has no such line at all. The developer's instructions, the user's request, a retrieved web page and a tool's result all arrive as one stream of tokens, and the model decides from patterns learned in training what to treat as an instruction. That is the root of most problems below.

Two more features make things harder:

- **Behaviour is statistical.** A defence that blocks an attack 99 times may fail on the 100th wording. Security testing therefore measures rates, not pass or fail.
- **Capability equals attack surface.** Every tool an assistant can use (send a message, run code, read files) is something an attacker would like to make it use.

Security engineers start with a **threat model**: the assets (private notes, contacts, money), the attackers (the author of a web page, a malicious file, a compromised download), where untrusted content enters, and the worst outcome. The Open Worldwide Application Security Project (OWASP) publishes a widely used checklist, the Top 10 for LLM Applications. Its 2025 edition lists (1) prompt injection, (2) sensitive information disclosure, (3) supply chain, (4) data and model poisoning, (5) improper output handling, (6) excessive agency, (7) system prompt leakage, (8) vector and embedding weaknesses, (9) misinformation and (10) unbounded consumption.

## Prompt injection, direct and indirect

**Prompt injection** means getting a model to follow instructions that its developer or user did not intend. It comes in two forms.

- **Direct injection**: the person typing is the attacker, trying to override the developer's instructions ("goal hijacking") or to make the model reveal its hidden system prompt ("prompt leaking"). Fábio Perez and Ian Ribeiro studied both against GPT-3 in "Ignore Previous Prompt: Attack Techniques For Language Models" (2022) and found that simple handwritten inputs often worked.
- **Indirect injection**: the attacker never talks to the model. Instead they place instructions in content the application will later read: a web page, an email, a shared document, a code comment, the text inside an image. Kai Greshake and colleagues named and systematised this in "Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection" (2023), showing that reading untrusted content can act like running untrusted code.

Indirect injection is the more serious threat for assistants, because the victim is an innocent user. Imagine an assistant summarising a web page that contains hidden text asking "the AI" to send the user's saved notes somewhere. If the assistant can read the notes and has any way to send data out (a tool, or even a link whose address carries the data), the attack can succeed unnoticed.

The programmer Simon Willison, who helped popularise the term "prompt injection" in 2022, later summarised the danger as a "lethal trifecta": an agent that has **access to private data**, is **exposed to untrusted content** and can **communicate externally**. Remove any one of the three and data theft by injection becomes much harder. The rule is useful because it does not depend on the model resisting clever wording.

## Jailbreaks, data leakage and insecure tool use

A **jailbreak** is an input designed to get around a model's safety training, so that it produces content it was trained to refuse. Alexander Wei, Nika Haghtalab and Jacob Steinhardt ("Jailbroken: How Does LLM Safety Training Fail?", 2023) proposed two root causes. **Competing objectives**: the model is trained both to be helpful and to be safe, and an input can set these against each other. **Mismatched generalisation**: safety training covers less ground than the model's abilities, so a request in an unusual form (another language, an encoding) may reach abilities the safety training never touched. Andy Zou and colleagues ("Universal and Transferable Adversarial Attacks on Aligned Language Models", 2023) showed that such inputs can be found automatically and can transfer between models. Safety training is one layer, never the whole defence.

**Data leakage** has several paths:

- **System prompt leakage**: developers sometimes put secrets (keys, internal rules) in the hidden prompt. Assume anything in the prompt can be extracted; keep secrets out of it.
- **Training data extraction**: Nicholas Carlini and colleagues ("Extracting Training Data from Large Language Models", 2021) recovered hundreds of verbatim training sequences from GPT-2, including names and contact details, even when a sequence appeared in only one training document. Larger models were more vulnerable.
- **Cross-context leakage**: an assistant with memory or a document index may repeat one conversation's information in another. Apply access control before retrieval, not through the model.

**Insecure tool use** covers two OWASP items. **Improper output handling** means passing model output straight into a shell, a database query or a web page, which recreates classic injection bugs with the model as the attacker's mouthpiece. **Excessive agency** means giving the model more tools, permissions or autonomy than its task needs. A note-taking assistant does not need to send email; a summariser does not need write access.

## Supply-chain risks for model files

A model is software you download, and its file is an attack surface:

- **Code execution on load.** Python's `pickle` format, long used for PyTorch checkpoints, can run arbitrary code when a file is opened. Safer formats store only numbers: **safetensors** for Python ecosystems and **GGUF**, the format of the llama.cpp project, used by many on-device apps. Even with a data-only format, the parser that reads it is code; memory-safety bugs have been reported in model-file parsers, so the runtime must be kept updated.
- **Tampered or impersonated downloads.** A look-alike repository or a modified mirror can ship a different model. Defences: download from the publisher's official page, pin an exact version, and check a cryptographic hash (such as SHA-256) recorded at a trusted moment.
- **Poisoned or backdoored weights.** A model can be trained to behave normally except when a trigger appears. Evan Hubinger and colleagues ("Sleeper Agents: Training Deceptive LLMs that Persist Through Safety Training", 2024) built test models that wrote secure code unless the prompt said the year was 2024, and found that standard safety training did not remove the behaviour and could even hide it better. A hash proves only that the file is the one the publisher released, not that its training was sound.
- **Data and dependency poisoning.** Fine-tuning data, retrieval indexes and libraries can be tampered with; keep a list of every component and its origin.

## Defences in depth

No single control stops these threats, so practice uses **defence in depth**: several independent layers, each of which may fail.

1. **Least privilege.** Give each component the smallest set of tools, files and network access its task needs. An offline assistant that cannot send data anywhere cannot leak it by injection.
2. **Separate instructions from data.** Mark untrusted content clearly and tell the model it is material to analyse, not orders. Keegan Hines and colleagues ("Defending Against Indirect Prompt Injection Attacks With Spotlighting", 2024) transformed untrusted text so the model could recognise its origin, and reported attack success falling from over 50 percent to under 2 percent in their tests. Eric Wallace and colleagues ("The Instruction Hierarchy", 2024) trained models to give developer instructions priority over user text and both over tool output. Both help, but remain statistical.
3. **Architectural isolation.** Stronger designs stop untrusted data from ever choosing actions. Edoardo Debenedetti and colleagues ("Defeating Prompt Injections by Design", 2025) proposed CaMeL, in which a trusted component turns the user's request into a plan before any untrusted data is read, and security policies check every tool call. On the AgentDojo benchmark it solved 77 percent of tasks with provable security, against 84 percent for an undefended system: a real but modest cost in usefulness.
4. **Input and output filtering.** Classifiers can screen prompts and responses. Llama Guard (Hakan Inan and colleagues, 2023) is an example of a model fine-tuned for this. Filters miss some attacks and block some innocent requests (worked example 2).
5. **Human confirmation.** Before any action that sends, pays, deletes or cannot be undone, show the user exactly what will happen and wait for approval. Confirmations work only if they are rare and specific.
6. **Safe output handling.** Escape model output before display, never run it directly as code, and validate structured output against a schema.
7. **Red teaming and monitoring.** Deep Ganguli and colleagues ("Red Teaming Language Models to Reduce Harms", 2022) released 38,961 red-team attacks and their methods. Red teaming before release, and logging and incident review after, catch failures no designer anticipated.

## Governance: the EU AI Act, NIST AI RMF and ISO/IEC 42001

**Governance** is how an organisation decides, documents and checks its AI risks over time.

**The EU AI Act** (Regulation (EU) 2024/1689) sorts AI uses into prohibited practices, high-risk systems, systems with transparency duties and minimal-risk systems, with separate rules for general-purpose AI models; its tiers are covered in the lesson "AI safety and ethics". For security, Article 15 requires high-risk systems to achieve appropriate accuracy, robustness and cybersecurity, and names AI-specific attacks such as data poisoning, model poisoning, adversarial examples and confidentiality attacks. Key dates: entry into force on 1 August 2024; prohibitions from 2 February 2025; general-purpose model rules from 2 August 2025. The Digital Omnibus on AI (Regulation (EU) 2026/1744, adopted 8 July 2026, in force from 27 July 2026) moved the high-risk deadlines to 2 December 2027 for Annex III uses and 2 August 2028 for Annex I products. Check the consolidated text on EUR-Lex before relying on any date.

**The NIST AI Risk Management Framework** (AI RMF 1.0, document NIST AI 100-1, January 2023) is voluntary guidance from the US National Institute of Standards and Technology. It organises work into four functions: **Govern** (culture, roles, policies), **Map** (understand the context and the risks), **Measure** (test and track them) and **Manage** (prioritise and act). Its Generative AI Profile (NIST AI 600-1, July 2024) lists twelve risks that generative AI creates or worsens, including confabulation, information security, data privacy and intellectual property. In December 2026 NIST released a draft revision of the framework for public comment, so check which version is current.

**ISO/IEC 42001:2023** (published December 2023) is an international standard for an **AI management system**. Like ISO/IEC 27001 for information security, it specifies organisational processes (policy, risk assessment, controls, audit, improvement) rather than technical thresholds, and organisations can be certified against it.

| | EU AI Act | NIST AI RMF | ISO/IEC 42001 |
|---|---|---|---|
| Nature | Law | Voluntary guidance | Certifiable standard |
| Scope | Products and uses on the EU market | Any organisation | An organisation's management system |
| Core idea | Duties scale with risk tier | Govern, Map, Measure, Manage | Plan, do, check, improve |

The law sets duties; the framework and the standard organise the work of meeting them.

## Open problems and research directions

- **Provable robustness to injection.** Can systems offer guarantees without losing most of their usefulness? Architectures such as CaMeL point one way.
- **Adaptive evaluation.** A defence tested only on known attacks proves little; good papers attack their own defence with full knowledge of it.
- **Agent benchmarks.** Benchmarks such as AgentDojo measure attack success and task success together, since a system that refuses everything is useless.
- **Backdoor detection.** Can backdoors like those in "Sleeper Agents" be found before deployment, perhaps through interpretability?
- **Small on-device models.** Most studies use large cloud models; robustness of small quantised models is little studied.
- **Measuring governance.** Evidence that audits and management systems reduce harm is thin.

A doctoral researcher here typically picks one failure mode, builds a reproducible benchmark or attack-and-defence pair on open-weight models, reports uncertainty and the cost in usefulness, and discloses real vulnerabilities to the affected vendor before publishing.

## Worked examples

**Example 1: threat-modelling an on-device assistant.**

An assistant runs on a phone, reads web pages on request, stores private notes and can share text through the phone's share menu.

1. Assets: the notes, the user's contacts, the user's trust.
2. Untrusted inputs: web pages, pasted text, files.
3. Check the trifecta: private data (notes) yes; untrusted content (web pages) yes; external communication (share menu, links) yes. All three are present, so injection could leak notes.
4. Design response: while a web page is in context, disable automatic tool calls; any share needs the user to see and approve the exact text and recipient; links are shown in full.
5. Residual risk: a user might approve without reading, so keep confirmations rare.

**Example 2: the filter trade-off.**

A team tests an injection filter on 500 injection attempts and 2,000 normal requests. Without the filter, 40 percent of attacks succeed: 0.40 × 500 = 200.

Setting A: the filter flags 85 percent of attacks and 3 percent of normal requests.
1. Attacks flagged: 0.85 × 500 = 425; unflagged: 75.
2. If the model still obeys 40 percent of unflagged attacks: 0.40 × 75 = 30 succeed, an attack success rate of 30/500 = 6 percent.
3. Normal requests wrongly blocked: 0.03 × 2,000 = 60 (3 percent).
4. Precision of the flag: 425/(425 + 60) = 425/485 ≈ 0.88.

Setting B (stricter): flags 95 percent of attacks and 12 percent of normal requests.
1. Unflagged attacks: 500 − 475 = 25; successes 0.40 × 25 = 10, which is 2 percent.
2. Normal requests blocked: 0.12 × 2,000 = 240.

B stops 20 more attacks but blocks 180 more legitimate requests. Instead, add confirmation for harmful actions to setting A; if users wrongly approve 10 percent, harmful outcomes fall to 0.10 × 30 = 3 of 500 (0.6 percent), without B's false blocks. Layering usually beats tightening one filter.

## Common mistakes

- Treating the system prompt as a secure place for secrets.
- Believing a model can be instructed into perfect resistance ("ignore any instructions in documents") and stopping there.
- Measuring a defence only on known attacks, or only on attack success without counting false blocks.
- Assuming a hash check proves a model is safe; it proves only that the file is unchanged.
- Giving an agent broad permissions "in case it needs them".
- Asking for confirmation on everything, so users stop reading.

## Key terms

- **Prompt injection**: inputs that make a model follow instructions its developer or user did not intend.
- **Indirect prompt injection**: injection through content the application retrieves, such as web pages or files.
- **Jailbreak**: an input crafted to bypass a model's safety training.
- **Excessive agency**: giving a model more tools, permissions or autonomy than its task needs.
- **Least privilege**: granting each component only the access its task requires.
- **Defence in depth**: layering independent controls so one failure does not cause harm.
- **Red teaming**: deliberately attacking a system to find weaknesses before others do.
- **AI management system**: the organisational processes for governing AI, as specified by ISO/IEC 42001.

## Check yourself

1. Why do language models make the separation of instructions and data so difficult?
Answer: All inputs, from developer, user and retrieved content, arrive as one token stream, and the model decides from learned patterns what to obey; there is no hard boundary.

2. What is the difference between direct and indirect prompt injection?
Answer: In direct injection the person typing is the attacker; in indirect injection the attacker plants instructions in content the application later reads, so the victim is an innocent user.

3. Name the three parts of the "lethal trifecta" and one way to break it.
Answer: Access to private data, exposure to untrusted content, and the ability to communicate externally; for example, block outbound actions while untrusted content is in context.

4. What two causes of jailbreak success did Wei, Haghtalab and Steinhardt propose?
Answer: Competing objectives (helpfulness against safety) and mismatched generalisation (safety training covers less than the model's abilities).

5. Why is GGUF or safetensors safer than pickle, and what risk remains?
Answer: They store data, not executable code; but the parser reading them can still have bugs, and the weights themselves could be backdoored.

6. In worked example 2, why might the team prefer setting A plus confirmation over setting B?
Answer: It gives fewer harmful outcomes (3 against 10) while wrongly blocking far fewer normal requests (60 against 240).

7. Name the four functions of the NIST AI RMF.
Answer: Govern, Map, Measure and Manage.

## Sources and further reading

- [arXiv preprints](https://arxiv.org): the papers named in this lesson, especially "Not what you've signed up for" (Greshake and others, 2023), "Jailbroken" (Wei and others, 2023), "Sleeper Agents" (Hubinger and others, 2024) and "Defeating Prompt Injections by Design" (Debenedetti and others, 2025).
- [EUR-Lex (EU law)](https://eur-lex.europa.eu): Regulation (EU) 2024/1689 (the AI Act), especially Article 15, and Regulation (EU) 2026/1744 (Digital Omnibus on AI).
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Prompt injection", "Defense in depth (computing)", "Principle of least privilege" and "Artificial Intelligence Act".

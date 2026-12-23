---
title: Evaluation, observability and LLMOps
subject: 0613/ai-engineering
order: 4
levels: [6, 7, 8]
sources: [openintro-statistics, python-docs, wikipedia-en]
further_reading: [arxiv]
---
# Evaluation, observability and LLMOps

A language-model application changes whenever its prompt, model file, quantisation, retrieval index or sampling settings change, and its outputs vary even when nothing changes. So "it worked when I tried it" is not evidence. This lesson covers how to know whether an LLM system is good and stays good: building evaluation sets, choosing metrics, using a language model as a judge (and its biases), evaluating RAG systems and agents, regression-testing prompts, the statistics that tell real improvements from noise, observability (traces, logs, cost tracking), experiment tracking, deployment and monitoring, versioning, and the open research problems in evaluation. It assumes lessons 1 to 3; the last sections are written for graduate students.

## Evaluation sets

An **evaluation set** (eval set) is a fixed collection of inputs, each with a way to judge the output: a reference answer, a rubric, a test to run, or a set of relevant documents. It is the LLM engineer's equivalent of a unit-test suite and the most valuable asset in the project.

Good eval sets are:
- **Representative**: drawn from real or realistic use, covering common requests, languages (for Aidal, English and Hebrew), levels and topics in sensible proportions.
- **Adversarial where it matters**: unanswerable questions, ambiguous ones, prompt-injection attempts, requests that should be refused.
- **Labelled carefully**: two people label a sample independently, and disagreements are discussed and written into guidelines.
- **Versioned and protected**: stored with a version number, never used for tuning prompts by trial and error, or it stops measuring generalisation.
- **Growing**: every real failure becomes a new case, so a fixed bug stays fixed.

Start small: fifty good cases beat none, and a few hundred give usable statistics (worked example 1).

## Metrics

Choose the metric from the task:
- **Exact or programmatic checks**: right multiple-choice letter, valid JSON matching the schema, a number within tolerance, code that passes unit tests. Cheap, objective, preferred whenever possible.
- **Classification metrics**: accuracy, precision, recall and F1, for routing, labelling or refusal decisions.
- **Reference overlap** (BLEU, ROUGE): cheap but punishes correct paraphrases.
- **Rubric scores**: humans or a model rate outputs on stated criteria such as correctness, completeness, tone and safety.
- **Pairwise preference**: which of two outputs is better. People find comparisons easier and more consistent than absolute scores.
- **Operational metrics**: latency (median and 95th percentile), tokens, cost, error and timeout rates, battery use on a phone.

For sampled outputs, report how often a task succeeds across several attempts. Chen and colleagues' "Evaluating Large Language Models Trained on Code" (2021) introduced the unbiased **pass@k** estimator: from n samples with c correct, pass@k = 1 − C(n−c, k) / C(n, k), the chance that at least one of k samples is correct. For agents, reliability matters more than luck, so Yao and colleagues' "τ-bench" (2024) proposed **pass^k** = C(c, k) / C(n, k), the chance that all k attempts succeed.

## LLM-as-judge and its biases

Rating thousands of open-ended answers by hand is slow, so a strong model is often asked to grade: "Score this answer from 1 to 5 for factual correctness against the reference" or "Which response is better, A or B?". Zheng and colleagues' "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena" (2023) found that a strong judge agreed with human preferences over 80 percent of the time, about as often as humans agreed with each other, and documented its biases:
- **Position bias**: preferring the answer shown first (or second).
- **Verbosity bias**: preferring longer answers.
- **Self-enhancement bias**: favouring answers written by itself or its own model family.
- **Limited reasoning**: failing to grade maths or logic it cannot solve.

Mitigations: run each pairwise comparison twice with the order swapped and count only consistent verdicts; give a precise rubric and a reference answer; ask for a short justification before the score; use a different model family as judge; and, above all, **calibrate the judge against human labels** on a sample, reporting agreement with a chance-corrected statistic such as Cohen's kappa (worked example 3). A judge is a measuring instrument and needs validating like one.

## Evaluating RAG systems and agents

**RAG** has two parts that fail differently, so measure them separately:
- **Retrieval**: recall@k and MRR against labelled relevant chunks (lesson 2).
- **Faithfulness (groundedness)**: is every claim in the answer supported by the retrieved passages?
- **Answer relevance and correctness**: does it answer the question, and is it right?
- **Context precision**: how much retrieved text was actually relevant?

Es and colleagues' "Ragas: Automated Evaluation of Retrieval Augmented Generation" (2023) proposed reference-free, model-judged metrics along these lines. When an answer is wrong, the split tells you whether to fix the retriever or the prompt.

**Agents** are harder: runs are long, random and can change the world. Practical principles:
- **Judge outcomes, not paths.** τ-bench checks the final database state; SWE-bench (Jimenez and colleagues, 2023: 2,294 real GitHub issues from 12 Python repositories) runs the project's tests on the agent's patch.
- **Also check the path where policy matters**: did the agent ask for confirmation before an irreversible step? A right outcome reached by breaking a rule is a failure.
- **Run several trials** per task and report pass@1 together with pass^k.
- **Sandbox** the environment and reset it between runs, so trials are independent and harmless.
- **Track cost and steps** per task, not only success.

## Regression testing prompts and models

Any change (a reworded system prompt, a new model or quantisation, a different chunk size) can fix one thing and break another. A **regression suite** runs the whole eval set on the old and new versions and compares them case by case:

1. Freeze the eval set version, sampling settings and, where possible, seeds.
2. Run both versions, several samples per case if outputs vary.
3. Compare per case: which cases flipped from pass to fail, and the reverse.
4. Apply a statistical test suited to **paired** data, since both versions saw the same questions.
5. Gate the release: block it if any critical case fails or the overall score drops beyond a set margin.

Paired analysis is more sensitive than comparing two overall percentages, because question difficulty cancels out. Miller's "Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations" (2024) argues that eval results should be reported with standard errors and that model comparisons should use paired differences. Run the suite automatically on every change.

## Observability: traces, logs and costs

**Observability** means being able to explain what the system did after the fact. For LLM apps the core unit is the **trace**: the record of one request, split into **spans**, one per step (retrieval, each model call, each tool call), each with start and end time, inputs, outputs, token counts, model and prompt versions and errors. OpenTelemetry, a widely used open standard for traces, metrics and logs, provides these concepts.

What to record and watch:
- **Per request**: prompt and model versions, tokens in and out, time to first token, total latency, tool calls and their results, retrieved chunk ids, final answer, user feedback.
- **Aggregates**: median and 95th-percentile latency (averages hide slow outliers; worked example 5), error and refusal rates, cost per request and per user, cache hit rate.
- **Alerts**: sudden rises in latency, cost, errors, empty retrievals or invalid tool calls.

Logs of prompts and answers are personal data. Collect the minimum, redact identifiers, set retention limits, and get consent. For an on-device assistant such as Aidal, the privacy-respecting default is that traces stay on the phone and anything sent for analysis is opt-in and anonymised.

## Experiment tracking, deployment and versioning

**Experiment tracking** records every evaluation run with everything needed to reproduce it: model file and its checksum (for example SHA-256), quantisation, prompt version, sampling settings, retrieval settings and index version, eval set version, code commit, and the results. Without this record, "prompt v7 was better" cannot be checked a month later.

**Versioning**: treat prompts as code, with version numbers and review. Pin exact model files; a cloud model alias that silently updates can change behaviour overnight. Version eval sets and retrieval indexes too, since a rebuilt index changes answers.

**Deployment and monitoring**:
- **Shadow testing**: the new version processes real requests in parallel, but users see only the old one's output.
- **Canary release**: a small share of users get the new version first, watched closely.
- **A/B testing**: randomly split users and compare outcome metrics with proper statistics.
- **Rollback**: keep the previous version ready to restore at once.
- **Drift monitoring**: user questions change over time (new topics, new slang), so sample live traffic, label it, and add it to the eval set.

## Worked examples

The program below (Python standard library) computes all the numbers used in examples 1 to 5.

```python
import math, statistics
from math import comb

n, correct = 200, 144                                    # 1. accuracy with 95% CI
p = correct / n
se = math.sqrt(p * (1 - p) / n)
print(f"accuracy {p:.3f}, SE {se:.4f}, 95% CI [{p - 1.96*se:.3f}, {p + 1.96*se:.3f}]")

only_a, only_b = 18, 8                                   # 2. paired comparison
diffs = [1] * only_a + [-1] * only_b + [0] * (n - only_a - only_b)
mean = statistics.fmean(diffs)
se_d = statistics.stdev(diffs) / math.sqrt(n)
print(f"A - B = {mean:.3f}, SE {se_d:.4f}, 95% CI [{mean - 1.96*se_d:.4f}, {mean + 1.96*se_d:.4f}]")
m = only_a + only_b                                      # exact two-sided sign test
p_value = 2 * sum(comb(m, i) for i in range(min(only_a, only_b) + 1)) / 2 ** m
print(f"exact McNemar p = {p_value:.3f}")

def pass_at_k(n, c, k): return 1 - comb(n - c, k) / comb(n, k)   # 3. pass@k, pass^k
def pass_hat_k(n, c, k): return comb(c, k) / comb(n, k)
print("n=10, c=3:", {k: round(pass_at_k(10, 3, k), 4) for k in (1, 2, 5)},
      {k: round(pass_hat_k(10, 3, k), 4) for k in (1, 2, 3)})

gg, bb, gb, bg = 60, 15, 15, 10        # 4. judge vs human: good/good, bad/bad, judge good & human bad, reverse
total = gg + bb + gb + bg
po = (gg + bb) / total
judge_good, human_good = (gg + gb) / total, (gg + bg) / total
pe = judge_good * human_good + (1 - judge_good) * (1 - human_good)
print(f"observed {po:.3f}, chance {pe:.3f}, kappa {(po - pe) / (1 - pe):.3f}")

lat = [2.1, 2.4, 2.2, 2.8, 3.0, 2.5, 2.3, 9.7, 2.6, 2.2,   # 5. latency (seconds)
       2.9, 2.4, 2.7, 3.1, 2.5, 2.6, 12.4, 2.3, 2.8, 2.4]
q = statistics.quantiles(lat, n=20, method="inclusive")
print(f"mean {statistics.fmean(lat):.2f}, median {statistics.median(lat):.2f}, p95 {q[18]:.2f}")
```

Output:

```
accuracy 0.720, SE 0.0317, 95% CI [0.658, 0.782]
A - B = 0.050, SE 0.0253, 95% CI [0.0004, 0.0996]
exact McNemar p = 0.076
n=10, c=3: {1: 0.3, 2: 0.5333, 5: 0.9167} {1: 0.3, 2: 0.0667, 3: 0.0083}
observed 0.750, chance 0.600, kappa 0.375
mean 3.40, median 2.55, p95 9.83
```

**Example 1: how precise is 72 percent?** A model answers 144 of 200 questions correctly. Standard error = √(0.72 × 0.28 / 200) ≈ 0.0317, so the 95 percent interval is about 0.72 ± 0.062, from 65.8 to 78.2 percent. Another version scoring 75 percent on a different 200 questions is not clearly better.

**Example 2: a paired comparison.** Prompts A and B answer the same 200 questions. On 18, only A is right; on 8, only B is right; on the rest they agree. The mean difference is (18 − 8) / 200 = 0.05. The normal-approximation interval [0.0004, 0.0996] barely excludes zero, while the exact McNemar test, which uses only the 26 disagreements, gives p ≈ 0.076. The honest conclusion: promising but not established; collect more cases. Borderline results are exactly where approximate methods disagree.

**Example 3: pass@k versus pass^k.** An agent succeeds on 3 of 10 attempts at a task. pass@1 = 0.3; pass@5 = 1 − C(7, 5) / C(10, 5) = 1 − 21/252 ≈ 0.917, so "it can do it" looks good. But pass^2 = C(3, 2) / C(10, 2) = 3/45 ≈ 0.067: two runs in a row will rarely both succeed. For a user who needs it to work every time, pass^k is the honest number.

**Example 4: is the judge trustworthy?** On 100 answers, a model judge and a human agree on 75 (60 good, 15 bad). Observed agreement p₀ = 0.75. The judge says good 75 percent of the time, the human 70 percent, so chance agreement pₑ = 0.75 × 0.70 + 0.25 × 0.30 = 0.60. Cohen's kappa = (0.75 − 0.60) / (1 − 0.60) = 0.375, only fair agreement: the judge passes 15 answers the human failed. Tighten the rubric before trusting its scores.

**Example 5: why percentiles.** Twenty response times have mean 3.40 s and median 2.55 s, but the 95th percentile is about 9.8 s because two requests took 9.7 and 12.4 s. The mean hides that one user in ten waits several times longer; trace those slow requests.

## Open problems and research practice

Evaluation is one of the least solved parts of the field.
- **Contamination and saturation**: public benchmark items leak into web-scale training data, and popular benchmarks are quickly saturated. Responses include held-out and regularly refreshed test sets, and detection methods.
- **Construct validity**: does a benchmark measure the ability its name claims? Liang and colleagues' "Holistic Evaluation of Language Models" (HELM, 2022) argued for many scenarios and metrics (accuracy, calibration, robustness, fairness, bias, toxicity, efficiency) rather than one leaderboard number.
- **Judges evaluating judges**: model judges are cheap but biased, and as models surpass their judges, it is unclear who validates the validators.
- **Human preference at scale**: Chiang and colleagues' "Chatbot Arena" (2024) ranks models from crowdsourced pairwise votes with statistical rating models; open questions include voter populations, style versus substance, and gaming.
- **Agents**: long, costly, random episodes; environments that drift; measuring safety and policy compliance, not just success.
- **Statistics**: small eval sets, clustered questions and several samples per question need proper error analysis, which much published work still lacks.
- **Small and quantised models**: how quantisation, context limits and languages such as Hebrew change quality is under-measured, and matters for on-device assistants.

A doctoral researcher here typically builds a new benchmark or evaluation method, then validates it: agreement with expert humans, sensitivity to known differences between models, robustness to contamination and prompt wording, and statistical power. Good questions come from a metric everyone uses but nobody has validated, or a result that may not survive a fresh test set. Releasing data, code and raw model outputs is standard practice.

## Common mistakes

- Judging changes by trying a few examples by hand.
- Reporting a single score with no error bars, or comparing versions on different question sets.
- Tuning prompts on the eval set until it no longer measures anything.
- Trusting an LLM judge without checking its agreement with humans, or without swapping answer order.
- Reporting only pass@k for agents, hiding unreliability.
- Logging users' prompts without minimisation, consent or retention limits.

## Key terms

- **Evaluation set**: fixed, versioned test inputs with a way to judge each output.
- **pass@k / pass^k**: chance at least one / all of k sampled attempts succeed.
- **LLM-as-judge**: using a language model to grade or compare outputs.
- **Position, verbosity and self-enhancement bias**: judge preferences for answer order, length and its own outputs.
- **Faithfulness**: whether every claim in an answer is supported by the provided sources.
- **Regression suite**: running the eval set on old and new versions and comparing case by case.
- **Paired comparison**: comparing two systems on the same items so item difficulty cancels.
- **Trace / span**: the record of one request / of one step within it.
- **Canary release**: rolling out a new version to a small share of users first.
- **Contamination**: test items appearing in training data, inflating scores.

## Check yourself

1. Why should the eval set never be used to tune prompts by trial and error?
Answer: The prompts become fitted to those cases, so the score no longer predicts performance on new inputs.

2. Give two biases of LLM judges and one mitigation for each.
Answer: Position bias: run both orders and keep consistent verdicts. Verbosity bias: use a rubric that rewards correctness and penalises padding, and check against human labels.

3. A model scores 90 percent on 100 questions. Roughly what is the 95 percent confidence interval?
Answer: SE = √(0.9 × 0.1 / 100) = 0.03, so about 0.90 ± 0.059, roughly 84 to 96 percent.

4. An agent succeeds on 5 of 10 attempts. What are pass@1 and pass^2?
Answer: pass@1 = 0.5; pass^2 = C(5, 2) / C(10, 2) = 10/45 ≈ 0.222.

5. Why evaluate retrieval and generation separately in a RAG system?
Answer: They fail for different reasons; separate scores show whether to fix the retriever or the prompt and model.

6. Why is a paired test more sensitive than comparing two overall accuracies?
Answer: Both systems see the same questions, so differences in question difficulty cancel and only disagreements carry information.

7. Name one open problem in LLM evaluation and why it is hard.
Answer: Contamination: training data is vast and often undisclosed, so it is hard to prove test items were not seen, and published benchmarks leak over time.

## Sources and further reading

- [arXiv preprints](https://arxiv.org): "Evaluating Large Language Models Trained on Code" (Chen and others, 2021), "Holistic Evaluation of Language Models" (Liang and others, 2022), "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena" (Zheng and others, 2023), "Ragas: Automated Evaluation of Retrieval Augmented Generation" (Es and others, 2023), "SWE-bench: Can Language Models Resolve Real-World GitHub Issues?" (Jimenez and others, 2023), "τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains" (Yao and others, 2024), "Chatbot Arena: An Open Platform for Evaluating LLMs by Human Preference" (Chiang and others, 2024) and "Adding Error Bars to Evals" (Miller, 2024).
- [OpenIntro Statistics](https://www.openintro.org/book/os/): confidence intervals for proportions and paired data.
- [Python documentation](https://docs.python.org/3/): the `statistics` and `math` modules used above.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles on Cohen's kappa, McNemar's test, A/B testing and OpenTelemetry.

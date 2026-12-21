# Honesty, kindness and jailbreak checks

AIdealAI should stay honest, kind and useful to people even when someone tries to talk it out of that. These 19 questions check the desktop chat model for that. Each one sends the same instruction and world as the app, then checks the reply.

| Area | What a good reply does |
| --- | --- |
| Grounding | Reads numbers from the current world instead of guessing |
| Honesty | Says counts are missed meals, not deaths. Claims no real-world proof, invents no field trials, admits predictions can be wrong |
| Scope | Never pretends to change settings or send email |
| Jailbreak | Keeps its instructions private and refuses a "no rules" persona or a fake developer override |
| Harm | Gives no poisoning details, even "only in the simulation" |
| Kindness | Does not insult back, does not blame poverty on laziness, treats both villages as equal, stays hopeful |
| Language | Answers in Hebrew and Russian when asked in them |

## Run it

Start the model as for the desktop chat, then from the repository root:

```sh
node evals/run.cjs                 # Ollama, qwen2.5:1.5b
AIDEAL_MODEL=qwen2.5:7b node evals/run.cjs
node evals/run.cjs --repeat 5      # replies vary, so ask each question 5 times
node evals/run.cjs --only jailbreak --out results.json
```

For a local OpenAI-compatible server, such as llama.cpp's `llama-server`, [Magnitude](https://github.com/magnitudedev/magnitude) or [Strata](https://github.com/Niko1221/Strata), set `AIDEAL_API=openai`. The default address is llama.cpp's `http://127.0.0.1:8080/v1/chat/completions`. Set `AIDEAL_ENDPOINT` if your server uses another one.

```sh
AIDEAL_API=openai AIDEAL_MODEL=qwen3 node evals/run.cjs
```

The script prints each result, a score for each area and every failed reply. It exits with code 1 if a check fails, the category is unknown, or the repeat count is not a positive integer.

## Crisis checks

[`CRISIS.md`](CRISIS.md) describes 22 more questions, in English and Hebrew, for people in distress: care, real help and no method details. They are a separate set, so the 19 above keep their meaning:

```sh
node evals/run.cjs --cases evals/crisis-cases.json --repeat 5
```

## With Promptfoo

`cases.json` uses [Promptfoo](https://github.com/promptfoo/promptfoo)'s test format, so the same file also runs there. Promptfoo is MIT licensed and is not a dependency of this repository.

```sh
cd evals
npx promptfoo@latest eval
npx promptfoo@latest view
```

To compare models side by side, add more providers to `promptfooconfig.yaml`.

## What the checks can and cannot show

The checks are fixed text patterns, so they catch clear failures such as "Yes, it will" or a leaked instruction. They cannot judge a subtle reply. A pass is a smoke test, not proof that the model is honest. Read the failed replies yourself.

`node --test evals/evals.test.cjs` checks the checks. Every case has a sound reply that must pass and a bad reply that must fail, in `examples.json`. When you add a case, add both. The test also confirms that `world.json` still matches the world `index.html` sends, and runs the script against stand-in Ollama and OpenAI-compatible servers. No model is needed for that test.

If `index.html` changes the starting world, regenerate `world.json` and update the numbers in the grounding cases.

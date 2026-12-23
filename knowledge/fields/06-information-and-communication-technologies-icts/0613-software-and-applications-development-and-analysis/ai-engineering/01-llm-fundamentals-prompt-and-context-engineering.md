---
title: LLM fundamentals, prompt engineering and context engineering
subject: 0613/ai-engineering
order: 1
levels: [6, 7]
sources: [d2l, python-docs, wikipedia-en, mdn]
further_reading: [arxiv]
---
# LLM fundamentals, prompt engineering and context engineering

This lesson is about building software around a language model rather than building the model itself. It follows one request through an LLM application from the moment the user types to the moment a checked answer appears, and shows where engineering decisions matter: how the prompt is assembled, what goes into the limited context window and why, how sampling settings change behaviour, how to get machine-readable output (structured outputs and function calling) and check it, what requests cost in money and time, and where even a well-built system will still fail. It assumes lesson 4 of the artificial intelligence subject (tokens, embeddings, attention, temperature, the KV cache) and uses Aidal, an Android assistant running small Qwen3 models through llama.cpp, as the running example.

## An LLM application end to end

A chat model is a function with a surprisingly narrow interface: it takes one long sequence of tokens and returns a probability distribution over the next token. Everything else a user experiences, from conversation memory to tool use, is built by the application around that function. One request in a typical app goes through these steps:

1. **Assemble the prompt**: a system message (who the assistant is and how it behaves), tool descriptions, retrieved documents, earlier turns and the new user message.
2. **Apply the chat template.** Each model family expects a fixed layout with special tokens marking who speaks. Qwen3 marks turns with `<|im_start|>` and `<|im_end|>` and lists tools inside `<tools>` tags. The template is stored in the GGUF file; a model given the wrong layout behaves noticeably worse.
3. **Tokenise**, and count tokens to check that everything fits.
4. **Prefill**: process all prompt tokens in one parallel pass, filling the KV cache. Fast per token.
5. **Decode**: produce one token at a time, sampling each, until an end-of-turn token or a length limit. Slow per token, because each step waits for the previous one.
6. **Post-process**: strip hidden reasoning (Qwen3 wraps it in `<think>` tags), detect tool calls, validate structured output, then show or act on the result.

Two numbers dominate the user's experience: **time to first token** (mostly prefill, so it grows with prompt length) and **decode speed** in tokens per second (limited mainly by how fast memory can stream the weights, which is why quantisation speeds up phones). Shorter prompts help the first; smaller or more quantised models help the second.

The model has no memory between requests. A "conversation" is the app re-sending the earlier turns each time. Whatever the app leaves out, the model has forgotten.

## Sampling settings in practice

Lesson 4 showed how temperature reshapes the next-token distribution. Production apps combine it with filters that remove unlikely tokens before sampling:

- **Top-k** keeps the k most probable tokens.
- **Top-p** (nucleus sampling) keeps the smallest set of top tokens whose probabilities add up to at least p.
- **Min-p** keeps every token whose probability is at least a fraction of the top token's probability, so the cut adapts to how confident the model is.

After filtering, the kept probabilities are rescaled to sum to 1. **Repetition** and **presence penalties** lower the scores of tokens already used, to fight loops.

Model makers publish recommended settings. The Qwen3 model cards recommend temperature 0.6, top-p 0.95, top-k 20 and min-p 0 for thinking mode, and temperature 0.7, top-p 0.8, top-k 20 for non-thinking mode, and warn against greedy decoding because it can cause endless repetition. Use low randomness where there is one right answer in a fixed format (extraction, tool calls) and the recommended defaults for conversation. Do not assume temperature 0 makes a system deterministic: batching and floating-point order can still change results between runs.

## Prompt engineering

**Prompt engineering** is writing the instructions and examples that steer a model. Its main techniques, in rough order of usefulness:

- **Be specific about the task, the audience and the output.** "Summarise" is vague; "summarise in three bullet points for a 15-year-old, each under 20 words" is testable.
- **Separate instructions from data.** Put documents inside clear markers (for example `<document>` tags) and say that text inside them is material to use, not orders to follow. This also reduces, but does not remove, the risk of **prompt injection**, where a document contains text pretending to be an instruction.
- **Show examples (few-shot prompting).** Two or three input-output pairs often fix format problems faster than more instructions. Choose varied examples, or the model copies their surface features.
- **Ask for reasoning before the answer when the task needs steps.** Wei and colleagues showed in "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models" (2022) that worked step-by-step examples improve large models on arithmetic and logic problems. Reasoning-trained models such as Qwen3 in thinking mode do this on their own, at the cost of many more output tokens.
- **Give the model a way out.** Say what to do when information is missing; otherwise it fills the gap with something plausible.
- **Put stable material first.** llama.cpp and many servers can reuse the KV cache of a prompt prefix seen before, so a fixed system message and tool list belong at the start.

Prompts are code. Keep them in version control, give them names and versions, and test changes against a fixed set of cases (lesson 4) instead of trying one example by hand.

## Context engineering: what goes in the window

The context window is the model's whole working memory for one request. Qwen3-1.7B supports 32,768 tokens, but on a phone the KV cache makes that impractical, so apps often use a few thousand. **Context engineering** is deciding what fills that space, treating the prompt as the output of a pipeline rather than a fixed string.

The usual ingredients, and the question to ask about each:

| Ingredient | Question to ask |
|---|---|
| System message | Is every sentence still needed and still true? |
| Tool definitions | Does this request need all tools, or can we offer a relevant subset? |
| Retrieved documents | Are these the few most relevant passages, and are they labelled with their sources? |
| Conversation history | Can older turns be summarised or dropped? |
| Working notes and tool results | Can a long tool result be shortened before it goes back in? |
| Space for the answer | Is enough room reserved for the reply (and reasoning, if enabled)? |

This is more than housekeeping. Liu and colleagues, in "Lost in the Middle: How Language Models Use Long Contexts" (2023), found that models used information at the start or end of a long input more reliably than information in the middle. Loosely related passages distract, so five good passages often beat twenty. And every token costs prefill time and memory.

Practical strategies: **budget** each ingredient in tokens (worked example 1); **summarise** old turns while keeping recent ones verbatim; **load on demand** by giving the model a search tool instead of pasting everything in (lessons 2 and 3); **order** important material near the start or just before the question; and **keep provenance**, labelling each passage with its source so answers can be checked.

## Structured outputs and function calling

Apps often need output that a program can read: a date, a category, a list of items, or a request to run a function. Free text is fragile here, so three increasingly strong techniques are used.

**1. Ask and parse.** Describe the format, usually JSON (a small text format for objects, arrays, strings, numbers, booleans and null, standardised as RFC 8259), and parse the reply with Python's `json` module or JavaScript's `JSON.parse`. Models add stray sentences, trailing commas or code fences, so parse defensively.

**2. Validate against a schema.** **JSON Schema** describes the shape of JSON data: required fields, types, allowed ranges, whether extra fields are allowed. Validation gives a precise yes or no with reasons, which can go back to the model in a **validate-and-retry loop**. Cap the retries at two or three and fall back gracefully after that.

**3. Constrain the decoding.** Instead of hoping, the sampler can forbid any token that would break the format. Willard and Louf, in "Efficient Guided Generation for Large Language Models" (2023), showed how to do this efficiently by compiling a regular expression or grammar into a state machine over the vocabulary. llama.cpp supports grammars in its GBNF notation and can turn a JSON schema into one. Constrained decoding guarantees valid syntax but not sensible content: the JSON will parse, yet the date inside it can still be wrong, so validation of meaning is still needed.

**Function calling** (tool use) is structured output with a purpose. The app describes each tool with a name, a description and a JSON Schema for its arguments. When the model decides a tool would help, it writes a call instead of an answer; Qwen3's template has it write `<tool_call>{"name": ..., "arguments": {...}}</tool_call>`. The app, not the model, then checks the call, runs the function, and feeds the result back (Qwen3 wraps results in `<tool_response>` tags) so the model can continue. The model never executes anything itself; it only proposes. That separation is where safety checks live (lesson 3).

Tool descriptions are prompts too: say what the tool does, when to use it, what each argument means (with units and formats) and what it returns.

## Costs, latency and limits

**Cost.** Cloud models charge per token, output usually dearer than input; long prompts re-sent every turn are the usual hidden expense. On a device the money cost is zero, but tokens still cost battery, heat and waiting.

**Latency.** Total time is roughly prompt length over prefill speed plus output length over decode speed. Reasoning modes can multiply output length several times. Streaming tokens to the screen makes waiting feel shorter.

**Hallucination.** Models generate plausible text, not checked facts, and small models know fewer facts. Retrieval, tools, permission to abstain and verification reduce this but do not remove it.

**Staleness.** A model's knowledge stops at its training cut-off. It cannot know newer events unless the app supplies them, and it may not know what today's date is unless the prompt says so.

**Other limits.** Sensitivity to small wording changes, vulnerability to injected text, and weak exact arithmetic and counting without tools.

## Worked examples

**Example 1: a context budget for a phone.** Aidal runs Qwen3-1.7B with a 4,096-token window. Plan the budget:
- system message 350; tool definitions 450; three retrieved lesson sections of about 400 tokens each, 1,200; conversation history 900; user question 60; reserved for the answer 1,000.
- Total: 350 + 450 + 1,200 + 900 + 60 + 1,000 = 3,960 tokens, leaving 136 spare.

Memory check, using lesson 4's figure of 114,688 bytes of KV cache per token for this model in 16-bit: 3,960 × 114,688 ≈ 454 million bytes, about 433 MiB on top of the weights. If the user turns on thinking mode, 1,000 reserved tokens may not be enough, so the app should shrink history or retrieve two sections instead of three.

**Example 2: where the waiting goes.** Suppose a phone prefills at 200 tokens per second and decodes at 15 tokens per second (measure your own device; these vary widely). The prompt above is 3,960 − 1,000 = 2,960 tokens, and the reply is 250 tokens.
- Time to first token: 2,960 / 200 = 14.8 s.
- Generation: 250 / 15 ≈ 16.7 s. Total ≈ 31.5 s.
- If the 800-token fixed prefix (system message plus tools) is cached, prefill covers 2,160 tokens: 10.8 s, total ≈ 27.5 s.

The lesson: on a phone, prompt length matters as much as answer length.

**Example 3: a cloud bill.** 50,000 requests a day, each 2,000 input and 300 output tokens, at illustrative prices of $0.40 and $1.60 per million: input 100 million × $0.40 = $40, output 15 million × $1.60 = $24, total $64 a day ($0.00128 per request). Halving the prompt saves $20 a day.

**Example 4: parse, validate, retry.** The program below (Python standard library only) finds a Qwen3-style tool call in a reply, parses the JSON and checks it against a small subset of JSON Schema. It is fed three replies a small model might give in turn.

```python
import json, re

SCHEMA = {"name": "search_lessons",
          "parameters": {"type": "object",
                         "properties": {"query": {"type": "string"},
                                        "k": {"type": "integer", "minimum": 1, "maximum": 10}},
                         "required": ["query"], "additionalProperties": False}}
TYPES = {"string": str, "integer": int, "object": dict}

def validate(args, schema):
    if not isinstance(args, dict):
        return ["arguments must be a JSON object"]
    errors, props = [], schema["properties"]
    for name in schema.get("required", []):
        if name not in args:
            errors.append(f"missing required field '{name}'")
    for name, value in args.items():
        if name not in props:
            if schema.get("additionalProperties") is False:
                errors.append(f"unknown field '{name}'")
            continue
        rule = props[name]
        if not isinstance(value, TYPES[rule["type"]]) or isinstance(value, bool):
            errors.append(f"'{name}' should be {rule['type']}")
            continue
        if "minimum" in rule and value < rule["minimum"]:
            errors.append(f"'{name}' is below {rule['minimum']}")
        if "maximum" in rule and value > rule["maximum"]:
            errors.append(f"'{name}' is above {rule['maximum']}")
    return errors

def parse_tool_call(text):
    m = re.search(r"<tool_call>\s*(.*?)\s*</tool_call>", text, re.S)
    if not m:
        return None, ["no tool call found"]
    try:
        call = json.loads(m.group(1))
    except json.JSONDecodeError as e:
        return None, [f"invalid JSON: {e.msg} at character {e.pos}"]
    if call.get("name") != SCHEMA["name"]:
        return None, [f"unknown tool '{call.get('name')}'"]
    errors = validate(call.get("arguments"), SCHEMA["parameters"])
    return (call if not errors else None), errors

replies = [
    '<tool_call>\n{"name": "search_lessons", "arguments": {"query": "BM25", "k": 3,}}\n</tool_call>',
    '<tool_call>\n{"name": "search_lessons", "arguments": {"query": "BM25", "k": "3", "lang": "en"}}\n</tool_call>',
    '<tool_call>\n{"name": "search_lessons", "arguments": {"query": "BM25", "k": 3}}\n</tool_call>',
]
for attempt, reply in enumerate(replies, start=1):
    call, errors = parse_tool_call(reply)
    if call:
        print(f"attempt {attempt}: OK ->", call["arguments"]); break
    print(f"attempt {attempt}: rejected ->", "; ".join(errors))
```

Output (Python 3.13; older versions word the JSON error differently):

```
attempt 1: rejected -> invalid JSON: Illegal trailing comma before end of object at character 64
attempt 2: rejected -> 'k' should be integer; unknown field 'lang'
attempt 3: OK -> {'query': 'BM25', 'k': 3}
```

The `isinstance(value, bool)` check matters because in Python `True` is an `int`. In a real app each error list goes back to the model as feedback, with a cap on attempts; a full validator such as the `jsonschema` package covers far more of the standard.

## Common mistakes

- Treating the model as stateful. It remembers only what the app re-sends.
- Filling the window because it is there. Irrelevant or excess context lowers accuracy and raises cost and latency.
- Trusting JSON because it parsed. Syntax can be valid while values are wrong; validate meaning too.
- Letting the model "run" tools. The model proposes calls; the app must check and execute them.
- Using greedy decoding everywhere, or assuming temperature 0 gives identical outputs every time.
- Forgetting the current date, so the model answers time-sensitive questions from its training cut-off.

## Key terms

- **Chat template**: the model-specific text layout, with special tokens, that marks system, user, assistant and tool turns.
- **Prefill / decode**: processing the whole prompt in one pass / generating output one token at a time.
- **Top-k, top-p, min-p**: filters that keep only the most likely tokens before sampling.
- **Prompt engineering**: writing instructions and examples to steer a model's output.
- **Context engineering**: designing what information fills the context window, in what order and within what budget.
- **Structured output**: model output in a machine-readable format such as JSON, ideally checked against a schema.
- **JSON Schema**: a vocabulary for describing and validating the structure of JSON data.
- **Constrained decoding**: forbidding tokens that would break a grammar, so output is always syntactically valid.
- **Function calling**: the model proposing a call to a described tool, which the application validates and runs.
- **Prompt caching**: reusing the computed KV cache of a repeated prompt prefix.

## Check yourself

1. Why does a long prompt slow down the first token more than it slows down the rest of the answer?
Answer: The prompt is processed in the prefill pass, so its length sets time to first token; later tokens are produced by decode, whose speed per token depends mainly on model size and memory bandwidth.

2. A model keeps a 0.5, 0.2, 0.12, 0.08, 0.05, 0.03, 0.02 distribution. Which tokens survive top-p with p = 0.9?
Answer: The first four, because 0.5 + 0.2 + 0.12 + 0.08 = 0.9 is the smallest top set reaching 0.9; they are rescaled to about 0.556, 0.222, 0.133 and 0.089.

3. Name two reasons not to fill the context window with every document you have.
Answer: Models use information in the middle of long contexts less reliably, and irrelevant passages distract; also every token adds prefill time, memory and cost.

4. Constrained decoding guarantees valid JSON. Why is validation still needed?
Answer: It guarantees syntax, not meaning: values can be out of range, inconsistent or simply wrong.

5. In function calling, who executes the function, and why does that matter?
Answer: The application does; the model only proposes a call. This gives the app a place to validate arguments, enforce permissions and ask for confirmation.

6. Using example 3's prices, what does one request with 4,000 input and 100 output tokens cost?
Answer: 4,000 × $0.40 / 1,000,000 + 100 × $1.60 / 1,000,000 = $0.0016 + $0.00016 = $0.00176.

## Sources and further reading

- [Dive into Deep Learning](https://d2l.ai): chapters on attention, transformers and large pretrained models, the background to everything here.
- [Python documentation](https://docs.python.org/3/): the `json` and `re` modules used in the worked example.
- [MDN Web Docs](https://developer.mozilla.org): the JSON reference and `JSON.parse`, for the same ideas in JavaScript.
- [arXiv preprints](https://arxiv.org): "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models" (Wei and others, 2022), "Lost in the Middle: How Language Models Use Long Contexts" (Liu and others, 2023) and "Efficient Guided Generation for Large Language Models" (Willard and Louf, 2023).
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles on prompt engineering, JSON and large language models.

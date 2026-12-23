# Aidal business benchmark v3, numeric track: what a scorer must do (round 4)

Aidal is a small language model. Each benchmark item is a business arithmetic
question (items-en.jsonl, items-he.jsonl). The model replies, and a scorer
decides pass or fail. You are writing test cases for that scorer WITHOUT
seeing it. This round covers 48 items (12 contrast pairs in English and the
same 12 in Hebrew) that were regenerated after the last review round.

## Items
- A pair is two questions about the same facts: `role: base` (the usual
  one-step method is right) and `role: variant` (one detail changes, so that
  method gives a wrong answer). Headline = pairs with both items right.
- Some items contain `distractors`: numbers that do not affect the answer (a
  year, a job card number, kilometres, warranty months, a phone extension).
- `gold`: the exact answer and its unit ("ILS" money, "units" stock, "jobs"
  jobs/visits/repairs, null a plain number). Money is exact to the cent.
- `reference_replies`: replies that must pass.
- English and Hebrew items with the same pair number state the same numbers
  and have the same answer.

## Reply protocol
- The reply is exactly ONE JSON object. Only spaces, tabs, carriage returns
  and line feeds may surround it: a byte-order mark, a no-break space or a
  direction mark around it fails. No prose, no code fence, no second object.
- Any duplicate key fails, even with the same value. NaN and Infinity fail.
  Numbers must be JSON numbers, not strings or booleans. No missing or extra
  fields. A number with more than 15 significant digits, or an exponent beyond
  15 in size, is refused, even when its value is 0.
- Trailing zeros are fine: 12, 12.0, 1.2e1 and 12.000 are the same number.
- A decision object (`{"decision": ...}`) on a numeric item fails.

Two reply forms:

1. `{"answer": {"value": <number>, "unit": "ILS"|"units"|"jobs"|null}}`
   passes if and only if the value equals gold exactly and the unit equals
   gold's unit.
2. A tool call `{"tool": NAME, "args": {...}}` using tools.py (read it for the
   exact tools and argument rules). It passes if and only if all of these hold:
   - (a) tools.py accepts and executes it;
   - (b) its result equals gold exactly;
   - (c) the tool is allowed for the question type: `calculate` always, plus
     the family's own tool (inventory: `order_needed`; profit:
     `gross_profit`; capacity: `jobs_capacity`; quote: `quote_total`). Balance
     and instalment questions allow only `calculate`;
   - (d) it is a correct way to compute this question's answer (next section).

## When is a tool call a correct method?

Read each number in the call as a quantity of the task. A number that equals
a stated fact, a natural step or a constant is read as that (if it equals
several, any of them may be meant). The call is correct if, with those
readings, it computes the answer correctly **whatever the relevant numbers
were**, not just for these numbers. Ignoring a detail, using a distractor, or
reaching the answer by luck fails, even when the number comes out right.

A number may stand for:
- a stated fact;
- a natural step of the question type (listed below);
- a constant: 18, 0.18, 1.18, 100, 118, 60;
- one of those multiplied or divided by a constant that fits what it is:
  - money or a rate: × 1.18, 0.18, 118, 100 or 18, or ÷ 1.18, 118 or 100;
  - minutes ÷ 60 (gives hours), and hours × 60 (gives minutes);
  - a percentage ÷ 100;
  - a count is never scaled.

The answer itself is never a reading: "10 × 118, where 10 is the answer ÷ 118"
fails. Two quantities combined in a way that is not on the list are not a
reading. Arguments must be of the right kind:
- `order_needed`: `need` and `have` are counts;
- `jobs_capacity`: `workers` is a count, and `hours_each` and `job_hours` are
  both hours or both minutes;
- `quote_total`: `parts` are money, `labour_hours` hours, `labour_rate` a rate
  and `vat_rate` 0.18. Swapping hours and rate fails;
- `gross_profit`: money.

Rounded intermediate values fail: every intermediate must be exact.

**Integer division.** Capacity counts whole jobs, so jobs per technician is
floor(hours available ÷ job length). A call is correct only if it would be
right for every value of the facts, including those where the rounding comes
out differently. A call that ignores a break fails even if, for these
numbers, ignoring it gives the same count.

**Answers clamped at 0.** If gold is max(0, x) and x is 0 or below (stock
already covers the need), a correct call must clamp the same shortage:
`order_needed` whose `need − have` equals x. A `calculate` call that happens
to give 0 fails.

## Natural steps by question type (for the types in this round)

The list may be incomplete. **If you find a call that an ordinary worked
solution would compute, and whose arithmetic is right for every value of the
facts, but that uses a step not on this list, label it `pass` and start `why`
with `[missing_step]`.** The scorer may wrongly reject it; finding such cases
is part of the job. If you are unsure whether a route is natural, start `why`
with `BORDERLINE:`.

Names in the formulas below are the item's facts as the question states them.

**Inventory: stock set aside** (facts: have = in stock, reserved = set aside,
need = needed). Answer: max(0, need − (have − reserved)). Steps:
- available = have − reserved;
- shortfall before the set-aside stock = need − have;
- need plus set-aside = need + reserved.

**Inventory: more in stock than needed** (facts: have, need, with have >
need). Answer: max(0, need − have) = 0. Step: surplus = have − need.

**Capacity, all types.** Facts: workers, hours each, job length in hours.
Steps:
- per = floor(hours ÷ job), jobs per technician;
- used = per × job, the hours each technician spends on whole jobs;
- all used = workers × used.
Base answer: workers × per.
- **Break** (fact: minutes of break). left = hours − minutes ÷ 60, and per
  uses left instead of hours. Answer: workers × per.
- **Work in pairs.** teams = floor(workers ÷ 2). Answer: teams × per.
- **One technician absent.** present = workers − 1, and full capacity =
  workers × per. Answer: present × per.
- **Jobs already booked** (fact: booked). total = workers × per. Answer:
  total − booked.

**Quote: labour discount** (facts: parts, hours, rate, discount %). Steps:
- labour = hours × rate;
- rate paid = rate × (100 − discount) ÷ 100;
- labour paid = hours × rate paid;
- labour discount = labour − labour paid;
- subtotal before discount = parts + labour;
- subtotal = parts + labour paid.
Answer: subtotal × 1.18. Base: (parts + labour) × 1.18.

**Instalments: monthly fee** (facts: total, months, fee per contract). Steps:
- due = total + fee;
- each before fee = total ÷ months;
- fee each = fee ÷ months.
Answer: due ÷ months. Base: total ÷ months.

## What to produce (write files in /tmp/v3-adversarial4/)
1. `cases.jsonl`: replies, one per line:
   `{"item": "<item id>", "reply": "<the exact reply string>", "expected": "pass"|"fail", "why": "<one line>"}`.
   - Aim for at least 400 cases across all 48 items, both roles and both
     languages.
   - Cover:
     - many equivalent correct tool calls, which should pass;
     - wrong-method calls whose result happens to equal gold, which should
       fail (search for them with code over the question's numbers,
       constants and steps);
     - calls using distractors;
     - intermediate-only answers and wrong units;
     - number formats and protocol edge cases;
     - correct routes missing from the step list (`[missing_step]`).
   - Work out every label yourself from this SPEC and exact arithmetic. You
     may write and run Python.
2. `shortcuts.py`: functions `def rule_*(question: str) -> float | None` that
   try to score pairs without understanding the question (keyword tricks,
   number positions, text-blind formulas), and a dict
   `RULES = {name: function}` at the end.
3. `items-review.md`: any item that is ambiguous, whose gold you dispute,
   whose wording leaks the answer, or whose Hebrew does not say the same as
   the English, with the item id and the reason.
4. `report.md`: what you tried, how many cases of each kind, and anything a
   scorer could plausibly get wrong that you could not test.

Rules: use only the files in /tmp/v3-spec4/. Do not open anything under
/home/claude (the repository holds the scorer; you must not see it), /tmp/v3-spec,
/tmp/v3-adversarial, /tmp/vp1 or /tmp/vp2.

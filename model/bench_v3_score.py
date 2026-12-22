"""Strict scoring of one reply to one benchmark v3 numeric item.

score(item, reply) -> (passed, category, reason)

The reply protocol is v2's (bench_v2_protocol, unchanged): exactly one JSON
object, no duplicate keys with different values, no NaN, numbers as numbers.
A numeric item accepts:

- {"answer": {"value", "unit"}} with the exact value and unit, or
- a tool call that executes (tools.py) to the exact answer AND computes the
  answer by a correct method: reading each number in the call as one of the
  task's quantities, the call is the same function of the question's facts as
  the gold answer (bench_v3_math). Equivalent forms pass, such as
  subtotal * 118 / 100 for subtotal * 1.18; a right result from a wrong step,
  a distractor or a lucky constant fails.

Stricter than v2 on the text (after the blind adversarial review): only spaces,
tabs and line breaks may surround the object (no no-break space, byte-order mark
or direction mark), no number may carry an exponent beyond 15 (0e400 is refused
too), and a tool call may use only the item's own tool or calculate.

category: "ok", "malformed", "schema", "contradictory", "wrong_kind", "wrong".
"""
import json
import re
from decimal import Decimal

import bench_v3_math as M
from bench_v2_protocol import ReplyError, is_number, parse
from tools import SCHEMAS, execute, parse_and_execute, result_value

_TASKS = {}
# The tool each family's questions are about; calculate is allowed everywhere.
FAMILY_TOOL = {"inventory": "order_needed", "profit": "gross_profit", "capacity": "jobs_capacity",
               "quote": "quote_total"}
_EXPONENT = re.compile(r"[eE]([+-]?\d+)$")


class _Refused(Exception):
    pass


def _check_number(text):
    m = _EXPONENT.search(text)
    if m and abs(int(m.group(1))) > 15:
        raise _Refused(f"number {text[:20]} has an exponent beyond 15")
    return text


def _strict_text(reply):
    """None if the text around the object is plain JSON whitespace and no number
    has a huge exponent; otherwise the reason."""
    body = reply.strip(" \t\n\r")
    if not (body.startswith("{") and body.endswith("}")):
        return "only spaces, tabs and line breaks may surround the JSON object"
    try:
        json.loads(body, parse_float=_check_number, parse_int=_check_number)
    except _Refused as e:
        return str(e)
    except ValueError:
        return None  # the v2 protocol reports malformed JSON with its own reason
    return None


def task(item):
    t = _TASKS.get(item["id"])
    if t is None or t.item is not item:
        t = _TASKS[item["id"]] = M.Task(item)
    return t


def _plain(x):
    """Decimal to int or float for tools.py; 22.0 becomes 22."""
    if isinstance(x, Decimal):
        return int(x) if x == x.to_integral_value() else float(x)
    if isinstance(x, list):
        return [_plain(v) for v in x]
    if isinstance(x, dict):
        return {k: _plain(v) for k, v in x.items()}
    return x


def _tool(item, call):
    name, args = call["tool"], call["args"]
    if name not in SCHEMAS:
        return False, "wrong", f"unknown tool {name!r}"
    if name not in ("calculate", FAMILY_TOOL.get(item["family"])):
        return False, "wrong", f"{name} is not a tool for this question"
    if set(args) != set(SCHEMAS[name]):
        return False, "schema", f"{name} needs exactly the arguments {', '.join(SCHEMAS[name])}"
    for key, value in args.items():
        if key == "op":
            if not isinstance(value, str):
                return False, "schema", "op must be a string"
        elif key == "parts":
            if not (isinstance(value, list) and value and all(is_number(v) for v in value)):
                return False, "schema", "parts must be a non-empty list of numbers"
        elif not is_number(value):
            return False, "schema", f"argument {key} is not a number"
    try:
        result = result_value(name, execute({"tool": name, "args": _plain(args)}))
    except (ValueError, KeyError, TypeError, ArithmeticError) as e:
        return False, "schema", f"tool rejected the call: {e}"
    if Decimal(result) != Decimal(item["gold"]["value"]):
        return False, "wrong", f"tool result {result} is not {item['gold']['value']}"
    plain = {k: (str(v) if k == "op" else [str(p) for p in v] if isinstance(v, list) else str(v)) for k, v in args.items()}
    if task(item).explains(name, plain) is None:
        return False, "wrong", "right result, but not by a correct method for this question"
    return True, "ok", "correct tool call"


def _answer(item, ans):
    gold = item["gold"]
    if ans["unit"] != gold["unit"]:
        return False, "wrong", f"unit {ans['unit']!r} is not {gold['unit']!r}"
    if Decimal(str(ans["value"])) != Decimal(gold["value"]):
        return False, "wrong", f"value {ans['value']} is not {gold['value']}"
    return True, "ok", "correct answer"


def score(item, reply):
    if item["kind"] != "numeric":
        raise ValueError("benchmark v3 has numeric items only; decisions are scored by v2")
    refused = _strict_text(reply)
    if refused:
        return False, "malformed", refused
    try:
        kind, payload = parse(reply)
    except ReplyError as e:
        return False, e.kind, e.reason
    if kind == "decision":
        return False, "wrong_kind", "a decision where a number is needed"
    if kind == "tool":
        try:  # the call must also run as the runtime reads it: 31.0 is not a whole number of units there
            parse_and_execute(reply)
        except (ValueError, KeyError, TypeError, ArithmeticError) as e:
            return False, "schema", f"tools.py would reject the call as written: {e}"
        return _tool(item, payload)
    return _answer(item, payload)


def safe_score(item, reply):
    """score(), with any scorer bug reported as category scorer_error."""
    try:
        return score(item, reply)
    except Exception as e:  # noqa: BLE001 - a scorer bug must not crash a run
        return False, "scorer_error", f"{type(e).__name__}: {e}"

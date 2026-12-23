"""Strict scoring of one reply to one benchmark v2 item.

score(item, reply) -> (passed, category, reason)

category: "ok", "malformed" (not one well-formed JSON object), "schema"
(wrong fields or types), "contradictory" (two values or a decision that
contradicts itself), "wrong_kind" (an answer where a decision is needed, or
the other way round), "wrong" (well-formed but incorrect).

Numeric items accept {"answer": {"value", "unit"}} with the exact value and
unit, or a tool call whose executed result is the answer: either the item's
own tool with exactly the item's own arguments (list order aside), or a
calculate call that is one of the item's listed final steps (item["calculate"],
a and b swapped for + and *). A right result from any other call is a lucky
guess, not a correct method. Decision items accept a decision of the item's
type whose every field meets the item's gold constraint.
"""
from decimal import Decimal

from bench_v2_protocol import ReplyError, is_number, parse
from tools import execute, result_value


def _num(x):
    return Decimal(str(x)) if is_number(x) else None


def _plain(x):
    """Decimal to int or float for tools.py, which accepts only those. A whole
    number written as 22.0 becomes 22, as decisions accept it."""
    if isinstance(x, Decimal):  # parse() has already refused absurd magnitudes
        return int(x) if x == x.to_integral_value() else float(x)
    if isinstance(x, list):
        return [_plain(v) for v in x]
    if isinstance(x, dict):
        return {k: _plain(v) for k, v in x.items()}
    return x


def _same(a, b):
    if is_number(a) and is_number(b):
        return Decimal(str(a)) == Decimal(str(b))
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    return a == b


def _numeric(v):
    return is_number(v) or (isinstance(v, float) and v == v and v not in (float("inf"), float("-inf")))


def _canonical(args):
    """Arguments with every number as a Decimal and lists sorted."""
    out = {}
    for k, v in args.items():
        if isinstance(v, list):
            out[k] = sorted(Decimal(str(n)) for n in v) if all(_numeric(n) for n in v) else v
        elif _numeric(v):
            out[k] = Decimal(str(v))
        else:
            out[k] = v
    return out


def _listed(item, args):
    """Is this calculate call one of the item's final steps?"""
    a, b, op = Decimal(str(args["a"])), Decimal(str(args["b"])), args["op"]
    for x, y, o in item["calculate"]:
        x, y = Decimal(x), Decimal(y)
        if op == o and ((a, b) == (x, y) or (op in ("+", "*") and (a, b) == (y, x))):
            return True
    return False


def _tool(item, call):
    if call["tool"] not in (item["tool"]["tool"], "calculate"):
        return False, "wrong", f"wrong tool {call['tool']!r}"
    for key, value in call["args"].items():
        if key == "op":
            continue
        for v in value if isinstance(value, list) else [value]:
            if not is_number(v):
                return False, "schema", f"argument {key} is not a number"
    if call["tool"] == "calculate":
        if set(call["args"]) != {"a", "b", "op"}:
            return False, "schema", "calculate needs exactly a, b and op"
        if not (is_number(call["args"]["a"]) and is_number(call["args"]["b"])):
            return False, "schema", "calculate needs one number for a and one for b"
        if not _listed(item, call["args"]):
            return False, "wrong", "not a final step of this task"
    elif _canonical(call["args"]) != _canonical(item["tool"]["args"]):
        # A right result from wrong arguments (a shift length instead of the
        # hours left after the break) is a lucky guess, not a calculation.
        return False, "wrong", "tool arguments do not match the question"
    try:
        result = result_value(call["tool"], execute({"tool": call["tool"], "args": _plain(call["args"])}))
    except (ValueError, KeyError, TypeError) as e:
        return False, "schema", f"tool rejected the call: {e}"
    if Decimal(result) != Decimal(item["gold"]["value"]):
        return False, "wrong", f"tool result {result} is not {item['gold']['value']}"
    return True, "ok", "correct tool call"


def _answer(item, ans):
    gold = item["gold"]
    if ans["unit"] != gold["unit"]:
        return False, "wrong", f"unit {ans['unit']!r} is not {gold['unit']!r}"
    if _num(ans["value"]) != Decimal(gold["value"]):
        return False, "wrong", f"value {ans['value']} is not {gold['value']}"
    return True, "ok", "correct answer"


def _field(name, rule, value):
    if "eq" in rule:
        return _same(value, rule["eq"]) or f"{name} should be {rule['eq']!r}"
    if "in" in rule:
        return any(_same(value, v) for v in rule["in"]) or f"{name} should be one of {rule['in']}"
    chosen = set(value)
    if not chosen <= set(rule["allowed"]):
        return f"{name} includes {sorted(chosen - set(rule['allowed']))}, which does not fit this case"
    if not set(rule["all"]) <= chosen:
        return f"{name} lacks {sorted(set(rule['all']) - chosen)}"
    if rule["any"] and not chosen & set(rule["any"]):
        return f"{name} needs one of {rule['any']}"
    return True


def _decision(item, d):
    if d["type"] != item["family"]:
        return False, "wrong_kind", f"a {d['type']} decision for a {item['family']} task"
    if item["family"] == "duplicate_payment" and d["refunds"] and \
            Decimal(str(d["refund_amount"])) != d["refunds"] * Decimal(item["facts"]["payment"]):
        return False, "contradictory", "refund amount is not the number of refunds times the payment"
    for name, rule in item["gold"].items():
        ok = _field(name, rule, d[name])
        if ok is not True:
            return False, "wrong", ok
    return True, "ok", "correct decision"


def score(item, reply):
    try:
        kind, payload = parse(reply)
    except ReplyError as e:
        return False, e.kind, e.reason
    if item["kind"] == "numeric":
        if kind == "decision":
            return False, "wrong_kind", "a decision where a number is needed"
        return _tool(item, payload) if kind == "tool" else _answer(item, payload)
    if kind != "decision":
        return False, "wrong_kind", "a number or tool call where a decision is needed"
    return _decision(item, payload)


def safe_score(item, reply):
    """score() that never raises, so a scorer bug cannot lose a long run."""
    try:
        return score(item, reply)
    except Exception as e:  # noqa: BLE001
        return False, "scorer_error", f"{type(e).__name__}: {e}"

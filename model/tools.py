#!/usr/bin/env python3
"""Deterministic business tools for Aidal. The model emits one-line JSON
tool calls; this code validates and executes them. Exact arithmetic never
depends on the language model.

A call must be exactly {"tool": name, "args": {...}} with exactly the
argument names in SCHEMAS. Anything else raises ValueError: missing or extra
keys, aliases, booleans or strings for numbers, fractions for counts, a VAT
rate given as a percentage, division by zero. Nothing is defaulted or repaired.
"""
import json
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_UP

SCHEMAS = {
    "calculate": ("a", "b", "op"),
    "quote_total": ("parts", "labour_hours", "labour_rate", "vat_rate"),
    "gross_profit": ("price", "cost"),
    "order_needed": ("need", "have"),
    "jobs_capacity": ("workers", "hours_each", "job_hours"),
}
TOOLS = set(SCHEMAS)
RESULT_KEY = {"quote_total": "total"}


def _num(x, minimum=None, positive=False):
    if not isinstance(x, (int, float)) or isinstance(x, bool):
        raise ValueError(f"expected a number, got {x!r}")
    d = Decimal(str(x))
    if not d.is_finite():
        raise ValueError("expected a finite number")
    if minimum is not None and d < minimum:
        raise ValueError(f"expected at least {minimum}, got {x!r}")
    if positive and d <= 0:
        raise ValueError(f"expected a positive number, got {x!r}")
    return d


def _count(x):
    if not isinstance(x, int) or isinstance(x, bool) or x < 0:
        raise ValueError(f"expected a whole number of at least 0, got {x!r}")
    return x


def _fmt(d):
    return str(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def result_value(tool, result):
    """The number a tool call answers with."""
    return result[RESULT_KEY.get(tool, "result")]


def execute(call):
    """call: {"tool": name, "args": {...}}. Returns a dict or raises ValueError."""
    if not isinstance(call, dict) or set(call) != {"tool", "args"}:
        raise ValueError(f"a call needs exactly the keys tool and args: {call!r}")
    tool, args = call["tool"], call["args"]
    if tool not in SCHEMAS:
        raise ValueError(f"unknown tool: {tool!r}")
    if not isinstance(args, dict) or set(args) != set(SCHEMAS[tool]):
        raise ValueError(f"{tool} needs exactly the arguments {', '.join(SCHEMAS[tool])}")
    if tool == "calculate":
        a, b, op = _num(args["a"]), _num(args["b"]), args["op"]
        if op not in ("+", "-", "*", "/"):
            raise ValueError(f"unknown operator: {op!r}")
        if op == "/" and b == 0:
            raise ValueError("divide by zero")
        result = {"+": a + b, "-": a - b, "*": a * b, "/": a / b if op == "/" else None}[op]
        return {"result": _fmt(result) if result != result.to_integral_value() else str(int(result))}
    if tool == "quote_total":
        if not isinstance(args["parts"], list) or not args["parts"]:
            raise ValueError("parts must be a non-empty list of prices")
        parts = sum(_num(p, minimum=0) for p in args["parts"])
        labour = _num(args["labour_hours"], minimum=0) * _num(args["labour_rate"], minimum=0)
        vat = _num(args["vat_rate"], minimum=0)
        if vat >= 1:
            raise ValueError("vat_rate is a fraction, for example 0.18 for 18%")
        subtotal = parts + labour
        total = subtotal * (1 + vat)
        return {"parts": _fmt(parts), "labour": _fmt(labour),
                "subtotal": _fmt(subtotal), "total": _fmt(total)}
    if tool == "gross_profit":
        return {"result": _fmt(_num(args["price"]) - _num(args["cost"]))}
    if tool == "order_needed":
        return {"result": str(max(0, _count(args["need"]) - _count(args["have"])))}
    workers = _count(args["workers"])
    per_worker = (_num(args["hours_each"], minimum=0) / _num(args["job_hours"], positive=True)
                  ).to_integral_value(rounding=ROUND_FLOOR)
    return {"result": str(workers * int(per_worker))}


def parse_and_execute(text):
    """Parse model output as one JSON tool call and execute it."""
    call = json.loads(text.strip())
    return execute(call)


if __name__ == "__main__":
    import sys
    print(json.dumps(parse_and_execute(sys.argv[1])))

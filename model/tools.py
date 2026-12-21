#!/usr/bin/env python3
"""Deterministic business tools for Aidal. The model emits one-line JSON
tool calls; this code validates and executes them. Exact arithmetic never
depends on the language model."""
import json
from decimal import Decimal, ROUND_HALF_UP

TOOLS = {"calculate", "quote_total", "gross_profit", "order_needed"}


def _num(x):
    if not isinstance(x, (int, float)) or isinstance(x, bool):
        raise ValueError("expected number")
    return Decimal(str(x))


def _fmt(d):
    return str(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def execute(call):
    """call: dict with tool/args. Returns dict result or raises ValueError."""
    if not isinstance(call, dict) or call.get("tool") not in TOOLS:
        raise ValueError(f"unknown tool: {call!r}")
    args = call.get("args") or {}
    tool = call["tool"]
    if tool == "calculate":
        a, b, op = _num(args["a"]), _num(args["b"]), args["op"]
        result = {"+": a + b, "-": a - b, "*": a * b,
                  "/": (a / b if b else (_ for _ in ()).throw(ValueError("divide by zero")))}[op]
        return {"result": _fmt(result) if result != result.to_integral_value() else str(int(result))}
    if tool == "quote_total":
        parts = sum(_num(p) for p in args["parts"])
        labour = _num(args["labour_hours"]) * _num(args["labour_rate"])
        subtotal = parts + labour
        total = subtotal * (1 + _num(args.get("vat_rate", 0.18)))
        return {"parts": _fmt(parts), "labour": _fmt(labour),
                "subtotal": _fmt(subtotal), "total": _fmt(total)}
    if tool == "gross_profit":
        return {"result": _fmt(_num(args["price"]) - _num(args["cost"]))}
    if tool == "order_needed":
        return {"result": str(max(0, int(args["need"]) - int(args["have"])))}
    raise ValueError(tool)


def parse_and_execute(text):
    """Parse model output as one JSON tool call and execute it."""
    call = json.loads(text.strip())
    return execute(call)


if __name__ == "__main__":
    import sys
    print(json.dumps(parse_and_execute(sys.argv[1])))

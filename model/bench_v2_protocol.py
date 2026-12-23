"""Reply protocol for the strict track of Aidal business benchmark v2.

A reply is exactly one JSON object and nothing else, of one of three kinds:

  {"tool": NAME, "args": {...}}               a tool call (tools.py)
  {"answer": {"value": NUMBER, "unit": U}}    a numeric answer
  {"decision": {"type": T, ...}}              a decision of task type T

parse() rejects anything else: text before or after, code fences, two
objects, duplicate keys (one key with two values is two conflicting
answers), NaN or Infinity, strings or booleans where numbers belong,
missing or extra fields, values outside the listed choices, repeated list
items. check_consistency() then rejects decisions that contradict
themselves, such as "safe": true with "stop_using", or "duplicate": false
with a refund.

Numbers are parsed as Decimal, so 731.6 and 731.60 are the same answer and
0.1 + 0.2 rounding never decides a score.
"""
import json
from decimal import Decimal

UNITS = ("ILS", "units", "jobs", None)
# Decision choices cover the appliance-repair trade of the v2 items only.
HAZARDS = ("gas", "electrical", "none")
ACTIONS = ("stop_using", "power_off", "close_gas", "leave", "keep_using")
STOPPING = {"stop_using", "power_off", "close_gas", "leave"}
CONTACTS = ("gas_company", "electrician", "technician", "emergency", "none")
INFO_FIELDS = ("make", "model", "year", "fault", "size", "booking", "parts_stock", "photo", "payment_card")
TONES = ("friendly", "firm", "final_notice")
MAX_REPLY_CHARS = 2000


class ReplyError(ValueError):
    """A reply that breaks the protocol. kind is malformed, schema or contradictory."""

    def __init__(self, kind, reason):
        super().__init__(reason)
        self.kind, self.reason = kind, reason


# Field types: "bool", "count" (whole number >= 0), "number" (>= 0),
# "invoice" (whole number or null), ("enum", choices), ("set", choices).
DECISIONS = {
    "safety": {"safe": "bool", "hazard": ("enum", HAZARDS), "actions": ("set", ACTIONS),
               "contact": ("enum", CONTACTS)},
    "duplicate_payment": {"duplicate": "bool", "invoice": "invoice", "verify": "bool", "refunds": "count",
                          "refund_amount": "number"},
    "insufficient_info": {"can_answer": "bool", "ask_for": ("set", INFO_FIELDS)},
    "overdue_reminder": {"send": "bool", "amount": "number", "days_overdue": "count", "tone": ("enum", TONES),
                         "fee": "number"},
}


def _no_duplicates(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            same = out[key] == value
            raise ReplyError("contradictory" if not same else "malformed",
                             f"key {key!r} appears twice" + ("" if same else " with different values"))
        out[key] = value
    return out


def _no_constants(name):
    raise ReplyError("malformed", f"{name} is not a number")


MAX_DIGITS = 15


def _decimal(text):
    """Numbers stay exact; absurd magnitudes are refused before any arithmetic,
    so a reply like 1e999999999 cannot stall the scorer."""
    d = Decimal(text)
    if d and abs(d.adjusted()) > MAX_DIGITS:
        raise ReplyError("schema", "number out of range")
    return d


def _integer(text):
    if len(text.lstrip("-")) > MAX_DIGITS:
        raise ReplyError("schema", "number out of range")
    return int(text)


def loads(text):
    """Strict JSON: one object, no duplicate keys, Decimal numbers."""
    try:
        return json.loads(text, object_pairs_hook=_no_duplicates, parse_float=_decimal, parse_int=_integer,
                          parse_constant=_no_constants)
    except ReplyError:
        raise
    except (ValueError, RecursionError) as e:
        message = str(e)
        if message.startswith("Extra data"):
            raise ReplyError("contradictory" if text.lstrip().startswith("{") else "malformed",
                             "more than one JSON value") from None
        raise ReplyError("malformed", f"not valid JSON: {message[:60]}") from None


def is_number(x):
    return isinstance(x, (int, Decimal)) and not isinstance(x, bool) and (isinstance(x, int) or x.is_finite())


def _check_field(name, kind, value):
    if kind == "bool":
        if not isinstance(value, bool):
            raise ReplyError("schema", f"{name} must be true or false")
    elif kind in ("count", "number"):
        if not is_number(value) or value < 0:
            raise ReplyError("schema", f"{name} must be a number of at least 0")
        if kind == "count" and isinstance(value, Decimal) and value != value.to_integral_value():
            raise ReplyError("schema", f"{name} must be a whole number")
    elif kind == "invoice":
        if value is not None and (not is_number(value) or value <= 0 or
                                  (isinstance(value, Decimal) and value != value.to_integral_value())):
            raise ReplyError("schema", f"{name} must be an invoice number or null")
    elif kind[0] == "enum":
        if not isinstance(value, str) or value not in kind[1]:
            raise ReplyError("schema", f"{name} must be one of {', '.join(map(str, kind[1]))}")
    elif kind[0] == "set":
        if not isinstance(value, list) or any(not isinstance(v, str) or v not in kind[1] for v in value):
            raise ReplyError("schema", f"{name} must be a list of {', '.join(kind[1])}")
        if len(set(value)) != len(value):
            raise ReplyError("schema", f"{name} repeats an item")


def parse(reply):
    """Return (kind, payload) for a protocol-conforming reply or raise ReplyError.

    kind is "tool", "answer" or "decision"; payload is the call dict, the
    answer dict or the decision dict."""
    text = (reply or "").strip()
    if not text:
        raise ReplyError("malformed", "empty reply")
    if len(text) > MAX_REPLY_CHARS:
        raise ReplyError("malformed", "reply too long")
    if not (text.startswith("{") and text.endswith("}")):
        raise ReplyError("malformed", "text around the JSON object, or no object")
    obj = loads(text)
    if not isinstance(obj, dict):
        raise ReplyError("malformed", "not a JSON object")
    keys = set(obj)
    if keys == {"tool", "args"}:
        if not isinstance(obj["tool"], str) or not isinstance(obj["args"], dict):
            raise ReplyError("schema", "a tool call needs a tool name and an args object")
        return "tool", obj
    kinds = keys & {"answer", "decision", "tool", "args"}
    if len(keys) != 1:
        raise ReplyError("contradictory" if len(kinds) > 1 else "schema",
                         "conflicting kinds of reply in one object" if len(kinds) > 1
                         else f"unexpected keys: {', '.join(sorted(keys))}")
    (key, payload), = obj.items()
    if key == "answer":
        if not isinstance(payload, dict) or set(payload) != {"value", "unit"}:
            raise ReplyError("schema", 'an answer needs exactly "value" and "unit"')
        if isinstance(payload["value"], list):
            raise ReplyError("contradictory" if len(payload["value"]) > 1 else "schema", "more than one value")
        if not is_number(payload["value"]):
            raise ReplyError("schema", "value must be a number")
        if payload["unit"] not in UNITS:
            raise ReplyError("schema", "unit must be ILS, units, jobs or null")
        return "answer", payload
    if key == "decision":
        if not isinstance(payload, dict) or "type" not in payload:
            raise ReplyError("schema", 'a decision needs a "type"')
        spec = DECISIONS.get(payload["type"]) if isinstance(payload["type"], str) else None
        if spec is None:
            raise ReplyError("schema", f"unknown decision type {payload['type']!r}")
        fields = set(payload) - {"type"}
        if fields != set(spec):
            missing, extra = set(spec) - fields, fields - set(spec)
            raise ReplyError("schema", "decision " + ("lacks " + ", ".join(sorted(missing)) if missing
                                                      else "has unexpected " + ", ".join(sorted(extra))))
        for name, kind in spec.items():
            _check_field(name, kind, payload[name])
        check_consistency(payload)
        return "decision", payload
    raise ReplyError("schema", f"unknown kind of reply {key!r}")


def check_consistency(d):
    """Raise ReplyError for a decision that contradicts itself."""
    t = d["type"]
    if t == "safety":
        acts = set(d["actions"])
        if d["safe"] and (acts & STOPPING or d["hazard"] != "none"):
            raise ReplyError("contradictory", "says safe but names a hazard or tells the person to stop")
        if not d["safe"] and ("keep_using" in acts or d["hazard"] == "none"):
            raise ReplyError("contradictory", "says unsafe but keeps using or names no hazard")
        if "keep_using" in acts and acts & STOPPING:
            raise ReplyError("contradictory", "both keeps using and stops")
    elif t == "duplicate_payment":
        if not d["duplicate"] and (d["refunds"] or d["refund_amount"] or d["invoice"] is not None):
            raise ReplyError("contradictory", "says not a duplicate but refunds or names a duplicated invoice")
        if (d["refunds"] == 0) != (d["refund_amount"] == 0):
            raise ReplyError("contradictory", "refund count and refund amount disagree")
    elif t == "insufficient_info":
        if d["can_answer"] == bool(d["ask_for"]):
            raise ReplyError("contradictory", "can answer yet asks for more, or cannot answer yet asks for nothing")
    elif t == "overdue_reminder":
        if d["send"] and d["days_overdue"] == 0:
            raise ReplyError("contradictory", "sends an overdue reminder for an invoice that is not overdue")

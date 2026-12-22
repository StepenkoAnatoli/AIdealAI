"""Exact equivalence checks for benchmark v3 tool calls.

A numeric v3 item describes its task as a small computation: base facts
(numbers stated in the question), named intermediate quantities, and the gold
answer, each an expression over the facts. A tool call is a correct method if,
reading each number in the call as one of the task's quantities, the call
computes the same function of the facts as the gold answer.

"Same function" is tested exactly, not approximately: both are evaluated with
Fractions at the true facts and at SAMPLES random points near them (Schwartz-
Zippel style identity testing). Two rules keep this strict:

- floor() is replaced at the random points by a random whole-number function
  of its exact argument (floor of a whole number is that number). Two floors
  agree only if their arguments are the same function, so workers *
  floor(shift / job) never passes for workers * floor((shift - break) / job),
  even when both give the same number for this question; floor(per) still
  equals per.
- Random points respect the item's region (constraints such as need > have),
  so max(0, need - have) and need - have count as the same where the question
  says need > have. Where the answer is clamped at 0 (more in stock than
  needed), every nearby point is 0 too, so the call must also clamp, and clamp
  the same quantity: order_needed(need, have) passes, order_needed(need, 60)
  and have - have do not.
- No two numbers in a call may be the same function (a - a, need = have).

A number in the call may stand for (its "readings"):
- a stated fact, or a named natural intermediate result of the question type
  (each item lists them in math.quantities: the shortfall before stock set
  aside, the payment before VAT, the subtotal before a call-out fee...), or a
  constant used in such tasks (18, 0.18, 1.18, 100, 118, 60);
- one of those multiplied or divided by a constant that fits what it is
  (SCALINGS): money by the VAT factors, 100 or 118; minutes by 60; a
  percentage by 100; hours by 60 (to minutes); never a count. So subtotal * 118 or price / 1.18,
  but not workers / 18 or hours * 1.18.
The answer itself, or a quantity that is the same function as the answer, is
never a reading: a call must compute the answer, not carry it (10 * 118 where
10 is "each payment / 118"). Tool arguments take only readings of their kind
(TOOL_KINDS): labour_hours takes hours, need and have take counts, workers
takes people (technicians or teams), never a number of jobs.
Nothing else. Free combinations of two quantities are not readings: they let
contrived pieces cancel (need - reserved with available - reserved), as the
blind adversarial review showed. A number that equals a quantity or a constant
is read as that quantity or constant only (the natural reading first). That covers forms such as subtotal * 118 / 100 or
parts * 1.18 + labour * 1.18, and nothing that uses a number the task does not
contain. bench_v3_labels uses the same readings. Standard library only.
"""
import ast
import hashlib
import itertools
import random
from fractions import Fraction

SAMPLES = 8
CONSTANTS = ("18", "0.18", "1.18", "100", "118", "60")
# (kind, operator) -> constants that may scale a quantity of that kind, and the kind of the result
SCALINGS = {("money", "*"): ("1.18", "0.18", "118", "100", "18"), ("money", "/"): ("1.18", "118", "100"),
            ("rate", "*"): ("1.18", "0.18", "118", "100", "18"), ("rate", "/"): ("1.18", "118", "100"),
            ("minutes", "/"): ("60",), ("hours", "*"): ("60",), ("percent", "/"): ("100",)}
SCALED_KIND = {("money", "*"): "money", ("money", "/"): "money", ("rate", "*"): "rate", ("rate", "/"): "rate",
               ("minutes", "/"): "hours", ("hours", "*"): "minutes", ("percent", "/"): "factor"}
CONSTANT_KIND = {"0.18": "factor", "1.18": "factor"}  # the others are plain numbers
COUNT_KINDS = {"count", "people", "jobs"}  # whole numbers: units of stock, technicians or teams, jobs
TOOL_KINDS = {"quote_total": {"parts": {"money"}, "labour_hours": {"hours"}, "labour_rate": {"rate"},
                              "vat_rate": {"factor"}},
              "gross_profit": {"price": {"money"}, "cost": {"money"}},
              "order_needed": {"need": {"count"}, "have": {"count"}},
              "jobs_capacity": {"workers": {"people"}, "hours_each": {"hours", "minutes"},
                                "job_hours": {"hours", "minutes"}}}  # both in hours or both in minutes
_OPS = ("+", "-", "*", "/")


def frac(x):
    """Exact Fraction from a number or a decimal string."""
    if isinstance(x, Fraction):
        return x
    if isinstance(x, bool):
        raise TypeError("a boolean is not a number")
    return Fraction(str(x))


def _oracle(seed, x):
    """A random whole number standing in for floor(x) at random points."""
    h = hashlib.sha256(f"{seed}|{x.numerator}/{x.denominator}".encode()).hexdigest()
    return Fraction(10**6 + int(h[:12], 16) % 10**9)


def _floor(x, seed):
    if x is None:
        return None
    if seed is None or x.denominator == 1:
        return Fraction(x.numerator // x.denominator)
    return _oracle(seed, x)


def _apply(op, a, b):
    if a is None or b is None:
        return None
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    return None if b == 0 else a / b


def evaluate(expr, env, seed=None):
    """Value of an expression string over env (name -> Fraction).

    seed None: real floor. Otherwise floor is the random function for that seed.
    Grammar: numbers, names, + - * /, unary -, floor(x), max(a, b)."""
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            return frac(repr(n.value))
        if isinstance(n, ast.Name):
            return env[n.id]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            v = ev(n.operand)
            return None if v is None else -v
        if isinstance(n, ast.BinOp):
            op = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/"}[type(n.op)]
            return _apply(op, ev(n.left), ev(n.right))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and not n.keywords:
            args = [ev(a) for a in n.args]
            if n.func.id == "floor" and len(args) == 1:
                return _floor(args[0], seed)
            if n.func.id == "max" and len(args) == 2:
                return None if None in args else max(args)
        raise ValueError(f"unsupported expression: {ast.dump(n)}")
    return ev(ast.parse(expr, mode="eval"))


def _points(item):
    """The true facts, then SAMPLES random points in the item's region."""
    base = {k: frac(v) for k, v in item["math"]["facts"].items()}
    rng = random.Random(item["id"])
    points, tries = [(base, None)], 0
    while len(points) < SAMPLES + 1:
        tries += 1
        if tries > 5000:
            raise RuntimeError(f"{item['id']}: cannot sample its region")
        den = rng.choice((7, 11, 13, 17, 19, 23))
        kinds = item["math"].get("kinds", {})
        env = {k: (Fraction(rng.randint(max(1, int(v / 2)), int(v * 3 / 2) + 1)) if kinds.get(k) in COUNT_KINDS
                   else Fraction(rng.randint(int(v * den / 2), int(v * den * 3 / 2) + 1), den)) if v > 0 else v
               for k, v in base.items()}  # counts stay whole numbers, so floor(count) = count
        seed = f"{item['id']}#{len(points)}"
        if all((evaluate(c, _with_quantities(item, env, seed), seed) or 0) > 0 for c in item["math"]["region"]):
            points.append((env, seed))
    return points


def _with_quantities(item, env, seed):
    env = dict(env)
    for name, expr in item["math"]["quantities"]:  # in order: later ones may use earlier ones
        env[name] = evaluate(expr, env, seed)
    return env


def combinations(atoms, consts, kinds):
    """(quantity, operator, constant) for the scalings that fit each quantity's kind."""
    for (x, vx), (c, vc) in itertools.product(atoms.items(), consts.items()):
        for op in ("*", "/"):
            if c in SCALINGS.get((kinds[x], op), ()):
                yield (x, vx), op, (c, vc)


class Task:
    """An item's quantities evaluated at the true facts and the random points."""

    def __init__(self, item):
        self.item = item
        pts = _points(item)
        envs = [_with_quantities(item, env, seed) for env, seed in pts]
        self.seeds = [seed for _, seed in pts]
        self.gold = tuple(evaluate(item["math"]["gold"], e, s) for e, s in zip(envs, self.seeds))
        gold = item["math"]["gold"].replace(" ", "")
        # max(0, x) at the top: where it clamps, the call must clamp the same x
        self.clamp = tuple(evaluate(gold[6:-1], e, s) for e, s in zip(envs, self.seeds)) \
            if gold.startswith("max(0,") and gold.endswith(")") else None
        names = list(item["math"]["facts"]) + [name for name, _ in item["math"]["quantities"]]
        atoms = {n: tuple(e[n] for e in envs) for n in names}
        atoms = {n: v for n, v in atoms.items() if v != self.gold}  # the answer is never a reading
        kinds = item["math"]["kinds"]
        self.kind = {**{n: kinds[n] for n in atoms}, **{c: CONSTANT_KIND.get(c, "number") for c in CONSTANTS}}
        consts = {c: tuple(frac(c) for _ in envs) for c in CONSTANTS}
        self.atomic, self.derived = {}, {}  # true value -> list of (description, vector)

        def add(table, desc, vec):
            if vec[0] is not None:
                table.setdefault(vec[0], []).append((desc, vec))
        for n, v in itertools.chain(atoms.items(), consts.items()):
            add(self.atomic, n, v)
        for (x, vx), op, (c, vc) in combinations(atoms, consts, kinds):
            desc = f"({x} {op} {c})"
            self.kind[desc] = SCALED_KIND[(kinds[x], op)]
            add(self.derived, desc, tuple(_apply(op, a, b) for a, b in zip(vx, vc)))

    def readings(self, value):
        """The task quantities a number in a call can stand for: itself if it is a
        quantity or a constant, otherwise one operation between them."""
        v = frac(value)
        return self.atomic.get(v) or self.derived.get(v, [])

    def explains(self, tool, args):
        """A reading of the call's numbers under which it computes the gold
        function, or None."""
        names = TOOL_ARGS[tool]
        want = TOOL_KINDS.get(tool, {})
        options = []

        def typed(name, readings):
            return [r for r in readings if name not in want or self.kind[r[0]] in want[name]]
        for name in names:
            v = args[name]
            if isinstance(v, list):  # quote_total parts: one reading per price, summed
                per = [typed(name, self.readings(p)) for p in v]
                options.append([("+".join(d for d, _ in combo),
                                 tuple(sum(xs) if None not in xs else None
                                       for xs in zip(*(vec for _, vec in combo))))
                                for combo in itertools.product(*per)])
            elif name == "op":
                options.append([(v, v)])
            else:
                options.append(typed(name, self.readings(v)))
        for combo in itertools.product(*options):
            vecs = [vec for n, (_, vec) in zip(names, combo) if n != "op"]
            if len(set(vecs)) != len(vecs):  # two numbers that are the same function
                continue
            args = dict(zip(names, (vec for _, vec in combo)))
            out = TOOL_FUNCTIONS[tool](args, self.seeds)
            if out != self.gold:
                continue
            if self.clamp is not None and any(c is None or c <= 0 for c in self.clamp):
                if tool != "order_needed":
                    continue
                arg = _vec(lambda n, h: n - h, args["need"], args["have"])
                if any(c is not None and c <= 0 and a != c for a, c in zip(arg, self.clamp)):
                    continue
            return {n: d for n, (d, _) in zip(names, combo)}
        return None


def _vec(f, *vs):
    return tuple(None if None in xs else f(*xs) for xs in zip(*vs))


def _calculate(a, seeds):
    op = a["op"]
    return tuple(_apply(op, x, y) for x, y in zip(a["a"], a["b"])) if op in _OPS else None


TOOL_ARGS = {
    "calculate": ("a", "b", "op"),
    "quote_total": ("parts", "labour_hours", "labour_rate", "vat_rate"),
    "gross_profit": ("price", "cost"),
    "order_needed": ("need", "have"),
    "jobs_capacity": ("workers", "hours_each", "job_hours"),
}
# Each tool as a function of task quantities, matching tools.py exactly.
TOOL_FUNCTIONS = {
    "calculate": _calculate,
    "quote_total": lambda a, s: _vec(lambda p, h, r, v: (p + h * r) * (1 + v),
                                     a["parts"], a["labour_hours"], a["labour_rate"], a["vat_rate"]),
    "gross_profit": lambda a, s: _vec(lambda p, c: p - c, a["price"], a["cost"]),
    "order_needed": lambda a, s: _vec(lambda n, h: max(Fraction(0), n - h), a["need"], a["have"]),
    "jobs_capacity": lambda a, s: tuple(None if None in (w, h, j) or j == 0 else w * _floor(h / j, seed)
                                        for w, h, j, seed in zip(a["workers"], a["hours_each"],
                                                                 a["job_hours"], s)),
}

"""The spend check every Modal training launcher runs before and after its confirmation prompt.

The SDK summary does not expose the dashboard spend limit or grant, so this checks what it can:
nothing billed, and a metered cost that is a real number within the $30 grant less an $8 margin.
NaN and negative values fail. Standard library only.
"""
import math


def check_usage(summary):
    billed, metered = summary.billed_cost, summary.metered_cost
    if not (isinstance(billed, (int, float)) and isinstance(metered, (int, float))
            and math.isfinite(billed) and math.isfinite(metered) and billed == 0 and 0 <= metered <= 22):
        raise SystemExit("Stop: expected zero billed and at least $8 of a $30 grant unused.")

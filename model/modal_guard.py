"""The spend check every Modal training launcher runs before and after its confirmation prompt.

It cannot prove that a run costs nothing. The SDK summary shows what has been billed and metered,
but not the dashboard spend limit or the grant, and only those stop a charge. So the guard fails
closed: it refuses unless the owner has checked the dashboard today (spend limit $0, at least $8 of
the $30 grant left) and recorded that by setting AIDAL_MODAL_DASHBOARD_CHECKED to today's UTC date
(YYYY-MM-DD). That is the owner's statement, not a check by this code. It also needs nothing billed
and a metered cost that is a finite number (modal 1.7.1 reports Decimal) within the grant less an $8 margin; NaN and negative
values fail. Training is stopped by POLICY.md: run a launcher only with the owner's approval.
Standard library only.
"""
import datetime
import os
from decimal import Decimal


def _today():
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()


def check_usage(summary):
    if os.environ.get("AIDAL_MODAL_DASHBOARD_CHECKED") != _today():
        raise SystemExit("Stop: the Modal SDK cannot show the spend limit or the grant. Check both on the Modal "
                         "dashboard (spend limit $0, at least $8 of the $30 grant left), then set "
                         f"AIDAL_MODAL_DASHBOARD_CHECKED={_today()} and run again.")
    billed, metered = _cost(summary.billed_cost), _cost(summary.metered_cost)
    if billed is None or metered is None or billed != 0 or not 0 <= metered <= 22:
        raise SystemExit("Stop: expected zero billed and at least $8 of a $30 grant unused.")


def _cost(value):
    """A finite cost as a Decimal, or None. modal 1.7.1 reports Decimal; int and float are accepted
    too. type(), not isinstance, so True and False are refused (bool is an int to isinstance)."""
    if type(value) not in (int, float, Decimal):
        return None
    d = value if type(value) is Decimal else Decimal(str(value))
    return d if d.is_finite() else None

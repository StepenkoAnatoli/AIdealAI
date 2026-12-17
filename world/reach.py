"""Compare hunger warnings when some economies have no recent hunger history."""
from dataclasses import dataclass
import json
from math import ceil

import numpy as np

import context_data
import hunger
import replay
from forecast import ROOT, load

# Each fixed reserve keeps the original ranking for places with hunger history.
NAMES = ("Original", "10% reserve", "20% reserve", "Services", "Pressure rule",
         "Regression", "Trees + regression", "Pooled regressions", "Pooled trees + regression")
BUDGETS = (.2, .1, .3)
THRESHOLDS = (1, .5, 2)


def features(h, history):
    """Include persistent price and income stress alongside this year's signals."""
    with np.errstate(invalid="ignore", divide="ignore"):
        persistence = np.column_stack((
            np.arcsinh((h[:, :, 1].mean(axis=1) - 4) / 8),
            np.arcsinh(-h[:, :, 2].mean(axis=1) / 4),
        ))
    x = np.column_stack((hunger.stress(h), np.clip(persistence, -3, 3)))
    if not history:
        return x
    food = h[:, :, 0]
    changes = np.arcsinh(np.diff(food, axis=1) / 2)
    return np.column_stack((x, np.log1p(food[:, -1] / 5), changes,
                            np.abs(changes).mean(axis=1)))


def design(x):
    return np.column_stack((np.nan_to_num(x), np.isnan(x), np.ones(len(x))))


def services(h):
    """Separate the most recent coverage gap from the direction of change."""
    other = h[:, :, 8:]
    return design(np.column_stack((features(h[:, :, :8], False),
                                   np.arcsinh((100 - other[:, -1]) / 10),
                                   np.arcsinh((other[:, 0] - other[:, -1]) / 5))))


def predict(x, labels, test):
    """Both predictors target the same event on the same training population."""
    if not len(test):
        return np.empty((2, 0))
    if not labels.any() or labels.all():
        return np.full((2, len(test)), (labels.sum() + .5) / (len(labels) + 1))
    logits = design(test) @ replay.fit(design(x), labels)
    linear = 1 / (1 + np.exp(-np.clip(logits, -30, 30)))
    from sklearn.ensemble import HistGradientBoostingClassifier
    from threadpoolctl import threadpool_limits
    trees = HistGradientBoostingClassifier(max_iter=80, max_leaf_nodes=5, learning_rate=.05,
                                           min_samples_leaf=30, l2_regularization=2,
                                           early_stopping=False, random_state=317)
    with threadpool_limits(limits=1):
        tree = trees.fit(x, labels).predict_proba(test)[:, 1]
    return np.stack((linear, .5 * (linear + tree)))


@dataclass(frozen=True)
class Rankings:
    ids: np.ndarray
    extra: np.ndarray
    original: np.ndarray
    separate: np.ndarray
    pooled: np.ndarray


def rankings(food, context, year, threshold):
    """Keep evaluation data out. Each call receives exactly one archived release."""
    ids, current, past, change, _, _ = hunger.inputs(food, context, year, include_services=True)
    now, train = current[:, :, :8], past[:, :, :8]
    ref_ids, ref, _ = hunger.scores(food, context, year, threshold)
    np.testing.assert_array_equal(ids, ref_ids)
    signals = hunger.stress(now)
    extra = np.setdiff1d(np.flatnonzero(np.isfinite(signals).sum(axis=1) >= 3), ids)
    labels = change >= threshold - 1e-8
    # Reproduce the previous flat reserve policy using its original seven inputs.
    gap = design(signals[extra]) @ replay.fit(design(hunger.stress(train)), labels)
    main = predict(features(train, True), labels, features(now[ids], True))
    fallback = predict(features(train, False), labels, features(now[extra], False))
    service = services(current[extra]) @ replay.fit(services(past), labels)
    raw = np.nan_to_num(signals[extra])
    pressure = (raw[:, 0] + raw[:, 1])/2 + (raw[:, 2] + raw[:, 3])/2 + raw[:, 4:].sum(axis=1)
    return Rankings(ids, extra, ref[5], np.vstack((gap, service, pressure, fallback)),
                    np.column_stack((main, fallback)))


def assignments(ranks, size, budget):
    ids, extra = ranks.ids, ranks.extra
    slots = ceil(len(ids) * budget - 1e-10)
    w = np.zeros((len(NAMES), size))
    for rows, fraction in ((slice(0, 1), 0), (slice(1, 2), .1), (slice(2, 7), .2)):
        reserve = min(int(slots * fraction), len(extra))
        w[rows, ids] = replay.allocate(ranks.original[None, :], (slots - reserve) / len(ids))
        if reserve:
            scores = ranks.separate if fraction == .2 else ranks.separate[:1]
            w[rows, extra] = replay.allocate(scores, reserve / len(extra))
    eligible = np.concatenate((ids, extra))
    w[7:, eligible] = replay.allocate(ranks.pooled, slots / len(eligible))
    np.testing.assert_allclose(w.sum(axis=1), slots)
    return w


def compare(flags, actual, threshold):
    """Hold every decision fixed. Unknown shared flags cancel in the paired bounds."""
    positive = actual >= threshold - 1e-8
    missing = ~np.isfinite(actual)
    diff = flags - flags[0]
    gain = np.maximum(diff, 0) @ positive
    loss = np.maximum(-diff, 0) @ positive
    return np.column_stack((flags @ positive, flags @ missing, gain, loss,
                            gain - loss + np.minimum(diff, 0) @ missing,
                            gain - loss + np.maximum(diff, 0) @ missing))


def summarize(records, budget, threshold):
    totals = np.zeros((len(NAMES), 8))
    slots = events = outside = unreachable = count = seen = 0
    annual = []
    for year, ranks, actual in records:
        w = assignments(ranks, len(actual), budget)
        positive = actual >= threshold - 1e-8
        extra = ranks.extra
        count += len(extra)
        seen += int(np.isfinite(actual[extra]).sum())
        hit = int(positive.sum())
        excluded = hit - int(positive[ranks.ids].sum())
        events += hit
        outside += excluded
        unreachable += excluded - int(positive[extra].sum())
        slots += round(w[0].sum())
        stats = compare(w, actual, threshold)
        totals += np.column_stack((stats, w[:, extra].sum(axis=1), w[:, extra] @ positive[extra]))
        annual.append(dict(year=year, flags=round(w[0].sum()), events=hit, outside=excluded,
                           caught=stats[:, 0].round(3).tolist(), unknown=stats[:, 1].round(3).tolist()))
    methods = []
    for name, row in zip(NAMES, totals):
        hits, unknown, gained, lost, low, high, moved, additional = row
        methods.append(dict(name=name, caught=replay.rounded(hits), unknown=replay.rounded(unknown),
                            false=replay.rounded(slots - hits - unknown), gained=replay.rounded(gained),
                            lost=replay.rounded(lost), bounds=[replay.rounded(low), replay.rounded(high)],
                            moved=replay.rounded(moved), additional=replay.rounded(additional)))
    return dict(budget=budget, threshold=threshold, flags=slots, events=events, outside=outside,
                unreachable=unreachable, extraRecords=count, extraObserved=seen, methods=methods, years=annual)


def evaluate(saved, names, years, release, threshold):
    records = []
    for year in years:
        ranks = rankings(saved[year-1], context_data.read(year-1, names), year, threshold)
        actual = replay.outcome(saved[release], year, 0)
        records.append((year, ranks, actual))
    return [summarize(records, b, threshold) for b in BUDGETS]


def run():
    names, _ = load()
    saved = replay.releases()
    early = evaluate(saved, names, range(2016, 2019), 2020, 1)[0]
    later = [scenario for t in THRESHOLDS
             for scenario in evaluate(saved, names, hunger.LATE, 2026, t)]
    return dict(early=early, later=later)


if __name__ == "__main__":
    result = run()
    for s in result["later"]:
        print(s["threshold"], s["budget"], [m["caught"] for m in s["methods"]])
    (ROOT / "reach.json").write_text(json.dumps(result, allow_nan=False, indent=1)+"\n",
                                     encoding="utf-8")

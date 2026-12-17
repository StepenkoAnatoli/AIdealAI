"""Recreate end-of-year review decisions using archived data only. Run from any cwd."""
import csv
import gzip
import json
from math import ceil

import numpy as np

from extract import CODES, YEARS
from forecast import ROOT, load

NAMES = ["Food", "DPT immunization", "Basic water", "Electricity"]
SIGN = np.array([1, -1, -1, -1])
METHODS = ["Model", "Last change", "Current burden", "One series", "Unseen economies", "Random"]


def archive(year, places):
    panel = np.full((len(places), len(YEARS), len(CODES)), np.nan)
    index = {code: i for i, code in enumerate(places)}
    seen = set()
    with gzip.open(ROOT / "releases" / f"{year}.csv.gz", "rt") as f:
        rows = csv.reader(f)
        if next(rows) != ["series", "id", *map(str, YEARS)]:
            raise ValueError("Bad year header")
        for code, iso, *values in rows:
            if (code, iso) in seen or len(values) != len(YEARS):
                raise ValueError("Duplicate or malformed series")
            seen.add((code, iso))
            panel[index[iso], :, CODES.index(code)] = [float(v) if v else np.nan for v in values]
    if np.any((panel < 0) | (panel > 100.001)) or np.isfinite(panel[:, year-1999:]).any():
        raise ValueError("Out-of-range or future values")
    return panel


def releases():
    places, data = load()
    saved = {year: archive(year, places) for year in range(2015, 2027)}
    # DPT replaces the sparse, definition-changing UHC index in this experiment.
    data[:, :, 1] = saved[2026][:, :, 1]
    saved[2026] = data
    return saved


def features(history):
    last = history[:, -1, :] / 50 - 1
    differences = np.diff(history, axis=1).reshape(len(history), -1)
    raw = np.column_stack((last, np.arcsinh(differences / 2)))
    return np.column_stack((np.nan_to_num(raw), np.isnan(raw), np.ones(len(history))))


def fit(x, target):
    """Penalized logistic regression with a weakly regularized intercept."""
    beta = np.zeros(x.shape[1])
    if not target.any() or target.all():
        # A one-class training set offers no evidence for within-set differences.
        # Use a smoothed constant log-odds, with equal review weights among ties.
        beta[-1] = np.log((target.sum() + .5) / ((~target).sum() + .5))
        return beta
    penalty = 4 * np.eye(len(beta))
    penalty[-1, -1] = .01
    for _ in range(15):
        prob = 1 / (1 + np.exp(-np.clip(x @ beta, -30, 30)))
        grad = x.T @ (prob - target) + penalty @ beta
        hessian = (x.T * (prob * (1-prob))) @ x + penalty
        step = np.linalg.solve(hessian, grad)
        beta -= step
        if np.max(np.abs(step)) < 1e-8:
            break
    return beta


def rank(panel, target, k, threshold=1):
    """Use a single historical release. Never take later outcomes as input."""
    current = panel[:, :target-2000, :]
    # Match the lags of EACH indicator when constructing historical training examples.
    latest = []
    for j in range(4):
        years = np.flatnonzero(np.isfinite(current[:, :, j]).sum(axis=0) >= 100)
        latest.append(int(years[-1]) if len(years) else -1)

    def window(shift):
        hist = np.full((len(panel), 4, 4), np.nan)
        for j, end in enumerate(latest):
            if end - shift >= 3:
                hist[:, :, j] = current[:, end-shift-3:end-shift+1, j]
        return hist

    def usable(hist):
        return np.isfinite(hist[:, :, k]).all(axis=1)

    now = window(0)
    ids = np.flatnonzero(usable(now))
    if len(ids) < 50:
        return None
    histories, changes, groups = [], [], []
    for y in range(1, latest[k] + 1):
        hist = window(target - 2000 - y)
        change = SIGN[k] * (current[:, y, k] - current[:, y-1, k])
        ok = usable(hist) & np.isfinite(change)
        histories.append(hist[ok])
        changes.append(change[ok])
        groups.append(np.flatnonzero(ok))
    train = np.concatenate(histories)
    group = np.concatenate(groups)
    if len(train) < 100:
        return None
    labels = np.concatenate(changes) >= threshold - 1e-8
    x = features(train)
    test = features(now[ids])
    full = test @ fit(x, labels)
    single = features(now[ids, :, k:k+1]) @ fit(features(train[:, :, k:k+1]), labels)
    # Deterministic partitions independent of outcome or year.
    fold = np.random.default_rng(428).permutation(len(panel)) % 5
    unseen = np.zeros(len(ids))
    for f in range(5):
        keep = fold[group] != f
        mask = fold[ids] == f
        unseen[mask] = test[mask] @ fit(x[keep], labels[keep])
    burden = SIGN[k] * now[ids, -1, k]
    trend = burden - SIGN[k] * now[ids, -2, k]
    scores = np.stack((full, trend, burden, single, unseen, np.zeros(len(ids))))
    return ids, scores, latest[k]+2000, len(train), int(labels.sum())


def allocate(scores, budget):
    """Expected flags with uniform selection among all ties at the cutoff."""
    if not (0 < budget <= 1) or not np.isfinite(scores).all():
        raise ValueError("Invalid budget or score")
    seats = ceil(scores.shape[1] * budget - 1e-10)
    scores = np.round(scores, 9)
    cut = np.sort(scores, axis=1)[:, -seats, None]
    above, equal = scores > cut, scores == cut
    weights = above + equal * ((seats-above.sum(axis=1, keepdims=True)) /
                               equal.sum(axis=1, keepdims=True))
    if not np.allclose(weights.sum(axis=1), seats):
        raise AssertionError("Budget mismatch")
    return weights


def outcome(panel, target, k):
    y = target - 2000
    return SIGN[k] * (panel[:, y, k] - panel[:, y-1, k])


def rounded(x):
    return round(float(x), 3)


def summarize(runs, budget, threshold):
    flags, hits, unknown = (np.zeros(len(METHODS)) for _ in range(3))
    contributions = np.zeros((len(METHODS), runs[0]["size"]))
    events = excluded = observed = eligible = flipped = common = 0
    yearly = []
    for r in runs:
        ids = r["ids"]
        weights = allocate(r["scores"], budget)
        actual = r["actual"][ids]
        first = r["early"][ids]
        known = np.isfinite(actual)
        positive = actual >= threshold - 1e-8
        matched = known & np.isfinite(first)
        common += int(matched.sum())
        flipped += int((matched & ((first >= threshold - 1e-8) != positive)).sum())
        detected = weights @ positive
        contributions[:, ids] += weights * positive
        flags += weights.sum(axis=1)
        hits += detected
        unknown += weights @ ~known
        eligible += len(ids)
        observed += int(known.sum())
        events += int(positive.sum())
        excluded += int((r["actual"] >= threshold - 1e-8).sum() - positive.sum())
        yearly.append(dict(year=r["year"], available=r["cutoff"], training=r["n"],
                           trainingEvents=r["train_events"], eligible=len(ids),
                           events=int(positive.sum()), hits=rounded(detected[0]),
                           slots=round(weights[0].sum()), unknown=rounded(weights[0] @ ~known)))
    # Resample paired country contributions with fixed decisions, retaining all years.
    draws = np.random.default_rng(114).integers(runs[0]["size"], size=(2000, runs[0]["size"]))
    methods = []
    for j, name in enumerate(METHODS):
        diff = (contributions[0] - contributions[j])[draws].sum(axis=1)
        correct, assessed = hits[j], flags[j] - unknown[j]
        methods.append(dict(name=name, flagged=round(flags[j]), unknown=rounded(unknown[j]),
                            caught=rounded(correct), false=rounded(assessed-correct),
                            missed=rounded(events-correct),
                            precision=rounded(correct/assessed) if assessed else None,
                            recall=rounded(correct/events) if events else None,
                            diff95=[rounded(v) for v in np.quantile(diff, [.025,.975])]))
    return dict(events=events, eligible=eligible, observed=observed,
                eventsOutsideReview=excluded, revisedEvents=flipped,
                matchedReleases=common, methods=methods, years=yearly)


def paired_check(saved, k, runs):
    """Diagnostic only. Intersect pools for a constant denominator and budget."""
    catches, count, events, slots = np.zeros(3), 0, 0, 0
    for r in runs:
        year = r["year"]
        # Swap revised values into only previously observed cells. Preserve any
        # archived observations withdrawn in the new release.
        issue = saved[year-1]
        today = saved[2026]
        substitute = np.where(np.isfinite(issue) & np.isfinite(today), today, issue)
        variants = [(r["ids"], r["scores"]), rank(substitute, year, k), rank(today, year, k)]
        ids = r["ids"]
        for item in variants[1:]:
            ids = np.intersect1d(ids, item[0])
        ids = ids[np.isfinite(r["actual"][ids])]
        outcome_labels = r["actual"][ids] >= 1 - 1e-8
        for j, item in enumerate(variants):
            positions = np.searchsorted(item[0], ids)
            flags = allocate(item[1][0:1, positions], .2)[0]
            catches[j] += flags @ outcome_labels
        count += len(ids)
        events += int(outcome_labels.sum())
        slots += round(flags.sum())
    return dict(known=count, events=events, slots=slots,
                caught=[rounded(x) for x in catches])


def audit(saved):
    report = []
    for k, name in enumerate(NAMES):
        scenarios = []
        for threshold in (1, .5, 2):
            runs = []
            for year in range(2016, 2025):
                ranked = rank(saved[year-1], year, k, threshold)
                if ranked is None:
                    continue
                ids, scores, cutoff, n, events = ranked
                actual = outcome(saved[2026], year, k)
                # First later year-end release with broad coverage of both years.
                early = np.full(len(actual), np.nan)
                for release in range(year, 2026):
                    pair = outcome(saved[release], year, k)
                    if np.isfinite(pair).sum() >= 100:
                        early = pair
                        break
                runs.append(dict(year=year, ids=ids, scores=scores, cutoff=cutoff,
                                 actual=actual, early=early, size=len(actual), n=n, train_events=events))
            if threshold == 1:
                paired = paired_check(saved, k, runs)
            for budget in (.2, .1, .3):
                result = summarize(runs, budget, threshold)
                if threshold != 1 or budget != .2:
                    result.pop("years")
                scenarios.append(dict(threshold=threshold, budget=budget, **result))
        report.append(dict(name=name, code=CODES[k], scenarios=scenarios, paired=paired))
    return report


if __name__ == "__main__":
    results = audit(releases())
    for item in results:
        s = item["scenarios"][0]
        print(item["name"], s["events"], "deteriorations,", s["eligible"], "eligible",
              s["revisedEvents"], "changed labels out of", s["matchedReleases"])
        print(s["methods"][0], [m["caught"] for m in s["methods"]])
    (ROOT / "audit.json").write_text(json.dumps(results, allow_nan=False, indent=1)+"\n")

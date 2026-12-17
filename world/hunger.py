"""Archived hunger experiment. Ranking sees only the release before the target year."""
import argparse
from math import ceil
import json
import numpy as np

import context_data
import replay
from forecast import load, ROOT

MODELS = ["Previous model", "Highest burden", "Last change", "Pressure rule",
          "Context model", "Blended model"]
DEV = range(2016, 2021)
LATE = range(2021, 2025)


def inputs(food, context, target, *, include_services=False):
    """Anchor all training windows to the lags of the actual archived inputs."""
    t = target - 2000
    table = np.concatenate((food[:, :t, 0:1], context[:, :t]), axis=2)
    if include_services:
        # Use the same windows and row masks for the optional DPT, water and power inputs.
        table = np.concatenate((table, food[:, :t, 1:]), axis=2)
    latest = np.max(np.where(np.isfinite(table).sum(axis=0) >= 100,
                            np.arange(t)[:, None], -1), axis=0)
    # Use matching dates for the numerator and denominator.
    latest[5] = latest[6] = min(latest[5], latest[6])

    def window(y):
        out = np.full((len(table), 4, len(latest)), np.nan)
        for j, cutoff in enumerate(latest):
            end = cutoff - (t-y)
            if end >= 3:
                out[:, :, j] = table[:, end-3:end+1, j]
        return out

    now = window(t)
    ids = np.flatnonzero(np.isfinite(now[:, :, 0]).all(axis=1))
    xs, changes, groups = [], [], []
    for year in range(1, latest[0]+1):
        x = window(year)
        change = table[:, year, 0] - table[:, year-1, 0]
        keep = np.isfinite(change) & np.isfinite(x[:, :, 0]).all(axis=1)
        xs.append(x[keep])
        groups.append(np.flatnonzero(keep))
        changes.append(change[keep])
    return ids, now, np.concatenate(xs), np.concatenate(changes), np.concatenate(groups), latest


def stress(h):
    """Dimensionless, bounded indicators. Preserve unknowns until imputation."""
    _, prices, growth, cereal, production, refugees, pop, gdp = h.transpose(2, 0, 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        ratio = refugees / np.where(pop > 0, pop, np.nan)
        inflation = np.arcsinh((prices[:, -1]-4)/8)
        recession = np.arcsinh(-growth[:, -1]/4)
        def fall(series):
            reference = np.mean(series[:, :-1], axis=1)
            return (1 - series[:, -1] / np.where(reference > 0, reference, np.nan))
        shocks = np.column_stack((
            inflation, recession, fall(cereal)*5, fall(production)*10,
            np.arcsinh(1000*(ratio[:, -1]-ratio[:, -2])),
            np.log1p(100*ratio[:, -1]),
            np.log(7000 / np.where(gdp[:, -1] > 0, gdp[:, -1], np.nan)),
        ))
    return np.clip(shocks, -3, 3)


def design(h):
    food = h[:, :, 0]
    signals = stress(h)
    return np.column_stack((np.log1p(food[:, -1]/5), np.arcsinh(np.diff(food,axis=1)/2),
                            np.nan_to_num(signals), np.isnan(signals), np.ones(len(h))))


def percentile(values):
    ordered = np.sort(values)
    return (np.searchsorted(ordered, values, side="left") +
            np.searchsorted(ordered, values, side="right")) / (2*len(values))


def scores(food, context, target, threshold=1, held_out=False):
    ids, now, train, changes, groups, latest = inputs(food, context, target)
    now = now[ids]
    ref_ids, original, *_ = replay.rank(food, target, 0, threshold)
    if not np.array_equal(ref_ids, ids):
        raise ValueError("Different review populations")
    burden = now[:, -1, 0]
    raw = np.nan_to_num(stress(now))
    pressure = (raw[:, 0]+raw[:, 1])/2 + (raw[:, 2]+raw[:, 3])/2 + raw[:, 4] + raw[:, 5] + raw[:, 6]
    rule = .65*percentile(burden) + .35*percentile(pressure)
    x, z = design(train), design(now)
    labels = changes >= threshold - 1e-8
    if held_out:
        fold = np.random.default_rng(428).permutation(len(food)) % 5
        logits = np.empty(len(ids))
        for f in range(5):
            keep = fold[groups] != f
            mask = fold[ids] == f
            logits[mask] = z[mask] @ replay.fit(x[keep], labels[keep])
    else:
        logits = z @ replay.fit(x, labels)
    blend = .5*percentile(logits) + .5*rule
    return ids, np.stack((original[4 if held_out else 0], burden, original[1], rule, logits, blend)), latest


def collect(saved, extra, years, threshold=1, held_out=False, release=2026):
    rows = []
    for target in years:
        ids, ranks, dates = scores(saved[target-1], extra[target-1], target, threshold, held_out)
        actual = replay.outcome(saved[release], target, 0)
        rows.append((target, ids, ranks, actual, dates))
    return rows


def metrics(rows, budget=.2, threshold=1, selected=None):
    n = len(MODELS)
    totals = np.zeros((n, 3))
    cases = eligible = outside = 0
    differences = np.zeros((n, len(rows[0][3])))
    yearly = []
    for year, ids, ranks, actual, dates in rows:
        w = replay.allocate(ranks, budget)
        worse = actual >= threshold - 1e-8
        hits = w @ worse[ids]
        unscored = w @ ~np.isfinite(actual[ids])
        slots = w.sum(axis=1)
        totals += np.column_stack((hits, unscored, slots))
        differences[:, ids] += w * worse[ids]
        count = int(worse[ids].sum())
        eligible += len(ids)
        cases += count
        outside += int(worse.sum()) - count
        yearly.append(dict(target=year, eligible=len(ids), events=count, slots=round(slots[0]),
                           hits=hits.round(3).tolist(), latest=(dates+2000).tolist()))
    result = []
    draws = np.random.default_rng(114).integers(differences.shape[1], size=(2000, differences.shape[1]))
    for i, (hits, unknown, slots) in enumerate(totals):
        m = dict(name=MODELS[i], caught=round(float(hits),3), missed=round(float(cases-hits),3),
                 unknown=round(float(unknown),3), false=round(float(slots-unknown-hits),3),
                 flagged=round(slots))
        if selected is not None:
            diff = (differences[selected] - differences[i])[draws].sum(axis=1)
            m["difference95"] = np.quantile(diff, [.025, .975]).round(3).tolist()
        result.append(m)
    return dict(budget=budget, threshold=threshold, eligible=eligible, events=cases,
                excludedEvents=outside, methods=result, years=yearly)


def pick(dev):
    # Prefer a learned candidate, with the pressure rule and burden as benchmarks.
    return max((4,5), key=lambda i: dev["methods"][i]["caught"])


def screen_gaps(food, context, target, slots, selected):
    """An exploratory reallocation at a fixed total budget, never a second budget."""
    ids, now, train, changes, _, _ = inputs(food, context, target)
    _, ranks, _ = scores(food, context, target)
    nonfood = stress(now)
    extras = np.setdiff1d(np.flatnonzero(np.isfinite(nonfood).sum(axis=1) >= 3), ids)

    def encode(signals):
        return np.column_stack((np.nan_to_num(signals), np.isnan(signals), np.ones(len(signals))))

    context_scores = encode(nonfood[extras]) @ replay.fit(encode(stress(train)), changes >= 1 - 1e-8)
    weights = []
    for share in (0, .1, .2):
        reserved = min(int(slots*share), len(extras))
        w = np.zeros(len(food))
        w[ids] = replay.allocate(ranks[selected:selected+1], (slots-reserved)/len(ids))[0]
        if reserved:
            w[extras] = replay.allocate(context_scores[None, :], reserved/len(extras))[0]
        if not np.isclose(w.sum(), slots):
            raise ValueError("Reallocation changed the review budget")
        weights.append(w)
    return ids, extras, np.stack(weights)


def gaps(saved, extra, selected):
    totals = np.zeros((3, 5))
    events = outside = 0
    for y in LATE:
        n = len(inputs(saved[y-1], extra[y-1], y)[0])
        ids, extras, w = screen_gaps(saved[y-1], extra[y-1], y, ceil(n/5), selected)
        actual = replay.outcome(saved[2026], y, 0)
        positive = actual >= 1 - 1e-8
        events += int(positive.sum())
        outside += int(positive.sum() - positive[ids].sum())
        totals += np.column_stack((w.sum(axis=1), w[:,extras].sum(axis=1), w[:,ids]@positive[ids],
                                   w[:,extras]@positive[extras], w@~np.isfinite(actual)))
    result = []
    for share, (flags, reserved, regular, additional, unknown) in zip((0,.1,.2),totals):
        result.append(dict(share=share, flagged=round(flags), reserve=round(reserved),
                           regular=replay.rounded(regular), extra=replay.rounded(additional),
                           missed=replay.rounded(events-regular-additional), unknown=replay.rounded(unknown),
                           false=replay.rounded(flags-regular-additional-unknown)))
    return dict(events=events, outside=outside, plans=result)


def run(development_only=False):
    names, _ = load()
    saved = replay.releases()
    extra = {y-1: context_data.read(y-1, names) for y in DEV}
    dev = metrics(collect(saved, extra, DEV))
    # Select between learned designs using outcomes already observable at end-2020.
    # Newer outcomes in "development" are a separate diagnostic, never selection inputs.
    selection = metrics(collect(saved, extra, range(2016, 2019), release=2020))
    selected = pick(selection)
    print("Development", [(m["name"],m["caught"]) for m in dev["methods"]], MODELS[selected])
    if development_only:
        return
    extra.update({y-1: context_data.read(y-1, names) for y in LATE})
    scenarios = []
    for threshold in (1, .5, 2):
        rows = collect(saved, extra, LATE, threshold)
        for capacity in (.2,.1,.3):
            scenarios.append(metrics(rows, capacity, threshold, selected))
    geography = metrics(collect(saved, extra, LATE, held_out=True), selected=selected)
    print("Later period", scenarios[0])
    result = dict(chosen=selected, selection=selection, development=dev, later=scenarios,
                  geographic=geography, coverage=gaps(saved, extra, selected))
    return result


if __name__ == "__main__":
    arg = argparse.ArgumentParser()
    arg.add_argument("--development-only", action="store_true")
    results = run(arg.parse_args().development_only)
    if results:
        (ROOT / "hunger.json").write_text(json.dumps(results, allow_nan=False, indent=1)+"\n")

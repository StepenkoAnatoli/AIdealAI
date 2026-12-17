"""Historical one-year backtests. No forecasts beyond the archived WDI release."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from snapshot import CODES, YEARS

ROOT = Path(__file__).resolve().parent
METHODS = ["No change", "3-year trend", "Last change", "Learned"]
NAMES = ["Undernourishment", "Health service coverage", "Basic drinking water", "Electricity access"]


def backend(name):
    if name == "gpu":
        import cupy as cp
        if cp.cuda.runtime.getDeviceCount() < 1:
            raise RuntimeError("GPU requested but unavailable")
        return cp
    return np


def load(directory=ROOT / "data"):
    names = {}
    series = []
    for code in CODES:
        with (directory / (code + ".csv")).open(encoding="utf-8") as f:
            rows = csv.reader(f)
            if next(rows) != ["id", "economy", *map(str, YEARS)]:
                raise ValueError("Unexpected years")
            places, values = {}, []
            for iso, name, *row in rows:
                if iso in places or len(row) != len(YEARS):
                    raise ValueError("Duplicate economy or invalid row")
                places[iso] = name
                values.append([float(v) if v else np.nan for v in row])
            if names and list(names.items()) != list(places.items()):
                raise ValueError("Economies differ")
            names = places
            series.append(values)
    a = np.array(series).transpose(1, 2, 0)
    if np.any((a < 0) | (a > 100)):
        raise ValueError("Expected values within 0–100")
    return names, a


def samples(data, target):
    # Each feature window ends in the year BEFORE the outcome.
    windows = np.lib.stride_tricks.sliding_window_view(data, 5, axis=1)
    own = windows[:, :, target]
    rows, cols = np.where(np.isfinite(own).all(axis=2))
    hist = windows[rows, cols, :, :4]
    y = own[rows, cols, 4]
    levels = hist[:, :, -1]
    changes = np.diff(hist, axis=2).reshape(len(rows), hist.shape[1] * 3)
    # Missing auxiliary features carry their own mask. No future interpolation.
    raw = np.column_stack((levels / 50 - 1, np.arcsinh(changes / 2)))
    features = np.column_stack((np.nan_to_num(raw), np.isnan(raw).astype(float)))
    v = hist[:, target]
    last = v[:, -1]
    bases = np.column_stack((last, last + (last - v[:, 0]) / 3, 2 * last - v[:, -2]))
    return rows, cols + YEARS.start + 4, features, bases, y


def learn(x, delta, train, xp):
    """Random hidden layer with robust ridge readout for annual change."""
    rng = np.random.default_rng(721)
    matrix = rng.normal(0, 0.35, (x.shape[1] + 1, 64))
    x = xp.asarray(np.column_stack((x, np.ones(len(x)))))
    design = xp.column_stack((x, xp.tanh(x @ xp.asarray(matrix))))
    a, b = design[xp.asarray(train)], xp.asarray(delta[train])
    w = xp.ones(len(a))
    for _ in range(8):
        at = a.T * w
        theta = xp.linalg.solve(at @ a + 3 * xp.eye(a.shape[1]), at @ b)
        w = 1 / xp.sqrt((b - a @ theta) ** 2 + 0.05 ** 2)
    result = design @ theta
    return result if xp is np else xp.asnumpy(result)


def screen(x, delta, years, previous, direction, xp):
    """Exploratory classifier. Independent of the level forecast selection."""
    train = years <= 2020
    labels = direction * delta >= 1 - 1e-8
    # Learn a ridge-penalized logistic model for deterioration with Newton steps.
    # No class weighting. Evaluate only ranks within a year, not probabilities.
    design = xp.asarray(np.column_stack((x, np.ones(len(x)))))
    a = design[xp.asarray(train)]
    b = xp.asarray(labels[train].astype(float))
    penalty = 4 * xp.eye(a.shape[1])
    penalty[-1, -1] = 0.01
    beta = xp.zeros(a.shape[1])
    for _ in range(15):
        prob = 1 / (1 + xp.exp(-xp.clip(a @ beta, -30, 30)))
        gradient = a.T @ (prob - b) + penalty @ beta
        hessian = (a.T * (prob * (1 - prob))) @ a + penalty
        beta -= xp.linalg.solve(hessian, gradient)
    z = design @ beta
    scores = z if xp is np else xp.asnumpy(z)
    if not np.isfinite(scores).all():
        raise ValueError("Invalid classifier")
    # Fixed review budget of 20% per year. No names or rankings exported.
    count = hits = 0
    expected = momentum = 0.
    for year in np.unique(years[~train]):
        rows = np.flatnonzero(years == year)
        n = int(np.ceil(len(rows) / 5))
        top = rows[np.argsort(-scores[rows], kind="stable")[:n]]
        count += n
        hits += int(labels[top].sum())
        expected += n * labels[rows].mean()
        # Fair comparison with a same-budget last-change rule. Average tied rows.
        recent = np.round(previous[rows] * direction, 6)
        threshold = np.sort(recent)[-n]
        above = recent > threshold
        momentum += labels[rows[above]].sum()
        momentum += (n - above.sum()) * labels[rows[recent == threshold]].mean()
    return dict(reviewed=count, caught=hits, randomExpected=round(float(expected), 1),
                momentumExpected=round(float(momentum), 1))


def evaluate(data, target, xp=np):
    ids, years, x, bases, y = samples(data, target)
    valid = (years >= 2017) & (years <= 2020)
    test = years >= 2021
    last = bases[:, 0]
    # Some reported 2.5 values are censored. Target the published series only.
    floor = 2.5 if target == 0 else 0

    def forecasts(end):
        change = learn(x, y - last, years <= end, xp)
        return np.clip(np.column_stack((bases, last + change)), floor, 100)

    errors = np.abs(forecasts(2016)[valid] - y[valid, None])
    validation = errors.mean(axis=0)
    chosen = int(validation.argmin())
    predicted = forecasts(2020)[test]
    errors = np.abs(predicted - y[test, None])
    if not np.isfinite(errors).all():
        raise ValueError("Non-finite prediction")
    # Retrospective stress check on a one-point deterioration. This is an
    # evaluation convention, not a humanitarian threshold.
    direction = 1 if target == 0 else -1
    adverse = direction * (y[test] - last[test]) >= 1 - 1e-8
    signals = direction * (predicted - last[test, None]) >= 1 - 1e-8
    hits = np.count_nonzero(signals & adverse[:, None], axis=0)
    metrics = dict(screen=screen(x, y - last, years, bases[:, 2] - last, direction, xp),
                   adverse=int(adverse.sum()), hits=hits.tolist(),
                   flags=signals.sum(axis=0).tolist(), name=NAMES[target], code=CODES[target], chosen=chosen,
                   n=int(test.sum()), economies=int(len(np.unique(ids[test]))),
                   last=int(years.max()), validation=validation.round(4).tolist(),
                   mae=errors.mean(axis=0).round(4).tolist(),
                   p90=round(float(np.quantile(errors[:, chosen], .90)), 3))
    records = [(int(i), int(year), float(value), float(estimate))
               for i, year, value, estimate in zip(ids[test], years[test], y[test], predicted[:, chosen])]
    return metrics, records


def report(xp=np):
    names, data = load()
    metrics = []
    # Compare the same historical year across the four series in the viewer.
    economies = [[iso, name, []] for iso, name in names.items()]
    for k in range(len(CODES)):
        m, records = evaluate(data, k, xp)
        metrics.append(m)
        estimates = {i: round(p, 2) for i, year, _, p in records if year == 2023}
        for i, row in enumerate(economies):
            values = data[i, 2019 - YEARS.start:2024 - YEARS.start, k]
            row[2].append([*(None if np.isnan(v) else round(float(v), 2) for v in values),
                           estimates.get(i)])
    return dict(release=(ROOT / "data/release.txt").read_text().strip(),
                methods=METHODS, metrics=metrics, economies=economies)


def render(result):
    archive = json.loads((ROOT / "audit.json").read_text(encoding="utf-8"))
    hunger = json.loads((ROOT / "hunger.json").read_text(encoding="utf-8"))
    stability = json.loads((ROOT / "stability.json").read_text(encoding="utf-8"))
    reach = json.loads((ROOT / "reach.json").read_text(encoding="utf-8"))
    questions = json.loads((ROOT / "questions.json").read_text(encoding="utf-8"))
    text = json.dumps(dict(result, hunger=hunger, archive=archive, stability=stability,
                           reach=reach, questions=questions),
                      ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    template = (ROOT / "viewer.html").read_text(encoding="utf-8")
    template = template.replace("/*QUESTIONS*/", (ROOT / "questions.js").read_text(encoding="utf-8"))
    return template.replace("/*DATA*/", text.replace("<", r"\u003c"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", choices=("cpu", "gpu"), default="cpu")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    print("Device", args.device)
    result = report(backend(args.device))
    print("Methods", METHODS)
    for m in result["metrics"]:
        print(m["name"], m["n"], "validation", m["validation"],
              "test MAE", m["mae"], "selected", METHODS[m["chosen"]])
        print("One-point declines in welfare", m["adverse"], "detected", m["hits"], "flags", m["flags"])
        print("Exploratory review", m["screen"])
    if args.out:
        args.out.write_text(render(result), encoding="utf-8")


if __name__ == "__main__":
    main()

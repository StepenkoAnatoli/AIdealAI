"""Check the fixed 2025 retrospective comparison when WDI outcomes arrive."""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import torch

import context_data
import hunger
import replay
import stability

CODE = "SN.ITK.DEFC.ZS"
URL = f"https://api.worldbank.org/v2/country/all/indicator/{CODE}?date=2000:2025&format=json&per_page=20000"
METHODS = ("burden", "pressure", "original", "ensemble")
LOCK = hunger.ROOT / "comparison_2025.json"


def predict():
    """Only the 2024 vintage and a fixed roster are used to assign reviews."""
    names, _ = hunger.load()
    food = replay.archive(2024, names)
    context = context_data.read(2024, names)
    ids, blend = stability.refit(food, context, 2025, 1, torch.device("cpu"), 512, 32, 317, True)
    ref, scores, _ = hunger.scores(food, context, 2025)
    np.testing.assert_array_equal(ref, ids)
    original, _, ensemble, _ = stability.decisions(blend, .2)
    flags = np.vstack((replay.allocate(scores[[1, 3]], .2), original, ensemble))
    return np.array(list(names))[ids].tolist(), flags


def commitment(places, flags):
    # Bind each weight to its economy code, including unflagged eligible places.
    digest = {}
    for method, weights in zip(METHODS, flags, strict=True):
        rows = sorted((iso, f"{w:.12f}") for iso, w in zip(places, weights, strict=True))
        digest[method] = hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()
    return dict(target=2025, input=2024, series=CODE, threshold=1, budget=.2, draws=512,
                seed=317, eligible=len(places), flags=round(flags[0].sum()),
                minimumPairs=100, sha256=digest)


def verify(places, flags):
    locked = json.loads(LOCK.read_text(encoding="utf-8"))
    if commitment(places, flags) != locked:
        raise ValueError("Review assignments differ from the published 2025 comparison")
    return locked


def evaluate(raw, places, flags):
    lock = verify(places, flags)
    meta, rows = json.loads(raw)
    if (str(meta["sourceid"]) != "2" or int(meta["pages"]) != 1 or int(meta["page"]) != 1
            or int(meta["total"]) != len(rows)):
        raise ValueError("Expected one complete WDI response")
    release = date.fromisoformat(meta["lastupdated"])
    values = {}
    for r in rows:
        if r["indicator"]["id"] != CODE:
            raise ValueError("Unexpected indicator")
        key = r["countryiso3code"], int(r["date"])
        if key[0] not in places or key[1] not in (2024, 2025):
            continue
        value = r["value"]
        if key in values or (value is not None and
                             (type(value) not in (float, int) or not 0 <= value <= 100)):
            raise ValueError("Duplicate or invalid observation")
        values[key] = np.nan if value is None else round(value, 3)
    if len(values) != 2 * len(places):
        raise ValueError("Expected both years for every eligible economy, including nulls")
    change = np.array([values[iso, 2025] - values[iso, 2024] for iso in places])
    pairs = int(np.isfinite(change).sum())
    result = dict(release=release.isoformat(), sourceSHA256=hashlib.sha256(raw).hexdigest(),
                  eligible=len(places), pairs=pairs)
    if pairs < lock["minimumPairs"]:
        return dict(result, status="pending")
    events = int((change >= 1 - 1e-8).sum())
    methods = {name: stability.report(stability.counts(w, change, 1))
               for name, w in zip(METHODS, flags, strict=True)}
    return dict(result, status="scored", events=events, methods=methods)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--live", action="store_true", help="Read the World Bank API once")
    mode.add_argument("--file", type=Path, help="Read a saved World Bank JSON response")
    args = parser.parse_args()
    torch.set_num_threads(1)
    places, flags = predict()
    lock = verify(places, flags)
    print(f"Reproduced all four sets of {lock['flags']} flags across {len(places)} eligible records.")
    if args.live:
        with urlopen(URL, timeout=90) as response:
            raw = response.read()
    elif args.file:
        raw = args.file.read_bytes()
    else:
        return
    print(json.dumps(evaluate(raw, places, flags), indent=2))


if __name__ == "__main__":
    main()

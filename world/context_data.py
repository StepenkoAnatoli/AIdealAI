"""Extract additional food-warning inputs from known WDI releases."""
import csv
import io
import json
import math
from pathlib import Path
import sys

import numpy as np

from extract import extract, YEARS
from forecast import ROOT, load

SERIES = ("FP.CPI.TOTL.ZG", "NY.GDP.PCAP.KD.ZG", "AG.YLD.CREL.KG", "AG.PRD.FOOD.XD",
          "SM.POP.REFG.OR", "SP.POP.TOTL", "NY.GDP.PCAP.PP.KD")
HEADER = ["series", "id", *map(str, YEARS)]


def generate(source, dest):
    places, _ = load()
    manifest = json.loads((ROOT / "sources.json").read_text())
    for year in range(2015, 2024):
        meta = manifest[str(year)]
        raw = extract(source / meta["url"].split("/")[-1], meta, SERIES)
        stream = io.StringIO()
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(HEADER)
        counts = []
        for code in SERIES:
            n = 0
            for iso in places:
                row = raw.get((code, iso), {})
                if not row:
                    continue
                if any(not math.isfinite(v) or y > year for y, v in row.items()):
                    raise ValueError((year, iso, code))
                writer.writerow([code, iso, *(round(row[y], 3) if y in row else "" for y in YEARS)])
                n += len(row)
            counts.append(n)
        if not all(counts):
            raise ValueError((year, counts))
        print(year, counts, flush=True)
        (dest / f"{year}.csv").write_bytes(stream.getvalue().encode())


def read(year, names):
    table = np.full((len(names), len(YEARS), len(SERIES)), np.nan)
    idx = {name: i for i, name in enumerate(names)}
    seen = set()
    with (ROOT / "context" / f"{year}.csv").open(encoding="utf-8") as f:
        rows = csv.reader(f)
        if next(rows) != HEADER:
            raise ValueError("Invalid dates")
        for code, iso, *values in rows:
            if (code, iso) in seen or len(values) != len(YEARS):
                raise ValueError("Invalid input row")
            seen.add((code, iso))
            table[idx[iso], :, SERIES.index(code)] = [float(v) if v else np.nan for v in values]
    if np.isinf(table).any() or np.isfinite(table[:, year - 1999:]).any():
        raise ValueError("Invalid or future data")
    return table


if __name__ == "__main__":
    generate(Path(sys.argv[1]), Path(sys.argv[2]))

"""Rebuild a WDI snapshot in a NEW directory. Existing snapshots are immutable."""
import csv
import json
from pathlib import Path
import sys
from urllib.request import urlopen

API = "https://api.worldbank.org/v2/"
CODES = ["SN.ITK.DEFC.ZS", "SH_UHC_SCI", "SH.H2O.BASW.ZS", "EG.ELC.ACCS.ZS"]
YEARS = range(2000, 2025)


def read(key, path, cache):
    if cache:
        obj = json.loads((cache / key).read_text())
    else:
        with urlopen(API + path, timeout=90) as response:
            obj = json.load(response)
    meta, rows = obj
    if int(meta["pages"]) != 1 or int(meta["total"]) != len(rows):
        raise ValueError(f"Incomplete response for {key}")
    return meta, rows


def build(directory, cache=None):
    _, countries = read("places", "country?format=json&per_page=500", cache)
    places = {r["id"]: r["name"] for r in countries if r["region"]["id"] != "NA"}
    tables, dates = {}, set()
    for code in CODES:
        path = f"country/all/indicator/{code}?date=2000:2024&format=json&per_page=20000"
        meta, rows = read(code, path, cache)
        if str(meta["sourceid"]) != "2":
            raise ValueError("Expected World Development Indicators")
        dates.add(meta["lastupdated"])
        lookup = {}
        for r in rows:
            iso, year, value = r["countryiso3code"], int(r["date"]), r["value"]
            if iso not in places:
                continue
            if r["indicator"]["id"] != code or year not in YEARS or (iso, year) in lookup:
                raise ValueError("Unexpected observation")
            if value is not None and not 0 <= value <= 100:
                raise ValueError("Out of range")
            lookup[iso, year] = "" if value is None else round(value, 3)
        tables[code] = lookup
    if len(dates) != 1:
        raise ValueError("Mixed releases")
    directory.mkdir()
    for code, values in tables.items():
        with (directory / (code + ".csv")).open("w", newline="", encoding="utf-8") as out:
            w = csv.writer(out, lineterminator="\n")
            w.writerow(["id", "economy", *YEARS])
            for iso, name in sorted(places.items()):
                w.writerow([iso, name, *(values.get((iso, y), "") for y in YEARS)])
    (directory / "release.txt").write_text(dates.pop() + "\n")


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)

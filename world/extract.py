"""Extract small annual panels from the exact WDI archive workbooks in sources.json."""
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from forecast import ROOT, load

CODES = ["SN.ITK.DEFC.ZS", "SH.IMM.IDPT", "SH.H2O.BASW.ZS", "EG.ELC.ACCS.ZS"]
YEARS = range(2000, 2025)


def cells(xml, strings):
    # Old worksheets have explicit column letters, newer ones omit consecutive refs.
    column, out = 0, {}
    for cell in ET.fromstring(b"<row>" + xml + b"</row>"):
        if cell.get("r"):
            column = 0
            for letter in re.match("[A-Z]+", cell.get("r"))[0]:
                column = column * 26 + ord(letter) - 64
        else:
            column += 1
        if cell.find("v") is not None:
            v = cell.findtext("v")
            out[column] = strings[int(v)] if cell.get("t") == "s" else v
    return out


def extract(path, meta, codes=CODES):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != meta["sha256"]:
        raise ValueError(f"Unexpected archive {path.name}")
    with ZipFile(io.BytesIO(raw)) as archive:
        book = archive.read(archive.namelist()[0])
    with ZipFile(io.BytesIO(book)) as workbook:
        strings = ["".join(t.itertext()) for t in ET.fromstring(workbook.read("xl/sharedStrings.xml"))]
        sheet = workbook.read("xl/worksheets/sheet%d.xml" % meta["sheet"])
    # Only parse complete rows whose fourth cell references a requested series.
    wanted = b"|".join(str(i).encode() for i, s in enumerate(strings) if s in codes)
    shared = rb'<c[^>]* t="s"[^>]*><v>'
    prefix = (shared + rb'\d+</v></c>') * 3 + shared + b'(' + wanted + b')</v>'
    match = re.compile(rb'<row[^>]*>(' + prefix + rb'.*?)</row>')
    header = cells(re.search(rb'<row[^>]*>(.*?)</row>', sheet)[1], strings)
    if header[2] != "Country Code" or header[4] != "Indicator Code":
        raise ValueError("Unexpected header")
    out = {}
    for m in match.finditer(sheet):
        row = cells(m[1], strings)
        key = row[4], row[2]
        if key in out or key[0] not in codes:
            raise ValueError(key)
        out[key] = {int(header[j]): float(v) for j, v in row.items()
                    if j > 4 and int(header[j]) in YEARS}
    return out


def save(rows, places, year, dest):
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["series", "id", *YEARS])
    counts = []
    for code in CODES:
        count = 0
        for iso in places:
            values = rows.get((code, iso), {})
            if any(not 0 <= v <= 100.001 or y > year for y, v in values.items()):
                raise ValueError((year, code, iso, values))
            if values:
                count += 1
                writer.writerow([code, iso, *(round(values[y], 3) if y in values else "" for y in YEARS)])
        counts.append(count)
    print(year, counts, flush=True)
    (dest / f"{year}.csv.gz").write_bytes(gzip.compress(buffer.getvalue().encode(), mtime=0))


def build(source, dest):
    names, _ = load()
    manifest = json.loads((ROOT / "sources.json").read_text())
    for key, meta in manifest.items():
        year = int(key)
        if year == 2026:
            header, data = json.loads((source / "SH.IMM.IDPT.data").read_text())
            if header["lastupdated"] != "2026-12-16" or len(data) != header["total"]:
                raise ValueError("Unexpected API release")
            rows = {}
            for r in data:
                if r["value"] is not None and int(r["date"]) in YEARS:
                    rows.setdefault((r["indicator"]["id"], r["countryiso3code"]), {})[int(r["date"])] = r["value"]
        else:
            rows = extract(source / meta["url"].split("/")[-1], meta)
        save(rows, names, year, dest)


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))

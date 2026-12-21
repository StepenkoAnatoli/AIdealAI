#!/usr/bin/env python3
"""Join github.json and huggingface.txt into screened.csv and print the counts README.md quotes.

    python3 research/business/build_csv.py

huggingface.txt holds results of Hugging Face Hub searches: a header line "kind|job|licence", then
"name downloads likes updated". The licence is the search filter used, so it is the card's own tag."""
import collections, csv, json, pathlib, re
HERE = pathlib.Path(__file__).parent
# Same classes as ../screen_sources.py, so the two lists can be compared.
PERMISSIVE = {"mit", "apache-2.0", "bsd-2-clause", "bsd-3-clause", "cc-by-4.0", "cc-by-3.0", "cc0-1.0", "odc-by",
              "mpl-2.0", "epl-2.0", "isc", "unlicense", "bsl-1.0", "ofl-1.1"}
COPYLEFT = {"gpl-2.0", "gpl-3.0", "agpl-3.0", "lgpl-2.1", "lgpl-3.0", "cc-by-sa-4.0", "cc-by-sa-3.0"}

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")  # contact details in descriptions are not needed here

def licence_class(name):
    name = (name or "").lower()
    return "permissive" if name in PERMISSIVE else "copyleft" if name in COPYLEFT else "restricted-or-unknown"

rows = []
for r in json.loads((HERE / "github.json").read_text()):
    rows.append(["github", r["name"], r["url"], r["license"] or "", r["stars"], "", r["language"] or "", r["updated"],
                 "yes" if r["archived"] else "", ";".join(r["jobs"]), EMAIL.sub("[email]", " ".join(r["description"].split()))[:200]])
kind = job = licence = None
for line in (HERE / "huggingface.txt").read_text().splitlines():
    if "|" in line:
        kind, job, licence = line.split("|")
        continue
    name, downloads, _likes, updated = line.split()
    path = name if kind == "models" else f"{kind}/{name}"
    rows.append([f"huggingface-{kind}", name, f"https://huggingface.co/{path}", licence, "", downloads, "", updated, "", job, ""])

first = {r["url"].lower() for r in csv.DictReader(open(HERE.parent / "screened.csv", encoding="utf-8"))}
with open(HERE / "screened.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["source", "name", "url", "license", "license_class", "stars", "downloads", "language", "updated",
                "archived", "jobs", "in_first_screen", "description"])
    for r in rows:
        w.writerow(r[:4] + [licence_class(r[3])] + r[4:10] + ["yes" if r[2].lower() in first else "", r[10]])

count = collections.Counter
print("total", len(rows), dict(count(r[0] for r in rows)))
print("classes", dict(count(licence_class(r[3]) for r in rows)))
print("not in the first screen", sum(r[2].lower() not in first for r in rows))
jobs = collections.defaultdict(count)
for r in rows:
    for j in r[9].split(";"):
        jobs[j]["all"] += 1
        jobs[j][licence_class(r[3])] += 1
for j, c in jobs.items():
    print(f"{j:12} {c['all']:5} permissive {c['permissive']:4} copyleft {c['copyleft']:4} other {c['restricted-or-unknown']:4}")

#!/usr/bin/env python3
"""Join each github*.json with its huggingface*.txt into screened*.csv and print the counts README.md quotes.

    python3 research/business/build_csv.py

huggingface*.txt hold results of Hugging Face Hub searches: a header line "kind|job|licence", then
"name downloads likes updated". The licence is the card's own tag. "?" means the search did not show the number."""
import collections, csv, json, pathlib, re, subprocess
HERE = pathlib.Path(__file__).parent
# Classify tags for triage only. MPL and EPL have source obligations.
PERMISSIVE = {"mit", "apache-2.0", "bsd-2-clause", "bsd-3-clause", "cc-by-4.0", "cc-by-3.0", "cc0-1.0", "odc-by",
              "isc", "unlicense", "bsl-1.0", "ofl-1.1", "mit-0", "0bsd", "zlib"}
COPYLEFT = {"mpl-2.0", "epl-2.0", "gpl-2.0", "gpl-3.0", "agpl-3.0", "lgpl-2.1", "lgpl-3.0", "cc-by-sa-4.0", "cc-by-sa-3.0"}

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")  # contact details in descriptions are not needed here

def licence_class(name):
    name = (name or "").lower()
    return "permissive" if name in PERMISSIVE else "copyleft" if name in COPYLEFT else "restricted-or-unknown"

def build(suffix, earlier):
    """Write screened<suffix>.csv, print its counts and return the addresses in it."""
    rows = []
    for r in json.loads((HERE / f"github{suffix}.json").read_text()):
        rows.append(["github", r["name"], r["url"], r["license"] or "", r["stars"], "", r["language"] or "", r["updated"],
                     "yes" if r["archived"] else "", ";".join(r["jobs"]),
                     EMAIL.sub("[email]", " ".join(r["description"].split()))[:200]])
    kind = job = licence = None
    for line in (HERE / f"huggingface{suffix}.txt").read_text().splitlines():
        if "|" in line:
            kind, job, licence = line.split("|")
            continue
        name, downloads, _likes, updated = line.split()
        path = name if kind == "models" else f"{kind}/{name}"
        rows.append([f"huggingface-{kind}", name, f"https://huggingface.co/{path}", licence, "", downloads.replace("?", ""),
                     "", updated, "", job, ""])
    with open(HERE / f"screened{suffix}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["source", "name", "url", "license", "license_class", "stars", "downloads", "language", "updated",
                    "archived", "jobs", "seen_before", "description"])
        for r in rows:
            w.writerow(r[:4] + [licence_class(r[3])] + r[4:10] + ["yes" if r[2].lower() in earlier else "", r[10]])

    count = collections.Counter
    print(f"screened{suffix}.csv total", len(rows), dict(count(r[0] for r in rows)))
    print("classes", dict(count(licence_class(r[3]) for r in rows)))
    print("not screened before", sum(r[2].lower() not in earlier for r in rows))
    jobs = collections.defaultdict(count)
    for r in rows:
        for j in r[9].split(";"):
            jobs[j]["all"] += 1
            jobs[j][licence_class(r[3])] += 1
    for j, c in jobs.items():
        print(f"{j:14} {c['all']:5} permissive {c['permissive']:4} copyleft {c['copyleft']:4} other {c['restricted-or-unknown']:4}")
    return {r[2].lower() for r in rows}

if __name__ == "__main__":
    # The first screen left main on 23 December 2026 and is read from the history (needs a full clone).
    old = subprocess.run(["git", "show", "1ba79bfef26791ec1d2384ab3f7432f2e2fbca2b:research/screened.csv"],
                         cwd=HERE, capture_output=True, check=True).stdout.decode("utf-8")
    first = {r["url"].lower() for r in csv.DictReader(old.splitlines())}
    business = build("", first)
    wide = build("-wide", first | business)
    product = build("-product", first | business | wide)
    print("all four screens together", len(first | business | wide | product))

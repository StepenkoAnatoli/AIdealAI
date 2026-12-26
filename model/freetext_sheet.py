"""The blind free-text grading sheet, safe for any reply text.

bench_v2_freetext.py is frozen with benchmark v2, and its sheet() reads reply
files with str.splitlines(), which also splits on U+0085, U+2028 and U+2029.
The benchmarks write replies with ensure_ascii=False, so one of those
characters in a reply would crash the sheet after all generation (rescore.sh
runs under set -e, and greedy decoding repeats it on a re-run).

This module gives the frozen sheet() copies of the reply files in which only
those three characters are written as JSON escapes. Each line then parses to
exactly the same record, so the sheet and key are the same, byte for byte, as a
reader that split on line feeds only would write.

  python3 model/freetext_sheet.py --lang en --out DIR NAME=path/to/freetext-en.replies.jsonl ...
"""
import argparse
import json
import tempfile
from pathlib import Path

import bench_v2_freetext as ft

SEPARATORS = {"\u0085": "\\u0085", "\u2028": "\\u2028", "\u2029": "\\u2029"}  # str.splitlines() splits on them


def escaped(text):
    """Reply-file text with the separators escaped inside each JSON line; the records are unchanged."""
    out = []
    for line in text.split("\n"):
        if line.strip():
            json.loads(line)  # a malformed line fails here, as it would in the frozen reader
            for raw, escape in SEPARATORS.items():
                line = line.replace(raw, escape)
        out.append(line)
    return "\n".join(out)


def sheet(lang, runs, out_dir, seed=None):
    """bench_v2_freetext.sheet on copies of the reply files that its splitlines() reads correctly."""
    with tempfile.TemporaryDirectory() as tmp:
        copies = {}
        for n, (name, path) in enumerate(runs.items()):
            copy = Path(tmp) / f"{n}.jsonl"
            copy.write_text(escaped(Path(path).read_text(encoding="utf-8")), encoding="utf-8")
            copies[name] = copy
        return ft.sheet(lang, copies, Path(out_dir), seed)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lang", required=True, choices=ft.LANGS)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("runs", nargs="+", help="NAME=path/to/freetext-LANG.replies.jsonl")
    args = ap.parse_args()
    runs = dict(r.split("=", 1) for r in args.runs)
    print("wrote", sheet(args.lang, runs, args.out), "responses to", args.out / "sheet.csv")


if __name__ == "__main__":
    main()

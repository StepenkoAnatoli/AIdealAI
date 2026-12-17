"""Rebuild the Colab / Kaggle notebook from the tested local training program."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

INTRO = """# AIdealAI · Can we trust a hunger warning?

Run all cells. In Colab choose **Runtime → Change runtime type → GPU** if a free GPU is available. In Kaggle import this notebook, enable Internet and choose **Accelerator → GPU**. CPU works too. The log identifies the device actually used. Choose `gpu` below to require CUDA.

We retrain the model on whole economies, compare it with the original and check how later data revisions affect the result. The default experiment fits 512 resamples and one reference model for each of four years and three thresholds. NumPy checks the original and two resamples in each group. Turn on full verification for all 6,156 comparisons.

This exercise is retrospective. The data describe chronic undernourishment. A repeated warning can still be wrong. Use these results for research only."""

CONFIG = '''DEVICE = "auto"  # @param ["auto", "gpu", "cpu"]
VERIFY_ALL = False  # @param {type:"boolean"}
# Optional offline copy of the exact GitHub ZIP named in the next cell.
ARCHIVE = ""
import torch
print("PyTorch", torch.__version__, "| CUDA available", torch.cuda.is_available())
if DEVICE == "gpu" and not torch.cuda.is_available():
    raise RuntimeError("CUDA unavailable. Select a GPU runtime and run all cells again.")'''

LOAD = '''import hashlib, io, json, os, subprocess, sys, tempfile, zipfile
from pathlib import Path
from urllib.request import urlopen

commit = "7821cd20412cd1fc938b0ef10b371b5b3876ad66"
source = f"https://codeload.github.com/StepenkoAnatoli/AIdealAI/zip/{commit}"
if ARCHIVE:
    raw = Path(ARCHIVE).read_bytes()
else:
    with urlopen(source, timeout=90) as response:
        raw = response.read()
# Use only named files from the pinned experiment. Verify before importing.
paths = ["forecast.py", "extract.py", "context_data.py", "snapshot.py", "replay.py", "hunger.py"]
paths += [f"context/{y}.csv" for y in range(2015, 2024)]
paths += [f"releases/{y}.csv.gz" for y in range(2015, 2027)]
paths += ["data/" + p for p in ("EG.ELC.ACCS.ZS.csv", "SH.H2O.BASW.ZS.csv",
          "SH_UHC_SCI.csv", "SN.ITK.DEFC.ZS.csv", "release.txt")]
digest = hashlib.sha256()
with zipfile.ZipFile(io.BytesIO(raw)) as archive:
    inputs = {p: archive.read(f"AIdealAI-{commit}/world/{p}") for p in sorted(paths)}
for path, data in inputs.items():
    digest.update(path.encode() + bytes(1) + hashlib.sha256(data).digest())
if digest.hexdigest() != "e5c8cd03cca34c5dad927f305b9f34325783ca4f63e3d6154338132b1cc1f06d":
    raise ValueError("Archive differs from the verified experiment")
work = Path(tempfile.mkdtemp(prefix="aidealai-"))
for path, data in inputs.items():
    (work/path).parent.mkdir(exist_ok=True)
    (work/path).write_bytes(data)
print("Verified", len(inputs), "files from", commit)'''

START = '''(work/"stability.py").write_text(training, encoding="utf-8")
args = [sys.executable, "-u", "stability.py", "--device", DEVICE, "--out", "results.json"]
if VERIFY_ALL:
    args.append("--verify-all")
env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
with subprocess.Popen(args, cwd=work, env=env, stdout=subprocess.PIPE,
                      stderr=subprocess.STDOUT, text=True) as proc:
    for line in proc.stdout:
        print(line, end="")
    if proc.wait():
        raise RuntimeError("Training failed. See the log above.")
results = json.loads((work/"results.json").read_text())
print("Report saved to", work/"results.json")'''

SUMMARY = '''encoded = json.dumps(results, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
if hashlib.sha256(encoded).hexdigest() != "REPORT_DIGEST":
    raise ValueError("Results differ from the CPU reference. Check the runtime before using them.")
print("All nine settings matched the CPU reference.")
print("Minimum rise | Reviewed | Original hits | Ensemble hits | Repeated flags")
for s in results["scenarios"]:
    o, e = s["original"], s["ensemble"]
    print(f"{s['threshold']:>11}  | {s['budget']:>8.0%} | {o['caught']:>13g} | "
          f"{e['caught']:>13g} | {s['steady']['flags']:g} of {o['flags']:g}")
s = results["scenarios"][0]
print(f"At one point and 20%, about {s['meanReplaced']:.1f} flags change per resample across four years.")
print("Repeated means the original flag reappeared in at least 80% of resamples.")
print("When revising the same records, how many rises appeared or disappeared?")
for row in s["revisions"]:
    print(row["year"], "| first archive", row["release"], "vs 2026 |",
          row["added"], "added and", row["removed"], "removed among", row["matched"], "pairs.")'''

SOURCES = """[Method and limits](https://github.com/StepenkoAnatoli/AIdealAI/blob/main/world/STABILITY.md) · [Original public data and checksums](https://github.com/StepenkoAnatoli/AIdealAI/blob/7821cd20412cd1fc938b0ef10b371b5b3876ad66/world/sources.json)

Adapted from [World Development Indicators](https://datatopics.worldbank.org/world-development-indicators/wdi-archives.html), World Bank, FAO, IMF, UNHCR and contributing agencies, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [World Bank terms](https://data.worldbank.org/summary-terms-of-use). Values are rounded, grouped into windows and transformed for training. No endorsement is implied."""


def build():
    reference = json.loads((ROOT / "stability.json").read_text(encoding="utf-8"))
    encoded = json.dumps(reference, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    summary = SUMMARY.replace("REPORT_DIGEST", hashlib.sha256(encoded).hexdigest())
    training = "training = r'''\n" + (ROOT / "stability.py").read_text(encoding="utf-8") + "'''"
    cells = []
    for key, kind, source in [
        ("intro", "markdown", INTRO), ("config", "code", CONFIG),
        ("archive", "code", LOAD), ("trainer", "code", training),
        ("run", "code", START), ("summary", "code", summary), ("sources", "markdown", SOURCES)
    ]:
        cell = dict(id=key, cell_type=kind, metadata={}, source=source.splitlines(True))
        if kind == "code":
            cell.update(outputs=[], execution_count=None)
        cells.append(cell)
    kernel = dict(display_name="Python 3", language="python", name="python3")
    return dict(nbformat=4, nbformat_minor=5, cells=cells, metadata=dict(kernelspec=kernel))


if __name__ == "__main__":
    (ROOT / "HungerGPU.ipynb").write_text(json.dumps(build(), indent=1, ensure_ascii=False)+"\n",
                                          encoding="utf-8")

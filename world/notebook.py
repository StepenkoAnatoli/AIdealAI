"""Generate an offline notebook with visible model code and compressed CSVs."""
import base64
import json
from pathlib import Path
import textwrap
import zlib

from snapshot import CODES, YEARS

root = Path(__file__).resolve().parent
cells = []


def cell(kind, body):
    meta = {"cell_type":kind, "metadata":{}, "source":body.strip().splitlines(keepends=True)}
    if kind == "code":
        meta.update(execution_count=None, outputs=[])
    cells.append(meta)


cell("markdown", """# AIdealAI · Historical checks across four public indicators

Run all cells on CPU or choose a free GPU runtime if available. No API keys, paid compute, Drive access or dataset downloads are required. GPU use is optional. The last cell reports which backend actually ran. GPU execution needs [CuPy](https://docs.cupy.dev/en/stable/install.html) compatible with the runtime’s CUDA version.

These are historical research checks. The health index measures service coverage. This notebook cannot diagnose disease or select aid recipients.

## Public data

Adapted from World Development Indicators (World Bank), release 2026-12-16, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). FAO [food](https://data.worldbank.org/indicator/SN.ITK.DEFC.ZS), WHO [health](https://data.worldbank.org/indicator/SH_UHC_SCI), WHO/UNICEF JMP [water](https://data.worldbank.org/indicator/SH.H2O.BASW.ZS), World Bank [electricity](https://data.worldbank.org/indicator/EG.ELC.ACCS.ZS). Excludes aggregates, rounds to three decimals and preserves missing entries. The compressed blocks contain CSV data only. Expand them in a fresh temporary folder.""")
payload = []
for code in CODES:
    data = (root / "data" / (code + ".csv")).read_bytes()
    encoded = base64.b64encode(zlib.compress(data, 9)).decode()
    payload.append(f"    {code!r}: '''\n{textwrap.fill(encoded, 96)}\n''',")
cell("code", f'''import base64, tempfile, zlib
from pathlib import Path
ROOT = Path(tempfile.mkdtemp(prefix="aidealai-"))
(ROOT / "data").mkdir()
CODES = {CODES!r}
YEARS = {YEARS!r}
(ROOT / "data/release.txt").write_text({(root/"data/release.txt").read_text().strip()!r})
tables = {{
''' + "\n".join(payload) + '''
}
for code, block in tables.items():
    (ROOT / "data" / (code + ".csv")).write_bytes(zlib.decompress(base64.b64decode(block)))
print("Restored four archived tables.")''')
cell("markdown", """## Model and evaluation
Four previous years feed one-year forecasts. Choose the forecasting method on 2017–2020, refit through 2020 and evaluate on 2021 onward. A separate logistic model flags about 20% of records each year. The event is at least a one-point deterioration. The screen was added after inspecting the forecast results. The test is exploratory and the data include retrospective revisions.""")
source = (root / "forecast.py").read_text().split("def render(")[0]
source = source.replace("from snapshot import CODES, YEARS", "").replace("ROOT = Path(__file__).resolve().parent", "")
cell("code", source)
cell("markdown", """## Run and compare
The CPU reference always runs. If a CUDA device and CuPy are available, fit on the GPU too and check results against the CPU. Errors use percentage points, or index points for health. Review counts are cases flagged, not confirmed crises.""")
cell("code", '''try:
    xp = backend("gpu")
except Exception as error:
    print("GPU unavailable. Using CPU.", str(error)[:140])
    xp = np
cpu = report(np)
assert sum(m["n"] for m in cpu["metrics"]) == 2911
result = cpu
if xp is not np:
    result = report(xp)
    for expected, actual in zip(cpu["metrics"], result["metrics"]):
        np.testing.assert_allclose(expected["mae"], actual["mae"], atol=0.0002)
        assert expected["screen"]["caught"] == actual["screen"]["caught"]
    print("GPU checks passed.")
print("Backend:", xp.__name__)
for m in result["metrics"]:
    s = m["screen"]
    print(m["name"], "·", m["n"], "test cases")
    print("   Selected method:", METHODS[m["chosen"]], "· mean error:", m["mae"][m["chosen"]])
    print("   Caught", s["caught"], "of", m["adverse"], "· false alarms", s["reviewed"]-s["caught"])
    print("   Expected catches at equal budget · prior change", s["momentumExpected"], "· random", s["randomExpected"])''')
nb = {"cells":cells, "nbformat":4, "nbformat_minor":4,
      "metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"}}}
(root / "AIdealAI.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1)+"\n", encoding="utf-8")

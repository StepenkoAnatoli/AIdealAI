#!/usr/bin/env bash
# Run inside an existing Linux PyTorch instance. Does not rent a GPU.
set -euo pipefail
: "${AIDAL_TRAINING_APPROVED:?POLICY.md stops training until the owner approves a run in writing; set it to that approval}"
cd "$(dirname "$0")/.."
root=${1:-/workspace/Aidal-runs}
python - <<'PY'
import sys, torch
if sys.version_info < (3, 11) or not torch.cuda.is_available():
    raise SystemExit("Select Python 3.11+ and a CUDA PyTorch image")
print(torch.__version__, torch.cuda.get_device_name(0))
PY
node --version
mkdir -p "$root"
exec 9>"$root/.v7.lock"
flock -n 9 || { echo "Another local writer is active" >&2; exit 1; }
python -m pip install sentencepiece==0.2.1 huggingface_hub==0.36.0 pyarrow==21.0.0
exec python -u model/v7.py "$root"

"""Launch with python model/modal_v7.py after checking Modal Usage & Billing."""
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
FILES = ("model/policy_gate.py", "model/benchmark_fingerprints.py", "model/v7.py", "model/train.py", "model/DATA_NOTICE.md", "model/corpus_split.py",
         "model/generate.py", "model/build-instruction-data.py",
         "model/build-corpus.cjs", "search/search.cjs")
app = modal.App("aidal-v7-c")
volume = modal.Volume.from_name("aidal-v7-c", create_if_missing=True)
image = (modal.Image.debian_slim(python_version="3.11")
         .apt_install("nodejs")
         .pip_install("torch==2.8.0", "sentencepiece==0.2.1",
                      "huggingface_hub==0.36.0", "pyarrow==21.0.0"))
for file in FILES:
    image = image.add_local_file(ROOT / file, "/aidal/" + file)


@app.function(image=image, gpu="L4", cpu=4, memory=32768, timeout=10800,
              retries=0, max_containers=1, volumes={"/runs": volume},
              include_source=True)
def train_v7(dashboard_checked, training_approved):
    import subprocess
    import sys
    sys.path.insert(0, "/aidal/model")
    from policy_gate import check_remote
    check_remote(dashboard_checked, training_approved)  # `modal run` would skip launch(); refuse here too

    try:
        subprocess.run([sys.executable, "-u", "/aidal/model/v7.py", "/runs"],
                       cwd="/aidal", check=True)
    finally:
        volume.commit()


def launch():
    from policy_gate import refuse_historical
    refuse_historical("modal_v7.py")
    import os
    from modal_guard import check_usage  # inside launch(): modal mounts only this file in the container
    from policy_gate import require_training_approval
    approval = require_training_approval()
    workspace = modal.Workspace.from_context()
    check_usage(workspace.billing.summary())
    print("Workspace:", workspace.name, flush=True)
    print("Check Usage & Billing in this same Starter workspace. Confirm $30 monthly "
          "compute credit, at least $8 remaining, spend limit $0, no other v7 writer.")
    if input("Type FREE to confirm all four checks: ").strip() != "FREE":
        raise SystemExit("Cancelled before starting Modal")
    check_usage(workspace.billing.summary())
    with modal.enable_output(), app.run(detach=True):
        call = train_v7.spawn(os.environ["AIDAL_MODAL_DASHBOARD_CHECKED"], approval)
        print("Submitted", call.object_id, "Monitor the app in Modal.", flush=True)
        call.get()


if __name__ == "__main__":
    launch()

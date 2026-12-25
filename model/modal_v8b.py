"""Launch v8-B on Modal L4 free credits: python model/modal_v8b.py
Checks usage guard first; never spends real money (spend limit must be $0
in dashboard, verified manually before typing FREE)."""
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
FILES = ("model/policy_gate.py", "model/benchmark_fingerprints.py", "model/v8b.py", "model/business_sim_v8_legacy.py", "model/tools.py", "model/train.py", "model/DATA_NOTICE.md",
         "model/corpus_split.py", "model/generate.py",
         "model/build-instruction-data.py", "model/build-corpus.cjs",
         "search/search.cjs")
app = modal.App("aidal-v8-b")
v7_volume = modal.Volume.from_name("aidal-v7-c")
v8_volume = modal.Volume.from_name("aidal-v8-b", create_if_missing=True)
image = (modal.Image.debian_slim(python_version="3.11")
         .apt_install("nodejs")
         .pip_install("torch==2.8.0", "sentencepiece==0.2.1",
                      "huggingface_hub==0.36.0", "pyarrow==21.0.0"))
for file in FILES:
    image = image.add_local_file(ROOT / file, "/aidal/" + file)


@app.function(image=image, gpu="L4", cpu=4, memory=32768, timeout=7200,
              retries=0, max_containers=1,
              volumes={"/runs": v7_volume, "/runs8": v8_volume},
              include_source=True)
def train_v8b(dashboard_checked, training_approved):
    import subprocess
    import sys
    sys.path.insert(0, "/aidal/model")
    from policy_gate import check_remote
    check_remote(dashboard_checked, training_approved)  # `modal run` would skip launch(); refuse here too
    try:
        subprocess.run([sys.executable, "-u", "/aidal/model/v8b.py",
                        "/runs", "/runs8/v8-b"], cwd="/aidal", check=True)
    finally:
        v8_volume.commit()


def launch():
    from policy_gate import refuse_historical
    refuse_historical("modal_v8b.py")
    import os
    from modal_guard import check_usage
    from policy_gate import require_training_approval
    approval = require_training_approval()
    workspace = modal.Workspace.from_context()
    summary = workspace.billing.summary()
    print("Workspace:", workspace.name, "billed", summary.billed_cost,
          "metered", summary.metered_cost, flush=True)
    check_usage(summary)
    if input("Confirm spend limit $0 and no other v8 writer. Type FREE: ").strip() != "FREE":
        raise SystemExit("Cancelled")
    check_usage(workspace.billing.summary())
    with modal.enable_output(), app.run(detach=True):
        call = train_v8b.spawn(os.environ["AIDAL_MODAL_DASHBOARD_CHECKED"], approval)
        print("Submitted", call.object_id, flush=True)
        call.get()


if __name__ == "__main__":
    launch()

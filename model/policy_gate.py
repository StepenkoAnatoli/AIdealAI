"""POLICY.md stops training until the owner approves a run in writing.

Every way to train calls this first: train.py, the Modal launchers (locally in launch(), and again inside
the container, since `modal run` would call the job directly), the notebooks and vast_v7.sh. The owner
approves a run by setting AIDAL_TRAINING_APPROVED to the approval itself, for example
"owner, 2027-01-05: v9-T, POLICY.md section 7 exception". That is the owner's statement, not a check of
the data: it stops a run nobody approved, and the run's record should quote it. Standard library only.
"""
import datetime
import os

VAR = "AIDAL_TRAINING_APPROVED"


def today():
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()


def require_training_approval():
    note = os.environ.get(VAR, "").strip()
    if not note:
        raise SystemExit(f"Stop: POLICY.md stops training until the owner approves a run in writing. Set {VAR} "
                         "to that approval (who, when, which run, and the POLICY.md section 7 exception if one is "
                         "needed), then run again.")
    return note


def check_remote(dashboard_checked, training_approved):
    """Inside the Modal container: refuse unless launch() passed today's dashboard check and the approval,
    then hand the approval to train.py through the environment."""
    if dashboard_checked != today() or not (training_approved or "").strip():
        raise SystemExit("Stop: start this job with launch() (python model/modal_v*.py), never `modal run`: "
                         "it checks the spend limit and the owner's approval first.")
    os.environ[VAR] = training_approved

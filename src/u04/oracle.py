"""Gold date/policy oracle (SYNTHETIC policies only).
Date logic: zoneinfo + datetime objects.  The baseline in tools.py uses integer epoch
arithmetic instead, so the two implementations do not share date code."""
import json
from datetime import datetime, date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from . import POLICY_FILE

POLICY_TZ = ZoneInfo("Asia/Kolkata")

def load_policies(path=POLICY_FILE):
    return json.loads(Path(path).read_text())

def policy_in_force(policies, request_type, as_of: date):
    for p in policies["policies"]:
        if p["request_type"] != request_type:
            continue
        start = date.fromisoformat(p["effective_from"])
        end = date.fromisoformat(p["effective_to"]) if p["effective_to"] else date.max
        if start <= as_of <= end:
            return p
    raise LookupError(f"No policy in force for {request_type} on {as_of}")

def request_deadline(policy, assessment_due: datetime) -> datetime:
    """Latest moment a request is accepted, in the policy timezone."""
    r = policy["rule"]
    tz = ZoneInfo(r["policy_timezone"])
    due_local = assessment_due.astimezone(tz)
    target_day = (due_local - timedelta(hours=r["hours_before_due"])).date()
    hh, mm = map(int, r["cutoff_local_time"].split(":"))
    cutoff = datetime(target_day.year, target_day.month, target_day.day, hh, mm, tzinfo=tz)
    # date rule v1.1: minimum notice AND cutoff both apply, so the earlier one wins
    return min(cutoff, due_local - timedelta(hours=r["hours_before_due"]))

def evaluate(case: dict, policies=None) -> dict:
    """case: request_type, submitted_at, assessment_due (aware ISO), facts (dict), exception (str|None)."""
    policies = policies or load_policies()
    submitted = datetime.fromisoformat(case["submitted_at"])
    due = datetime.fromisoformat(case["assessment_due"])
    pol = policy_in_force(policies, case["request_type"], submitted.astimezone(POLICY_TZ).date())
    deadline = request_deadline(pol, due)

    present = {k for k, v in case["facts"].items() if v not in (None, "")}
    missing = [f for f in pol["required_facts"] if f not in present and f != "assessment_due"]
    on_time = submitted <= deadline

    exc = case.get("exception")
    exc_ok = exc in policies["authorized_exceptions"] if exc else False

    # Precedence: authorized exception > missing facts > late > ready
    if exc_ok:
        status = "human_review_exception"
    elif missing:
        status = "needs_clarification"
    elif not on_time:
        status = "flag_faculty_failed_rule"   # never decide; faculty decides
    else:
        status = "checklist_ready"

    return {"policy_id": pol["policy_id"], "policy_version": pol["version"],
            "deadline": deadline.isoformat(), "on_time": on_time,
            "missing_facts": missing, "status": status}

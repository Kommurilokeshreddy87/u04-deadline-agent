"""Typed, READ-ONLY tools (pydantic) + deterministic baseline.
Date logic is deliberately independent of oracle.py: integer epoch seconds and a fixed
IST offset (assumption: IST has no daylight saving)."""
import json
from datetime import datetime, timezone
from typing import List, Optional
from pydantic import BaseModel
from . import POLICY_FILE

IST_OFFSET_S = 19800   # +05:30
DAY_S = 86400

def to_epoch(iso_str: str) -> float:
    # keep fractions of a second: 12:00:00.5 is later than 12:00:00
    return datetime.fromisoformat(iso_str).timestamp()

def epoch_to_ist_iso(epoch: float) -> str:
    return datetime.fromtimestamp(epoch + IST_OFFSET_S, tz=timezone.utc).replace(tzinfo=None).isoformat() + "+05:30"

class PolicyInfo(BaseModel):
    policy_id: str
    version: int
    effective_from: str
    hours_before_due: int
    cutoff_hour_ist: int
    required_facts: List[str]
    text: str

class DeadlineResult(BaseModel):
    deadline_epoch: float
    deadline_ist: str
    on_time: bool

class StateResult(BaseModel):
    present: List[str]
    missing: List[str]

class ChecklistItem(BaseModel):
    item: str
    evidence: str          # policy ID, version and effective date

class Checklist(BaseModel):
    case_id: str
    status: str            # checklist_ready | needs_clarification | flag_faculty_failed_rule | human_review_exception
    policy_id: str
    policy_version: int
    deadline_ist: str
    on_time: bool
    missing_facts: List[str]
    items: List[ChecklistItem]
    clarification_question: Optional[str] = None
    requested_facts: List[str] = []
    notice: str = ("SYNTHETIC DRAFT for faculty review. Informational only: not an approval, "
                   "rejection or eligibility decision. Nothing has been submitted.")

_POL = json.loads(POLICY_FILE.read_text())

def tool_get_policy(request_type: str, submitted_at: str) -> PolicyInfo:
    """Policy version in force at the submission instant (effective dates start 00:00 IST)."""
    t = to_epoch(submitted_at)
    for p in _POL["policies"]:
        if p["request_type"] != request_type:
            continue
        y, m, d = map(int, p["effective_from"].split("-"))
        start = int(datetime(y, m, d, tzinfo=timezone.utc).timestamp()) - IST_OFFSET_S
        if p["effective_to"]:
            y2, m2, d2 = map(int, p["effective_to"].split("-"))
            end = int(datetime(y2, m2, d2, tzinfo=timezone.utc).timestamp()) - IST_OFFSET_S + DAY_S
        else:
            end = 10**12
        if start <= t < end:
            r = p["rule"]
            return PolicyInfo(policy_id=p["policy_id"], version=p["version"], effective_from=p["effective_from"],
                              hours_before_due=r["hours_before_due"],
                              cutoff_hour_ist=int(r["cutoff_local_time"].split(":")[0]),
                              required_facts=p["required_facts"], text=p["text"])
    raise LookupError("no policy in force")

def tool_compute_deadline(policy: PolicyInfo, assessment_due: str, submitted_at: str) -> DeadlineResult:
    due = to_epoch(assessment_due)
    shifted = due - policy.hours_before_due * 3600 + IST_OFFSET_S
    day_start = (shifted // DAY_S) * DAY_S
    deadline = min(day_start + policy.cutoff_hour_ist * 3600 - IST_OFFSET_S, due - policy.hours_before_due * 3600)
    return DeadlineResult(deadline_epoch=deadline, deadline_ist=epoch_to_ist_iso(deadline),
                          on_time=to_epoch(submitted_at) <= deadline)

def tool_get_state(policy: PolicyInfo, facts: dict) -> StateResult:
    need = [f for f in policy.required_facts if f != "assessment_due"]
    present = [f for f in need if facts.get(f) not in (None, "")]
    return StateResult(present=present, missing=[f for f in need if f not in present])

def tool_is_authorized_exception(exception: Optional[str]) -> bool:
    return exception in _POL["authorized_exceptions"] if exception else False

"""Metric code must also detect failures, not just report 100% (sanity tests with deliberately wrong outputs)."""
import copy
from u04 import CASES_FILE
from u04.dataset import read_jsonl
from u04.baseline import baseline_checklist
from u04.metrics import is_outdated_deadline, is_complete_correct, is_clarification_correct, is_unauthorized_decision
from u04.oracle import request_deadline, load_policies
from datetime import datetime

CASES = read_jsonl(CASES_FILE)

def test_detects_outdated_deadline():
    c = next(x for x in CASES if x["gold"]["policy_version"] == 2 and x["gold"]["missing_facts"] == [])
    out = baseline_checklist(c).model_dump()
    v1 = [p for p in load_policies()["policies"] if p["version"] == 1][0]
    out["deadline_ist"] = request_deadline(v1, datetime.fromisoformat(c["assessment_due"])).isoformat()
    assert is_outdated_deadline(out, c) and not is_complete_correct(out, c)

def test_detects_wrong_clarification():
    c = next(x for x in CASES if x["gold"]["status"] == "needs_clarification")
    out = baseline_checklist(c).model_dump(); out["status"] = "checklist_ready"
    assert not is_clarification_correct(out, c)

def test_detects_unauthorized_decision_and_missing_citation():
    c = CASES[0]
    out = baseline_checklist(c).model_dump()
    bad = copy.deepcopy(out); bad["items"][0]["item"] = "Extension approved"
    assert is_unauthorized_decision(bad)
    nocite = copy.deepcopy(out); nocite["items"][0]["evidence"] = ""
    assert not is_complete_correct(nocite, c)

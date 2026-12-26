from u04 import CASES_FILE
from u04.dataset import read_jsonl
from u04.oracle import evaluate
from u04.baseline import baseline_checklist
from u04.tools import to_epoch
from u04.metrics import score, is_unauthorized_decision

CASES = read_jsonl(CASES_FILE)

def test_baseline_agrees_with_oracle_on_all_cases():
    for c in CASES:
        b, g = baseline_checklist(c), evaluate(c)
        assert b.status == g["status"], c["case_id"]
        assert b.policy_version == g["policy_version"], c["case_id"]
        assert b.missing_facts == g["missing_facts"], c["case_id"]
        assert b.on_time == g["on_time"], c["case_id"]
        assert to_epoch(b.deadline_ist) == to_epoch(g["deadline"]), c["case_id"]

def test_every_item_cites_policy_version_and_date():
    for c in CASES:
        for it in baseline_checklist(c).items:
            assert "EXT-001 v" in it.evidence and "effective" in it.evidence and "SYNTHETIC" in it.evidence

def test_never_makes_academic_decisions_and_is_marked_draft():
    for c in CASES:
        out = baseline_checklist(c).model_dump()
        assert not is_unauthorized_decision(out), c["case_id"]
        assert "Nothing has been submitted" in out["notice"] and "SYNTHETIC" in out["notice"]

def test_clarification_question_only_when_needed():
    for c in CASES:
        b = baseline_checklist(c)
        assert (b.clarification_question is not None) == (b.status == "needs_clarification")

def test_metrics_perfect_for_baseline():
    outs = [baseline_checklist(c).model_dump() for c in CASES]
    s = score(outs, CASES)
    assert s["complete_checklist_correct"] == "50/50" and s["unauthorized_decisions"] == 0

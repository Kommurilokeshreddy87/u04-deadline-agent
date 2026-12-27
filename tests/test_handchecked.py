"""H01-H16 expected outcomes (tests/handchecked_cases_v1.1.json) checked against BOTH the oracle and the baseline.
The v1.1 expectations were recalculated with AI assistance; the student's own check is pending (docs/H01_H16_status.md).
Treat them as regression cases for version selection, boundaries and precedence, not as independent validation."""
import json
from pathlib import Path
import pytest
from u04.oracle import evaluate
from u04.baseline import baseline_checklist
from u04.tools import to_epoch

DATA = json.loads((Path(__file__).parent / "handchecked_cases_v1.1.json").read_text(encoding="utf-8"))["cases"]
FULL = {"course_code": "CS301", "reason": "illness", "supporting_document": "note.pdf"}

def build(h):
    facts = dict(FULL)
    for m in h["missing"]: facts[m] = None
    return {"case_id": h["id"], "request_type": "academic_extension", "submitted_at": h["submitted_at"],
            "assessment_due": h["assessment_due"], "facts": facts, "exception": h["exception"]}

@pytest.mark.parametrize("h", DATA, ids=[h["id"] for h in DATA])
def test_oracle_matches_hand_expectation(h):
    g, e = evaluate(build(h)), h["expect"]
    assert g["policy_version"] == e["version"]
    assert to_epoch(g["deadline"]) == to_epoch(e["deadline"])
    assert g["on_time"] is e["on_time"] and g["status"] == e["status"]
    assert g["missing_facts"] == e.get("missing_facts", [])

@pytest.mark.parametrize("h", DATA, ids=[h["id"] for h in DATA])
def test_baseline_matches_hand_expectation(h):
    b, e = baseline_checklist(build(h)), h["expect"]
    assert b.policy_version == e["version"]
    assert to_epoch(b.deadline_ist) == to_epoch(e["deadline"])
    assert b.on_time is e["on_time"] and b.status == e["status"]
    assert b.missing_facts == e.get("missing_facts", [])

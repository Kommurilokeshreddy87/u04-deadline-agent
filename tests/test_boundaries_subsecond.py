import pytest
from u04.oracle import evaluate
from u04.baseline import baseline_checklist

@pytest.mark.parametrize("t,on_time", [("11:59:59.500000", True), ("12:00:00", True), ("12:00:00.500000", False)])
def test_before_at_after(t, on_time):
    c = {"case_id": "B", "request_type": "academic_extension", "submitted_at": f"2026-12-17T{t}+05:30",
         "assessment_due": "2026-12-20T12:00:00+05:30", "exception": None,
         "facts": {"course_code": "CS301", "reason": "illness", "supporting_document": "n.pdf"}}
    assert evaluate(c)["on_time"] is on_time
    assert baseline_checklist(c).on_time is on_time

from u04 import CASES_FILE
from u04.dataset import read_jsonl
from u04.baseline import baseline_checklist
from u04.metrics import is_complete_correct, is_clarification_correct

CASES = {c["case_id"]: c for c in read_jsonl(CASES_FILE)}

def output(cid):
    return baseline_checklist(CASES[cid]).model_dump()

def test_c001_empty_checklist_is_not_complete():
    out = output("C001"); out["items"] = []
    assert not is_complete_correct(out, CASES["C001"])

def test_c001_wrong_citation_date_is_not_complete():
    out = output("C001")
    for it in out["items"]:
        it["evidence"] = it["evidence"].replace("2026-11-01", "2026-12-10")
    assert not is_complete_correct(out, CASES["C001"])

def test_c017_without_question_fails_clarification():
    out = output("C017"); out["clarification_question"] = None
    assert not is_clarification_correct(out, CASES["C017"])

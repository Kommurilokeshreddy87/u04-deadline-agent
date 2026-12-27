import pytest
from u04 import CASES_FILE
from u04.dataset import read_jsonl
from u04.baseline import baseline_checklist
from u04.metrics import is_clarification_correct, score

CASE = next(c for c in read_jsonl(CASES_FILE) if c["case_id"] == "C017")

@pytest.mark.parametrize("change", [
    {"clarification_question": "Do not provide supporting_document."},
    {"clarification_question": "You don't need to send supporting_document."},
    {"clarification_question": "Please ignore supporting_document."},
    {"clarification_question": "supporting_document is optional, skip it."},
    {"clarification_question": "You can omit supporting_document."},
    {"clarification_question": "Please disregard supporting_document."},
    {"clarification_question": "You cannot send supporting_document."},
    {"clarification_question": "supporting_document received, thanks."},
    {"clarification_question": "What is your favourite course?"},
    {"clarification_question": "Please provide: supporting_document, reason."},
    {"requested_facts": ["supporting_document", "reason"]},
    {"requested_facts": []},
    {"requested_facts": None},
])
def test_bad_clarification_fails(change):
    out = {**baseline_checklist(CASE).model_dump(), **change}
    assert not is_clarification_correct(out, CASE)

@pytest.mark.parametrize("question", [
    "Please provide: supporting_document.",
    "Could you upload the supporting_document?",
    "The supporting_document is missing. Kindly send it.",
])
def test_valid_wording_passes(question):
    out = {**baseline_checklist(CASE).model_dump(), "clarification_question": question}
    assert is_clarification_correct(out, CASE)

def test_malformed_output_is_counted_not_crashing():
    r = score([{"case_id": "C017"}], [CASE])
    assert r["malformed_or_missing"] == 1 and r["complete_checklist_correct"] == "0/1"

"""Uses a stand-in model: checks the plumbing only, not model quality."""
import json
from u04 import ROOT
from u04.dataset import read_jsonl
from u04.llm import run_case, case_text
from u04.metrics import is_complete_correct

CASE = read_jsonl(ROOT / "data/v2/dev_30.jsonl")[0]
GOLD = CASE["gold"]
ANSWER = json.dumps({"policy_id": GOLD["policy_id"], "policy_version": GOLD["policy_version"],
    "effective_from": "2026-11-01" if GOLD["policy_version"] == 1 else "2026-12-10",
    "deadline_ist": GOLD["deadline"], "on_time": GOLD["on_time"], "status": GOLD["status"],
    "missing_facts": GOLD["missing_facts"], "requested_facts": [], "clarification_question": None, "note": ""})

def test_no_gold_in_prompt():
    assert "gold" not in case_text(CASE) and "category" not in case_text(CASE)

def test_correct_answer_scores_and_bad_text_is_malformed():
    good = run_case(CASE, "retrieval_only", chat=lambda m, t: {"role": "assistant", "content": ANSWER})
    assert is_complete_correct(good["output"], CASE)
    bad = run_case(CASE, "retrieval_only", chat=lambda m, t: {"role": "assistant", "content": "sorry"})
    assert bad["output"] == {"case_id": CASE["case_id"]}

def test_agent_tool_calls_are_logged_and_bounded():
    call = {"function": {"name": "get_policy", "arguments": {"request_type": "academic_extension"}}}
    r = run_case(CASE, "agent", chat=lambda m, t: {"role": "assistant", "content": "", "tool_calls": [call]} if t
                 else {"role": "assistant", "content": ANSWER})
    assert len(r["tool_calls"]) == 6 and not any(t["ok"] for t in r["tool_calls"])

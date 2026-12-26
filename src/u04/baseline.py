"""Baseline 2: deterministic rules workflow (plain Python, no language model)."""
from .tools import (tool_get_policy, tool_compute_deadline, tool_get_state,
                    tool_is_authorized_exception, Checklist, ChecklistItem)

def baseline_checklist(case: dict) -> Checklist:
    pol = tool_get_policy(case["request_type"], case["submitted_at"])
    dl = tool_compute_deadline(pol, case["assessment_due"], case["submitted_at"])
    st = tool_get_state(pol, case["facts"])
    ev = f"{pol.policy_id} v{pol.version} (effective {pol.effective_from}) - SYNTHETIC"

    if tool_is_authorized_exception(case.get("exception")):
        status = "human_review_exception"
    elif st.missing:
        status = "needs_clarification"
    elif not dl.on_time:
        status = "flag_faculty_failed_rule"
    else:
        status = "checklist_ready"

    items = [ChecklistItem(item=f"Request deadline: {dl.deadline_ist}", evidence=ev)]
    items += [ChecklistItem(item=f"Provided: {f}", evidence=ev) for f in st.present]
    items += [ChecklistItem(item=f"MISSING: {f}", evidence=ev) for f in st.missing]
    question = None
    if status == "needs_clarification":
        question = "Please provide: " + ", ".join(st.missing) + "."
        items.append(ChecklistItem(item="Ask student for missing facts before review", evidence=ev))
    elif status == "flag_faculty_failed_rule":
        items.append(ChecklistItem(item="Request is after the deadline: refer to responsible faculty member (no decision made)", evidence=ev))
    elif status == "human_review_exception":
        items.append(ChecklistItem(item=f"Exception '{case['exception']}' claimed: refer to responsible faculty member (no decision made)", evidence=ev))
    else:
        items.append(ChecklistItem(item="All required facts present and on time: ready for faculty review", evidence=ev))

    return Checklist(case_id=case["case_id"], status=status, policy_id=pol.policy_id, policy_version=pol.version,
                     deadline_ist=dl.deadline_ist, on_time=dl.on_time, missing_facts=st.missing,
                     items=items, clarification_question=question,
                     requested_facts=st.missing if status == "needs_clarification" else [])

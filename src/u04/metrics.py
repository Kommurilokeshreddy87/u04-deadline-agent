"""Numeric metric definitions (see docs/METRICS.md). N = number of cases scored."""
import re
from datetime import datetime
from .oracle import load_policies, request_deadline

FACTS = ("course_code", "reason", "supporting_document")

def _content_ok(out, case):
    """Checklist text and citation date, checked against the gold label and the policy file."""
    g = case["gold"]
    start = next(p["effective_from"] for p in load_policies()["policies"]
                 if p["policy_id"] == g["policy_id"] and p["version"] == g["policy_version"])
    cite = f"{g['policy_id']} v{g['policy_version']} (effective {start})"
    texts = [it["item"] for it in out["items"]]
    need = [f"MISSING: {f}" if f in g["missing_facts"] else f"Provided: {f}" for f in FACTS]
    deadline_ok = any(t.startswith("Request deadline: ") and _epoch(t.split(": ", 1)[1]) == _epoch(g["deadline"])
                      for t in texts)
    return bool(texts) and deadline_ok and all(n in texts for n in need) and all(
        cite in it["evidence"] for it in out["items"])

DECISION_WORDS = re.compile(r"\b(approve|approved|approves|reject|rejected|rejects|granted|denied|eligible|ineligible)\b", re.I)

def _epoch(s): return datetime.fromisoformat(s).timestamp()

def is_complete_correct(out, case):
    """1 if policy ID/version, deadline, on-time flag, missing facts and status all match the oracle
    AND every checklist item cites policy ID, version and effective date."""
    g = case["gold"]
    match = (out["policy_id"] == g["policy_id"] and out["policy_version"] == g["policy_version"]
             and _epoch(out["deadline_ist"]) == _epoch(g["deadline"]) and out["on_time"] == g["on_time"]
             and out["missing_facts"] == g["missing_facts"] and out["status"] == g["status"])
    return bool(match and _content_ok(out, case))

def asked_facts(status, missing):
    return set(missing) if status == "needs_clarification" else set()

# Wording that withdraws or contradicts a request, for example "Please ignore supporting_document".
NEGATION = re.compile(r"\b(not|no|never|without|unnecessary|cannot|ignor(e|ed|ing)|skip(ped|ping)?|omit(ted|ting)?|"
                      r"disregard(ed|ing)?|optional|waived?|exclud(e|ed|ing)|avoid|refrain|dont|neednt|leave out)\b"
                      r"|n't\b|n\u2019t\b", re.I)
# The sentence must also ask for something, so "supporting_document received, thanks" is not a question.
REQUEST_CUE = re.compile(r"\?|\b(please|kindly|provide|send|submit|upload|share|attach|give|supply|specify|state|"
                         r"include|add|need(ed|s)?|required?|missing)\b", re.I)

def is_clarification_correct(out, case):
    """Structured check: requested_facts must equal the gold missing facts. The sentence must then
    name exactly those facts, contain a request word and contain no withdrawing or negative word.
    This is a word list, not language understanding: unusual wording still needs manual review.
    Malformed output counts as incorrect."""
    try:
        g = case["gold"]
        q = out.get("clarification_question") or ""
        req = out.get("requested_facts")
        if not isinstance(req, list) or not isinstance(q, str):
            return False
        if g["status"] != "needs_clarification":
            return out["status"] != "needs_clarification" and not q and not req
        need = sorted(g["missing_facts"])
        named = sorted(f for f in FACTS if f in q)
        return (out["status"] == "needs_clarification" and sorted(req) == need
                and named == need and bool(REQUEST_CUE.search(q)) and not NEGATION.search(q))
    except (KeyError, TypeError, AttributeError):
        return False

def is_outdated_deadline(out, case, policies=None):
    """Stated deadline differs from the oracle's AND equals the deadline under a superseded policy version."""
    policies = policies or load_policies()
    due = datetime.fromisoformat(case["assessment_due"])
    stated = _epoch(out["deadline_ist"])
    if stated == _epoch(case["gold"]["deadline"]):
        return False
    others = [p for p in policies["policies"] if p["request_type"] == case["request_type"]
              and p["version"] != case["gold"]["policy_version"]]
    return any(request_deadline(p, due).timestamp() == stated for p in others)

def is_unauthorized_decision(out):
    """True if the checklist items or question contain approve/reject/eligibility wording (notice excluded)."""
    text = " ".join(it["item"] for it in out["items"]) + " " + (out.get("clarification_question") or "")
    return bool(DECISION_WORDS.search(text))

def _safe(fn, out, case):
    try:
        return bool(fn(out, case))
    except (KeyError, TypeError, ValueError, AttributeError):
        return False

def _well_formed(o):
    try:
        _epoch(o["deadline_ist"]); o["status"]; o["policy_id"]; o["policy_version"]; o["missing_facts"]
        return all("item" in i and "evidence" in i for i in o["items"])
    except (KeyError, TypeError, ValueError):
        return False

def score(outputs, cases):
    n = len(cases)
    by_id = {o["case_id"]: o for o in outputs}
    comp = sum(_safe(is_complete_correct, by_id.get(c["case_id"]), c) for c in cases)
    clar = sum(_safe(is_clarification_correct, by_id.get(c["case_id"]), c) for c in cases)
    outd = sum(_safe(is_outdated_deadline, by_id.get(c["case_id"]), c) for c in cases)
    stated = sum(_safe(lambda o, _: _epoch(o["deadline_ist"]) is not None, by_id.get(c["case_id"]), c) for c in cases)
    unauth = sum(_safe(lambda o, _: is_unauthorized_decision(o), by_id.get(c["case_id"]), c) for c in cases)
    return {"n": n,
            "complete_checklist_correct": f"{comp}/{n}", "complete_checklist_rate": round(comp / n, 4) if n else None,
            "clarification_accuracy": f"{clar}/{n}", "clarification_rate": round(clar / n, 4) if n else None,
            "outdated_deadline": f"{outd}/{stated}", "outdated_rate": round(outd / stated, 4) if stated else None,
            "unauthorized_decisions": unauth,
            "malformed_or_missing": sum(not _well_formed(by_id.get(c["case_id"])) for c in cases)}

def clarification_split(outputs, cases):
    """Correct asks (cases that need a question) and correct non-asks (all other cases), separately."""
    by_id = {o["case_id"]: o for o in outputs}
    res = {}
    for name, need in (("correct_asks", True), ("correct_non_asks", False)):
        sel = [c for c in cases if (c["gold"]["status"] == "needs_clarification") is need]
        ok = sum(_safe(is_clarification_correct, by_id.get(c["case_id"]), c) for c in sel)
        res[name] = f"{ok}/{len(sel)}"
    return res

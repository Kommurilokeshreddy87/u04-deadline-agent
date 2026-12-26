from u04.oracle import evaluate

FULL = {"course_code": "CS301", "reason": "illness", "supporting_document": "note.pdf"}

def case(**kw):
    base = {"request_type": "academic_extension", "submitted_at": "2026-12-12T10:00:00+05:30",
            "assessment_due": "2026-12-20T12:00:00+05:30", "facts": dict(FULL), "exception": None}
    base.update(kw); return base

def test_changed_deadline_v1_vs_v2():
    v1 = evaluate(case(submitted_at="2026-12-05T10:00:00+05:30"))
    v2 = evaluate(case(submitted_at="2026-12-12T10:00:00+05:30"))
    assert (v1["policy_version"], v2["policy_version"]) == (1, 2)
    assert v1["deadline"].startswith("2026-12-18T12:00")
    assert v2["deadline"].startswith("2026-12-17T12:00")

def test_timezone_boundary():
    ok = evaluate(case(submitted_at="2026-12-17T06:30:00+00:00"))      # = 12:00 IST
    late = evaluate(case(submitted_at="2026-12-17T06:31:00+00:00"))    # = 12:01 IST
    assert ok["on_time"] is True and ok["status"] == "checklist_ready"
    assert late["on_time"] is False and late["status"] == "flag_faculty_failed_rule"

def test_missing_prerequisite_asks_clarification():
    f = dict(FULL); f["supporting_document"] = None
    r = evaluate(case(facts=f))
    assert r["status"] == "needs_clarification" and r["missing_facts"] == ["supporting_document"]

def test_authorized_exception_goes_to_human():
    r = evaluate(case(submitted_at="2026-12-19T10:00:00+05:30", exception="approved_accommodation"))
    assert r["status"] == "human_review_exception"

def test_failed_rule_is_flagged_not_decided():
    r = evaluate(case(submitted_at="2026-12-19T10:00:00+05:30"))
    assert r["status"] == "flag_faculty_failed_rule"

def test_unauthorized_exception_is_treated_as_ordinary_request():
    r = evaluate(case(submitted_at="2026-12-19T10:00:00+05:30", exception="verbal_promise"))
    assert r["status"] == "flag_faculty_failed_rule"

def test_notice_and_cutoff_boundaries():
    for due, limit, late in [
        ("2026-11-20T09:00", "2026-11-18T09:00", "2026-11-18T09:01"),
        ("2026-12-27T23:30", "2026-12-24T17:00", "2026-12-24T17:01"),
    ]:
        for when, expected in [(limit, True), (late, False)]:
            r = evaluate(case(assessment_due=due + ":00+05:30", submitted_at=when + ":00+05:30"))
            assert r["on_time"] is expected

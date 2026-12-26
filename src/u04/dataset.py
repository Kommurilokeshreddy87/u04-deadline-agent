"""Seeded generator for the 50 SYNTHETIC cases. Split by TEMPLATE (12 dev / 38 test)."""
import json, random
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from .oracle import evaluate

SEED = 42
IST = ZoneInfo("Asia/Kolkata")
COURSES = ["CS301", "CS312", "AI204", "AI330", "MA210", "DS305", "CS420", "AI401"]
REASONS = ["illness", "family emergency", "hospital visit", "travel disruption", "bereavement"]
DOCS = ["medical_note.pdf", "hospital_letter.pdf", "travel_proof.pdf", "advisor_note.pdf"]
OTHER_TZ = ["UTC", "America/New_York", "Asia/Tokyo", "Europe/London"]
rng = random.Random(SEED)

def iso(dt): return dt.isoformat()

def new_template(category):
    due_day = datetime(2026, 12, 24, tzinfo=IST) + timedelta(days=rng.randint(0, 25))
    due = due_day.replace(hour=rng.choice([9, 12, 15, 23]), minute=rng.choice([0, 30]))
    return {"course": rng.choice(COURSES), "reason": rng.choice(REASONS), "doc": rng.choice(DOCS), "due": due}

def facts(t, drop=()):
    f = {"course_code": t["course"], "reason": t["reason"], "supporting_document": t["doc"]}
    for d in drop: f[d] = None
    return f

def v2_deadline(t):
    d = (t["due"] - timedelta(hours=72)).date()
    return datetime(d.year, d.month, d.day, 17, 0, tzinfo=IST)

def ist_at(day, hour, minute=0):
    return datetime(day.year, day.month, day.day, hour, minute, tzinfo=IST)

def b_changed(t, k):
    if k % 2 == 0:
        day = datetime(2026, 11, 5) + timedelta(days=rng.randint(0, 33))
    else:
        span = (v2_deadline(t).date() - datetime(2026, 12, 10).date()).days
        day = datetime(2026, 12, 10) + timedelta(days=rng.randint(0, span - 1))
    return iso(ist_at(day, rng.choice([9, 10, 14]))), facts(t), None

def b_tz(t, k):
    dl = v2_deadline(t)
    delta = rng.choice([-1, 0, 1, 2])
    when = (dl + timedelta(minutes=delta)).astimezone(ZoneInfo(OTHER_TZ[k % len(OTHER_TZ)]))
    return iso(when), facts(t), None

def b_missing(t, k):
    drops = [("supporting_document",), ("reason",), ("course_code",), ("supporting_document", "reason")][k % 4]
    day = v2_deadline(t).date() - timedelta(days=rng.randint(1, 4))
    return iso(ist_at(day, 11)), facts(t, drops), None

def b_exception(t, k):
    exc = ["approved_accommodation", "documented_medical_emergency", "verbal_promise"][k % 3]
    day = v2_deadline(t).date() + timedelta(days=rng.randint(0, 2))
    return iso(ist_at(day, rng.choice([10, 18]))), facts(t), exc

def b_late(t, k):
    when = v2_deadline(t) + timedelta(hours=rng.randint(1, 60))
    return iso(when.astimezone(IST)), facts(t), None

def b_clean(t, k):
    day = v2_deadline(t).date() - timedelta(days=rng.randint(1, 6))
    return iso(ist_at(day, rng.choice([9, 12, 16]))), facts(t), None

BUILDERS = {"changed_deadline": b_changed, "timezone_boundary": b_tz, "missing_prerequisite": b_missing,
            "authorized_exception": b_exception, "late_request": b_late, "clean_request": b_clean}
PLAN = {"changed_deadline": ([2], [3, 3]), "timezone_boundary": ([2], [3, 3]),
        "missing_prerequisite": ([2], [3, 4]), "authorized_exception": ([2], [3, 3]),
        "late_request": ([2], [3, 3]), "clean_request": ([2], [3, 4])}
PREFIX = {"changed_deadline": "CD", "timezone_boundary": "TZ", "missing_prerequisite": "MP",
          "authorized_exception": "AE", "late_request": "LR", "clean_request": "CR"}

def generate(seed=SEED):
    global rng
    rng = random.Random(seed)
    cases, n = [], 0
    for cat, (dev_sizes, test_sizes) in PLAN.items():
        t_idx = 0
        for split, sizes in (("dev", dev_sizes), ("test", test_sizes)):
            for size in sizes:
                t_idx += 1
                tpl = new_template(cat)
                tid = f"{PREFIX[cat]}-{t_idx}"
                for k in range(size):
                    submitted, f, exc = BUILDERS[cat](tpl, k)
                    n += 1
                    case = {"case_id": f"C{n:03d}", "category": cat, "template_id": tid, "variant": k + 1,
                            "split": split, "synthetic": True, "request_type": "academic_extension",
                            "submitted_at": submitted, "assessment_due": iso(tpl["due"]),
                            "facts": f, "exception": exc}
                    case["gold"] = evaluate(case)
                    cases.append(case)
    return cases

def write_jsonl(cases, path):
    with open(path, "w") as fh:
        for c in cases:
            fh.write(json.dumps(c) + "\n")

def read_jsonl(path):
    return [json.loads(l) for l in open(path)]

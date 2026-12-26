"""SYNTHETIC 120-case set v2.0: 30 dev (12 existing dev cases + 18 new) and 90 new final cases.
One-time, seeded; refuses to overwrite. Labels come from the oracle and are NOT hand-verified."""
import sys, json, random, csv
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from u04 import ROOT, CASES_FILE
from u04.dataset import read_jsonl, write_jsonl, COURSES, REASONS, DOCS, IST
from u04.oracle import evaluate
from u04.integrity import sha256_file

OUT = ROOT / "data" / "v2"
if (OUT / "HASHES.json").exists():
    sys.exit("REFUSED: data/v2 is already frozen.")
rng = random.Random(20261226)
old = read_jsonl(CASES_FILE)
used_due = {datetime.fromisoformat(c["assessment_due"]) for c in old}

def new_due():
    while True:
        d = datetime(2027, 1, 4, tzinfo=IST) + timedelta(days=rng.randint(0, 80))
        d = d.replace(hour=rng.choice([8, 9, 11, 14, 16, 18, 21, 23]), minute=rng.choice([0, 15, 30, 45]))
        if d not in used_due:
            used_due.add(d); return d

def deadline(due):  # v2: earlier of 72 h notice and 17:00 that day
    n = due - timedelta(hours=72)
    return min(n, n.replace(hour=17, minute=0))

def utc(x): return x.astimezone(timezone.utc)

def variants(cat, i, due):
    """Three (submitted_at, dropped facts, exception) tuples."""
    d = deadline(due); early = d - timedelta(days=rng.randint(1, 5))
    fact = ["supporting_document", "reason", "course_code"][i % 3]
    if cat == "changed_deadline":
        v1 = datetime(2026, 11, 3, 10, tzinfo=IST) + timedelta(days=rng.randint(0, 34))
        return [(v1, (), None), (datetime(2026, 12, 9, 23, 59, 59, tzinfo=IST), (), None),
                (datetime(2026, 12, 10, 0, 0, tzinfo=IST), (), None)]
    if cat == "timezone_boundary":
        edge = datetime(2026, 12, 10, tzinfo=IST) - timedelta(seconds=i % 2)
        return [(utc(edge), (), None), (utc(d), (), None), (utc(d + timedelta(seconds=1)), (), None)]
    if cat == "missing_prerequisite":
        return [(early, (fact,), None), (early, ("supporting_document", "reason"), None),
                (d + timedelta(hours=rng.randint(1, 20)), (fact,), None)]
    if cat == "authorized_exception":
        exc = ["approved_accommodation", "documented_medical_emergency"][i % 2]
        late = d + timedelta(hours=rng.randint(1, 30))
        return [(late, (), exc), (late, (fact,), exc), (late, (), "verbal_promise")]
    if cat == "late_request":
        return [(d, (), None), (d + timedelta(microseconds=500000), (), None),
                (d + timedelta(hours=rng.randint(1, 40)), (), None)]
    return [(early, (), None), (d - timedelta(seconds=1), (), None), (d - timedelta(days=7), (), "verbal_promise")]

CATS = ["changed_deadline", "timezone_boundary", "missing_prerequisite",
        "authorized_exception", "late_request", "clean_request"]

def build(split, per_cat, start):
    cases, n = [], start
    for cat in CATS:
        for i in range(per_cat):
            due = new_due(); tid = f"V2-{split}-{cat}-{i+1}"
            base = {"course_code": rng.choice(COURSES), "reason": rng.choice(REASONS), "supporting_document": rng.choice(DOCS)}
            for k, (sub, drop, exc) in enumerate(variants(cat, i, due), 1):
                n += 1
                c = {"case_id": f"N{n:03d}", "category": cat, "template_id": tid, "variant": k, "split": split,
                     "synthetic": True, "request_type": "academic_extension", "submitted_at": sub.isoformat(),
                     "assessment_due": due.isoformat(), "exception": exc,
                     "facts": {f: (None if f in drop else v) for f, v in base.items()}}
                c["gold"] = evaluate(c); cases.append(c)
    return cases

dev = [c for c in old if c["split"] == "dev"] + build("dev", 1, 0)
final = build("final", 5, 18)
OUT.mkdir(parents=True, exist_ok=True)
files = {"dev_30.jsonl": dev, "final_90.jsonl": final}
for name, cs in files.items():
    write_jsonl(cs, OUT / name)
with open(OUT / "label_review_blank.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["case_id", "split", "submitted_at", "assessment_due", "course_code", "reason", "supporting_document",
                "exception", "my_policy_version", "my_deadline", "my_status", "date", "initials"])
    for c in dev + final:
        w.writerow([c["case_id"], c["split"], c["submitted_at"], c["assessment_due"], *c["facts"].values(), c["exception"]] + [""] * 5)
(OUT / "HASHES.json").write_text(json.dumps({f"data/v2/{n}": sha256_file(OUT / n) for n in files}, indent=2) + "\n")
print(len(dev), len(final))

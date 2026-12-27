"""Ordinary evaluation. READS the frozen files, VERIFIES their hashes, scores the baseline against the
oracle and saves results. It never regenerates or modifies data/ or PROVENANCE.json.
Usage (repo root):  python scripts/evaluate.py"""
import sys, json, platform, collections, importlib.metadata as md
from pathlib import Path
from datetime import datetime, timezone
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from u04 import ROOT, CASES_FILE, FROZEN_HASHES_FILE
from u04.integrity import sha256_file, verify_frozen
from u04.dataset import read_jsonl
from u04.oracle import evaluate
from u04.baseline import baseline_checklist
from u04.tools import to_epoch
from u04.metrics import score

problems = verify_frozen(FROZEN_HASHES_FILE, ROOT)
if problems:
    sys.exit("REFUSED - frozen files do not match their recorded hashes:\n  " + "\n  ".join(problems))
print("Hash verification: OK (policies.json and cases_50_v1.1.jsonl match data/FROZEN_HASHES.json)")

cases = read_jsonl(CASES_FILE)
print(f"Dataset: {len(cases)} cases | by split {dict(collections.Counter(c['split'] for c in cases))}")
outputs, mismatch = [], []
for c in cases:
    b = baseline_checklist(c); outputs.append(b.model_dump()); g = evaluate(c)
    ok = (b.status == g["status"] and b.policy_version == g["policy_version"] and b.missing_facts == g["missing_facts"]
          and b.on_time == g["on_time"] and to_epoch(b.deadline_ist) == to_epoch(g["deadline"]))
    if not ok: mismatch.append(c["case_id"])
print(f"Baseline vs oracle: {len(cases) - len(mismatch)}/{len(cases)} cases agree", mismatch or "")
print("NOTE: this checks date arithmetic only; oracle and baseline share the policy file and status precedence.")

res = ROOT / "results" / "v1.3"; res.mkdir(parents=True, exist_ok=True)
(res / "baseline_outputs.json").write_text(json.dumps(outputs, indent=2), encoding="utf-8", newline="\n")
scores = {}
for s in ("all", "dev", "test"):
    sel = [c for c in cases if s in ("all", c["split"])]
    ids = {c["case_id"] for c in sel}
    scores[s] = score([o for o in outputs if o["case_id"] in ids], sel)
    print(f"Baseline metrics [{s}]:", scores[s])
(res / "baseline_metrics.json").write_text(json.dumps(scores, indent=2), encoding="utf-8", newline="\n")

code_files = sorted(list((ROOT / "src" / "u04").glob("*.py")) + list((ROOT / "scripts").glob("*.py")))
pk = ["pydantic", "pydantic_core", "pytest", "openpyxl", "tzdata"]
record = {"run_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
          "command": "python scripts/evaluate.py", "python": platform.python_version(), "platform": platform.platform(),
          "packages": {k: md.version(k) for k in pk},
          "frozen_hashes_file_sha256": sha256_file(FROZEN_HASHES_FILE),
          "code_version_sha256": {f.relative_to(ROOT).as_posix(): sha256_file(f) for f in code_files},
          "agreement": f"{len(cases) - len(mismatch)}/{len(cases)}"}
(res / "run_record.json").write_text(json.dumps(record, indent=2), encoding="utf-8", newline="\n")
print("Wrote results/v1.3/baseline_outputs.json, baseline_metrics.json, run_record.json")

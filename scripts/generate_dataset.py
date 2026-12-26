"""ONE-TIME dataset generation. Writes data/cases_50_v1.1.jsonl and data/FROZEN_HASHES.json.
Ordinary evaluation must NOT use this script (use scripts/evaluate.py).
Refuses to overwrite an existing frozen dataset unless --force is given (and then the change must be
logged in PROJECT_DIARY.md)."""
import sys, json
from pathlib import Path
from datetime import date
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from u04 import ROOT, POLICY_FILE, CASES_FILE, FROZEN_HASHES_FILE
from u04.dataset import generate, write_jsonl, SEED
from u04.integrity import sha256_file

if FROZEN_HASHES_FILE.exists() and "--force" not in sys.argv:
    sys.exit("REFUSED: data/FROZEN_HASHES.json exists, so the dataset is frozen. Use --force only if you "
             "intend to create a NEW dataset and will record that in PROJECT_DIARY.md.")
cases = generate()
write_jsonl(cases, CASES_FILE)
rec = {"note": "Frozen on the date below. SHA-256 after CRLF->LF. scripts/evaluate.py refuses to run if any hash differs.",
       "frozen_on": date.today().isoformat(), "seed": SEED, "n_cases": len(cases),
       "files": {"data/policies.json": sha256_file(POLICY_FILE), "data/cases_50_v1.1.jsonl": sha256_file(CASES_FILE)}}
FROZEN_HASHES_FILE.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8", newline="\n")
print(f"Wrote {len(cases)} cases and {FROZEN_HASHES_FILE.relative_to(ROOT)}")

"""U04 - deadline-checking agent for academic requests (SYNTHETIC data only)."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
POLICY_FILE = ROOT / "data" / "policies.json"
CASES_FILE = ROOT / "data" / "cases_50_v1.1.jsonl"
FROZEN_HASHES_FILE = ROOT / "data" / "FROZEN_HASHES.json"

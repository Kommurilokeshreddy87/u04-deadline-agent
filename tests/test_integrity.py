import json, shutil, subprocess, sys
from pathlib import Path
from u04 import ROOT, FROZEN_HASHES_FILE
from u04.integrity import verify_frozen, sha256_file

def test_frozen_files_match_recorded_hashes():
    assert verify_frozen(FROZEN_HASHES_FILE, ROOT) == []

def test_verification_detects_a_changed_file(tmp_path):
    (tmp_path / "data").mkdir()
    for n in ("policies.json", "cases_50_v1.1.jsonl"): shutil.copy(ROOT / "data" / n, tmp_path / "data" / n)
    (tmp_path / "data" / "cases_50_v1.1.jsonl").write_text("tampered\n")
    assert any("cases_50_v1.1.jsonl" in p for p in verify_frozen(FROZEN_HASHES_FILE, tmp_path))

def test_generate_script_refuses_to_overwrite_frozen_dataset():
    before = sha256_file(ROOT / "data" / "cases_50_v1.1.jsonl")
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_dataset.py")], capture_output=True, text=True)
    assert r.returncode != 0 and "REFUSED" in (r.stdout + r.stderr)
    assert sha256_file(ROOT / "data" / "cases_50_v1.1.jsonl") == before

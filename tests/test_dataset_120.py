from u04 import ROOT
from u04.dataset import read_jsonl
from u04.integrity import sha256_file
from u04.baseline import baseline_checklist
from u04.metrics import score
import json

V2 = ROOT / "data" / "v2"
DEV, FINAL = read_jsonl(V2 / "dev_30.jsonl"), read_jsonl(V2 / "final_90.jsonl")

def test_counts_ids_and_separation():
    assert (len(DEV), len(FINAL)) == (30, 90)
    assert len({c["case_id"] for c in DEV + FINAL}) == 120
    for key in ("template_id", "assessment_due"):
        assert not {c[key] for c in DEV} & {c[key] for c in FINAL}

def test_frozen_hashes():
    for f, h in json.loads((V2 / "HASHES.json").read_text()).items():
        assert sha256_file(ROOT / f) == h

def test_baseline_on_dev_only():
    r = score([baseline_checklist(c).model_dump() for c in DEV], DEV)
    assert r["complete_checklist_correct"] == "30/30"

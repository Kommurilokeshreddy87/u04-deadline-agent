"""Usage: python scripts/run_llm.py            (DEVELOPMENT set, both methods)
        python scripts/run_llm.py --final    (reserved 90 cases: only after all methods are frozen)"""
import sys, json, statistics, urllib.request, platform
from datetime import datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from u04 import ROOT
from u04.dataset import read_jsonl
from u04.integrity import sha256_file, verify_frozen
from u04.baseline import baseline_checklist
from u04.metrics import score, clarification_split
from u04.llm import run_case, MODEL, OPTIONS

problems = verify_frozen(ROOT / "data/v2/FROZEN.json", ROOT)
if problems:
    sys.exit("REFUSED: " + "; ".join(problems))
split = "final_90" if "--final" in sys.argv else "dev_30"
cases = read_jsonl(ROOT / "data" / "v2" / f"{split}.jsonl")
out = ROOT / "results" / "llm" / f"{split}_{datetime.now():%Y%m%d_%H%M%S}"
out.mkdir(parents=True)
summary = {"split": split, "model": MODEL, "options": OPTIONS, "python": platform.python_version(),
           "code_sha256": sha256_file(ROOT / "src/u04/llm.py"),
           "data_sha256": sha256_file(ROOT / "data" / "v2" / f"{split}.jsonl")}
det = [baseline_checklist(c).model_dump() for c in cases]
summary["deterministic"] = {**score(det, cases), **clarification_split(det, cases)}

for method in ("retrieval_only", "agent"):
    # unload the model so that the first case is a cold run
    urllib.request.urlopen(urllib.request.Request("http://localhost:11434/api/generate",
        json.dumps({"model": MODEL, "keep_alive": 0}).encode(), {"Content-Type": "application/json"}), timeout=60).read()
    runs = []
    with open(out / f"{method}.jsonl", "w", encoding="utf-8") as fh:
        for i, c in enumerate(cases, 1):
            r = run_case(c, method)
            runs.append(r)
            fh.write(json.dumps(r) + "\n"); fh.flush()
            print(method, f"{i}/{len(cases)}", c["case_id"], r["seconds"], "s", flush=True)
    outputs = [r["output"] for r in runs]
    calls = [t for r in runs for t in r["tool_calls"]]
    summary[method] = {**score(outputs, cases), **clarification_split(outputs, cases),
                       "tool_calls": len(calls), "failed_tool_calls": sum(not t["ok"] for t in calls),
                       "cold_seconds": runs[0]["seconds"],
                       "warm_median_seconds": statistics.median(r["seconds"] for r in runs[1:])}
(out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2))

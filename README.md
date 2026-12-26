# U04 - A deadline-checking agent for academic requests

**University Service Agents | Woxsen University | Student: Kommuri Lokesh Reddy (24WU0104071) | Mentor: Dr. C. Rajesh Babu**

> **SYNTHETIC data only.** All policies, cases and students are fictional. No real student data, no live campus systems, nothing is ever submitted. Every checklist is an informational DRAFT for faculty review, never an approval, rejection or eligibility decision.

## What it does
Given a fictional academic extension request, the system picks the policy version in force on the submission date, computes the request deadline (time zones handled), finds which required facts are missing, and prepares a checklist where every item cites policy ID, version and effective date. Four outcomes: `checklist_ready`, `needs_clarification`, `flag_faculty_failed_rule`, `human_review_exception`.

**Research question:** Does tool-grounded state lookup improve complete, policy-correct checklists compared with retrieval-only answering under changed deadlines?

![Architecture](docs/architecture.png)

## Status (17 Dec 2026)
| Component | State |
|---|---|
| Versioned synthetic policies (`data/policies.json`) | done |
| Gold date/policy oracle (`src/u04/oracle.py`) | done, 12/50 labels hand-verified |
| 50 synthetic cases, template-grouped split (`data/cases_50.jsonl`, Excel copy in `data/`) | done |
| Typed read-only tools + deterministic baseline B2 | **done** (50/50 agree with oracle) |
| Metrics (`src/u04/metrics.py`) | done, unit-tested |
| Retrieval-only baseline B1, local model, tool-grounded agent, Streamlit page | planned 21 Dec - 3 Jan |
| Scope: only academic extension requests (scholarship, research programme later or not at all) | see `docs/KNOWN_ISSUES.md` |

## Setup and run
Requires Python 3.10+ (tested on 3.12).
```bash
git clone <repo-url> && cd u04_project      # or unzip the archive
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/run_all.py        # regenerates data, runs oracle + baseline, scores, writes results/ and PROVENANCE.json
python -m pytest -v             # 21 tests
```
Expected: `Baseline vs oracle: 50/50 cases agree` and `21 passed`.

## Layout
```
README.md  PROJECT_DIARY.md  PROVENANCE.json  requirements.txt  .gitignore
data/        policies.json  cases_50_v1.1.jsonl  U04_synthetic_cases_50.xlsx (Cases, Summary, Policies, Validation_Log, AI_Assisted_v1.1)
src/u04/     __init__.py  oracle.py  tools.py  baseline.py  dataset.py  metrics.py
scripts/     run_all.py  make_manifest.py
tests/       conftest.py  test_oracle.py  test_baseline.py  test_dataset.py  test_metrics.py
results/     initial_test_results.txt  baseline_outputs.json  baseline_metrics.json
docs/        METRICS.md  MODEL_SETTINGS.md  KNOWN_ISSUES.md  validation_log.md  architecture.svg  architecture.png
```

## Key design decisions
- **Independent date logic.** The oracle uses `zoneinfo`/`datetime`; the tools use integer epoch seconds with a fixed IST offset. Both must agree on every case, but they share the policy file and the status precedence, so this tests date arithmetic only (see Known issues).
- **Precedence:** authorized exception > missing facts > late > ready. An unauthorized "exception" (for example `verbal_promise`) is treated as an ordinary request.
- **Missing facts versus failed rules:** a missing fact triggers a clarification question; a failed rule (late request) is flagged to faculty and not asked again.
- **Split by scenario template** so related cases never leak between development and test; test set frozen before any tuning.
- **Reproducibility:** fixed seed 42; `PROVENANCE.json` records file hashes, library versions and counts.

## Metrics and model
Numeric definitions: `docs/METRICS.md`. Local model and generation settings (model installed 17 Dec 2026, not yet run): `docs/MODEL_SETTINGS.md`.

## Roadmap
20 Dec package to mentor | 23 Dec first review | 3 Jan three systems built | 10 Jan full evaluation | **15 Jan evidence freeze** | 31 Jan manuscript draft | **7 Feb submission target** | 15 Feb completion review. Publication in a Scopus-indexed venue is mandatory.


## Update 26 Dec 2026 (supersedes older status text above)
- Timestamps keep fractions of a second. Clarification scoring uses `requested_facts` plus a negation/field-name check; paraphrased contradictions still need manual review.
- H01-H16 restored (v1.0 preserved, v1.1 separate). They are regression cases, not independent validation.
- Run `python scripts/evaluate.py` and `python -m pytest -v` (`run_all.py` removed).
- Pending: personal check of 12 dev cases, Windows rerun, repository access, B1, local-model agent, 120-case set. Current submission target: 15 Jan 2027.

- 26 Dec: 120-case set v2.0 (30 dev / 90 final) is in data/v2/; labels not yet independently reviewed. This supersedes the earlier "120-case set pending" notes.

- 26 Dec: retrieval-only and tool-grounded code added (scripts/run_llm.py); not yet run with the real model. This supersedes "not built" notes above.

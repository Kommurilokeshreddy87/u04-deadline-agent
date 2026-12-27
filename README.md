# U04 - A deadline-checking agent for academic requests

**University Service Agents | Woxsen University | Student: Kommuri Lokesh Reddy (24WU0104071) | Mentor: Dr. C. Rajesh Babu**

> **SYNTHETIC data only.** All policies, cases and students are fictional. No real student data, no live campus systems, nothing is ever submitted. Every checklist is an informational DRAFT for faculty review, never an approval, rejection or eligibility decision.

## What it does
Given a fictional academic extension request, the system picks the policy version in force on the submission date, computes the request deadline (time zones handled), finds which required facts are missing, and prepares a checklist where every item cites policy ID, version and effective date. Four outcomes: `checklist_ready`, `needs_clarification`, `flag_faculty_failed_rule`, `human_review_exception`.

**Research question:** Does tool-grounded state lookup improve complete, policy-correct checklists compared with retrieval-only answering under changed deadlines?

![Architecture](docs/architecture.png)

## Status (26 Dec 2026)
| Component | State |
|---|---|
| Versioned synthetic policies (`data/policies.json`) | done |
| Date/policy oracle (`src/u04/oracle.py`), date rule v1.1, fractions of a second kept | done |
| Typed read-only tools and deterministic baseline | done; agrees with the oracle on 50/50 regression cases (shared policy and precedence, so not independent validation) |
| Metrics (`src/u04/metrics.py`) | done, unit-tested; unusual clarification wording still needs manual review |
| 50-case set (`data/cases_50_v1.1.jsonl`) | done; regression evidence only |
| 120-case set (`data/v2/`: 30 development, 90 reserved final) | generated and hashed; labels not independently reviewed |
| H01-H16 | restored as regression cases; student check pending |
| Student's own calculation of the 12 development cases | **PENDING** (`docs/PERSONAL_VERIFICATION.md`) |
| Retrieval-only method | code done; **partial** run, 23 of 30 development cases (`docs/PARTIAL_LLM_RUN.md`) |
| Tool-grounded agent | code done; not yet run with the real model |
| Final 90 cases | no method scored on them |
| Windows rerun of the current code | **PENDING** (saved Windows log is the 23 Dec version, 21 tests) |

## Setup and run
Requires Python 3.10+ (current code tested on Linux; see `results/v1.3/`).
```bash
git clone https://github.com/Kommurilokeshreddy87/u04-deadline-agent
cd u04-deadline-agent
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/evaluate.py      # checks frozen hashes, scores the baseline, writes results/v1.3/
python -m pytest -v             # 82 tests
```
Expected: `Baseline vs oracle: 50/50 cases agree` and `82 passed`.

Language-model methods (needs Ollama with `llama3.2:3b`): `python scripts/run_llm.py` runs the 30 development cases only. Do not use `--final` until all methods are frozen.

## Layout
```
data/        policies, 50-case sets (v1.0, v1.1), Excel copy, frozen hashes
data/v2/     dev_30.jsonl, final_90.jsonl, hashes, blank label-review sheet
src/u04/     oracle, tools, baseline, llm, metrics, dataset, integrity
scripts/     evaluate.py  run_llm.py  generate_dataset.py  generate_120.py  make_manifest.py
tests/       automated tests, including H01-H16
results/     v1.3 (current baseline), v1.2 and earlier runs, llm/ (model runs)
results_v1.0/  original v1.0 results
docs/        metrics, model settings, known issues, method notes, verification sheets
```

## Key design decisions
- **Independent date logic.** The oracle uses `zoneinfo`/`datetime`; the tools use integer epoch seconds with a fixed IST offset. Both must agree on every case, but they share the policy file and the status precedence, so this tests date arithmetic only (see Known issues).
- **Precedence:** authorized exception > missing facts > late > ready. An unauthorized "exception" (for example `verbal_promise`) is treated as an ordinary request.
- **Missing facts versus failed rules:** a missing fact triggers a clarification question; a failed rule (late request) is flagged to faculty and not asked again.
- **Split by scenario template** so related cases never leak between development and test; test set frozen before any tuning.
- **Reproducibility:** fixed seed 42; `PROVENANCE.json` records file hashes, library versions and counts.

## Metrics and model
Numeric definitions: `docs/METRICS.md`. Local model and generation settings: `docs/MODEL_SETTINGS.md`.

## Schedule
27 Dec corrected checkpoint and saved tests | 30 Dec comparison tables, label checks, related work | 3 Jan complete first draft | 10 Jan evidence freeze | 15 Jan submission after mentor clearance | 15 Feb completion review.

## AI assistance
Claude (an AI assistant) was used to help draft and correct code and documents. Details are in `PROJECT_DIARY.md`.

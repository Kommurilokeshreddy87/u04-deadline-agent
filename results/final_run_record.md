# Final run record — U04 v1.1

Date: 23 December 2026

## Evaluation run
Command: `python scripts/run_all.py`

- Dataset: 50 synthetic cases
- Split: 12 development / 38 test
- Baseline vs oracle: 50/50 agreement
- Complete checklist correctness: 50/50 overall, 12/12 dev, 38/38 test
- Clarification accuracy: 50/50 overall, 12/12 dev, 38/38 test
- Outdated deadlines: 0/50
- Unauthorized decisions: 0

## Automated tests
Command: `python -m pytest -v`

- Result: **21 passed**
- Detailed Linux/container log: `results/test_log_23dec_linux.txt`
- Windows PowerShell 5.1 log supplied by student: `results/test_log_windows.txt` — **21 passed** (Python 3.11.9, pytest 9.2.0).

## Integrity
- Manifest generator: `scripts/make_manifest.py`
- SHA-256 of manifest generator at run-record preparation: `fcd7d9b798dda46d1ec93d47839b04a9bdc2050cebb38f2fd5f50c0f4607387f`
- Final file hashes are recorded in `MANIFEST.sha256`, including the manifest generator itself.
- The manifest excludes only `MANIFEST.sha256` itself; all other project files are listed.

## Outstanding student/mentor items
- The 12 development-case calculations in `docs/validation_log.md` and `data/U04_synthetic_cases_50.xlsx` are AI-assisted worked drafts. The student must independently recalculate and sign off before claiming independent validation.
- H01–H16 have not been created or supplied. No cases or results have been fabricated; see `docs/H01_H16_status.md`.
- Any further file edit requires rerunning the tests and `python scripts/make_manifest.py`.

## Update 26 Dec 2026 (supersedes the items above)
Commands: `python scripts/evaluate.py`; `python -m pytest -v`. Linux, Python 3.12.3: 67 passed in 0.19s. H01-H16 restored. Windows rerun pending.

## Update 26 Dec 2026, evening
Commands: `python scripts/evaluate.py`; `python -m pytest -v`. Linux: 82 passed. Baseline vs oracle 50/50. Outputs in `results/v1.3/`. Windows rerun and student checks pending.

# U04 Project Diary (cumulative - never delete earlier entries)

Student: Kommuri Lokesh Reddy | Register no.: 24WU0104071 | III B.Tech AIML | Mentor: Dr. C. Rajesh Babu
Project: U04 - A deadline-checking agent for academic requests (SYNTHETIC data only)

## Checkpoint schedule
| Date | Checkpoint |
|---|---|
| 20 Dec 2026 | First package emailed: repo, README, diagram, dataset, runnable baseline, tests with known failures |
| 23 Dec 2026 | First formal review |
| 3 Jan 2027 | Tools and the three systems built; dev-set results only |
| 10 Jan 2027 | Full evaluation on the frozen test set; tables and graphs |
| 15 Jan 2027 | Build and evaluation evidence FROZEN (code, dataset, raw results, logs) |
| 31 Jan 2027 | Manuscript draft written and reproduced, with mentor review |
| 7 Feb 2027 | Final checks and manuscript submission target |
| 15 Feb 2027 | Completion review |

## 13 Dec 2026 - Mentor feedback received
- Reviewed Week 1 feedback. Receipt matches the allocation journal; three-system comparison, versioned synthetic policies and read-only scope accepted.
- Refinements requested: model/version and settings; numeric metric definitions; independently validated oracle; template-grouped dev/test split; diary checkpoints; start with one request type.
- Acknowledgment email sent to the mentor. [Lokesh: add date/time sent.]

## 14-16 Dec 2026
- [Lokesh: write what you did on these days, even if small, for example reading the starting papers (tau-bench, ReAct, RAG), planning, setting up the laptop.]

## 17 Dec 2026 - Core workflow built
- Chose **academic extension requests** as the first and only request type for now (simplest deadline rule, covers all four required test scenarios).
- Wrote versioned SYNTHETIC policy EXT-001: v1 (1 Nov - 9 Dec, 48 h before due) and v2 (from 10 Dec, 72 h before due); cutoff 17:00 IST; supporting document required; authorized exceptions listed.
- Built the gold oracle (`src/u04/oracle.py`, zoneinfo/datetime) and 6 oracle tests.
- Decided to use **50 synthetic cases** for now (12 dev / 38 test), grouped by scenario template so related variants stay in one split; every category appears in both splits; seed 42. This is smaller than the 120 in the original plan.
- Built typed read-only tools with pydantic and a deterministic rules baseline (`src/u04/tools.py`, `baseline.py`). Date logic uses epoch arithmetic so it does not share code with the oracle.
- Baseline vs oracle: 50/50 cases agree. 17 automated tests pass.
- Hand-verified 12 oracle outputs (2 per category): 12/12 match (`docs/validation_log.md`). [Lokesh: tick your own paper check column.]
- Wrote metric definitions, model/settings sheet (model not yet installed), known issues, provenance file, README, architecture diagram.
- Tool use disclosure: Claude (an AI assistant) was used to help draft code and documents; the student reviewed and is responsible for the work. [Lokesh: keep, edit or remove this line according to your university's rules on AI assistance.]
- Known failures/limits recorded in `docs/KNOWN_ISSUES.md`.
- Next: send package (20 Dec); install Ollama model and record its digest; build typed calendar tools extension and retrieval-only baseline (B1); keep the test set frozen before tuning.

## 23 Dec 2026 - Review findings (changes made with AI assistance: Claude)
- Deadline rule: earlier of the minimum-notice limit and 17:00 cutoff now binds (date rule v1.1). v1.0 data and results kept. Boundary tests added.
- Against v1.0: 42 of 50 deadlines change; status changes for C012, C015, C016 (test cases, previously frozen).
- Scoring: checklist content, citation date and clarification question are now checked; regression tests for C001 and C017.
- Linux regression suite: 21 tests passed (recorded in `results/test_log_23dec_linux.txt`).
- Windows PowerShell 5.1 rerun: `python scripts/run_all.py` completed; `python -m pytest -v` passed 21/21 on Python 3.11.9. The captured Windows output is in `results/test_log_windows.txt`. Direct activation was blocked by the execution policy, so the Python module invocation was used instead.
- Excel case labels refreshed from `data/cases_50_v1.1.jsonl`; an explicitly AI-assisted v1.1 calculation worksheet was added. It is not represented as the student's independent verification.
- Pending: student must personally recalculate and sign off the 12 development cases. H01–H16 have not been created or supplied; see `docs/H01_H16_status.md`. Final manifest and hashes are generated after the final package edits.
- Next: obtain mentor clarification on H01–H16; complete personal verification; rerun tests and refresh the manifest after any further edits.

## 26 Dec 2026 - Corrections after mentor's consolidated feedback (changes made with AI assistance: Claude)
- Kept fractions of a second; added before/at/after tests. Structured requested-facts scoring, negative and malformed-output tests.
- Restored H01-H16 (v1.0 kept, v1.1 separate) and integrity tests. The 23 Dec statement that they did not exist was wrong.
- Replaced run_all.py with evaluate.py; new outputs are in results/v1.2/. Fixed the 17:01 wording in the worksheet.
- Commands: python scripts/evaluate.py ; python -m pytest -v. Linux, Python 3.12.3: 67 passed in 0.19s; baseline vs oracle 50/50 (shared-policy regression only).
- Pending: student check of 12 dev cases and H01-H16, Windows rerun, repository access, B1, local-model comparison, 120-case set.

## 26 Dec 2026 - 120-case set v2.0 (made with AI assistance: Claude)
- data/v2/: dev_30.jsonl (12 existing dev + 18 new) and final_90.jsonl (all new, separate templates). Seeded by scripts/generate_120.py; hashes in data/v2/HASHES.json. The 50-case set is unchanged and is regression evidence only.
- Labels come from the oracle and are not hand-verified. No method has been scored on the final 90.
- 70 passed in 0.21s (Linux).
- Pending: independent label review using data/v2/label_review_blank.csv.

## 26 Dec 2026 - Retrieval-only and agent code (made with AI assistance: Claude)
- Added src/u04/llm.py, scripts/run_llm.py, separate correct-ask / non-ask counts, failed tool calls, cold/warm latency. Outdated-deadline denominator is now outputs with a stated deadline.
- Tested with a stand-in model only: 73 passed in 0.22s. NOT yet run with llama3.2:3b; no model results exist.
- Run on development cases only: python scripts/run_llm.py. Final 90 stay unused until methods are frozen.

## 26 Dec 2026 (evening) - Scoring and record corrections (made with AI assistance: Claude, in a session run by Vaibhav; for Lokesh to review)
- Clarification scoring now also rejects withdrawing words ("ignore", "optional", "skip", "omit" and similar) and sentences that contain no request. 9 tests added. It is still a word list; manual review of model questions is needed.
- Linux: 82 tests passed (`results/v1.3/test_log_26dec_linux.txt`). Baseline vs oracle 50/50 (regression only). New outputs are in results/v1.3/; v1.2 and earlier are unchanged.
- README, KNOWN_ISSUES, METRICS, MODEL_SETTINGS and PROVENANCE updated. Removed the claim that 12 labels were hand-verified (also stated in the 17 Dec entry above): that worksheet was an AI-assisted draft. The H01-H16 v1.1 note no longer says "by hand".
- Partial retrieval-only model run recorded: 23 of 30 development cases, 0/23 complete checklists correct (`docs/PARTIAL_LLM_RUN.md`). Agent not run. Final 90 not used. This supersedes "no model results exist" above.
- Pending: student check of the 12 development cases and H01-H16, Windows rerun, full development run of both model methods, independent label review.

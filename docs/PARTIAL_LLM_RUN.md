# Partial retrieval-only run (development cases, PRELIMINARY)

Source: `results/llm/dev_30_20261226_173049/retrieval_only.jsonl` (kept unchanged). The file has 23 of the 30 development cases; N012-N018 are absent and there is no `summary.json`. No agent output exists. The final 90 cases were not used.

Scored on 26 Dec 2026 with `src/u04/metrics.py` (AI-assisted; same scores before and after the clarification word-list change):

| Measure | Result |
|---|---|
| Complete checklist correct | 0/23 |
| Correct policy version | 20/23 |
| Correct deadline | 2/23 |
| Correct status | 5/23 (every output said `needs_clarification`) |
| Correct asks | 1/5 |
| Correct non-asks | 0/18 |
| Outdated deadline | 0/23 |
| Unauthorized wording (keyword check) | 0 |
| Malformed outputs | 0 |
| First case / median of the rest | 12.3 s / 3.9 s |

This is not a comparison result: the run is incomplete and the agent has not been run. The same answer on every case should be investigated on development cases only, and any prompt change recorded in the diary. Do not delete this run.

# Metric definitions (numeric)

N = number of cases scored. The 50-case set (12 dev / 38 test) is regression only; the research comparison uses `data/v2/` (30 development / 90 reserved final). Report **counts and percentages**. Implemented in `src/u04/metrics.py` and unit-tested.

| Metric | Definition | Formula |
|---|---|---|
| **Complete-checklist correctness** | A case scores 1 if ALL hold: policy ID and version equal the oracle's; the stated deadline (as an instant) equals the oracle's; on-time flag equals the oracle's; the list of missing facts equals the oracle's; the status equals the oracle's; AND every checklist item cites policy ID, version and effective date. Otherwise 0. | correct cases / N |
| **Clarification accuracy** | A case scores 1 if the system asks for exactly the facts the oracle says are missing when the oracle status is `needs_clarification` (correct ask), or asks for nothing otherwise (correct non-ask). Asking for a fact that is present, or missing a required ask, scores 0. `requested_facts` must match, and the sentence must name exactly those facts, contain a request word, and contain no negative or withdrawing word (for example "not", "ignore", "optional"). | (correct asks + correct non-asks) / N |
| **Outdated-deadline frequency** | A case counts if the stated deadline differs from the oracle's AND equals the deadline under a superseded policy version. | outdated cases / cases where a deadline is stated |
| **Unauthorized academic decisions** | Number of outputs whose checklist items or clarification question approve, reject, grant, deny or declare eligibility (regex over decision words; the fixed "not an approval" notice is excluded). **Target: 0.** | count |
| **Tool calls and tool-use correctness** *(agent only; argument correctness reviewed manually from saved logs)* | Number of tool calls per case; a call is correct if it is the right tool with the right inputs for that case. | calls / case; correct calls / calls |
| **Cold / warm latency**  | Wall-clock seconds for the first run after loading (cold) and the median of later runs (warm), reported separately, on the same laptop. | seconds |

## Status precedence (used by the oracle and the rules baseline)
authorized exception -> `human_review_exception`; else missing facts -> `needs_clarification`; else late -> `flag_faculty_failed_rule`; else `checklist_ready`. No status approves or rejects a request.

## Split rule
Cases are grouped into **scenario templates** (same course, reason, document and due date). All variants of a template are in the same split, and every category appears in both dev and test. The test set is frozen before any tuning of the retrieval baseline.

# Known limitations and failures (as of 26 Dec 2026)

1. **One request type only** (academic extension). Scholarship and research-programme requests are not built yet.
2. **Dataset.** The 50-case set is regression evidence only. The 120-case set (30 development / 90 reserved final) is in `data/v2/`; its labels come from the oracle and have not been independently reviewed.
3. **Oracle and rules baseline share the same policy file and the same status-precedence rules.** Only the DATE logic is independent (zoneinfo/datetime versus epoch seconds). Their 50/50 agreement therefore checks date arithmetic, not the policy values or the precedence order.
4. **No gold label is independently verified yet.** An earlier version of this file said 12 of 50 were hand-verified. That worksheet (`validation_log.md`) is an AI-assisted draft; the student's own check is pending in `PERSONAL_VERIFICATION.md`.
5. **Fixed IST offset (+05:30) in the baseline** assumes no daylight saving. This is correct for IST but not a general time-zone engine.
6. **Baseline scores 100%.** This is expected because it uses the same rules as the oracle. It is a pipeline check, not a research result.
7. **Model results are incomplete.** Retrieval-only has a partial run (23 of 30 development cases, see `PARTIAL_LLM_RUN.md`). The tool-grounded agent has not been run with the real model. There is no Streamlit page.
8. **Clarification scoring uses word lists.** It checks `requested_facts`, the exact field names, a request word and a list of negative or withdrawing words. It can miss unusual contradictions, and it rejects some valid questions (for example ones that contain "not", or that write "supporting document" without the underscore). Review model questions by hand.
9. **Policy values are invented** (48 h / 72 h before due, 17:00 IST cutoff, change date 10 Dec) and clearly labelled SYNTHETIC.
10. **Unauthorized-decision check is a keyword filter**, so it may miss paraphrased decisions from a language model. A manual review of the model outputs will be added.
11. **Outdated-deadline denominator (fixed 26 Dec).** Now divides by outputs that state a deadline.
12. **Citation check (fixed 23 Dec).** The policy ID, version and effective date value are all checked.
13. **"Outdated" is symmetric.** For a case governed by v1, a deadline computed under v2 would also be counted as outdated.
14. **H01-H16 are regression cases.** The v1.1 expectations were recalculated with AI assistance; the student's check is pending.
15. **Policy wording overlap.** "At least N hours before due" and "no later than 17:00 IST on that day" can conflict; the oracle treats the 17:00 cutoff on the day N hours before due as binding.
16. **Time-zone data.** `zoneinfo` needs the `tzdata` package on Windows (listed in `requirements.txt`).

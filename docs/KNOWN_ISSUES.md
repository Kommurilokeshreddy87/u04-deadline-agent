# Known limitations and failures (as of 17 Dec 2026)

1. **One request type only** (academic extension). Scholarship and research-programme requests are not built yet.
2. **Dataset size: 50 synthetic cases** (12 dev / 38 test) instead of the 120 (30/90) in the original plan, by decision of the student. Generator is seeded and extendable.
3. **Oracle and rules baseline share the same policy file and the same status-precedence rules.** Only the DATE logic is independent (zoneinfo/datetime versus epoch seconds). Their 50/50 agreement therefore checks date arithmetic, not the policy values or the precedence order.
4. **Only 12 of 50 gold labels are hand-verified** (2 per category; see `validation_log.md`). The remaining 38 rely on the oracle.
5. **Fixed IST offset (+05:30) in the baseline** assumes no daylight saving. This is correct for IST but not a general time-zone engine.
6. **Baseline scores 100% on its own test set.** This is expected for a rules workflow built from the same rules as the oracle, so it is a sanity check of the pipeline, not a research result. The research comparison needs the retrieval-only baseline and the language-model agent.
7. **No retrieval baseline, no language model, no Streamlit page yet** (planned 21 Dec to 3 Jan).
8. **Metric code is tested with deliberately wrong outputs** (`tests/test_metrics.py`) but has not yet scored any real language-model output.
9. **Policy values are invented** (48 h / 72 h before due, 17:00 IST cutoff, change date 10 Dec) and clearly labelled SYNTHETIC.
10. **Unauthorized-decision check is a keyword filter**, so it may miss paraphrased decisions from a language model. A manual review of the model outputs will be added.
11. **Outdated-deadline denominator.** `METRICS.md` divides by cases where a deadline is stated; `metrics.py` currently divides by N and assumes every output has a deadline. Fine for the baseline, to be fixed before scoring language-model outputs.
12. **Citation check is partial.** The metric checks that each checklist item cites the policy ID, version and the word "effective", not the effective date value itself.
13. **"Outdated" is symmetric.** For a case governed by v1, a deadline computed under v2 would also be counted as outdated.
14. **Hand validation covers dev cases only.** The 12 hand-verified labels are the 12 development cases; none of the 38 test labels is hand-verified yet.
15. **Policy wording overlap.** "At least N hours before due" and "no later than 17:00 IST on that day" can conflict; the oracle treats the 17:00 cutoff on the day N hours before due as binding.
16. **Time-zone data.** `zoneinfo` needs the `tzdata` package on Windows (listed in `requirements.txt`).


## Update 26 Dec 2026 (supersedes older status text above)
- Timestamps keep fractions of a second. Clarification scoring uses `requested_facts` plus a negation/field-name check; paraphrased contradictions still need manual review.
- H01-H16 restored (v1.0 preserved, v1.1 separate). They are regression cases, not independent validation.
- Run `python scripts/evaluate.py` and `python -m pytest -v` (`run_all.py` removed).
- Pending: personal check of 12 dev cases, Windows rerun, repository access, B1, local-model agent, 120-case set. Current submission target: 15 Jan 2027.

- 26 Dec: 120-case set v2.0 (30 dev / 90 final) is in data/v2/; labels not yet independently reviewed. This supersedes the earlier "120-case set pending" notes.

- 26 Dec: retrieval-only and tool-grounded code added (scripts/run_llm.py); not yet run with the real model. This supersedes "not built" notes above.

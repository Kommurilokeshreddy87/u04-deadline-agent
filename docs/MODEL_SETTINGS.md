# Local model and generation settings

**Status: model installed on 17 Dec 2026 (Ollama 0.40.23). Partial retrieval-only run on 26 Dec 2026: 23 of 30 development cases (see `PARTIAL_LLM_RUN.md`). The agent has not been run.**

| Item | Value |
|---|---|
| Runtime | Ollama 0.40.23 (local, no paid service, extra cost INR 0; no Ollama account used) |
| Primary model | `llama3.2:3b` |
| Exact tag / model ID | `llama3.2:3b`, ID `a80c4f17acd5`, 2.0 GB (from `ollama list`, 17 Dec 2026) |
| Parameters / quantization | [FILL from `ollama show llama3.2:3b`] |
| Fallback if memory is low | a smaller model, or the deterministic workflow as the product (as in the plan) |
| Temperature | 0 |
| top_p | 1 |
| Seed | 42 |
| Context window (num_ctx) | 4096 |
| Max output tokens (num_predict) | 512 |
| Machine | HP Victus laptop, 16 GB RAM, Windows |
| Models run | one at a time (sequentially) |
| Used for | retrieval-only baseline (B1) and the tool-grounded agent: SAME model and SAME settings for both |
| Information access | Both use the same policy corpus (`data/policies.json`). B1 may only retrieve policy text. The agent additionally gets the typed read-only tools. Any other difference will be reported explicitly. |

Any change to these settings must be logged in `PROJECT_DIARY.md` with the date.

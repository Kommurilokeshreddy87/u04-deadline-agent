# Facts to write the paper from (notes, not manuscript text)
- Policy EXT-001 (fictional): v1 1 Nov to 9 Dec 2026, 48 h notice; v2 from 10 Dec, 72 h. Cutoff 17:00 IST. Version chosen by submission date in IST.
- Deadline = earlier of (due minus notice hours) and 17:00 IST on that date. Fractions of a second count.
- Precedence: authorized exception > missing facts > late > ready. No approval or rejection is ever made.
- Methods: (1) deterministic rules; (2) retrieval-only: llama3.2:3b given both policy texts; (3) same model and settings with four typed read-only tools, at most 6 calls.
- Disclose: the corpus has only two policy versions, so "retrieval" returns the whole corpus. The precedence rules are in both model prompts. Checklist lines are rendered by code from model-supplied fields.
- Data: 30 development, 90 final (separate templates), synthetic. Oracle labels; independent review pending.
- Deterministic and oracle share policy and precedence, so their agreement is not independent validation.
- Measures: complete checklist, correct asks, correct non-asks, outdated deadlines, unauthorized wording (keyword check), malformed outputs, tool calls and failed calls, cold and warm latency. Tool-argument correctness needs manual review of the saved logs.

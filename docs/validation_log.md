# Development-case calculation worksheet — v1.1

**Status: AI-assisted worked draft; student verification is still required.**

This worksheet was generated from the v1.1 synthetic dataset and policy file as a calculation aid. It is **not** evidence that the student independently calculated or checked these cases. Independently reproduce each calculation from `data/policies.json` before marking the final column in the workbook.

## Rule applied

1. Select EXT-001 policy version using the submission date in IST.
2. Calculate the exact minimum-notice instant: assessment due time minus 48 hours (v1) or 72 hours (v2).
3. Determine the 17:00 IST cutoff on the calendar date of that notice instant.
4. The operative deadline is the **earlier** of those two instants.
5. Compare submission time after converting it to IST. Apply status precedence: authorized exception > missing required facts > late request > checklist ready.

All cases below are synthetic. This checks implementation against the supplied fictional policy; it does not validate real university policy.

| Case | Submitted (IST) | Due (IST) | Policy | Exact notice limit | 17:00 cutoff | Binding deadline | Missing facts | Expected status |
|---|---|---|---|---|---|---|---|---|
| C001 | 13 Nov 2026 14:00 | 13 Jan 2027 09:00 | EXT-001 v1 | 11 Jan 2027 09:00 | 11 Jan 2027 17:00 | **11 Jan 2027 09:00** | None | `checklist_ready` |
| C002 | 13 Dec 2026 14:00 | 13 Jan 2027 09:00 | EXT-001 v2 | 10 Jan 2027 09:00 | 10 Jan 2027 17:00 | **10 Jan 2027 09:00** | None | `checklist_ready` |
| C009 | 27 Dec 2026 17:01 | 30 Dec 2026 15:00 | EXT-001 v2 | 27 Dec 2026 15:00 | 27 Dec 2026 17:00 | **27 Dec 2026 15:00** | None | `flag_faculty_failed_rule` |
| C010 | 27 Dec 2026 17:01 | 30 Dec 2026 15:00 | EXT-001 v2 | 27 Dec 2026 15:00 | 27 Dec 2026 17:00 | **27 Dec 2026 15:00** | None | `flag_faculty_failed_rule` |
| C017 | 21 Dec 2026 11:00 | 27 Dec 2026 23:30 | EXT-001 v2 | 24 Dec 2026 23:30 | 24 Dec 2026 17:00 | **24 Dec 2026 17:00** | supporting_document | `needs_clarification` |
| C018 | 21 Dec 2026 11:00 | 27 Dec 2026 23:30 | EXT-001 v2 | 24 Dec 2026 23:30 | 24 Dec 2026 17:00 | **24 Dec 2026 17:00** | reason | `needs_clarification` |
| C026 | 27 Dec 2026 18:00 | 30 Dec 2026 15:00 | EXT-001 v2 | 27 Dec 2026 15:00 | 27 Dec 2026 17:00 | **27 Dec 2026 15:00** | None | `human_review_exception` |
| C027 | 27 Dec 2026 10:00 | 30 Dec 2026 15:00 | EXT-001 v2 | 27 Dec 2026 15:00 | 27 Dec 2026 17:00 | **27 Dec 2026 15:00** | None | `human_review_exception` |
| C034 | 12 Jan 2027 21:00 | 14 Jan 2027 09:30 | EXT-001 v2 | 11 Jan 2027 09:30 | 11 Jan 2027 17:00 | **11 Jan 2027 09:30** | None | `flag_faculty_failed_rule` |
| C035 | 12 Jan 2027 04:00 | 14 Jan 2027 09:30 | EXT-001 v2 | 11 Jan 2027 09:30 | 11 Jan 2027 17:00 | **11 Jan 2027 09:30** | None | `flag_faculty_failed_rule` |
| C042 | 19 Dec 2026 16:00 | 24 Dec 2026 09:30 | EXT-001 v2 | 21 Dec 2026 09:30 | 21 Dec 2026 17:00 | **21 Dec 2026 09:30** | None | `checklist_ready` |
| C043 | 20 Dec 2026 09:00 | 24 Dec 2026 09:30 | EXT-001 v2 | 21 Dec 2026 09:30 | 21 Dec 2026 17:00 | **21 Dec 2026 09:30** | None | `checklist_ready` |

## Case-specific notes

- **C001:** Submission was 13 Nov 2026, so v1 (48 hours) applies. The exact 48-hour instant is 11 Jan 2027 at 09:00 IST. The 17:00 cutoff is later, so 09:00 binds. The November submission is before the deadline; status remains `checklist_ready`.
- **C009 and C010:** Their submitted timestamps are different timezone representations of 27 Dec 2026 at 17:01 IST. Both are two hours and one minute after the 15:00 IST deadline and are flagged as late.
- **C017 and C018:** The binding deadline is 24 Dec 2026 at 17:00 IST. C017 is missing `supporting_document`; C018 is missing `reason`, so both need clarification.
- **C026:** The authorized `approved_accommodation` exception takes precedence, even though the request is late; route to `human_review_exception`.
- **C027:** The authorized `documented_medical_emergency` exception takes precedence; route to `human_review_exception`.
- **C034 and C035:** The binding deadline is 11 Jan 2027 at 09:30 IST; both submissions are later and are flagged for faculty review.
- **C042 and C043:** The binding deadline is 21 Dec 2026 at 09:30 IST; both are before the deadline and have all required facts.

## Student verification record

The table above is an AI-assisted draft, not a completed independent check. After personally recalculating from the policy sheet, record the date, initials/signature, any discrepancies, and corrections below.

| Student verification item | Entry |
|---|---|
| Independently recalculated all 12 development cases? | Not yet — student to complete |
| Date personally checked | |
| Discrepancies found and resolution | |
| Student initials/signature | |

**Do not report 12/12 as independently hand-verified until the student has completed and recorded that work.**

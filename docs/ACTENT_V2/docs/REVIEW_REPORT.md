# V2 document review — 2026-12-29
All five original Markdown documents were read. This is a specification review, not a fresh repository audit or independent literature review.

| Original | Finding | Resolution |
|---|---|---|
| PRD | Old stack vs target React; API naming drift; insufficient proposal and focus semantics | Updated PRD; normative contracts |
| Architecture | R2 scope drift; optional concurrency choices; offline queue stage conflict | Unified milestones, body version/409, offline deferred |
| Master prompt | Missing architecture and contract references | Single updated prompt |
| Architecture addendum | Duplicated R0 and authority ambiguity | Integrated into master prompt; no second active prompt |
| README-FIRST | Missing new specs and recovery contract | Rewritten integration instructions |

Additional review: explicit workspace preservation, date vs instant deadlines, dependency closure, proposal terminal semantics, owner-scoped idempotency, pause timestamps, zero vs null, stable sorting, no fabricated offline writes. Candidate CSS tokens extracted; selected contrast pairs checked mathematically. Reference Python tests cover 273 coordinate round trips, zero urgency, risk monotonicity, capacity, calibration, invalid input. These are limited checks, not full algorithm, UI, API or migration validation. No GitHub modifications, no fresh Apple HIG/DOI verification. Brand clearance, authentication migration, framework approval, actual data schema and performance remain open. All new defaults are proposed engineering decisions subject to owner approval and ADR.

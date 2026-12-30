# Incremental roadmap
Decisions B01 B06 F01 and all product decisions. Candidate sequence; preserve historical R0–R4 records.

| Stage | Work | Exit gate |
|---|---|---|
| V2-R0 | Read current branch, status, history, docs, schema, routes, tests; snapshot disposable data; baseline screenshots and benchmarks | Evidence inventory and requirement gap map; no destructive changes |
| V2-R1 | Intention CRUD/link/outcome, action/session separation, versions, migrations, ownership | T-05/06/09/10 and old regression; restore verified |
| V2-R2 | Deterministic decision, capacity, AI adapter/proposal | T-07/08/11/12, EXP-03/05, no-AI flow |
| V2-R3 | Modularize existing frontend, isolated React prototype | EXP-01 decision recorded; no forced rewrite |
| V2-R4 | Matrix interactions, design tokens, responsive, motion, accessibility | T-01–04/15, EXP-02/06, real macOS evidence or explicit blocker |
| V2-R5 | Calibration and outcomes/Insights | T-13/14, chronological evaluation, privacy deletion |
| V2-R6 | Personal server hardening, full regression, documentation | T-16, all applicable P0/P1 gates and release report |

Dependencies: R1 before mutations in R2; R0 before R3; R3 decision before frontend migration; R5 needs reliable events and effort snapshots. Security and ownership are continuous gates, not postponed to R6. Keep application runnable after each slice. Separate commits by behavior; never mix unrelated formatting, migrations and feature changes. At most 3 subagents with nonoverlapping ownership (backend/data, frontend, verification), main agent integrates and reviews. No force push, reset, secret commits or destructive cleanup. Push only when explicitly authorized; inspect remote and branch first. If blocked, preserve work, report exact issue and next reproducible step.

Historical gap candidates to verify: incomplete intention lifecycle; focus finish directly completes task; calibration display not used by recommendation; existing greedy planner lacks richer unlock reasoning; provider tied to DeepSeek; open registration/localStorage token; stale AGENTS/CONTEXT; vanilla monolithic app.js; existing docs/ACTENT_V2 may conflict. Do not assume these remain true at HEAD. Keep current API compatibility and legacy import behavior until evidence supports migration. No new empty architecture scaffolding. Maintain a trace table with requirement, decision, source path/line, test, status, commit.

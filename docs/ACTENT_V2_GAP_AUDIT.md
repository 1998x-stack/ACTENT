# ACTENT V2 — Specification-to-code gap audit
Date: 2026-12-30. Baseline: [af431fdea7db77019bdc61c6015efe193fb64ee0](https://github.com/1998x-stack/ACTENT/commit/af431fdea7db77019bdc61c6015efe193fb64ee0), feat/actent-local. Status: static review, NOT release certification.

## Executive decision
Keep FastAPI, SQLite, existing task IDs, bridge, proposal transactions, matrix geometry and vanilla UI until a measured prototype justifies migration. Highest priority is semantic correctness and matrix-first navigation, not new engines. No runtime tests, live provider, macOS or benchmark reruns in this audit. Historical evidence is explicitly historical. Scope: all 12 specification files retrieved at pinned HEAD, their full text available from preceding publication; targeted source excerpts inspected, not exhaustive whole-repository security audit. No code changes.

## Evidence convention
Links below are relative to this report in docs/. Baseline SHA above fixes the reviewed revision; use GitHub permalink at that SHA for reproducibility. PARTIAL = useful implementation but unmet contract; CONFLICT = direct contradiction; UNKNOWN = evidence insufficient. No FR is certified PASS without runtime verification.

## Requirements matrix
| ID | State | Risk | Source evidence | Minimum change / acceptance |
|---|---|---|---|---|
| FR-01 | CONFLICT | P0 | [index.html](../index.html#L17-L21) Today active, five views; app.js:284–289 geometry | Matrix default, four approved destinations; reuse current canvas; T-01 |
| FR-02 | PARTIAL | P0 | index.html:107 capture; data.js:136–146 server writes | Move capture into Matrix, retain draft on error; test offline/retry T-02 |
| FR-03 | PARTIAL | P0 | app.js:284–309 coordinate/move, 664 keyboard; IMPLEMENTATION_STATUS:12 historical drag/273 projections | Preserve geometry and keyboard; test cancel, touch, zoom, 91 positions T-03 |
| FR-04 | PARTIAL | P0 | app.js:296–309 undo, 481 modal, 763 list; data.js:144–146 version | Inline title edit, explicit stale undo conflict, no silent overwrite T-04 |
| FR-05 | PARTIAL | P0 | sqlite.py:104–118 intention and action link; planning.py:145 apply; status:28 no CRUD | Add owner-scoped list/edit/link/unlink/outcome, additive migration T-05 |
| FR-06 | PARTIAL | P0 | planning.py:52 graph,184 replace; sqlite.py:119–126 edges; status:30 historical graph tests | Reuse DAG, test owner isolation and concurrent edge replacement, cancelled prerequisite semantics T-06 |
| FR-07 | PARTIAL | P0 | planning.py:209–250 score/rank/blocked; tasks.py:86–96,326 auto urgency | Filter feasible NBA before ranking; expose reasons, policy version; keep manual coordinates independent of computed risk T-07 |
| FR-08 | PARTIAL | P0 | planning.py:239–250 greedy capacity; app.js:1153 renderToday | Keep greedy, distinguish preview from explicit commitment, unknown/zero effort policy T-08 |
| FR-09 | CONFLICT | P0 | focus.py:78–86 finish sets task completed; index.html:176 button completes task | Separate finish and explicit Done; state/version/receipt regression T-09 |
| FR-10 | PARTIAL | P0 | sqlite.py:30–46,138–146 migrations; snapshot.py:7; planning.py:282 export; status:12 | Verify migration/restore on disposable old fixtures, retention/export completeness T-10 |
| FR-11 | PARTIAL | P1 | planning.py:115–178 proposal,259–279 compile; config.py:18–21 DeepSeek | Extract lightweight adapter, prompt version, strict validation and bounded response, real authorized provider test T-11 |
| FR-12 | PARTIAL | P1 | app.js:1109–1115; status:33 five editable suggestions | Contextual user-triggered help; preserve manual suggestions, test dismiss/no mutation T-12 |
| FR-13 | PARTIAL | P1 | focus.py:89–107 median uses current estimate; planning.py:209–210 raw effort | Snapshot estimate, aggregate by action, sparse fallback, feed calibrated effort only after held-out evaluation T-13 |
| FR-14 | PARTIAL | P1 | focus.py:89–123 summary/delete; planning.py:282 export; status:35–37 | Explicit intention outcome, sample counts, owner-scoped deletion/retention T-14 |
| FR-15 | PARTIAL | P1 | styles.css:861–883 tokens,912–913 orbit,933 reduced motion; data.js:193–194 two themes | System theme, first-entry reveal, independent ambient motion with pause/hidden stop; real performance/contrast T-15 |
| FR-16 | CONFLICT | P0 remote deployment blocker | auth.py:42–56 bcrypt/JWT,67–98 public registration; data.js:9–10,63–66 localStorage; status:56 no revocation/rate limits | Localhost default; explicit provisioning, revocation, rate limits, HTTPS, owner/SSRF tests before remote T-16 |

Count: 13 PARTIAL, 3 CONFLICT, 0 certified PASS. This is a conservative requirement-level classification, not a percentage of code completed.

## Decision trace (20/20)
| ID | Assessment | Evidence / action |
|---|---|---|
| P01 | Partial | Matrix/task and focus exist; explicit outcome missing FR05/09/14 |
| P02 | Unknown | No user study; do not infer target-market fit |
| P03 | Partial | planning.py compile/apply, capture, focus; integrate Clarify/Choose/Act without forced flow |
| P04 | Conflict | index.html:17–21 Today default; FR01 |
| P05 | Partial | planning.py:259–279 optional AI; manual fallback; provider extraction |
| P06 | Partial | sqlite.py:104–118 two logical entities, lifecycle missing |
| P07 | Partial | app.js:1109,1153; contextualize assistance |
| P08 | Partial | focus.py:89–107 effort totals not intention outcomes; feature gates govern future work |
| B01 | Aligned static | existing FastAPI/SQLite; preserve, no new infrastructure |
| B02 | Partial | local mode and export exist; remote security not ready |
| B03 | Conflict | focus.py:82–84; state/events and privacy incomplete |
| B04 | Partial | planning.py:209–250 greedy; blocked still in ranked list, no policy version/unlock/calibration; urgency risk overlap |
| B05 | Partial | config.py:18–21 and planning.py:259–279 provider-specific; preview exists |
| B06 | Unknown acceptance | status:48,56 historical tests and unrun gates; no fresh execution |
| F01 | Aligned conditional | app.js/data.js vanilla; no forced React; EXP01 pending |
| F02 | Conflict | index.html:17–21 five top-level views |
| F03 | Partial | app.js:284–309,664; auto urgency and inline/inspector gaps |
| F04 | Partial | styles.css:861–883 tokens; system theme/contrast manual validation pending |
| F05 | Partial | styles.css:912–933 orbit/reduced motion; reveal and lifecycle not verified |
| F06 | Unknown acceptance | status:48,56 browser history; actual Safari/VoiceOver/trackpad pending |

## All 12 documents: reconciliation
| Spec | Audit result |
|---|---|
| README-FIRST | Authority and historical-evidence distinction valid; link report from entry only in separate approved edit |
| DECISIONS | 20 decisions traced above; no changes proposed to approved choices |
| 01-PRODUCT-VISION | Outcome metric needs intention outcome and evaluation window; no efficacy claim |
| 02-PRD | FR01–16 matrix above; P0 remote security gate applies before any remote deployment despite FR16 listed P1 |
| 03-FRONTEND-DESIGN | Reuse geometry; navigation conflict; inline edit/undo/IME/accessibility verification |
| 04-DESIGN-SYSTEM | Reuse CSS tokens; avoid new animation framework; system theme and lifecycle |
| 05-BACKEND-ARCHITECTURE | Keep modular monolith; harden auth, migration and privacy |
| 06-DATA-AND-API | Add lifecycle fields, separate session/action, reuse existing tasks routes; no physical rename mandate |
| 07-DECISION-AND-AI | Keep greedy; fix feasibility and explainability, separate manual urgency/risk, calibration and adapter |
| 08-TESTING | T01–16 and EXP01–06 pending fresh runs; historical report not release proof |
| 09-IMPLEMENTATION-ROADMAP | R0 audit partial; R1 semantic/data first; security continuous |
| 10-CODEX-PROMPT | Follow phase zero, max 3 subagents, independent commits; no claim of implementation |

## Critical findings
1. Session finish mutates task completion (focus.py:82–84). Trigger sqlite.py:125–126 increments version, so do not claim version never changes; issue is semantic coupling and no explicit action completion authorization. Preserve legacy session history; do not retroactively reopen tasks without user decision.
2. Default Today and five views violate Matrix-first. Move existing Today/Plan/Focus capabilities into contextual panels, not duplicate implementations. Keep profile insights and settings accessible.
3. Recommendation ranks blocked actions before filtering selected capacity. Client may filter; verify before claiming user-visible bug. Make feasible recommendation contract explicit. Score currently combines urgency and deadline risk; avoid double counting. Zero remaining minutes currently falsy; define zero semantics. Keep exact small knapsack as benchmark comparator, not production requirement.
4. Auto urgency: sqlite.py:141–145 defaults deadline tasks to auto; tasks.py resolve_urgency/refresh_tasks and app.js manual drag coexist. Audit refresh behavior; preserve manual coordinate and display computed deadline pressure separately. Do not silently migrate user priorities.
5. Intention schema lacks outcome/status/update timestamp; no independent CRUD in historical status. Add minimal columns and owner-scoped versioned endpoints, preserve IDs.
6. Calibration groups by task/category/current estimate, not immutable original estimate. Add snapshot at execution start or first commitment, aggregate valid sessions; legacy unknowns remain unknown. No fabricated samples.
7. AGENTS.md:67 says no password/no backend, :28 localStorage tasks; conflicts with current architecture. Reconcile root instructions and old docs before coding; preserve historical records.
8. Public registration and localStorage bearer are explicit local-evaluation risks. Remote deployment blocked until auth and provider authorization reviewed; no broad network exposure. Custom endpoint SSRF is a future risk to test, not a demonstrated exploit.

## Minimal implementation backlog
| Slice | Priority | Scope | Evidence gate |
|---|---|---|---|
| A0 | P0 | Reconcile AGENTS/CONTEXT/README and spec authority; freeze baseline | git status, exact HEAD, existing test commands, screenshots, raw benchmark |
| A1 | P0 | Separate action/session transitions; explicit Done; additive lifecycle migration | T09, old fixtures, backup/restore, retry and version tests |
| A2 | P0 | Intention list/edit/link/unlink/outcome; DAG/ownership | T05/06/10, stale writes and concurrent graph tests |
| A3 | P0 | Matrix default and contextual navigation; capture, inline edit, undo | T01–04, 91 coordinates, keyboard/touch/IME |
| A4 | P0 | Deterministic feasible NBA, reasons, manual coordinates, capacity commitment | T07/08, exact small comparator, deterministic replay |
| A5 | P0 remote | Auth provisioning/revocation/rate limits/HTTPS, owner checks, privacy | T16 and threat-model negative tests; local-only until pass |
| A6 | P1 | Adapter, prompt version, proposal validation, friction help | T11/12, mock and authorized live provider |
| A7 | P1 | Estimate snapshots, calibration, outcome insights | T13/14, chronological held-out evaluation |
| A8 | P1 | Tokens/system theme, calm motion, responsive and accessibility | T15, EXP01/02/06, real macOS Safari/Chrome/VoiceOver |
Order A1/A2 before new mutation UI; A3 and A4 can proceed on stable contracts. A5 security continuous. No new dependencies unless feature gates pass. Each slice separate commit, max 3 subagents if execution environment supports them.

## Verification status and limitations
Historical docs/IMPLEMENTATION_STATUS.md:48 reports Playwright Chrome and axe; :56 explicitly lists unrun CI, dependency scan, real screen reader, INP/LCP, matrix frame benchmark, timezone and user experiments. tests/test_planning.py:16,40,63,77,121,152 contain existing plan/cycle/provider/focus/calibration/urgency tests; update conflicting focus expectations rather than deleting regressions. Fresh unit/domain/database/integration/E2E, EXP01–06, actual macOS and provider tests: NOT RUN. No exhaustive file-by-file code review or exploit test; no measured performance or coverage claim. Audit does not authorize architecture rewrite, remote deployment or production release. Next action: execute A0 and A1 in actual checkout, record commands/results and commits.

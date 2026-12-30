# Verification and release gates
Decisions B06 F06 P08. All tests below are planned, not executed in this package.

| Test | Requirement | Minimum acceptance |
|---|---|---|
| T-01 | FR-01 | Matrix default; display active actions at authoritative coordinates; positive, negative and regression cases |
| T-02 | FR-02 | Quick capture without AI; retain input on failure; positive, negative and regression cases |
| T-03 | FR-03 | Drag/snap and non-drag coordinate editing; positive, negative and regression cases |
| T-04 | FR-04 | Inline edit, filters, undo with conflict handling; positive, negative and regression cases |
| T-05 | FR-05 | Create/edit intentions, link/unlink actions, record outcome; positive, negative and regression cases |
| T-06 | FR-06 | Owner-scoped DAG; reject cycles and invalid prerequisites; positive, negative and regression cases |
| T-07 | FR-07 | Explainable next-action recommendation, no automatic moves; positive, negative and regression cases |
| T-08 | FR-08 | Optional time budget, buffer and explicit commitment; positive, negative and regression cases |
| T-09 | FR-09 | Independent action and session transitions; optional timer; positive, negative and regression cases |
| T-10 | FR-10 | Durable state, migration, backup, restore and export; positive, negative and regression cases |
| T-11 | FR-11 | Optional AI clarify/decompose with preview and confirmation; positive, negative and regression cases |
| T-12 | FR-12 | User-initiated friction help, no psychological inference; positive, negative and regression cases |
| T-13 | FR-13 | Historical duration calibration, sparse-data fallback; positive, negative and regression cases |
| T-14 | FR-14 | Outcome and lightweight insights; privacy deletion; positive, negative and regression cases |
| T-15 | FR-15 | Calm particles/reveal, theme, reduced motion and stop; positive, negative and regression cases |
| T-16 | FR-16 | Secure personal server and owner isolation; positive, negative and regression cases |

## Five backend layers
Unit (pure functions); domain (state/DAG/ownership); database (transactions, migration, recovery, concurrency); integration (HTTP/auth/provider mock); E2E (real server/browser). Five frontend layers: unit/property, component/API integration, browser E2E, performance, human experience. Reuse pytest/Playwright; add tools only when needed. Test all 91 coordinates and boundary/roundtrip, 273 historical projections if applicable, dense labels, drag cancel, keyboard, touch, undo conflict, IME, 200% zoom, theme and reduced motion. Real Safari and VoiceOver manual tests required; Playwright WebKit is not Safari certification. axe scans supplement manual review.

## Critical negative cases
Cross-owner reads/writes/edges/proposals/export; stale version and duplicate receipt races; malformed AI/cycle/expired proposal/partial acceptance; timeout and retry after committed response loss; session finish without action completion; crash/restart with active timer; paused elapsed time; backup restore and legacy import duplicate; offline save error and stale session response; XSS in titles, SSRF redirects, auth revocation, no secrets in logs; timezone/DST/date-only. Test on disposable DB, never production user data. P0 security/data/recovery failure blocks release.

## Experiments (all pending)
EXP-01 vanilla vs isolated React prototype: same dataset, flows, screenshots, bundle, interaction and maintenance cost; retain vanilla if no clear benefit. EXP-02 matrix mapping/label avoidance: exhaustive coordinates, random resize/zoom, dense collisions; zero business coordinate corruption. EXP-03 recommendation: DAG and capacity invariants, deterministic replay, greedy vs exact small cases, realistic datasets; report trade-offs. EXP-04 migration/restore: old fixture, snapshot, migrate, integrity/row/edge checks, restore and rerun. EXP-05 provider: mock malformed/timeout/oversize plus authorized real cloud/local capability tests; no live credentials means pending. EXP-06 real macOS Safari/Chrome/VoiceOver/trackpad: responsive, animation on/off/background, CPU/GPU/energy, long-running memory; unavailable hardware means pending.

Candidate budgets: CRUD p95 100ms, 1k recommendation p95 100ms, 10k pressure p95 500ms, LCP 2.5s, INP 200ms, CLS .1, drag 60fps target, decorative 30fps cap and zero hidden frames. Not measured or binding until calibrated. Record commit, hardware/OS/browser, dataset/seed, warmup, sample count, concurrency, command, raw results, p50/p95 and failures. Lab INP proxies are not field INP. Compare identical conditions. Historical report previously recorded 27 app tests and 1k-task TestClient p95 11.12/4.89/13.34ms for legacy list/v1 list/recommendation; not independently rerun, not network/browser performance. Recheck evidence files.

## Definition of Done
P0 correctness/security/data/recovery; P1 main flows and AI safety; P2 measured polish; P3 isolated experiments. Each slice: trace IDs, code review, relevant tests, regression, migration/recovery where applicable, security/privacy, actual performance evidence, docs, independent commit. Mark PASS only with command/output and environment; FAIL with reproduction; BLOCKED with reason; NOT RUN otherwise. No fake screenshots or test results. Final report lists unresolved risks and exact commit hashes. Release only after applicable gates; unavailable real hardware/provider tests remain explicit blockers for corresponding claims.

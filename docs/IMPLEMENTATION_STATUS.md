# ACTENT · 2026-12-29

R0 baseline 84bcb7f main (origin/main), only docs/ACTENT_V2 untracked on entry. Supplied specs remain there. Earlier redesign and phase plans describe history. CONTEXT and code supersede the login-free AGENTS description. README offline claims contradicted by runtime. Static entry + Chart.js 4.4.0, FastAPI, sqlite3 WAL users → tasks.user_id → subtasks.task_id. No tracked tests or build manifest. macOS arm64, uv CPython 3.12.13, Chrome via Python 3.14 Playwright. Temporary DB, audit, logs and clean browser contexts only.

* PASS from docs/ACTENT_V2, python -m unittest discover -s tests -v exit 0 (6 reference only). uv pip install -r backend/requirements.txt exit 0. cd backend && python -m uvicorn main:app --port 18763, GET /api/health 200. Token after process restart 401 with default secret.
* FAIL python -m unittest discover -s tests -v exit 1 (7/8 failed before fixes). Cross-user and invalid bearer checks passed. CORS echoed unrelated origin, ordinary key change 200, naive date 201 then refresh 500, null ignored, restore and subtask edits ignored, seven subtask selects for seven rows.
* Chrome file entry with requests aborted issued /api/api/auth/login, returned offline token, one urgency 0 became [8,8], lost on reload. (12,1) dot at (1193,635) on 1160×600. Mock success uploaded two tasks_* workspaces together then removed both keys. Mock polish replaced existing item. API returns reminder_at while UI reads reminderAt. Brand inventory index, main, guides and historical documents. Keep CEQT namespace, keys and DB path.
* Next run tests after R1, including backup recovery. No production changes authorized.

R1 API checkpoint · backend/routers/{tasks,auth,config,polish}.py, backend/main.py, database/{sqlite,snapshot}.py. Same eight regression tests PASS exit 0. New snapshot before additive bridge migration, explicit workspace required with original IDs retained in legacy_sources and mapped to collision-safe UUIDs. See adr/001-009-bridge.md. Next verify browser save failure, 91 positions and theme.

R1 bridge checkpoint · python -m unittest discover -s tests -v exit 0 (12), including SQLite backup/restore, repeat initialization, FK, original rows, retry, migration and thresholds. Chrome tests/browser.py exit 0 after replacing a CSP-blocked Playwright expression poll with page.evaluate (no CSP weakening). PASS offline save retry, UTC round trip Asia/Shanghai, edit and reload, 273 app projections, keyboard move/undo, pointer drag, complete and restore. Evidence entry.png and matrix.png. Remaining public-release checks include dependency review, credential revocation, rate limiting and accessibility. Continue authorized vanilla slices only.

R2 backend checkpoint · tests/test_planning.py initially failed (missing endpoints). After implementation and separating fixture identities, python -m unittest discover -s tests -v exit 0 (15). Planning is additive, only new nodes, so base_versions must be empty. No claims for external AI or a complete v1 API.

R2/R3 checkpoint · tests/test_planning.py reproduced missing problem response and session endpoints before implementation. 18 tests PASS exit 0 including mock provider invalid JSON, credentials absent, stale PATCH, cross-owner dependency rejection, duplicate focus and paused completion. Chrome initially FAIL exit 1 after concurrent focus and recommendation requests hit sqlite3.ProgrammingError (worker thread switch). Kept request-local connections with check_same_thread=False, rerun exit 0. Inspected screenshots and moved recommended action above capacity on narrow layouts. Next verify collision access, owner-only export, chart fallback, calibration and local performance.

## Local acceptance record

R0 reproduced. R1 local bridge and R2–R4 slices implemented. Release gates remain open. No remote, deployment, real user data migration or live AI call. See [engineering contracts](ACTENT_V2/docs/ENGINEERING_CONTRACTS.md) and [planning ADR](adr/010-planning.md). Git baseline unchanged. Status applies to the working tree.

| ID | Status | Source and evidence | Outstanding |
|---|---|---|---|
| F01 | PASS local UI | index.html, backend/main.py, README, USER_GUIDE, entry screenshot | Brand clearance unverified. Historical docs, archive and CEQT keys retained. |
| F02 | PASS tested flows | backend/routers/tasks.py, bridge.py, data.js, tests/test_app.py, browser.py | Legacy writes have no mandatory version. Full state machine pending. |
| F03 | PASS tested flows | app.js setupPlanning, data.js addTask, receipts, retry tests | Drafts live in this page only. |
| F04 | PASS basic | app.js coordToPos, posToCoord, renderTasks, browser.py | List and collision dialog available. No zoom, dependency lines or time preview. Colors retain legacy priority encoding. |
| F05 | PARTIAL | planning.py apply, sqlite.py intentions, joined goal on cards | No independent goals CRUD or reassignment UI. |
| F06 | PARTIAL | planning.py compile_goal, preview, apply, app.js setupPlanning, test_provider/partial/reject | Validated mock AI and manual browser path. No real provider, existing-node proposals or token accounting. |
| F07 | PASS tested graph | planning.py check_graph, replace, recommendations, test_cycle/version_dependency/plan | Graph replacement API only after acceptance. Task deletion with dependents refused. |
| F08 | PARTIAL | planning.py rank/recommendations, app.js renderToday, test_plan | Greedy plan, unknown duration separate, conflict check per task only. No global deadline feasibility or context filters. |
| F09 | PASS local | bridge.py action-plan, task editor, test_action_plan and browser reload | Stored in action_details. |
| F10 | PARTIAL | index.html friction, app.js setupFocus, focus screenshot | Five editable suggestions, browser exercised complexity only. |
| F11 | PASS tested transitions | focus.py, sqlite.py single_focus, test_focus, browser.py | No manual clock correction or background multi-device reconciliation. |
| F12 | PARTIAL | focus.py summary, app.js reflection, reflect screenshot | Lifetime totals and completion timeline only. No date-range analysis or outcome feedback. |
| F13 | PARTIAL | focus.py summary, test_calibration | Displays category factor after five measured completions. No adjusted estimates in planning. |
| F14 | PASS scoped | planning.py export, focus.py clear_history, test_history_removal, browser download | Exports business data. Deletion covers ended focus rows and associated receipt content. Operational logs, backups, original imports and other receipts have separate retention. |
| F15 | BLOCKED | No agent/calendar integration enabled | Explicit authorization, preview, rollback and audit design required. |

### Reproduction and evidence

Tested from repository root on macOS arm64 with uv, Python 3.12.13, backend/requirements.lock and tests/requirements.txt. The supplied reference suite is outside root tests. No npm. Earlier regressions included absent v1 collection (404), manual urgency 0 replaced by 12, missing action-plan and history paths. First axe run flagged contrast and accessible-name issues. Corrected labels, badge and tags. Initial benchmark invocation failed due to httpx test header syntax, corrected before collecting samples.

| Command | Exit | Evidence |
|---|---|---|
| python -m unittest discover -s tests -v | 0 | [27 app tests](evidence/application.txt), filtered runner output. Includes startup key reuse, auth, invalid JWT, tenancy, restore, stale patch conflicts, projections of user data, manual/auto urgency, NULLs, mocks and session arithmetic. |
| python tests/legacy_restore.py | 0 | [Original Git schema recovery](evidence/restore.txt), synthetic data only. |
| python tests/run_browser.py | 0 | [Chrome and axe](evidence/browser.txt), fresh loopback server, Playwright 1.66.1, axe-playwright-python 0.1.10. 1440/1024/768/390/320px, reduced motion, 200% root font, both themes, legacy file transfer, offline retry, pause/reload/finish, unlock. External CDN blocked, text chart fallback tested. |
| python tests/benchmark.py | 0 | [Local TestClient samples](evidence/benchmark.txt). One warmup, 30 sequential requests per route, 1,000 tasks with one subtask each, nearest rank. Includes serialization. No network or browser performance claim. |
| node --check app.js, node --check data.js, git diff --check | 0 each | Syntax and diff only. |

Screenshots from synthetic sessions [entry](evidence/entry.png), [Today](evidence/today-1440.png), [mobile](evidence/today-390.png), [320](evidence/today-320.png), [200%](evidence/zoom.png), [matrix](evidence/matrix.png), [preview](evidence/plan.png), [focus](evidence/focus.png), [reflect](evidence/reflect.png). Full-page captures include fixed navigation at viewport bottom. Nine scans with wcag2a, wcag2aa, wcag21a and wcag21aa tags found no violations in those states. Not a WCAG certification.

### Risks and next step

Local evaluation only. Registration open, bearer in localStorage, no logout revocation or rate limits. Shared provider cost exposure if configured. Do not expose publicly. JWT secret file or configured key required on restart. HTTP and file storage are separate. Legacy raw source rows and idempotency receipts retain private content. No production retention policy. Full v1/auth/settings/intentions, generated client and migration tooling incomplete. Legacy times without offset preserved, require explicit correction. Date-only deadlines, full DST ambiguity tests, account time zones and manual screen-reader checks NOT_RUN. CI, dependency advisory scan, live CDN rendering, INP/LCP and matrix frame benchmarks, user experiments and complete visual state matrix NOT_RUN. Starlette warns about future TestClient httpx changes. Framework adoption and R5 require approval.

Next executable slice: add owner-scoped intention list/edit/unlink tests to tests/test_planning.py, run python -m unittest discover -s tests -v, add versioned endpoints preserving linked tasks, then extend tests/run_browser.py coverage through the Plan view. Before any shared deployment complete authentication, limits and provider authorization review.

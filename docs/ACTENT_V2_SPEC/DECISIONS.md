# Approved decision register

All 20 decisions confirmed by the user. Implementation details in other documents remain subordinate.

| ID | Decision | Binding scope |
|---|---|---|
| P01 | Action-oriented | Actual action and outcomes, not task counts |
| P02 | High-autonomy knowledge workers | Researchers, developers, teachers, students and creators |
| P03 | Intention-first | Clarify, Choose, Act; Learn throughout; fast path |
| P04 | Matrix-first | Default and only core workspace |
| P05 | Embedded AI | Optional, on demand, no core dependency |
| P06 | Intention + Action | Two core entities; standalone actions allowed |
| P07 | Guided Execution | Optional assistance, no compulsory workflow |
| P08 | Outcome-first | Outcome and progress; simplicity, reliability, autonomy, privacy, interaction quality; five feature gates |
| B01 | Lean Modular Monolith | Python 3.12, FastAPI, SQLite WAL, Pydantic, REST, uv; incremental |
| B02 | Local-first, Self-hostable | One authoritative SQLite source, local and personal server modes, identity/isolation, backup/export; no distributed sync or SaaS |
| B03 | State + Selective Events | Separate action/session; transactions, optimistic locking, idempotency, DAG, migrations, privacy deletion |
| B04 | Deterministic Adaptive Planning | Feasibility, explainable scoring, DAG, capacity, calibration; rules/greedy first; no LLM ranker |
| B05 | Provider-agnostic Structured AI | Compatible API, configurable URL/model, versioned prompts, minimal context, Pydantic, preview/confirm/transaction; no agents/RAG |
| B06 | Evidence-driven Engineering | P0–P3, five test layers, real macOS, security, recovery, benchmark, independent commits, at most 3 subagents |
| F01 | Lean Modern Web | TS/React/Vite candidate only; audit, modularize, prototype, benchmark before incremental migration |
| F02 | Matrix-centered Workspace | Matrix, Intentions, Insights, Settings; contextual Today/Inbox/Focus/AI/capacity/friction; no permanent sidebar |
| F03 | Spatial Action Canvas | Importance 1–7 downward, urgency 0–12 rightward; snap, inline edit, inspector, keyboard, undo, deterministic label avoidance; no auto reorder; DOM/CSS/Pointer Events/SVG |
| F04 | Apple-inspired Calm Design | Calm, Precision, Momentum, Growth; system fonts, semantic colors, 4px tokens, system/light/dark, stable canvas, restrained translucency; WCAG 2.2 AA target |
| F05 | Calm Motion System | Ambient/interaction/feedback; breathing particles and first-entry character reveal; disable/pause/background stop/reduced motion; CSS/WAAPI/Canvas2D/SVG |
| F06 | Desktop-first, Universally Accessible | One responsive web app; real macOS Safari/Chrome/VoiceOver/trackpad; non-drag alternatives, error states, five frontend test layers, measured performance |

## Change control
Record proposed change, affected IDs, alternatives, evidence, migration impact and user approval. Do not treat an untested design as approved implementation. Feature admission requires Necessity, Alignment, Minimality, Cost and Evidence. Reject, simplify or defer features that fail. Preserve prior decisions and historical records.

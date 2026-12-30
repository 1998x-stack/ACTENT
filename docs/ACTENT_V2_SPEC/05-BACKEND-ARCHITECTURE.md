# Backend architecture
Decisions B01 B02 B03 B05 B06. FR-10 FR-16.

One FastAPI process, Python 3.12, Pydantic, SQLite WAL, uv, REST. Routers validate/authenticate; services own business rules and transaction boundaries; database module owns connections, migrations and snapshots; optional AI adapter handles provider transport. Extract modules only when responsibilities warrant it. No microservices, queue broker, separate analytics DB or distributed cache. Candidate services intentions/actions/clarify/choose/execution/feedback. Reuse existing task tables and routers where possible.

## Deployment
Local default bind 127.0.0.1; same-origin frontend/API. Personal server uses same code and one authoritative DB, HTTPS reverse proxy, explicit account provisioning, no open registration by default. Do not expose local development server directly to internet. Cross-device clients connect to server; no distributed sync. Use owner-scoped queries and constraints on every entity and edge. Review session expiry/revocation, password hashing, rate limits, CORS, CSP, XSS, CSRF appropriate to auth transport, secret storage and dependency advisories. Existing localStorage bearer is a risk to audit, not an endorsed target. If migrating to cookies, add CSRF defenses and test. No secrets in browser, logs, exports or Git. Custom AI endpoint is administrator-controlled, validate scheme/host/redirects, prevent SSRF while explicitly allowing configured local endpoints. No silent cloud fallback.

## Persistence and operations
Enable foreign keys per connection; WAL and bounded busy timeout; short write transactions; no provider network calls inside transaction. Schema versions and forward migrations, consistent SQLite backup API (not copying live DB alone), verify integrity and restore on disposable database. Back up before migration, preserve old data, document rollback/restore and downtime. No destructive migration without explicit approval. Export owner data in documented versioned JSON; deletion covers events, proposals, receipts and backup retention limitations. Avoid leaking cross-owner existence.

## Observability
Structured logs with request ID, operation, latency, outcome and sanitized error class; AI model/provider alias, token counts when available, latency and failure type. No raw prompts, titles, tokens or credentials by default. Bound retention and size. Health endpoint minimal; diagnostics local/admin. No external telemetry requirement.

## Historical source anchors (not reverified)
README previously described uv/Python 3.12 and same-origin app; backend/main.py startup/static/CSP; database/sqlite.py and snapshot.py; routers/auth.py, planning.py, focus.py; data.js. Earlier local launch: `uv venv --python 3.12`, activate, `uv pip install -r backend/requirements.lock`, `python -m uvicorn --app-dir backend main:app --host 127.0.0.1 --port 8000`. Recheck current instructions before execution. Root AGENTS and CONTEXT previously lagged README; reconcile, do not blindly overwrite.

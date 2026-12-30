# Data and API contracts
Decisions P06 B02 B03 B05. FR-05 FR-06 FR-09 FR-10 FR-14.

## Logical schema (not mandatory physical rename)
Intention: id, owner_id, title, purpose, success_criteria, outcome/status, version, timestamps. Action: id, owner_id, nullable intention_id, title, importance 1–7, urgency 0–12, status, estimate_minutes nullable positive, remaining_minutes nullable nonnegative, acceptance_criteria, deadline nullable, version, timestamps. Dependency: owner, prerequisite_id, dependent_id; unique edge, no self-edge, same owner, acyclic. Execution session: owner, action_id, state, start/end, pause accounting, actual duration. Selective event: owner, entity reference, event type, occurred_at, minimal payload/schema version. Proposal: owner, payload/hash, base versions, prompt version, expiry, status. Receipt: owner/operation/key, request fingerprint, response reference, retention. Settings: owner preferences; credentials separate. Reuse tasks/action_details/focus_sessions rather than rename solely for terminology. Index owner/status and dependency endpoints; verify query plans before extra indexes.

## State invariants
Action Pending → In Progress → Completed; direct Pending → Completed allowed; cancel nonterminal; explicit reopen completed to Pending, retain history. Session Running ↔ Paused → Finished or Cancelled; terminal states immutable except explicit privacy deletion. Finish session does not complete action. Start action can be independent of timer. Blocked is derived from incomplete prerequisites; cancelled prerequisite does not silently satisfy dependency. Explicitly remove/resolve edge. Completion of blocked action requires dependency resolution, not bypass. One active/paused session per owner is candidate existing constraint. Intentions may be active/achieved/closed without achievement; user confirms outcome, never infer from all actions done. Archive distinct from completion. UTC timestamps, preserve date-only semantics and timezone where relevant; test DST.

## API candidate contracts
Preserve existing routes until compatibility audit; names below describe target semantics, not confirmed endpoints.

| Method/path | Contract |
|---|---|
| GET/POST /api/v1/intentions | owner-scoped list/create |
| PATCH /api/v1/intentions/{id} | expected version, explicit null semantics |
| GET/POST /api/v1/actions | filter/list/create; existing tasks compatibility |
| PATCH /api/v1/actions/{id} | versioned edit/status/link/coordinates |
| PUT /api/v1/actions/{id}/dependencies | atomic replacement and DAG validation |
| POST /api/v1/recommendations | read-only deterministic preview with budget and reasons |
| POST /api/v1/proposals | validated draft, no domain mutation |
| POST /api/v1/proposals/{id}/apply | confirm accepted subset, versions, hash, idempotency |
| POST /api/v1/sessions | start optional timer |
| POST /api/v1/sessions/{id}/transition | pause/resume/finish/cancel |
| GET /api/v1/insights | sample counts, outcome and calibration |
| GET /api/v1/export | owner-scoped versioned JSON |

Mutation responses return canonical state/version; 401 unauthenticated, 404 inaccessible/missing, 409 stale version or mismatched receipt, 422 invalid fields/graph, 503 unavailable provider. Problem JSON with request ID, safe detail. Idempotency scoped by owner/operation/key; same fingerprint replay, different fingerprint conflict; atomic receipt+mutation+event. Version check in SQL update; no lost updates. Preview expiration and base versions checked again at apply; accepted subset must include required prerequisites or already satisfied ones. Undo is a new versioned compensating operation. No generic event replay as source of truth.

## Migration
Inventory schema, snapshot, test old fixtures, additive columns/tables first, deterministic backfill with explicit unknowns, preserve IDs and owner mapping, verify row counts/relationships/integrity and restore. Legacy imports must be explicit, idempotent and workspace scoped. Events only for meaningful transitions (proposal accepted, action started/completed/reopened, session finished, friction reported, outcome recorded); no clickstream. Privacy deletion must cover related events and receipts without retaining sensitive payloads. Historical focus completion directly updated task completion; verify and fix transaction/version semantics before new UI.

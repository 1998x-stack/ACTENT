# Product requirements

Implementation priority below is proposed sequencing, not a waiver of approved decisions or security gates.

| Requirement | Acceptance behavior | Decisions | Spec | Priority |
|---|---|---|---|---|
| FR-01 | Matrix default; display active actions at authoritative coordinates | P04 F02 F03 | 03 | P0 |
| FR-02 | Quick capture without AI; retain input on failure | P03 P05 P06 | 03 | P0 |
| FR-03 | Drag/snap and non-drag coordinate editing | F03 F06 | 03 | P0 |
| FR-04 | Inline edit, filters, undo with conflict handling | F02 F03 B03 | 03 | P0 |
| FR-05 | Create/edit intentions, link/unlink actions, record outcome | P06 P08 B03 | 06 | P0 |
| FR-06 | Owner-scoped DAG; reject cycles and invalid prerequisites | B03 B04 | 06 | P0 |
| FR-07 | Explainable next-action recommendation, no automatic moves | B04 P07 F03 | 07 | P0 |
| FR-08 | Optional time budget, buffer and explicit commitment | B04 P07 | 07 | P0 |
| FR-09 | Independent action and session transitions; optional timer | B03 P07 | 06 | P0 |
| FR-10 | Durable state, migration, backup, restore and export | B02 B03 B06 | 05 | P0 |
| FR-11 | Optional AI clarify/decompose with preview and confirmation | P05 B05 | 07 | P1 |
| FR-12 | User-initiated friction help, no psychological inference | P07 B05 | 07 | P1 |
| FR-13 | Historical duration calibration, sparse-data fallback | B04 P08 | 07 | P1 |
| FR-14 | Outcome and lightweight insights; privacy deletion | P08 B03 | 06 | P1 |
| FR-15 | Calm particles/reveal, theme, reduced motion and stop | F04 F05 F06 | 04 | P1 |
| FR-16 | Secure personal server and owner isolation | B02 B06 F06 | 05 | P1 |

## Journeys
Fast: capture title → save → matrix → optional Start → explicit Done. No AI or intention required. Guided: express goal → clarify success criteria → manually create actions or preview AI proposal → edit/confirm → matrix → choose feasible action → execute → record outcome. Cancel proposal without changes. Stuck: user requests help → select obstacle or describe it → receive optional next step → accept/edit/dismiss. Today: filter or select candidate actions, set available time, preview feasible plan, explicitly commit; no automatic coordinate changes. Insights: show outcomes and sample counts, distinguish missing data from zero. Settings: theme, motion, provider, export/delete, deployment guidance.

## Acceptance boundaries
Every mutation has pending/saved/error/conflict feedback. AI failure never disables manual workflows. No permanent sidebar; four top-level destinations only. No hidden automatic changes. Empty state offers capture. Completion and session finish are distinct. Reopening must not erase history. Archived/cancelled items remain accessible according to retention policy. Unknown duration must not be treated as zero. P0 data/security failures block any release, including P1 features. Full release requires applicable FR tests in 08. Native apps, calendar automation and advanced algorithms are deferred.

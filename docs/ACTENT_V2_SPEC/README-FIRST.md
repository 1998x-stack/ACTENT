# ACTENT V2 — Specification entry point
Version 1.0 | 2026-12-30 | Design baseline, not release certification

Read DECISIONS first, then 01–09; execute 10 only inside the target repository. Target: https://github.com/1998x-stack/ACTENT/tree/feat/actent-local . This package is a proposed replacement specification, not a command to overwrite existing documents. Reconcile existing docs/ACTENT_V2 and preserve history.

Authority: DECISIONS governs approved choices; 02 governs requirements; 03–07 govern implementation contracts; 08 governs evidence; 09 governs sequence. Conflicts require an explicit decision, not silent reinterpretation. MUST denotes a requirement; SHOULD a preferred implementation; candidate values require measurement. No fresh checkout, live provider call, browser test or benchmark was performed while preparing this package. Historical observations are not current verification.

## Reading map
- [DECISIONS](DECISIONS.md): approved decisions.
- [01 Product vision](01-PRODUCT-VISION.md), [02 PRD](02-PRD.md).
- [03 Frontend](03-FRONTEND-DESIGN.md), [04 Design system](04-DESIGN-SYSTEM.md).
- [05 Backend](05-BACKEND-ARCHITECTURE.md), [06 Data/API](06-DATA-AND-API.md), [07 Decision/AI](07-DECISION-AND-AI.md).
- [08 Testing](08-TESTING.md), [09 Roadmap](09-IMPLEMENTATION-ROADMAP.md), [10 Codex prompt](10-CODEX-PROMPT.md).

All requirements FR-01–FR-16 are traced in 02 and tested in 08. Numerical budgets are provisional. Do not confuse V2-R0–R6 with historical R0–R4. No secrets, user databases, generated logs or model credentials belong in Git.

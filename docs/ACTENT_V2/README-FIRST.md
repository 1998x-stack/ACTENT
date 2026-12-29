# ACTENT V2 — integration
This package contains specifications, not the application. Compare and merge files into the existing repository; do not overwrite existing AGENTS.md or user changes. Retire the previous architecture addendum from active instructions after comparing it; keep history in Git. ACTENT is a provisional brand; remote rename is manual and requires your decision.

1. Run `git status` and `git remote -v`; preserve uncommitted work. Create `git switch -c feat/actent-evolution-v2` if appropriate.
2. Copy the package files; merge AGENTS.md and existing status rather than replacing them.
3. Run `python -m unittest discover -s tests -p test_reference.py -v` from root for reference tests only (merge with existing tests if necessary).
4. Launch `codex` and send: Read CODEX_PROMPT.md, AGENTS.md and all three normative documents under docs. Execute R0 and proceed through authorized acceptance gates; make real changes and run real tests.
5. Resume with: Read docs/IMPLEMENTATION_STATUS.md, current git diff and actual test evidence; verify the first unfinished gate and continue.

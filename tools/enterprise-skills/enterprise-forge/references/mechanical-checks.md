# Mechanical Checks

Run these as binary checks before deeper probing:

1. import resolution
2. untracked or orphaned source files
3. contract items without tests
4. debug artifacts
5. obvious drift against the plan
6. tenant or auth safety flags where applicable
7. mutable module-level state or concurrency risks where applicable
8. changed runtime files without executing tests/live/E2E proof
9. schema/query/data claims without real DB proof
10. UI/PDF/file workflows without headless browser proof
11. edge cases from plan/contract without tests or explicit non-goal
12. missing local mirror for required PR body, delivery, no-new-mock, DB ownership, live-proof, or CI gates
13. review/forge evidence captured before a later code pivot

Hard failures should be fixed before deeper forge work continues.

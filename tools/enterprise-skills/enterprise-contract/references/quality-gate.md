# Contract Quality Gate

All checks must pass before the contract can move from `DRAFT` to `LOCKED`.

1. Every deliverable from the design appears in the contract.
2. Every postcondition can become a concrete test assertion.
3. Every changed output has a consumer map.
4. Blast radius covers siblings, consumers, and alternate entry points.
5. Error cases cover user input and external dependencies.
6. Non-goals are explicit.
7. Traceability matrix has no orphaned contract items.
8. Proof-scope label matches what is actually covered.
9. Order hardening docs were read when applicable.
10. No vague words like `works`, `handles`, `appropriately`, or `etc`.
11. Every postcondition is grounded in current code read in this branch/worktree.
12. No postcondition is based only on migrations, diffs, branch names, or plan prose.
13. Every schema/query/data-sensitive postcondition names real DB evidence and a mock-free live/integration test.
14. File and module architecture records responsibility, directory rationale, public seam, and SRP risk.
15. Every changed runtime file maps to code-level proof and source-to-consumer E2E trace.
16. Edge cases are tested or explicitly scoped out.
17. UI, PDF upload, file upload, preview/download, modal, navigation, and rendered-output workflows name headless browser proof.

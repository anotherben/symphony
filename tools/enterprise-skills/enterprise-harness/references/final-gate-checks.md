# Final Gate Checks

Run and record:

1. required artifacts exist
2. no forbidden Claude files were modified
3. expected skill folders exist
4. frontmatter exists in every `SKILL.md`
5. staged references exist where linked
6. install target is not touched without approval
7. verification report exists for the current agent session
8. every contract `PC-*` and invariant has trace proof: current evidence file, command output, test file, test name, and changed runtime path or documented non-runtime reason
9. changed runtime files have code execution proof, E2E trace proof, or documented non-runtime reason
10. schema, query, and data-sensitive changes have live/integration DB proof, not mock-only, migration-only, or diff-only evidence
11. UI, PDF, file upload, preview, download, and rendered workflow changes have headless browser evidence
12. edge cases named in plan or contract are verified or explicitly blocked
13. remaining risks are named explicitly
14. repo gate matrix passed locally: PR body/delivery gate, no-new-mock guard, DB ownership gate, live-proof registry, and required CI mirrors
15. review and forge artifacts cover the current final diff after any CI-driven pivot
16. PR timing policy is satisfied: normal PRs can remain open, high-risk PRs are draft until gates pass or have an explicit exception, and Copilot/advisory comments are either reviewed on current head or routed to advisory-harvest
17. Verification commands were run through `run_with_receipt.py`, producing current-head command receipts
18. `check_pc_trace.py` passes against the current postcondition registry, verification evidence, and receipt log
19. `changed_file_proof_map.py` passes for the current diff, verification evidence, and receipt log
20. `validate_worker_artifacts.py` passes for every delegated Codex worker output, or the verification report records that no delegated workers were used
21. `pr_readiness_gate.py` passes for PR-backed work or the verification report records `not-applicable`; high-risk non-draft exceptions need receipt-backed gate evidence
22. `validate_structured_proof.py` passes for verification, forge/review, and solution artifacts

Use `FAIL` for missing artifacts or unauthorized install writes.
Use `FAIL` when a contract item is represented only by a test count, suite summary, or stale report instead of PC-level trace proof.
Use `FAIL` for missing code execution proof, required live DB proof, required E2E trace proof, or required headless browser proof.
Use `FAIL` when required repo gates are only assumed from CI or when review/forge evidence predates the current code.
Use `FAIL` when a high-risk PR is treated as normal without rationale, when stale Copilot/advisory review is counted as current-head evidence, or when useful advisory comments are skipped without fix/follow-up/trap/gate/eval disposition.
Use `FAIL` when structured proof blocks are missing, stale, not on the current head, or do not map every changed runtime file.
Use `FAIL` when delegated worker claims are not backed by Codex headless worker result artifacts.

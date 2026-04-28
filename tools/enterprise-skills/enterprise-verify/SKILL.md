---
name: enterprise-verify
description: Use when enterprise work is about to be declared complete and the claim needs fresh evidence, postcondition tracing, and an explicit proof-scope verdict
---

# Enterprise Verify
## Global Precheck

Before reading further, writing artifacts, delegating, or changing files, run:

```bash
enterprise-precheck --skill enterprise-verify
```

If it exits non-zero, stop and report stderr verbatim. Do not hand-craft packet files or evidence markers to bypass it.


Final evidence gate for enterprise work.

## Required Background

- `verification-before-completion`

## PR Readiness Evidence

Verification must state the PR readiness mode when a PR exists or will be opened:

- `normal-open`: required checks and repo gates are enough for merge readiness; Copilot/advisory comments are harvested but not waited on indefinitely.
- `high-risk-draft`: PR remains draft until review/forge/verify/harness pass and Copilot has reviewed the current head or advisory-harvest follow-up is recorded.
- `advisory-harvest`: non-blocking Copilot comments are classified after merge/auto-merge readiness and routed into fix, follow-up, trap/gate/script, contract/plan rule, or eval.

If the repo's Copilot draft-review setting is unknown, do not claim draft-by-default improves safety. Say the setting is unknown and use high-risk draft only when it will not hide useful review.

## Required Workflow

1. Run the agent-bound verify gate in [agent-stage-gates.md](../enterprise/references/agent-stage-gates.md) before accepting stage entry.
2. Run the full relevant verification commands now, not from memory.
3. Trace contract items or task claims to actual test evidence.
4. Classify the final diff as `required`, `enabling`, or `drift`.
5. Map every changed runtime file to code-level execution proof.
6. Trace every cross-layer behavior source-to-consumer, including edge cases from plan/contract.
7. Require live DB proof for schema/query/data claims and headless browser proof for UI/PDF/file/upload/rendered workflows.
8. Run the repo gate matrix locally before final signoff: PR body/delivery gate, no-new-mock guard, DB ownership gate, live-proof registry, and required CI mirrors.
9. Confirm review/forge evidence covers the current final diff, not a pre-pivot version.
10. Classify PR readiness mode and record Copilot/advisory disposition for the current head.
11. Run verification commands through `tools/enterprise-skills/enterprise-harness/scripts/run_with_receipt.py` so proof has current-head command receipts.
12. Include structured `enterprise_pc_trace`, `enterprise_changed_file_proof`, and `enterprise_pr_readiness` records in the report. PC and changed-file records must cite receipt ids.
13. Validate the report with `tools/enterprise-skills/scripts/validate_structured_proof.py` before declaring verification complete.
13. Write the report using [verification-report-template.md](references/verification-report-template.md).
14. Record the verification report in the current agent session.
15. State the proof-scope verdict explicitly.
16. Only after fresh verification passes should work move to `enterprise-harness` for the final ship gate.

For non-trivial, schema-sensitive, tenant-sensitive, money/order/inventory/invoice, or UI workflow changes, verification should be multi-agent when available: split evidence freshness, schema/live DB proof, E2E/workflow trace, and headless browser/UI proof. If delegation is unavailable, run the same checks sequentially and label the limitation.

When verification lenses are delegated, use Codex headless by default and follow
[codex-headless-workers.md](../enterprise/references/codex-headless-workers.md).
Each worker must receive a compact verification packet with the assigned proof
surface, required receipt-backed commands, expected structured records, and
output path. Do not count cmux panes, OpenCode, Kimi, or other runtimes as
verification proof unless parity has been proven for MCP access, skills, repo
policy, and structured output in the current repo.

## Completion Reliability

- The verification document is the exit artifact. Write it before polishing optional prose or summaries.
- If time or context is tight, write a minimal but valid verification report first, then enrich it only if time remains.
- Update contract traceability statuses from `pending` to `passed` or `failed` based on the fresh evidence you just ran.
- If review already finished and fresh commands already ran in this session, move straight into the report and verdict. Do not reopen upstream design or discovery work.
- For bounded work, prefer a short, concrete report over a long narrative.

## Rules

- No `should work`
- No `probably fine`
- No completion claim without fresh output
- No `full-system` verdict unless the evidence actually covers the full system
- Do not invoke `enterprise-harness` as a substitute for fresh verification evidence
- No mocked DB proof for schema/query/data claims
- No GUI/manual browser proof as required evidence; UI verification must remain headless
- No stale review/forge proof after a CI or gate-driven code pivot
- No final claim while repo gate matrix commands are unrun, missing, or only assumed
- No final merge-readiness claim without PR mode, high-risk draft disposition, and Copilot/advisory-harvest disposition

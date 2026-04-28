---
name: enterprise-build
description: Use when a locked enterprise contract exists and implementation must proceed through strict TDD, contract traceability, and staged review handoffs
---

# Enterprise Build
## Global Precheck

Before reading further, writing artifacts, delegating, or changing files, run:

```bash
enterprise-precheck --skill enterprise-build
```

If it exits non-zero, stop and report stderr verbatim. Do not hand-craft packet files or evidence markers to bypass it.


Contract-driven implementation for portable enterprise work.

## Required Background

- `test-driven-development`
- `subagent-driven-development` when the plan has safe isolated tasks

## Entry Gate

Before editing source files, confirm:

- the current agent session recorded the plan
- the current agent session recorded the contract
- the recorded contract status is `LOCKED`

If any of those are missing, stop and go back upstream.

## Required Workflow

1. Read the locked contract, the implementation plan, and the current repo profile.
2. Run the agent-bound build gate in [agent-stage-gates.md](../enterprise/references/agent-stage-gates.md) before editing source files.
3. Decide the build mode before editing: `lead-only` for tightly coupled or tiny work, `subagent-sliced` when independent postconditions can be assigned with disjoint write ownership.
4. Implement one postcondition at a time with TDD.
5. Record progress in the build status model from [build-status-tracking.md](references/build-status-tracking.md).
6. Record build-stage handoff data in the current agent session before review.
7. Do not add scope that is not in the contract.
8. Run or stage the repo gate commands named by the contract as soon as their prerequisites exist, not only after PR creation.
9. Hand off to `enterprise-review` after each meaningful task boundary or after the whole build, depending on the path size.

## Subagent Build Mode

Use subagents by default when the contract has two or more independent build slices
with clear file ownership. Do not delegate the critical-path decision, integration
ownership, contract interpretation, or final verification.

For automated build workers, use Codex headless by default and follow
[codex-headless-workers.md](../enterprise/references/codex-headless-workers.md).
Do not use cmux panes, OpenCode, Kimi, or other runtimes as the primary build
automation path unless parity has been proven for MCP access, skills, repo policy,
and structured output in the current repo.

Before dispatch, write a compact build-slice map:

- slice id and contract PC ids
- owned files/directories each worker may edit
- forbidden files/directories each worker must not touch
- required RED test and GREEN command
- required receipt-backed proof command, when verification evidence is needed
- dependency order between slices
- Codex headless prompt/result paths under `.codex/enterprise-state/dispatch/<slug>/build/`

Only dispatch subagents when the write sets are disjoint or explicitly ordered. Each
worker must know they are not alone in the codebase, must not revert others' work,
and must return: changed files, test commands/results, receipt ids when used, PC ids
updated, and unresolved risks.

The lead agent remains responsible for integrating worker changes, resolving
conflicts, running the relevant combined checks, updating postcondition status from
actual runner output, and handing off to independent review/forge. A worker's local
GREEN is not build completion until the lead has integrated it and rerun the required
slice or combined gate.

For schema/query/data-sensitive work, the first relevant RED test must be live DB or real integration proof against migrated Postgres. Mocked DB tests may supplement behavior coverage but do not satisfy schema/query proof.

For UI, PDF upload, file upload, preview/download, modal, navigation, or rendered-output work, build must leave a headless browser command ready for review/verify.

For repos with no-new-mock or DB ownership gates, build must keep the diff compliant while coding. Do not introduce new inline DB mocks for schema/query proof, and do not route writes through mixed-owner direct-write files unless the locked contract explicitly owns that seam.

If the locked contract already exists and the prompt asks for the next step, classify the transition as `STAGE_ONLY` build entry rather than re-triaging the whole program.

If the prompt explicitly states that the committed repo profile and repo-local overlay are already current, do not reopen discover work by default.

## Rules

- One `RED` -> one `GREEN`
- The test must fail for the right reason before code is added
- Contract amendments only happen through the forge recycle loop
- If a planned task is independent, subagent-sliced execution is preferred over one large mixed diff
- Never give two subagents overlapping write ownership unless one is explicitly read-only or ordered after the other completes
- For bounded work, keep build-status notes terse and leave enough runway for review and verification in the same session
- CI-driven code pivots invalidate previous review/forge coverage for the affected files. Re-run review/forge on the current diff after the pivot.

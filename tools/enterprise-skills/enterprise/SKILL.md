---
name: enterprise
description: Use when starting a feature, significant refactor, enterprise hardening effort, or multi-stage bugfix that needs end-to-end workflow control, portable repo-local artifacts, and explicit proof scope
---

# Enterprise
## Global Precheck

Before reading further, writing artifacts, delegating, or changing files, run:

```bash
enterprise-precheck --skill enterprise
```

If it exits non-zero, stop and report stderr verbatim. Do not hand-craft packet files or evidence markers to bypass it.


Portable enterprise workflow wrapper. This suite is repo-agnostic, publishable, and intended to generate repo-local overlays that travel with the repository.

## Core Rules

- Use a GPT-5.5 fresh baseline: state the outcome, success criteria, constraints, output shape, and stop rules; load detailed stage procedure only when it changes behavior.
- Planning and contract quality may consume most of the lane. Do not rush to build while schema, tenant, identity, current-code, file-boundary, E2E, or evidence questions remain open.
- Keep proof scope explicit: `function-level`, `slice-level`, `domain-level`, or `full-system`.
- No production code before a locked contract, except a documented inline contract on `QUICK` path work.
- No completion claim before fresh verification evidence.
- Schema/query/data claims require current code reads plus real database proof. Migrations, diffs, and mocks are not enough.
- UI, PDF upload, file upload, preview/download, modal, navigation, and rendered-output claims require headless browser proof when verified.
- Mechanical gates are part of the baseline: eval validation, structured proof validation, PC trace checking, changed-file proof mapping, PR readiness checking, and overlay manifest hash validation must pass where relevant.
- Codex headless is the default enterprise worker runtime for delegated build, review, forge, and verify slices. Use [codex-headless-workers.md](references/codex-headless-workers.md) before dispatching automated workers.
- Repo-portable facts belong in committed `.codex/enterprise-state/` files.
- Machine-specific facts belong in gitignored local-machine state, not committed profiles.
- In-flight workflow state belongs in gitignored `.codex/enterprise-state/agent-sessions/<agent-id>.json`, not repo-global status files.
- For high-risk domains, fail closed if required docs, return legs, or downstream consumers remain untraced.

## Path Selection

Use the routing matrix in [workflow-routing.md](references/workflow-routing.md).

- `DISCOVER_ONLY`: initial repo uplift, environment setup, or portability refresh
- `QUICK`: tiny, bounded changes with no meaningful architecture ambiguity
- `STANDARD`: clear feature or fix with moderate blast radius
- `FULL`: multi-stage work needing discovery, design, contract, adversarial review, and evidence pack
- `DEBUG`: bug or regression path when the problem is not yet understood

## Required Workflow

1. Decide the path up front and say it plainly.
2. Resolve or mint the current agent id with `python3 tools/enterprise-skills/enterprise/scripts/agent_session.py ensure ...` and keep using that same agent session for the whole lane.
3. If the repo profile is missing, stale, or contradicted by reality, run `enterprise-discover`.
4. Keep `.codex/repo-skills/<repo-family>-enterprise*` in sync with the committed repo profile.
5. Produce the upstream artifact for each downstream stage and record it in the current agent session.
6. Stop if a required upstream artifact or required domain standard is missing.
7. State the final proof scope explicitly. If it is not truly `full-system`, say what remains unproven.
8. Run `python3 tools/enterprise-skills/scripts/validate_evals.py --root tools/enterprise-skills` before claiming the enterprise skill family itself is hardened.

## Execution Discipline

- Reuse only the minimal skill subset required by the chosen path. Do not open every related skill just because it exists.
- Keep delegated worker context packet-based and compact. Do not pass a whole chat transcript when a plan/contract/postcondition packet is enough.
- Probe and record Codex headless MCP visibility before relying on automated workers. If required MCPs are missing, fail closed or run the same lenses sequentially in the lead session.
- If the task brief is already specific, approved, and bounded, do not invoke `brainstorming` just to restate the brief.
- For `QUICK`, `STANDARD`, or other bounded slice work, keep plan, contract, review, and verification artifacts concise and task-specific.
- Preserve time and attention for downstream completion. Do not spend the whole lane polishing upstream prose while review or verification is still unwritten.
- If the user asked for end-to-end completion, continue through downstream stages in the same lane until the verification artifact exists or a real blocker stops you.

## Agent-Bound Enforcement

- Use [agent-session-model.md](references/agent-session-model.md) for the state split.
- Use [agent-stage-gates.md](references/agent-stage-gates.md) for stage-entry enforcement.
- Never use another agent's session file as the source of truth for your stage entry.

If the prompt explicitly states that the committed repo profile and repo-local overlay are already current, do not restart bootstrap work unless the prompt also describes new drift.

## Existing Codex Skills To Reuse

- `brainstorming` for feature design
- `writing-plans` for implementation plans
- `test-driven-development` for implementation
- `systematic-debugging` for root-cause work
- `code-reviewer` and `requesting-code-review` for review
- `verification-before-completion` for completion claims

## High-Risk Domain Rule

If the task touches money movement, orders, auth, privacy, regulated data, external integrations, user safety, or any end-to-end hardening claim:

- locate the repo's source-of-truth docs first
- trace downstream and return-leg consumers explicitly
- keep the proof label below `full-system` until every required leg is evidenced

If the repo has no clear source-of-truth docs for that domain, record the gap and fail closed on the enterprise claim.

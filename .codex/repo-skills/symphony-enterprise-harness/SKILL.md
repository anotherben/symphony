---
name: symphony-enterprise-harness
description: Use when working in the Symphony repo and final ship gating must be anchored to the repo-local profile, traps, and source-of-truth docs
---
# Symphony Enterprise Harness

Repo-local overlay for the Symphony repository.

## Global Precheck

Before reading further, writing artifacts, delegating, or changing files, run:

```bash
enterprise-precheck --skill symphony-enterprise-harness
```

If it exits non-zero, stop and report stderr verbatim. Do not hand-craft packet files or evidence markers to bypass it.

## Required Context

- Read `.codex/enterprise-state/repo-profile.json`
- Read `.codex/enterprise-state/repo-traps.json`
- Read `.codex/enterprise-state/repo-best-practices.json` if it exists
- Read `.codex/enterprise-state/local-machine.json` only when command availability or this computer matters
- Read your own gitignored agent-session file under `.codex/enterprise-state/agent-sessions/<agent-id>.json` once stage work begins

## Repo-Local Hard Rules

- Use the GPT-5.5 fresh baseline: outcome, success criteria, constraints, evidence, and stop rules come before legacy prompt ceremony.
- It is acceptable for planning and contract work to consume most of the lane when schema, tenant, identity, workflow, or file-boundary proof is unclear.
- Schema, query, and data-sensitive claims require current runtime code reads plus live/integration database proof. Mock-only proof, migration-only proof, and diff-only proof do not count.
- All verification and browser work must be headless. Manual GUI proof is supporting context only, never completion evidence.
- Mirror required CI and repo-specific local gates before PR, using commands from the current repository profile or repo-local config rather than assuming a fixed command list.
- Repo-local overlay freshness must be proven by `.codex/repo-skills/*-manifest.json` hashes. If the manifest is stale, rerun discover before relying on overlays.
- Codex headless is the default enterprise worker runtime for delegated build, review, forge, and verify slices. Probe `codex mcp list --json` before dispatch and fail closed if required MCP servers are missing.
- Do not use cmux panes, OpenCode, Kimi, or other runtimes as primary enterprise automation unless MCP, skills, repo policy, and structured-output parity are proven for this repo.
- Delegated worker prompts must be compact packet files with stage, PC/lens ids, owned paths, forbidden paths, required commands, output paths, and stop rules. Do not pass a whole chat transcript.
- Repo-local gate commands from the committed repo profile: `cd elixir && make test` for unit and integration tests (logic or adapter behavior changes); `cd elixir && make fmt-check` for format check (before review and verify); `cd elixir && make lint` for lint/spec gate (before review and verify); `cd elixir && make all` for full local CI (before completion when Elixir/mise is available); `cd elixir && make e2e` for live Linear/Codex E2E (only with LINEAR_API_KEY and live external test intent).
- If CI or a local gate forces a code pivot, prior review/forge evidence for affected files expires. Re-run the attack on the current final diff.
- If merge blockers, PR body requirements, live-proof commands, or ownership gates are unknown, stop before build instead of learning them from failed CI.
- Apply the PR reviewer trap matrix when relevant: migration runner compatibility, SQL literal/precedence/sargability/type hazards, atomic concurrency/idempotence, state-transition metadata cleanup, live-test safety, mock shape vs real query shape, UI/rendered-output parity and escaping, exact docs/contracts/paths, valid falsy values, and original-vs-transformed identity fields.
- Final ship gating must use receipt-backed PC trace proof, not test counts. Every contract postcondition must map to current command receipt, test file, test name, command output, and runtime path or documented non-runtime reason.
- If delegated workers were used, final ship gating must confirm Codex headless worker outputs exist and are referenced by structured proof or attack-lens records.
- Final ship gating must run `run_with_receipt.py` for verification commands, then `check_pc_trace.py`, `changed_file_proof_map.py`, `pr_readiness_gate.py` for PR-backed work, and `validate_structured_proof.py` on touched artifacts.
- Final ship gating must fail closed if code execution proof, live DB proof, E2E trace evidence, or headless browser evidence is required but missing.
- Final ship gating must fail closed if repo gate matrix evidence is missing or review/forge evidence predates the final diff.
- Final ship gating must fail closed when high-risk PRs skip draft/readiness policy without rationale or useful Copilot/advisory comments are not fixed, tracked, or converted into trap/gate/eval learning.

## Required Workflow

1. Resolve commands, relative paths, workspace packages, and source-of-truth docs from the committed repo profile.
2. If the committed profile is missing, stale, or contradicted by reality, run the repo-local discover wrapper first.
3. Invoke `enterprise-harness`.
4. Keep repo-specific learnings in committed `.codex/enterprise-state/` files, and keep machine-only facts out of git.
5. Use your own gitignored agent session under `.codex/enterprise-state/agent-sessions` as the only source of in-flight stage truth.

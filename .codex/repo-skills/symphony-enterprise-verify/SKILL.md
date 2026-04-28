---
name: symphony-enterprise-verify
description: Use when working in the Symphony repo and fresh verification must be anchored to the repo-local profile, traps, and source-of-truth docs
---
# Symphony Enterprise Verify

Repo-local overlay for the Symphony repository.

## Global Precheck

Before reading further, writing artifacts, delegating, or changing files, run:

```bash
enterprise-precheck --skill symphony-enterprise-verify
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
- Verify must re-test against current code, not only review artifacts. Every changed runtime file needs a code execution trace or a documented non-runtime reason.
- Delegated verification lenses should run as Codex headless workers by default, with worker outputs referenced by structured proof records.
- Verify commands must produce command receipts; structured `enterprise_pc_trace` and `enterprise_changed_file_proof` records must cite matching receipt ids.
- Verify must include structured `enterprise_pc_trace`, `enterprise_changed_file_proof`, and `enterprise_pr_readiness` records.
- Cross-layer behavior requires full E2E trace evidence. UI changes, including PDF upload/preview/download flows, require headless browser testing.
- Verify must run or explicitly justify every repo gate matrix command before final signoff.
- Verify must record PR mode, high-risk draft disposition, Copilot/current-head review status, and advisory-harvest routing.

## Required Workflow

1. Resolve commands, relative paths, workspace packages, and source-of-truth docs from the committed repo profile.
2. If the committed profile is missing, stale, or contradicted by reality, run the repo-local discover wrapper first.
3. Invoke `enterprise-verify`.
4. Keep repo-specific learnings in committed `.codex/enterprise-state/` files, and keep machine-only facts out of git.
5. Use your own gitignored agent session under `.codex/enterprise-state/agent-sessions` as the only source of in-flight stage truth.

---
name: symphony-enterprise-discover
description: Use when working in the Symphony repo and repo discovery and portability refresh must be anchored to the repo-local profile, traps, and source-of-truth docs
---
# Symphony Enterprise Discover

Repo-local overlay for the Symphony repository.

## Global Precheck

Before reading further, writing artifacts, delegating, or changing files, run:

```bash
enterprise-precheck --skill symphony-enterprise-discover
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
- Discover must write an overlay manifest with generator version, generated timestamp, repo-profile/trap/best-practice hashes, generic source hashes, and generated skill hashes.
- Discover must run `python3 tools/enterprise-skills/enterprise-discover/scripts/validate_overlay_manifest.py --repo-root . --manifest .codex/repo-skills/<repo-family>-manifest.json` before relying on overlays.

## Required Workflow

1. Refresh the committed repo profile, trap file, and best-practices file for this repo.
2. Refresh the gitignored local-machine file only for this computer.
3. Refresh the current agent session under `.codex/enterprise-state/agent-sessions` before relying on stage gates.
4. Regenerate this repo-local family with `python3 tools/enterprise-skills/enterprise-discover/scripts/generate_repo_overlay.py --repo-slug symphony --repo-display-name "Symphony"`.
5. Invoke `enterprise-discover`.
6. Stage and commit only the portable setup artifacts with `python3 tools/enterprise-skills/enterprise-discover/scripts/commit_portable_state.py --repo-root .`.
7. Do not commit machine-specific facts, live agent-session files, or absolute paths.

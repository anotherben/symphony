# Enterprise Skills

Portable enterprise workflow skills for Codex-style agents.

This suite is designed to take vague feature or hardening requests and force them through a controlled delivery cycle:

- discover
- brainstorm
- stack-review
- plan
- contract
- build
- review
- forge
- verify
- harness
- pr-review
- compound
- debug

The generic `enterprise-*` family is repo-agnostic and publishable. After bootstrap, it generates repo-local overlays that travel with the repository.

For a direct comparison against the existing Codex skill stack and the gaps this suite fills, see [COMPARISON.md](COMPARISON.md).

## What This Solves

Normal coding agents are good at producing code quickly, but they are weak at:

- keeping scope tight
- producing reviewable delivery artifacts
- preserving portable repo knowledge
- proving what is actually verified
- failing closed when evidence is incomplete

This suite adds those controls without tying the workflow to one repo or one machine.

## Setup Model

There are three layers:

1. Generic `enterprise-*` skills
2. Repo-committed state in `.codex/enterprise-state/`
3. Repo-local overlay skills in `.codex/repo-skills/`

The intended lifecycle is:

1. Install the generic `enterprise-*` family
2. Run `enterprise-discover` once in a new repo
3. Let discover generate the portable repo profile and repo-local overlay family
4. Let discover stage and commit the portable setup artifacts
5. Use the repo-local overlay family for normal delivery work

## Discover Auto-Commit

`enterprise-discover` is intended to finish repo setup, not just write files.

After discover refreshes the repo profile and repo-local overlays, it should stage and commit the portable setup artifacts with:

```bash
python3 tools/enterprise-skills/enterprise-discover/scripts/commit_portable_state.py --repo-root .
```

By default, the helper commits only:

- `.codex/enterprise-state/repo-profile.json`
- `.codex/enterprise-state/repo-traps.json`
- `.codex/enterprise-state/repo-best-practices.json` when present
- `.codex/repo-skills/`

If discover also changed another portable setup file such as `.gitignore`, include it explicitly:

```bash
python3 tools/enterprise-skills/enterprise-discover/scripts/commit_portable_state.py --repo-root . --extra-path .gitignore
```

The helper must not commit:

- `.codex/enterprise-state/local-machine.json`
- `.codex/enterprise-state/agent-sessions/`

Setup is not considered complete until the portable repo artifacts are committed.

## Portable Vs Local State

Commit these:

- repo profile
- repo traps
- repo best practices
- repo-local overlay skills

Do not commit these:

- machine-specific command locations
- usernames
- secrets
- local interpreter shims
- live agent session files

## Operational Guidance

Use the suite in two modes:

- cold repo bootstrap: `enterprise-discover` establishes the repo profile and overlay family
- warm repo delivery: normal work runs against the committed repo profile and repo-local overlay family

The suite performs better in warm repo mode than in cold fresh-worktree mode, because bootstrap cost is paid once and committed into the repository.

## Evidence And Claims

Current live A/B evidence supports this claim:

> improves enterprise workflow quality and consistency in warmed repos, especially for planning, bounded execution, and verification discipline

Current evidence does not support this stronger claim:

> universally outperforms direct reasoning in every cold-start scenario

If you publish this suite, keep the claim honest and evidence-backed.

## Mechanical Gate Scripts

These scripts are the hard edge of the suite:

- `tools/enterprise-skills/scripts/validate_evals.py` validates every enterprise skill eval suite.
- `tools/enterprise-skills/scripts/validate_structured_proof.py` rejects proof artifacts that only have headings or prose.
- `tools/enterprise-skills/enterprise/scripts/codex_worker_dispatch.py` launches Codex headless workers after MCP preflight and writes dispatch metadata.
- `tools/enterprise-skills/enterprise/scripts/validate_worker_artifacts.py` validates Codex worker outputs before they count as stage evidence.
- `tools/enterprise-skills/enterprise-harness/scripts/run_with_receipt.py` runs verification commands headlessly and appends JSONL command receipts.
- `tools/enterprise-skills/enterprise-harness/scripts/check_pc_trace.py` validates structured PC/invariant proof against the current head.
- `tools/enterprise-skills/enterprise-harness/scripts/changed_file_proof_map.py` maps changed runtime files to execution, live DB, E2E, or headless proof.
- `tools/enterprise-skills/enterprise-harness/scripts/pr_readiness_gate.py` checks PR draft/open policy, unresolved review threads, and Copilot/advisory disposition.
- `tools/enterprise-skills/enterprise-discover/scripts/validate_overlay_manifest.py` proves generated repo overlays are fresh by hash.

Run the whole suite locally with:

```bash
npm run enterprise:skills:validate
```

Do not replace these with prose. If a script cannot run, the relevant claim is blocked or downgraded.

## Suggested GitHub Positioning

Good positioning:

- "Enterprise workflow skills for Codex agents"
- "Turn vibe prompts into reviewable delivery cycles"
- "Portable repo discovery, committed overlays, and evidence-based verification"
- "Bootstrap once, then run a warmed enterprise workflow in any repo"

Avoid vague positioning like:

- "best enterprise AI coding system"
- "guaranteed enterprise-grade output"
- "fully autonomous software engineer"

## Recommended README Message

Lead with:

1. what it does
2. what problem it solves
3. how setup works
4. what gets committed
5. what the benchmark evidence actually shows

That is a stronger GitHub story than claiming magic.

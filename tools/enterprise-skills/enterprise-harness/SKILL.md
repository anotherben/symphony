---
name: enterprise-harness
description: Use when enterprise work has been built and reviewed and needs a final mechanical ship gate before merge, install, or release-level signoff
---

# Enterprise Harness
## Global Precheck

Before reading further, writing artifacts, delegating, or changing files, run:

```bash
enterprise-precheck --skill enterprise-harness
```

If it exits non-zero, stop and report stderr verbatim. Do not hand-craft packet files or evidence markers to bypass it.


Final quality gate for enterprise work.

Treat the harness as a fail-closed evidence gate. Schema, query, and data-sensitive changes need live/integration DB proof; UI/PDF/file changes need headless browser proof; every changed runtime file needs code execution proof, E2E trace proof, or a documented non-runtime reason.

Harness success is based on postcondition trace proof, not test counts. Every contract `PC-*` or invariant must map to a current evidence file, command receipt, test file, test name, and changed runtime path or documented non-runtime reason.

Harness also gates PR timing. Normal PRs can stay open and use Copilot as advisory harvest. High-risk PRs must be draft until review/forge/verify/harness pass and Copilot has reviewed the current head or a recorded advisory-harvest follow-up exists. If Copilot draft review is not confirmed enabled, draft-by-default is not treated as a safety improvement.

If build, review, forge, or verify used delegated workers, harness must confirm the
worker result files exist and are referenced by the relevant structured proof or
attack-lens records. Codex headless worker artifacts should live under
`.codex/enterprise-state/dispatch/<slug>/`; outputs from unproven cmux/OpenCode/Kimi
paths are supporting context only, not ship-gate proof.

## When To Use

- before merge
- before installation of generated skills
- before calling a change ship-ready

## Required Behavior

Run the checks in [final-gate-checks.md](references/final-gate-checks.md) as a fresh pass over the resulting artifacts, not as a recap of what build or review already said.

Before harness starts, run the agent-bound harness gate in [agent-stage-gates.md](../enterprise/references/agent-stage-gates.md).

Run verification commands through the receipt wrapper so proof is command-backed:

```bash
python3 tools/enterprise-skills/enterprise-harness/scripts/run_with_receipt.py \
  --id PC-1 \
  --proof-type integration \
  --test-file tests/example.test.js \
  --test-name "proves the contract behavior" \
  --changed-runtime-path apps/api/src/example.js \
  --edge-case tenant \
  -- npm test -- tests/example.test.js
```

When a postcondition registry exists, run the PC trace checker against the current verification/review evidence and receipt log:

```bash
python3 tools/enterprise-skills/enterprise-harness/scripts/check_pc_trace.py \
  --postconditions .codex/enterprise-state/<slug>-postconditions.json \
  --evidence docs/reviews/<current-verification-or-harness-report>.md \
  --receipt-log .codex/enterprise-state/command-receipts.jsonl
```

If the repo uses session-scoped postcondition registries, pass that exact registry path instead. A passing test-suite count without receipt-backed trace remains a `FAIL`.

Then run the changed-file proof mapper against the current diff and the same evidence:

```bash
python3 tools/enterprise-skills/enterprise-harness/scripts/changed_file_proof_map.py \
  --base origin/dev \
  --head HEAD \
  --evidence docs/reviews/<current-verification-or-harness-report>.md \
  --receipt-log .codex/enterprise-state/command-receipts.jsonl
```

If delegated workers were used, validate their result artifacts:

```bash
python3 tools/enterprise-skills/enterprise/scripts/validate_worker_artifacts.py \
  --dispatch-root .codex/enterprise-state/dispatch/<slug> \
  --repo-root . \
  --expected-head "$(git rev-parse HEAD)"
```

For PR-backed work, run the PR readiness gate:

```bash
python3 tools/enterprise-skills/enterprise-harness/scripts/pr_readiness_gate.py \
  --pr <number-or-url> \
  --evidence docs/reviews/<current-verification-or-harness-report>.md \
  --receipt-log .codex/enterprise-state/command-receipts.jsonl
```

Finally, validate structured proof blocks on every review, verification, harness, and
solution artifact touched by the lane:

```bash
python3 tools/enterprise-skills/scripts/validate_structured_proof.py \
  --artifact docs/reviews/<artifact>.md \
  --path docs/reviews/<artifact>.md
```

## Output

Produce a compact `PASS`, `FAIL`, or `WARN` verdict with exact failing checks and the blocking reason.

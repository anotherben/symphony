---
name: enterprise-forge
description: Use when reviewed enterprise work still needs adversarial probing, mechanical checks, and recycle-loop bug closure before final verification
---

# Enterprise Forge
## Global Precheck

Before reading further, writing artifacts, delegating, or changing files, run:

```bash
enterprise-precheck --skill enterprise-forge
```

If it exits non-zero, stop and report stderr verbatim. Do not hand-craft packet files or evidence markers to bypass it.


The forge exists to break optimistic assumptions before production does.

## Entry Rule

Run this after `enterprise-review`, not instead of it.

Before forge starts, run the agent-bound forge gate in [agent-stage-gates.md](../enterprise/references/agent-stage-gates.md).

For non-trivial, schema-sensitive, tenant-sensitive, money/order/inventory/invoice, or UI workflow changes, forge should be multi-agent when available: split schema/data, code execution, E2E/workflow, security/tenant, and headless UI attack lenses. If delegation is unavailable, run the same attack lenses sequentially.

When forge lenses are delegated, use Codex headless by default and follow
[codex-headless-workers.md](../enterprise/references/codex-headless-workers.md).
Each worker must receive only the compact forge packet for its lens and must
return the required proof artifact. Do not count cmux panes, OpenCode, Kimi, or
other runtimes as forge proof unless parity has been proven for MCP access,
skills, repo policy, and structured output in the current repo.

Forge must record a structured `enterprise_attack_lens_packet` in the forge report.
Missing lenses or lenses without agent/session/worker/receipt proof are a failed
forge, even if the prose sounds adversarial.

## PR Timing Attack

Forge must attack review timing, not just code:

- If the lane is high-risk, verify the PR is draft or that the open-PR exception is explicitly justified and backed by review/forge/verify/harness evidence.
- If Copilot/advisory review is slow or non-blocking, verify there is an `advisory-harvest` path so useful findings are not lost after merge.
- If Copilot has already reviewed an older head, treat that review as stale for changed files unless the repo is configured to review each push or a re-review was requested.
- If a Copilot/advisory comment credibly points at security, data loss, tenant, schema/query, money/order/invoice/inventory, or user-visible breakage, escalate it from advisory to blocking recycle.

## Required Workflow

1. Run the checks in [mechanical-checks.md](references/mechanical-checks.md).
2. Probe contract promises from a new angle.
3. Apply the lenses in [adversarial-lenses.md](references/adversarial-lenses.md).
4. Map every changed runtime file to code-level execution proof.
5. Trace every cross-layer behavior source-to-consumer, including edge cases from plan/contract.
6. Require live DB proof for schema/query/data claims and headless browser proof for UI/PDF/file/upload/rendered workflows.
7. Attack the repo gate matrix: PR body/delivery gate, no-new-mock guard, DB ownership gate, live-proof registry, and required CI mirrors.
8. Attack PR timing and Copilot/advisory state: draft policy for high-risk lanes, stale Copilot reviews after code pivots, and advisory-harvest follow-up for non-blocking comments.
9. Treat any CI-driven implementation pivot as a fresh forge target for the affected files; previous `FORGED` output does not cover code it never saw.
10. If a bug is found, append a new contract item and recycle it through TDD.
11. Re-run until no bugs remain or a circuit breaker fires.

## Safeguards

- maximum 5 recycle iterations
- bug count must decrease each round
- stop if the same class of failure repeats 3 times

## Output

Write a forge report under `docs/reviews/` with:

- mechanical check results
- new bugs and appended contract items
- PR timing, draft/high-risk, and Copilot/advisory-harvest findings
- structured `enterprise_attack_lens_packet` with every required lens
- recycle history
- final verdict: `FORGED`, `REJECTED`, or `CIRCUIT BREAK`

Record the forge report in the current agent session before moving to verification.

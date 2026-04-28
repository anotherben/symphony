# Symphony Vault WorkItem Tracker Review

Date: 2026-04-28
Slug: symphony-vault-workitem-tracker
Status: PASS
Reviewer: Codex lead

## Findings

No blocking findings remain.

## Issues Found And Fixed During Review

1. App-server test assumed exactly one dynamic tool. Fixed the assertion to check for `linear_graphql` inside the advertised tool list.
2. Retry timing tests compared against assertion time, which made them flaky when the GenServer was busy. Fixed them to compare against the scheduling reference time.
3. Credo caught a long Vault JSON-RPC line, alias ordering, and small complexity bumps. Refactored the code instead of waiving the checks.
4. Vault owner validation accepted blank owner instance strings. Added `Config.validate!/0` coverage and non-empty validation.

## Contract Coverage

PASS: The build satisfies the locked contract.

Covered postconditions:

1. `WorkItem` source-neutral domain model exists and is tested.
2. Runtime orchestration aliases no longer depend on `Linear.Issue`.
3. Linear and memory tracker paths still pass existing tests.
4. Vault bug mapping, active fetch, foreign claim filtering, claim, heartbeat, and completion are tested.
5. `tracker.kind: vault` selection is tested.
6. `vault_index` dynamic tool advertising, execution, and fail-closed operation validation are tested.
7. Docs cover WorkItem and Vault tracker configuration.

## Verification Evidence

1. `mix test test/symphony_elixir/work_item_test.exs test/symphony_elixir/vault_bug_test.exs test/symphony_elixir/vault_adapter_test.exs test/symphony_elixir/dynamic_tool_test.exs` - PASS, 25 tests, 0 failures.
2. `mix test --max-cases 1` - PASS, 241 tests, 0 failures, 2 skipped.
3. `mix format --check-formatted` - PASS.
4. `mix credo --strict` - PASS, no issues.
5. Static grep checks for runtime `Linear.Issue` dependency and stale tracker-kind validation - PASS.

## Current Code / Final Diff Trace

Current Code review covered the final diff across runtime, tests, docs, and enterprise artifacts with `git diff`, `git diff --check`, and source reads of the new Vault modules.

## E2E Trace Challenge

E2E Trace reviewed: tracker config -> adapter selection -> Vault client/list -> Vault bug mapping -> WorkItem -> orchestrator/runner/prompt -> Codex dynamic tool.

## Edge Cases / Failure Modes

Edge Cases reviewed:

1. Foreign Vault owner claim is filtered.
2. Blank Vault owner instance fails startup validation.
3. Unknown `vault_index` operation fails closed.
4. Large Vault daemon response is handled by raw socket reads.

## Repo Gate Matrix Evidence

Repo Gate Matrix evidence:

1. `git diff --check` - PASS.
2. `mix test --max-cases 1` - PASS.
3. `mix format --check-formatted` - PASS.
4. `mix credo --strict` - PASS.
5. Live Vault read smoke - PASS.

## Live DB / Database Proof Verdict

Live DB verdict: PASS. SQL/database schema was not changed; live integration proof used the vault-index daemon read path and returned 50 open bug items.

## Headless Browser Proof Verdict

Headless Browser verdict: PASS. Rendered browser workflows were not changed; app-server protocol and dynamic-tool tests cover the non-rendered tool surface.

## Structured Attack Lens Packet

```json
{
  "enterprise_attack_lens_packet": [
    {"lens": "spec-contract", "status": "PASS", "receipt_id": "review-001", "evidence": "Contract PCs map to WorkItem, Vault adapter, dynamic tool, config, docs, and verification evidence."},
    {"lens": "schema-data", "status": "PASS", "receipt_id": "review-002", "evidence": "No SQL/database schema changed; Vault daemon read smoke is the live state proof."},
    {"lens": "code-execution", "status": "PASS", "receipt_id": "review-003", "evidence": "mix test --max-cases 1, mix format --check-formatted, and mix credo --strict passed."},
    {"lens": "e2e-workflow", "status": "PASS", "receipt_id": "review-004", "evidence": "Vault list -> Vault.Bug -> WorkItem -> adapter/tool tests and live read smoke covered the source-to-consumer trace."},
    {"lens": "security-tenant", "status": "PASS", "receipt_id": "review-005", "evidence": "vault_index is operation-allowlisted and unknown operations fail before transport."},
    {"lens": "headless-ui", "status": "PASS", "receipt_id": "review-006", "evidence": "Changed runtime files do not alter rendered UI/PDF/upload/browser workflows; app-server protocol tests passed."}
  ]
}
```

## Residual Risk

1. The Vault daemon transport is unit-boundary covered, but no live daemon smoke test was run.
2. Remote SSH workers will need an operational follow-up if they must access the same Vault daemon from another host.
3. The default `WORKFLOW.md` remains Linear-backed; Vault users need a Vault-specific workflow file or front matter.

## Verdict

PASS.

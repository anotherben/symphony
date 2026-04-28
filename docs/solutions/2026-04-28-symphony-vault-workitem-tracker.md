# Symphony Vault WorkItem Tracker Solution

Date: 2026-04-28
Slug: symphony-vault-workitem-tracker
Status: COMPLETE

## Summary

Symphony now has a source-neutral work item model and an optional Vault-backed bug tracker path.

Linear remains supported and remains the default. Vault support is enabled with `tracker.kind: vault`.

## What Changed

1. Added `SymphonyElixir.WorkItem` as the orchestration domain model.
2. Migrated runtime orchestration modules away from `SymphonyElixir.Linear.Issue`.
3. Added `SymphonyElixir.Vault.Bug` for Vault item normalization.
4. Added `SymphonyElixir.Vault.Client` for vault-index daemon JSON-RPC.
5. Added `SymphonyElixir.Vault.Adapter` for tracker fetch, claim, heartbeat, and completion operations.
6. Added `tracker.kind: vault` config support and Vault tracker fields.
7. Added the `vault_index` dynamic tool with a fail-closed operation allowlist.
8. Updated docs and workflow examples for WorkItem and Vault tracker usage.

## Important Lesson

Do not make Vault pretend to be Linear. The stable seam is `WorkItem`.

Source adapters should normalize their native objects into `WorkItem`, then the orchestrator should stay source-neutral.

## Forge Lesson

The vault-index daemon can return large JSON-RPC payloads. `:gen_tcp` line-packet mode truncated a real `list_vault` response, so `Vault.Client` now reads raw socket chunks until newline or close.

## Verification

1. `mix test --max-cases 1` - 241 tests, 0 failures, 2 skipped.
2. `mix format --check-formatted` - PASS.
3. `mix credo --strict` - PASS.
4. `git diff --check` - PASS.
5. Live Vault read smoke - PASS, `vault_list_ok count=50`.

## Postcondition / Requirement Trace

Postcondition trace:

1. PC-D1 through PC-D3: `WorkItem` model and helper behavior are covered by `work_item_test.exs`.
2. PC-L1 and PC-M1: Linear and memory compatibility are covered by the full ExUnit suite.
3. PC-V1 through PC-V4: Vault bug mapping, adapter behavior, validation, and tracker selection are covered by Vault tests plus live Vault read smoke.
4. PC-T1 through PC-T4: dynamic tool advertising, `vault_index`, fail-closed operations, and `linear_graphql` compatibility are covered by `dynamic_tool_test.exs`.
5. PC-Doc1: docs updated in `SPEC.md`, `elixir/README.md`, and `elixir/WORKFLOW.md`.

## E2E Trace

E2E Trace:

Vault daemon item list -> `Vault.Client.list_vault/1` -> `Vault.Bug.from_vault_item/1` -> `WorkItem` -> `Vault.Adapter` -> orchestrator/runner/prompt path -> `vault_index` dynamic tool for worker-side Vault operations.

## Repo Gate Matrix

Repo Gate Matrix:

1. `git diff --check` - PASS.
2. `mix test --max-cases 1` - PASS.
3. `mix format --check-formatted` - PASS.
4. `mix credo --strict` - PASS.
5. Static runtime grep checks - PASS.
6. Live Vault read smoke - PASS.

## Live DB / Database Proof Verdict

Live DB verdict: PASS. SQL/database schema was not changed; live external-state proof used the vault-index daemon read path and returned 50 open bug items.

## Headless Browser Proof Verdict

Headless Browser verdict: PASS. Browser-rendered workflows were not changed; app-server protocol and dynamic-tool tests cover the changed non-rendered surface.

## Follow-Ups

1. Add a periodic heartbeat loop for very long-running Vault tasks.
2. Add remote-worker Vault access guidance for SSH workers.
3. Add a dedicated Vault workflow template if this is promoted beyond a prototype branch.

# Symphony Vault WorkItem Tracker Contract

**Date**: 2026-04-28
**Slug**: symphony-vault-workitem-tracker
**Status**: LOCKED
**Tier**: Medium
**Mode**: Solo lead
**Branch**: feat/vault-workitem-tracker
**Design**: docs/designs/2026-04-28-symphony-vault-workitem-tracker-tdd.md
**Plan**: docs/plans/2026-04-28-symphony-vault-workitem-tracker-plan.md
**Stack decisions**: .codex/enterprise-state/symphony-vault-workitem-tracker-stack-decisions.json
**Postconditions**: .codex/enterprise-state/symphony-vault-workitem-tracker-postconditions.json

## Preconditions

1. Symphony's existing Linear and memory tracker paths are the baseline behavior.
2. `tracker.kind: vault` is opt-in and must not change default Linear operation.
3. Vault integration uses the local `vault-index` daemon through a narrow client seam.
4. Unit tests may use fake Vault clients and must not require a live Vault daemon.
5. Completion cannot be claimed until Elixir tests and formatting are executed or an exact local toolchain blocker is recorded.

## Source And Database Grounding

Current code read before locking:

1. `elixir/lib/symphony_elixir/tracker.ex`
2. `elixir/lib/symphony_elixir/linear/issue.ex`
3. `elixir/lib/symphony_elixir/orchestrator.ex`
4. `elixir/lib/symphony_elixir/agent_runner.ex`
5. `elixir/lib/symphony_elixir/prompt_builder.ex`
6. `elixir/lib/symphony_elixir/codex/dynamic_tool.ex`
7. `elixir/lib/symphony_elixir/config.ex`
8. `elixir/lib/symphony_elixir/config/schema.ex`
9. `elixir/lib/symphony_elixir/linear/client.ex`
10. `elixir/lib/symphony_elixir/tracker/memory.ex`
11. `elixir/test/support/test_support.exs`
12. Vault daemon/proxy source under `~/.vault-index`.

Database Grounding:

1. No SQL, schema, migration, table, column, tenant, or Postgres query behavior is changed.
2. The external state surface is the vault-index daemon, and the required live proof is a read-only Vault daemon smoke test.

## Postconditions By Layer

### Domain Model

PC-D1: `SymphonyElixir.WorkItem` exists and contains the orchestration fields currently needed by the orchestrator, runner, prompt builder, workspace, and tests.

PC-D2: Runtime orchestration modules no longer depend on `SymphonyElixir.Linear.Issue` as their domain model.

PC-D3: Existing helper behavior for labels, blockers, and branch naming is preserved on `WorkItem`.

### Linear And Memory Compatibility

PC-L1: Linear client normalization returns `%SymphonyElixir.WorkItem{}` while preserving existing issue ids, identifiers, titles, descriptions, priorities, states, labels, blockers, and timestamps.

PC-M1: The memory tracker emits and filters `%SymphonyElixir.WorkItem{}` without changing test/demo behavior.

### Vault Bug Support

PC-V1: `SymphonyElixir.Vault.Bug` converts indexed Vault bug items into deterministic `%WorkItem{}` values.

PC-V2: `SymphonyElixir.Vault.Adapter` can fetch active Vault bug candidates through an injectable client and skip items already owned by another worker.

PC-V3: The Vault adapter exposes claim, heartbeat, and completion operations through `Vault.Client` without leaking JSON-RPC details to the orchestrator.

PC-V4: `tracker.kind: vault` is accepted by config validation and selects the Vault adapter.

### Dynamic Tool Surface

PC-T1: `Codex.DynamicTool.tool_specs/0` continues to advertise `linear_graphql`.

PC-T2: `Codex.DynamicTool.tool_specs/0` advertises `vault_index`.

PC-T3: `vault_index` executes only whitelisted Vault operations and rejects unknown operations fail-closed.

PC-T4: Existing `linear_graphql` dynamic tool behavior remains unchanged.

### Documentation

PC-Doc1: `SPEC.md`, `elixir/README.md`, and `elixir/WORKFLOW.md` document the source-neutral WorkItem model and optional Vault tracker configuration.

## Invariants

INV-1: Linear remains the default production tracker unless config explicitly sets `tracker.kind: vault` or `tracker.kind: memory`.

INV-2: Orchestrator dispatch, retry, backoff, and terminal-state cleanup remain source-neutral.

INV-3: Vault operations are mediated by `Vault.Client`; no direct SQLite reads or ad hoc markdown parsing are introduced.

INV-4: Unit tests for Vault adapter behavior do not depend on a live Vault daemon.

INV-5: Unknown tracker kinds and unknown dynamic tool operations fail closed.

INV-6: The change does not introduce Claude/cmux sidecar runtime dependencies.

## Error Cases

1. Missing Vault item title falls back to path or id.
2. Missing Vault item status falls back to `open`.
3. Missing labels, blockers, and body content normalize to empty safe values.
4. A Vault item owned by another worker does not dispatch.
5. A missing Vault owner instance fails config validation for `tracker.kind: vault`.
6. `vault_index` with an invalid operation returns a tool error without calling the client.
7. `linear_graphql` invalid argument errors remain unchanged.

## Consumer Map

| Output | Consumers | Proof |
| --- | --- | --- |
| `%WorkItem{}` | Orchestrator, AgentRunner, PromptBuilder, Workspace, Tracker.Memory, Linear.Client, Vault.Adapter | ExUnit compile and targeted tests |
| Vault bug mapping | Vault.Adapter, tests | `vault_bug_test.exs` |
| Vault adapter | Tracker, tests | `vault_adapter_test.exs` |
| Vault client | Vault.Adapter, DynamicTool | `vault_client_test.exs`, fake client tests |
| `vault_index` dynamic tool | Codex app-server workers | `dynamic_tool_test.exs`, app-server tests |
| Vault config fields | Config loader and docs | config tests |

## File And Module Architecture

The approved architecture is the one in `docs/plans/2026-04-28-symphony-vault-workitem-tracker-plan.md`.

New runtime files:

1. `elixir/lib/symphony_elixir/work_item.ex`
2. `elixir/lib/symphony_elixir/vault/bug.ex`
3. `elixir/lib/symphony_elixir/vault/client.ex`
4. `elixir/lib/symphony_elixir/vault/adapter.ex`

Modified runtime files:

1. `elixir/lib/symphony_elixir/linear/client.ex`
2. `elixir/lib/symphony_elixir/tracker.ex`
3. `elixir/lib/symphony_elixir/tracker/memory.ex`
4. `elixir/lib/symphony_elixir/orchestrator.ex`
5. `elixir/lib/symphony_elixir/agent_runner.ex`
6. `elixir/lib/symphony_elixir/prompt_builder.ex`
7. `elixir/lib/symphony_elixir/codex/dynamic_tool.ex`
8. `elixir/lib/symphony_elixir/config.ex`
9. `elixir/lib/symphony_elixir/config/schema.ex`

## E2E Trace And Edge Cases

Trace 1: Linear

Linear GraphQL response -> `Linear.Client` -> `%WorkItem{}` -> tracker -> orchestrator -> runner -> prompt -> Codex.

Trace 2: Memory

Configured memory items -> `Tracker.Memory` -> `%WorkItem{}` -> orchestrator test flow.

Trace 3: Vault

Vault indexed bug -> `Vault.Client.list_vault` -> `Vault.Bug` -> `%WorkItem{}` -> `Vault.Adapter` -> orchestrator.

Trace 4: Worker update

Codex dynamic tool request -> `vault_index` -> `Vault.Client.tool_call` -> Vault daemon.

## Repo Gate Matrix

Required local commands:

1. `cd elixir && mix test`
2. `cd elixir && mix format --check-formatted`
3. `cd elixir && mix credo --strict`

Required static checks:

1. `rg "alias SymphonyElixir.Linear.Issue|SymphonyElixir.Linear.Issue.t" elixir/lib`
2. `rg "tracker.kind not in \\[\\\"linear\\\", \\\"memory\\\"\\]" elixir/lib`
3. `rg "vault_index" elixir/lib elixir/test`

Live DB / Database Proof:

1. Database schema is unchanged.
2. Live integration evidence is required against the vault-index daemon read path.

Headless Browser Proof:

1. Browser-rendered behavior is unchanged.
2. App-server and dynamic-tool protocol tests are the required proof for this non-rendered tool surface.

No Mock-Only Proof Rule:

1. Fake Vault clients are allowed only for deterministic unit tests.
2. Final verification must include live Vault daemon read evidence; fake-client proof alone is rejected.

PR requirements:

1. Base branch: upstream default branch unless changed by user.
2. PR body names verification evidence.
3. PR body calls out Vault daemon as an optional local dependency.

## Live Proof Artifact Plan

This feature does not modify a database schema and does not require live Postgres proof.

Live Vault proof is optional for the first build because the adapter contract is unit-testable with fake clients. If a local Vault daemon smoke test is run, it must be recorded as supplemental evidence, not the only proof.

## Blast Radius

High:

1. Orchestration model alias and pattern matching.
2. Codex dynamic tool advertised schema.
3. Tracker config validation.

Medium:

1. Documentation wording around "issue" versus "work item".
2. Existing tests that construct `%Issue{}` fixtures.

Low:

1. Vault module additions when `tracker.kind` is not Vault.

## Side Effects

1. Existing Linear issue fixtures become WorkItem fixtures.
2. Dynamic tool specs include one extra supported tool.
3. Vault tracker config fields become part of schema docs.

## Explicit Non-Goals

1. No full replacement of Linear.
2. No direct Obsidian markdown parser.
3. No direct Vault SQLite dependency.
4. No production deployment.
5. No remote SSH Vault socket forwarding.
6. No new UI/dashboard work.

## Traceability Matrix

| Contract ID | Plan Task | Expected Test |
| --- | --- | --- |
| PC-D1 | Task 1, Task 2 | `work_item_test.exs` |
| PC-D2 | Task 2 | static grep, compile |
| PC-D3 | Task 1, Task 2 | `work_item_test.exs` |
| PC-L1 | Task 2 | existing Linear client tests |
| PC-M1 | Task 2 | existing memory/config tests |
| PC-V1 | Task 3, Task 4 | `vault_bug_test.exs` |
| PC-V2 | Task 5, Task 6 | `vault_adapter_test.exs` |
| PC-V3 | Task 5, Task 6 | `vault_adapter_test.exs`, `vault_client_test.exs` |
| PC-V4 | Task 6 | config tests |
| PC-T1 | Task 7, Task 8 | `dynamic_tool_test.exs` |
| PC-T2 | Task 7, Task 8 | `dynamic_tool_test.exs` |
| PC-T3 | Task 7, Task 8 | `dynamic_tool_test.exs` |
| PC-T4 | Task 8 | existing dynamic tool tests |
| PC-Doc1 | Task 9 | diff review |

LOCKED: This contract is the build scope. Any new forge finding must become an appended postcondition before additional implementation scope is added.

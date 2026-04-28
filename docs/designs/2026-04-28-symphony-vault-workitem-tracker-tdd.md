# Symphony Vault WorkItem Tracker TDD

Date: 2026-04-28
Slug: symphony-vault-workitem-tracker
Tier: Medium
Mode: Solo lead with Codex-native local execution
Status: DESIGN

## Actual Ask

Ben wants the clean version of an OpenAI Symphony modification that can work from Vault bugs instead of being coupled directly to Linear issues.

The key product request is:

1. Keep Symphony's orchestration model useful.
2. Stop making Linear the only source model.
3. Add a Vault bug class/adapter that can list, claim, heartbeat, and complete bug work.
4. Preserve the existing Linear and memory tracker behavior.
5. Run the enterprise pipeline instead of a quick patch.

## Source Read Before Design

The design is grounded in the current Symphony repository, not memory:

1. `README.md`: Symphony is a prototype orchestrator for Codex workers.
2. `SPEC.md`: current domain text says "Linear Issues are the source of truth".
3. `elixir/README.md`: runtime and configuration shape.
4. `elixir/WORKFLOW.md`: existing Linear-first operator workflow.
5. `elixir/mix.exs`: Elixir application, ExUnit, credo, dialyxir, telemetry dependencies.
6. `elixir/lib/symphony_elixir/tracker.ex`: tracker behavior and adapter switch.
7. `elixir/lib/symphony_elixir/linear/issue.ex`: issue struct currently used as domain model.
8. `elixir/lib/symphony_elixir/orchestrator.ex`: dispatch eligibility, active and terminal states, local claim tracking.
9. `elixir/lib/symphony_elixir/agent_runner.ex`: runner lifecycle and tracker update path.
10. `elixir/lib/symphony_elixir/prompt_builder.ex`: prompt rendering from the issue struct.
11. `elixir/lib/symphony_elixir/codex/dynamic_tool.ex`: only exposes `linear_graphql` today.
12. `elixir/lib/symphony_elixir/config.ex` and `config/schema.ex`: tracker kind validation and schema.
13. Vault daemon/proxy shape under `~/.vault-index`: JSON-RPC over Unix socket, tool calls like `list_vault`, `get_vault_item`, `claim_item`, `heartbeat_item`, and `complete_item`.

## Real Objective

The objective is not "replace Linear". The objective is to make Symphony track generic work items, then allow Linear and Vault to be different source adapters.

The clean architecture is:

1. `SymphonyElixir.WorkItem` is the orchestration contract.
2. `SymphonyElixir.Linear.*` normalizes Linear data into `WorkItem`.
3. `SymphonyElixir.Vault.Bug` normalizes Vault bug notes into `WorkItem`.
4. `SymphonyElixir.Vault.Adapter` implements the tracker behavior for Vault.
5. Dynamic tools expose narrow tracker operations to Codex workers.

## Important Assumptions

1. Symphony can keep `tracker.kind: linear` as the default path.
2. Vault integration should be optional and disabled unless `tracker.kind: vault`.
3. Vault bugs are stored as indexed Obsidian items with `folder`, `type`, `project`, `status`, `owner_*`, `branch`, `worktree_path`, title, path, and body metadata.
4. Symphony should not require workers to inherit the Vault MCP server. The orchestrator can talk to the local Vault daemon itself and expose a narrow `vault_index` dynamic tool when configured.
5. Local verification may require installing the repo's Elixir toolchain because this machine did not initially have `mise`, `elixir`, or `mix` on `PATH`.

## Ownership Seams

### Orchestration Domain

Owned by `SymphonyElixir.WorkItem`.

This model is the only shape the orchestrator, runner, prompt builder, and workspace lifecycle should depend on.

### Source Trackers

Owned by tracker adapters:

1. `Tracker.Linear` continues to fetch and update Linear-backed work.
2. `Tracker.Memory` continues to provide tests and demos.
3. `Vault.Adapter` fetches and updates Vault-backed bugs.

### Vault Transport

Owned by `Vault.Client`.

It should hide the JSON-RPC/Unix-socket details so adapter tests can use a fake client.

### Worker Tool Surface

Owned by `Codex.DynamicTool`.

It should expose narrow tool names and allowed operations instead of handing workers unrestricted access to the local machine.

## Blast Radius

High impact files:

1. `elixir/lib/symphony_elixir/linear/issue.ex`
2. `elixir/lib/symphony_elixir/tracker.ex`
3. `elixir/lib/symphony_elixir/orchestrator.ex`
4. `elixir/lib/symphony_elixir/agent_runner.ex`
5. `elixir/lib/symphony_elixir/prompt_builder.ex`
6. `elixir/lib/symphony_elixir/codex/dynamic_tool.ex`
7. `elixir/lib/symphony_elixir/config.ex`
8. `elixir/lib/symphony_elixir/config/schema.ex`
9. Tracker and Codex tests.

Consumers:

1. Existing Linear e2e workflow.
2. Existing in-memory tracker tests.
3. Workspace creation and cleanup.
4. Prompt rendering.
5. Codex app-server dynamic tool injection.

## Edge Cases

1. Vault daemon socket missing or stale.
2. Vault returns a note without a path.
3. Vault returns a note without frontmatter status.
4. Vault bug is already claimed by another worker.
5. Claim succeeds but Codex worker fails before completion.
6. Completion fails after worker succeeds.
7. Active and terminal status names differ between Linear and Vault.
8. A Vault note's title is absent and must fall back to path or id.
9. `blocked_by` and tags are missing or stored as non-list values.
10. Dynamic tool is requested while tracker kind is not Vault.
11. Existing Linear dynamic tool behavior must not regress.

## SRP / Refactor Classification

Fix now:

1. Add `WorkItem` as the source-neutral orchestration model.
2. Update orchestrator/runner/prompt/memory tests to depend on `WorkItem`.
3. Add Vault bug normalization and Vault tracker adapter.
4. Add config support for `tracker.kind: vault`.
5. Add narrow `vault_index` dynamic tool.

Follow-up:

1. Periodic heartbeat loop while long Codex workers run.
2. Remote worker Vault socket forwarding.
3. Rich status mapping profiles per vault project.
4. Dashboard labels that show tracker source kind.

Note only:

1. Symphony is a prototype/trusted-environment repo.
2. This does not make Vault a multi-tenant public API.
3. This does not solve cross-machine distributed locking unless all runners use the same Vault daemon and claim rules.

## Scope Lock

In scope:

1. Generic `WorkItem` domain model.
2. Vault bug model and tracker adapter.
3. Vault client transport with fake-client-friendly boundaries.
4. Config validation and docs for Vault tracker.
5. Tests proving Linear/memory compatibility and Vault behavior.

Out of scope:

1. Full production deployment system.
2. Browser dashboard redesign.
3. Replacing Linear.
4. New database or migration system.
5. Claude/cmux/sidecar orchestration.
6. Remote SSH worker Vault secret distribution.

## Target Test Plan

RED first:

1. `WorkItemTest`: generic model exposes prior issue helper behavior.
2. `Linear.ClientTest`: Linear normalization returns `WorkItem`.
3. `TrackerTest`: `adapter_module/0` supports `tracker.kind: vault`.
4. `ConfigTest`: `tracker.kind: vault` passes validation and unknown kinds fail.
5. `Vault.BugTest`: Vault item metadata maps into `WorkItem`.
6. `Vault.AdapterTest`: fetch candidates lists active Vault bugs and filters claimed items.
7. `Vault.AdapterTest`: claim/heartbeat/complete call the expected Vault operations.
8. `DynamicToolTest`: `vault_index` accepts allowed operations and rejects unknown operations.
9. Existing orchestration tests updated from `Linear.Issue` to `WorkItem`.

GREEN after implementation:

1. All existing ExUnit tests pass.
2. New Vault tests pass without a live Vault daemon by injecting fake clients.
3. Formatting passes.
4. Static grep confirms runtime orchestration modules no longer alias `SymphonyElixir.Linear.Issue`.

## Verification Plan

Primary commands:

1. `cd elixir && mix test`
2. `cd elixir && mix format --check-formatted`
3. `cd elixir && mix credo --strict` if dependencies and runtime allow it.
4. `rg "SymphonyElixir.Linear.Issue" elixir/lib elixir/test` to confirm only intentional compatibility references remain.

If the Elixir runtime is missing, install the repo-intended toolchain with `mise` or report verification blocked with exact command failures. The pipeline may not claim complete until tests have executable evidence or the blocker is stated clearly.

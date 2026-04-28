# Symphony Vault WorkItem Tracker Plan

Date: 2026-04-28
Slug: symphony-vault-workitem-tracker
Tier: Medium
Mode: Solo lead
Branch: feat/vault-workitem-tracker
Proof scope target: domain-level
Design: docs/designs/2026-04-28-symphony-vault-workitem-tracker-tdd.md
Stack decisions: .codex/enterprise-state/symphony-vault-workitem-tracker-stack-decisions.json
Contract target: docs/contracts/2026-04-28-symphony-vault-workitem-tracker-contract.md
Status: APPROVED FOR CONTRACT

## Objective

Make Symphony's orchestrator operate on generic work items, then add Vault bug support as a first-class tracker source.

The implementation must preserve existing Linear and memory behavior while adding a clean Vault path:

1. Source-neutral `WorkItem` model.
2. Vault bug normalization.
3. Vault tracker adapter.
4. Narrow Vault dynamic tool.
5. Config and docs for `tracker.kind: vault`.

## Current Code Read / Source Grounding

Current source files read before implementation planning:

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

Source truth: the current code made `Linear.Issue` the orchestration model, so the plan moves the model seam to `WorkItem` and keeps Linear/Vault as adapters.

## File And Module Architecture

### `elixir/lib/symphony_elixir/work_item.ex`

Owner: orchestration domain.

Public seam:

1. `%SymphonyElixir.WorkItem{}`
2. `label_names/1`
3. `blocked?/1`
4. `branch_name/1`

Expected consumers:

1. `Orchestrator`
2. `AgentRunner`
3. `PromptBuilder`
4. `Linear.Client`
5. `Tracker.Memory`
6. `Vault.Bug`
7. tests

Boundary: no API calls, no Vault calls, no Linear calls.

### `elixir/lib/symphony_elixir/linear/issue.ex`

Owner: Linear compatibility only.

Public seam:

1. Type compatibility and helper delegation if retained.
2. No new orchestration dependency should point here.

Expected consumers:

1. Legacy references only.
2. Linear-specific docs/tests if needed.

Boundary: this module should not be the active domain model after the change.

### `elixir/lib/symphony_elixir/linear/client.ex`

Owner: Linear transport and normalization.

Change:

1. Normalize GraphQL issue responses into `%WorkItem{}`.
2. Keep existing ordering and update behavior.

Trace:

Linear GraphQL -> `Linear.Client.normalize_issue/1` -> `%WorkItem{}` -> tracker -> orchestrator.

### `elixir/lib/symphony_elixir/tracker.ex`

Owner: source adapter behavior.

Change:

1. Return `Vault.Adapter` for `tracker.kind == "vault"`.
2. Add optional tracker callbacks for claim/heartbeat/complete if needed.
3. Keep default no-op behavior for Linear and memory where the source already owns state.

Trace:

Config -> `Tracker.adapter_module/0` -> adapter fetch/update operations.

### `elixir/lib/symphony_elixir/tracker/memory.ex`

Owner: test/demo in-memory tracker.

Change:

1. Use `%WorkItem{}`.
2. Preserve configured test issue behavior.

### `elixir/lib/symphony_elixir/orchestrator.ex`

Owner: dispatch and retry lifecycle.

Change:

1. Alias and pattern-match `%WorkItem{}`.
2. Keep active/terminal state logic unchanged.
3. Do not add Vault-specific logic here.

Trace:

Tracker candidates -> dispatch eligibility -> runner task -> completion/retry cleanup.

### `elixir/lib/symphony_elixir/agent_runner.ex`

Owner: one Codex worker lifecycle.

Change:

1. Accept `%WorkItem{}`.
2. After workspace creation, call tracker claim hook where available.
3. Keep Codex process behavior unchanged.
4. Keep continuation revalidation source-neutral.

Trace:

WorkItem -> workspace -> tracker claim -> prompt -> Codex app-server -> final state check.

### `elixir/lib/symphony_elixir/prompt_builder.ex`

Owner: prompt rendering.

Change:

1. Type spec moves from `Linear.Issue.t()` to `WorkItem.t()`.
2. Prompt can describe source-neutral work items.
3. Existing issue map rendering remains stable.

### `elixir/lib/symphony_elixir/vault/bug.ex`

Owner: Vault item normalization.

Public seam:

1. `%SymphonyElixir.Vault.Bug{}`
2. `from_vault_item/1`
3. `to_work_item/1`

Boundary:

No network calls and no daemon calls.

Trace:

Vault indexed note -> `Vault.Bug` -> `%WorkItem{}`.

### `elixir/lib/symphony_elixir/vault/client.ex`

Owner: Vault daemon transport.

Public seam:

1. `tool_call/2`
2. `list_vault/1`
3. `get_vault_item/1`
4. `claim_item/1`
5. `heartbeat_item/1`
6. `complete_item/1`

Boundary:

Only this module knows the JSON-RPC/Unix socket shape.

### `elixir/lib/symphony_elixir/vault/adapter.ex`

Owner: tracker adapter for Vault bugs.

Public seam:

1. `fetch_candidate_issues/0`
2. `fetch_issue_by_id/1`
3. `update_issue_status/2`
4. `claim_issue/2`
5. `heartbeat_issue/1`
6. `complete_issue/2`

Boundary:

Uses `Vault.Client` and `Vault.Bug`; emits `WorkItem`.

### `elixir/lib/symphony_elixir/codex/dynamic_tool.ex`

Owner: Codex app-server dynamic tool execution.

Change:

1. Keep `linear_graphql`.
2. Add `vault_index`.
3. Whitelist operations: `get_vault_item`, `list_vault`, `claim_item`, `heartbeat_item`, `complete_item`, `release_item`.
4. Reject unknown operations and invalid arguments.

### `elixir/lib/symphony_elixir/config.ex`

Owner: runtime validation.

Change:

1. Accept `tracker.kind == "vault"`.
2. Validate required Vault tracker config only when Vault is active.
3. Preserve Linear validation.

### `elixir/lib/symphony_elixir/config/schema.ex`

Owner: config schema.

Change:

1. Add Vault tracker fields:
   - `project`
   - `folder`
   - `type`
   - `owner_family`
   - `owner_instance`
   - `vault_socket`
   - `lease_seconds`
2. Preserve current Linear fields.

### Documentation

Files:

1. `SPEC.md`
2. `elixir/README.md`
3. `elixir/WORKFLOW.md`

Change:

1. Describe WorkItem instead of Linear issue as the orchestration domain.
2. Add Vault tracker config example.
3. Make clear Linear remains supported.

## Implementation Tasks

### Task 1: Write RED tests for WorkItem and compatibility

Files:

1. `elixir/test/symphony_elixir/work_item_test.exs`
2. `elixir/test/symphony_elixir/workspace_and_config_test.exs`
3. `elixir/test/support/test_support.exs`

Expected RED:

1. `%WorkItem{}` is undefined.
2. Existing tests still alias `Linear.Issue`.

Dependencies: none.

Safe isolated execution: yes.

### Task 2: Add `WorkItem` and migrate source-neutral runtime aliases

Files:

1. `elixir/lib/symphony_elixir/work_item.ex`
2. `elixir/lib/symphony_elixir/orchestrator.ex`
3. `elixir/lib/symphony_elixir/agent_runner.ex`
4. `elixir/lib/symphony_elixir/prompt_builder.ex`
5. `elixir/lib/symphony_elixir/tracker/memory.ex`
6. `elixir/lib/symphony_elixir/linear/client.ex`
7. selected tests

Expected GREEN:

1. Existing tests compile with `%WorkItem{}`.
2. Linear client returns `%WorkItem{}`.

Dependencies: Task 1.

Safe isolated execution: no; central orchestration seam.

### Task 3: Write RED tests for Vault bug normalization

Files:

1. `elixir/test/symphony_elixir/vault_bug_test.exs`

Expected RED:

1. `SymphonyElixir.Vault.Bug` is undefined.
2. `to_work_item/1` is undefined.

Dependencies: Task 2.

Safe isolated execution: yes.

### Task 4: Implement Vault bug model

Files:

1. `elixir/lib/symphony_elixir/vault/bug.ex`

Expected GREEN:

1. Vault item metadata maps into stable `%WorkItem{}` fields.
2. Missing title/status/labels/blockers have deterministic fallbacks.

Dependencies: Task 3.

Safe isolated execution: yes.

### Task 5: Write RED tests for Vault client and adapter

Files:

1. `elixir/test/symphony_elixir/vault_client_test.exs`
2. `elixir/test/symphony_elixir/vault_adapter_test.exs`

Expected RED:

1. Client and adapter modules are undefined.
2. Tracker does not support `kind: vault`.

Dependencies: Task 4.

Safe isolated execution: yes.

### Task 6: Implement Vault client, adapter, and tracker selection

Files:

1. `elixir/lib/symphony_elixir/vault/client.ex`
2. `elixir/lib/symphony_elixir/vault/adapter.ex`
3. `elixir/lib/symphony_elixir/tracker.ex`
4. `elixir/lib/symphony_elixir/config.ex`
5. `elixir/lib/symphony_elixir/config/schema.ex`

Expected GREEN:

1. `Tracker.adapter_module/0` returns `Vault.Adapter`.
2. Vault fetch maps active bugs to work items.
3. Already claimed bugs by a different owner do not dispatch.
4. Claim/heartbeat/complete call the expected Vault operations.

Dependencies: Task 5.

Safe isolated execution: no; config and tracker seam.

### Task 7: Write RED tests for Vault dynamic tool

Files:

1. `elixir/test/symphony_elixir/dynamic_tool_test.exs`

Expected RED:

1. `vault_index` is not advertised.
2. `vault_index` execution is unsupported.

Dependencies: Task 6.

Safe isolated execution: yes.

### Task 8: Implement `vault_index` dynamic tool

Files:

1. `elixir/lib/symphony_elixir/codex/dynamic_tool.ex`

Expected GREEN:

1. Tool specs include `linear_graphql` and `vault_index`.
2. Allowed Vault operations execute through `Vault.Client`.
3. Unknown operations fail closed.
4. Existing `linear_graphql` tests remain green.

Dependencies: Task 7.

Safe isolated execution: no; app-server tool surface.

### Task 9: Update docs and examples

Files:

1. `SPEC.md`
2. `elixir/README.md`
3. `elixir/WORKFLOW.md`

Expected GREEN:

1. Docs describe `WorkItem`.
2. Docs show Vault tracker config.
3. Docs keep Linear workflow intact.

Dependencies: Tasks 2, 6, 8.

Safe isolated execution: yes.

### Task 10: Run verification, review, and forge fixes

Commands:

1. `cd elixir && mix test`
2. `cd elixir && mix format --check-formatted`
3. `cd elixir && mix credo --strict`
4. `rg "SymphonyElixir.Linear.Issue" elixir/lib elixir/test`
5. `git diff --stat`

Expected GREEN:

1. Tests pass.
2. Formatting passes.
3. Credo passes or any pre-existing blocker is captured exactly.
4. Runtime orchestration files use `WorkItem`.

Dependencies: Tasks 1-9.

Safe isolated execution: no; final integration.

## E2E Trace And Edge Cases

### Trace A: Linear remains supported

Linear GraphQL response -> `Linear.Client` -> `%WorkItem{}` -> `Tracker.Linear` -> `Orchestrator` -> `AgentRunner` -> `PromptBuilder` -> Codex worker.

Proof:

1. Existing Linear client tests pass.
2. Existing orchestrator tests pass after WorkItem migration.
3. `linear_graphql` dynamic tool tests pass.

### Trace B: Memory tracker remains supported

Configured memory issues -> `Tracker.Memory` -> `%WorkItem{}` -> orchestrator dispatch.

Proof:

1. Existing memory tracker tests pass.
2. Existing status/orchestrator tests pass.

### Trace C: Vault bug dispatch

Vault indexed bug -> `Vault.Client.list_vault` -> `Vault.Bug` -> `%WorkItem{}` -> `Vault.Adapter` -> orchestrator dispatch.

Proof:

1. Vault adapter tests with fake client.
2. Claim filtering tests.
3. Config tests for `tracker.kind: vault`.

### Trace D: Vault worker update

Codex worker dynamic tool request -> `DynamicTool.execute("vault_index", args)` -> `Vault.Client.tool_call` -> Vault daemon.

Proof:

1. Dynamic tool tests for allowed operations.
2. Dynamic tool tests for blocked operations.
3. Existing app-server dynamic tool tests still pass.

## Edge Case Proof Targets

1. Missing Vault title falls back to path/id.
2. Missing Vault status falls back to `open`.
3. Missing labels/blockers produce empty lists.
4. Foreign owner claim prevents dispatch.
5. Unsupported tracker kind returns existing error shape.
6. Vault tracker without owner instance fails validation.
7. Unknown `vault_index` operation fails closed.
8. Linear API key validation still applies only to Linear.

## Repo Gate Matrix

Local verification:

1. `cd elixir && mix test`
2. `cd elixir && mix format --check-formatted`
3. `cd elixir && mix credo --strict`

Static source checks:

1. `rg "alias SymphonyElixir.Linear.Issue|SymphonyElixir.Linear.Issue.t" elixir/lib`
2. `rg "tracker.kind not in \\[\\\"linear\\\", \\\"memory\\\"\\]" elixir/lib`
3. `rg "vault_index" elixir/lib elixir/test`

Branch/base:

1. Branch is `feat/vault-workitem-tracker`.
2. Base is upstream Symphony main unless user later asks for a fork-specific target.

PR body gates:

1. What changed.
2. How to verify.
3. Risk note about prototype/trusted environment and local Vault daemon dependency.

Known local blocker:

1. This machine initially lacked `mise`, `elixir`, and `mix`.
2. Full completion requires installing or otherwise making the Elixir runtime available.

Live DB / Database Proof:

1. The plan does not change SQL, schema, migrations, tables, columns, or Postgres queries.
2. The live integration proof target is a read-only vault-index daemon smoke test, because Vault is the external state surface for this feature.

Headless Browser Proof:

1. The plan does not change rendered UI, PDF, upload, preview, modal, navigation, or browser-facing workflow code.
2. Browser proof is therefore represented by source trace plus ExUnit/app-server dynamic tool coverage rather than a Playwright command.

No Mock-Only Rule:

1. Unit tests may fake the Vault client for deterministic adapter assertions.
2. Final proof must also include live Vault daemon read evidence and source-to-consumer execution tests.

## Human Approval Gate

The user already gave explicit execution approval with "you do it" after the enterprise precheck bootstrap blocker was found. Proceed to contract and build without another planning loop.

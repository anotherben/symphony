# Symphony Vault WorkItem Tracker Stack Review

Date: 2026-04-28
Slug: symphony-vault-workitem-tracker
Status: LOCKED

## Result

STACK REVIEW - LOCKED

This feature stays on Symphony's existing Elixir/OTP stack. No new database, framework, queue, UI library, or deployment technology is required.

## Domains Reviewed

1. Runtime: keep Elixir/OTP.
2. Tracker contract: add a generic `SymphonyElixir.WorkItem`.
3. Vault transport: add a small `SymphonyElixir.Vault.Client`.
4. Testing: keep ExUnit and use injectable fake Vault clients.
5. Dynamic tools: extend the existing Codex dynamic tool seam.

## Decision Matrix

| Domain | Decision | Why |
| --- | --- | --- |
| Runtime | Elixir/OTP | Current supervision and task orchestration already fit the problem. |
| Tracker contract | WorkItem struct | Removes Linear coupling without forking orchestration. |
| Vault transport | Vault.Client over local JSON-RPC daemon | Uses the existing Vault service and avoids worker MCP inheritance assumptions. |
| Testing | ExUnit fake clients | Keeps tests fast and deterministic. |
| Dynamic tools | Narrow `vault_index` tool | Gives workers the operations they need without exposing arbitrary local access. |

## Alternatives Rejected

1. Make Vault bugs pretend to be Linear issues.
2. Parse Obsidian markdown files directly from Symphony.
3. Read the Vault SQLite database directly.
4. Require every Codex worker runtime to inherit Vault MCP tools.
5. Run a separate Node or Python bridge as part of Symphony.

## Locked Constraints For Planning

1. Existing Linear behavior remains source compatible.
2. Existing memory tracker behavior remains test compatible.
3. Vault behavior is optional and enabled only with `tracker.kind: vault`.
4. Unit tests must not require a live Vault daemon.
5. Any live Vault dependency must be isolated behind `Vault.Client`.

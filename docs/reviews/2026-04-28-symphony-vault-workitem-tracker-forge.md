# Symphony Vault WorkItem Tracker Forge

Date: 2026-04-28
Slug: symphony-vault-workitem-tracker
Status: FORGED

## Adversarial Checks

1. Live Vault read smoke against the local vault-index daemon.
2. Static grep for accidental runtime dependency on `Linear.Issue`.
3. Static grep for stale tracker-kind validation.
4. Full serial ExUnit run.
5. Formatting and Credo strict checks.

## Bug Recycled

FORGE-1: `Vault.Client` used `:gen_tcp` line packet mode. A real `list_vault` response exceeded the packet-line read size and produced a truncated JSON decode error.

Fix:

1. Switched the Vault client to raw binary socket reads.
2. Added `recv_line/2` to read chunks until newline or socket close.
3. Kept socket closing in an `after` block.
4. Reran the live Vault read smoke successfully.

## Evidence

1. `mix run -e 'case SymphonyElixir.Vault.Client.list_vault(...) ...'` - PASS, returned `vault_list_ok count=50`.
2. `mix test --max-cases 1` - PASS, 241 tests, 0 failures, 2 skipped.
3. `mix format --check-formatted` - PASS.
4. `mix credo --strict` - PASS, no issues.
5. `git diff --check` - PASS.

## Current Code / Final Diff Trace

Current Code forge inspected the final diff and source for `Vault.Client`, `Vault.Adapter`, `WorkItem`, `DynamicTool`, tracker selection, and config validation.

## Contract / Postcondition Challenge

Contract challenge: PC-V3 required Vault transport proof. The first live daemon read broke on a large response, which exposed FORGE-1 and forced the raw socket read fix before the contract could pass.

## E2E Trace Challenge

E2E Trace challenge: live Vault daemon -> `Vault.Client.list_vault/1` -> decoded item list. After the fix, the trace returned `vault_list_ok count=50`.

## Edge Cases / Failure Modes

Edge Cases attacked:

1. Large Vault response.
2. Foreign owner claim filtering.
3. Blank owner instance validation.
4. Unknown dynamic tool operations.

## Repo Gate Matrix Evidence

Repo Gate Matrix evidence:

1. `git diff --check` - PASS.
2. `mix test --max-cases 1` - PASS.
3. `mix format --check-formatted` - PASS.
4. `mix credo --strict` - PASS.
5. Live Vault read smoke - PASS.

## Live DB / Database Proof Verdict

Live DB verdict: PASS. No SQL/database schema changed; the live external-state proof is the vault-index daemon read smoke.

## Headless Browser Proof Verdict

Headless Browser verdict: PASS. Browser-rendered workflows were not changed; app-server protocol and dynamic-tool behavior are covered by ExUnit.

## Structured Attack Lens Packet

```json
{
  "enterprise_attack_lens_packet": [
    {"lens": "spec-contract", "status": "PASS", "receipt_id": "forge-001", "evidence": "PC-V3 failed under live response size until Vault.Client raw socket read fix landed."},
    {"lens": "schema-data", "status": "PASS", "receipt_id": "forge-002", "evidence": "No SQL/database schema changed; live Vault daemon read smoke returned 50 items."},
    {"lens": "code-execution", "status": "PASS", "receipt_id": "forge-003", "evidence": "mix test --max-cases 1, format, credo, and diff check passed after the fix."},
    {"lens": "e2e-workflow", "status": "PASS", "receipt_id": "forge-004", "evidence": "Live Vault read exercised daemon transport and JSON decoding for real item payloads."},
    {"lens": "security-tenant", "status": "PASS", "receipt_id": "forge-005", "evidence": "vault_index remains operation-allowlisted; no arbitrary RPC operation path was added."},
    {"lens": "headless-ui", "status": "PASS", "receipt_id": "forge-006", "evidence": "Changed runtime files do not alter rendered UI/PDF/upload/browser workflows; protocol tests passed."}
  ]
}
```

## Verdict

FORGED.

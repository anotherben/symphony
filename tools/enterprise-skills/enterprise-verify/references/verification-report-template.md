# Verification Report Template

```markdown
# Enterprise Verification Report

**Task**: ...
**Date**: YYYY-MM-DD
**Evidence Window**: fresh commands run in this session
**Proof Scope Verdict**: function-level | slice-level | domain-level | full-system

## Automated Checks

- tests:
- build:
- lint:
- import resolution:
- debug artifact scan:

## Postcondition Trace

| Contract Item | Evidence |
|---------------|----------|
| PC-1 | `test name` |

## Structured Proof Records

Every verification report must include machine-readable proof. Headings and test
counts are not proof.

```json
{
  "enterprise_pc_trace": [
    {
      "id": "PC-1",
      "receipt_id": "receipt UUID from run_with_receipt.py",
      "proof_type": "unit | integration | live_db | headless_browser | e2e | code_execution | repo_gate",
      "command": "exact command run",
      "command_status": "PASS",
      "verified_at": "YYYY-MM-DDTHH:MM:SSZ",
      "head_sha": "current git head SHA",
      "test_file": "path/to/test-or-proof-file",
      "test_name": "test/proof name",
      "changed_runtime_paths": ["path/to/runtime-file.js"],
      "edge_cases": ["null", "empty", "tenant", "retry"],
      "pass_output": "short PASS output excerpt"
    }
  ],
  "enterprise_changed_file_proof": [
    {
      "id": "PC-1",
      "receipt_id": "receipt UUID from run_with_receipt.py",
      "proof_type": "code_execution",
      "command": "exact command run",
      "command_status": "PASS",
      "head_sha": "current git head SHA",
      "changed_runtime_paths": ["path/to/runtime-file.js"],
      "pass_output": "short PASS output excerpt"
    }
  ],
  "enterprise_pr_readiness": {
    "mode": "normal-open | high-risk-draft | advisory-harvest | not-applicable",
    "head_sha": "current PR head SHA or current git head SHA",
    "draft_status": "draft | open | not-applicable",
    "open_exception": "",
    "gate_evidence": ["review", "forge", "verify", "harness"],
    "receipt_ids": ["receipt UUIDs for gate commands when high-risk non-draft"],
    "copilot_current_head_status": "reviewed | pending | not-applicable",
    "advisory_disposition": "none | harvested | tracked-follow-up | escalated-blocker"
  }
}
```

## Code Execution Trace

| Changed Runtime File | Executing Evidence | Result |
|----------------------|--------------------|--------|
| `path/to/file.js` | test/live/E2E command | PASS/FAIL |

## E2E Trace And Edge Cases

| Workflow | Source Of Truth | Final Consumer | Edge Cases Tested | Evidence |
|----------|-----------------|----------------|-------------------|----------|
| ... | DB/API/input/file | UI/export/log | null/empty/tenant/permission/retry | command |

## Live DB Proof

| Schema/Query Claim | Mock-Free Evidence | Result |
|--------------------|--------------------|--------|
| ... | `.live.test.js` / psql / integration command | PASS/FAIL |

## Repo Gate Matrix

| Gate | Local Command | Result |
|------|---------------|--------|
| PR body / delivery gate | `...` | PASS/FAIL |
| no-new-mock guard | `...` | PASS/FAIL |
| DB ownership gate | `...` | PASS/FAIL |
| live-proof registry | `...` | PASS/FAIL/N/A with reason |
| required CI mirror | `...` | PASS/FAIL |

## Command Receipts

- Receipt log: `.codex/enterprise-state/command-receipts.jsonl`
- Every `enterprise_pc_trace` and `enterprise_changed_file_proof` record cites a receipt from that log.
- Do not hand-write proof without a matching receipt.

## Review Freshness

- Final diff SHA:
- Review artifact covers this diff: YES/NO
- Forge artifact covers this diff: YES/NO
- CI/gate-driven pivots after review/forge:
- Re-review/re-forge evidence if pivot occurred:

## PR Readiness And Advisory Review

- PR mode: `normal-open` | `high-risk-draft` | `advisory-harvest` | `not-applicable`
- Draft status or exception:
- Copilot/current-head review status:
- Advisory comments harvested:
- Follow-up/trap/gate/eval disposition:

## Headless Browser Proof

| UI/PDF/File Workflow | Headless Command | Result |
|----------------------|------------------|--------|
| ... | `npx playwright test ...` | PASS/FAIL/SKIPPED with reason |

## Diff Classification

- required:
- enabling:
- drift:

## Conclusion

- what is proven
- what is not proven
- final verdict
```

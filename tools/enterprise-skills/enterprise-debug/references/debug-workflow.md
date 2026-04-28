# Debug Workflow Reference

This reference holds the detailed execution mechanics for `enterprise-debug`.

## Phase 1: Investigate

Reproduce the exact failure:

```text
Trigger: exact API call, user action, job, webhook, or test
Observed: exact error, wrong value, stack trace, or screenshot state
Expected: expected behavior
Frequency: always, intermittent, data-dependent, environment-dependent
Environment: local, dev, production, CI, browser, worker
```

For test failures, run the exact failing test and keep the full output. For
runtime errors, use logs, API calls, worker execution, or headless browser runs.
For wrong-data reports, query the database or source of truth directly.

Trace every layer:

```text
Entry point
  -> middleware/auth/validation
  -> route/controller
  -> service/domain logic
  -> query/repository/API client
  -> database/external source of truth
  -> response/event/job output
  -> consumer/UI/rendered state
```

Form a hypothesis only after the trace is read. A good hypothesis states:

- the suspected root cause
- source evidence
- what it predicts should also be true
- how to falsify it

Challenge it:

- why is this not merely a symptom?
- why does it break in this case?
- what evidence would prove it wrong?
- says who: code/data or memory?

## Phase 2: Blast Radius

Scan for the same bug class before coding:

- same-file sibling functions
- same-directory services/routes/workers
- similar SQL/query patterns
- validation and serialization paths
- consumers of the affected field/event/state
- retry, idempotency, concurrency, empty/null, stale-data, permission, and tenant
  variants
- integration siblings such as Shopify, REX, invoices, purchase orders, and PDFs
  when those surfaces are involved

Blast radius summary:

```text
Bug class:
Primary broken path:
Siblings checked:
Same bug found:
Consumers affected:
Edge cases to test:
Out-of-scope follow-ups:
```

## Phase 3: Root Cause

State one root cause in this shape:

```text
Root cause:
Evidence:
Why existing tests missed it:
Why schema/migration/diff-only reasoning would miss it:
Smallest correct fix:
Prevention upgrade:
```

Root cause is not:

- "legacy"
- "nobody knew"
- "test failed"
- "field missing"
- "race condition"

Those can be clues. Keep drilling until you can name the design, ownership,
contract, or execution mismatch that allowed the bug.

## Phase 4: Fix With TDD

TDD sequence:

1. Write or update the smallest reproduction test.
2. Run it and confirm it fails for the expected reason.
3. If needed, invert or harden the assertion to prove the test can fail.
4. Implement the smallest root-cause fix.
5. Run the targeted test and required sibling tests.
6. Run live/integration DB proof for schema/query/data-sensitive bugs.
7. Run headless browser/E2E proof for UI, PDF, upload, preview, or download bugs.
8. Update postconditions or verification records with current-head command
   receipts where the lane requires harness evidence.

Do not base correctness on:

- migrations without reading runtime query code
- diffs without running the changed path
- mocks for schema/query/data-sensitive behavior
- browser-affecting code without headless browser proof
- stale CI or stale review artifacts

## Prevention

Every debug report should include one prevention record:

```text
Finding:
Root cause:
Should have been caught at: plan | contract | build | review | forge | verify | harness
Prevention upgrade: trap | gate | eval | follow-up
Status: implemented | tracked-follow-up | gate-added | eval-added | blocked-with-reason
```

If the prevention upgrade is not implemented immediately, record the follow-up
path or blocker. Compound will use this to strengthen future skills and gates.

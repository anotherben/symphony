# Adversarial Lenses

Use at least these five lenses:

1. `3AM diagnosis`: would logs and evidence explain the failure to an on-call engineer?
2. `Delete test`: what can be removed with no effect, suggesting dead code or dead assertions?
3. `New hire`: would a future maintainer understand the contract and implementation boundary?
4. `Adversary`: how would a malicious or careless caller break this?
5. `Scale`: what changes at 10x, 100x, or under bursty concurrency?
6. `Schema reality`: does current code actually match the live DB schema/query behavior without mocks?
7. `Code execution`: did the tests/E2E commands execute every changed runtime file?
8. `E2E edge path`: does each workflow run source-to-consumer with null/empty/tenant/permission/error/retry cases?
9. `Headless UI`: do browser-visible, PDF upload, file upload, preview/download, modal, or navigation flows pass in headless browser automation?
10. `Gate pessimist`: would the PR body, delivery gate, no-new-mock guard, DB ownership gate, live-proof registry, or required CI checks fail this after push?
11. `Stale pass`: did any review/forge pass happen before a later code pivot, leaving unreviewed current code?

Classify each finding as either:

- `bug` -> recycle into the contract
- `improvement` -> log, but do not block unless risk is material

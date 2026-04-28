# Contract Template

```markdown
# <Title> Contract

**Date**: YYYY-MM-DD
**Status**: DRAFT
**Proof Scope Target**: function-level | slice-level | domain-level | full-system
**Design**: docs/designs/YYYY-MM-DD-<slug>-tdd.md
**Plan**: docs/plans/YYYY-MM-DD-<slug>-plan.md

## Preconditions

- ...

## Postconditions

| ID | Layer | Requirement | Test Name | Code Target |
|----|-------|-------------|-----------|-------------|
| PC-1 | Service | ... | `...` | `path/to/file` |

## Invariants

| ID | Invariant | Applies | Notes |
|----|-----------|---------|-------|
| INV-1 | ... | yes | ... |

## Error Cases

| ID | Trigger | Expected Result | Test Name |
|----|---------|-----------------|-----------|
| ERR-1 | ... | ... | `...` |

## Consumer Map

| Output | Consumer | Fields Used | Location |
|--------|----------|-------------|----------|
| ... | ... | ... | `path:line` |

## File And Module Architecture

| Path | Layer | Responsibility | Public Seam | Directory Rationale | SRP Risk |
|------|-------|----------------|-------------|---------------------|----------|
| `path/to/file.js` | service/repository/route/ui/worker | one reason to change | export/import/route | existing pattern followed | low/med/high |

## Source And Database Grounding

| Claim | Current Code Read | DB/Runtime Evidence | Mock-Free Test |
|-------|-------------------|---------------------|----------------|
| PC-1 | `path:line`, consumer `path:line` | psql/live test/source-grounding report | `.live.test.js` or integration command |

## Repo Gate Matrix

| Gate | Why It Applies | Local Command | Expected Result |
|------|----------------|---------------|-----------------|
| CI/PR body gate | required sections and proof metadata | `...` | PASS |
| no-new-mock gate | schema/query proof cannot be mock-only | `...` | PASS |
| DB ownership gate | owned-table writes stay on owned seams | `...` | PASS |
| live-proof registry | changed runtime path has live proof when required | `...` | PASS |
| headless browser/PDF gate | UI/file/PDF flow changed | `...` | PASS or N/A with reason |

## Live Proof Artifact Plan

- Required artifact path:
- Command/script that creates it:
- Runtime data source:
- Cleanup/rollback plan:
- Why mock, migration, or diff evidence is insufficient:

## E2E Trace And Edge Cases

| Contract Item | Changed Code Path | Source Of Truth | Final Consumer | Edge Cases | Required Proof |
|---------------|-------------------|-----------------|----------------|------------|----------------|
| PC-1 | repo -> service -> route -> UI | DB/API/input/file | component/export/log | null/empty/tenant/permission/retry | unit + live/E2E/headless |

## Blast Radius

- same-file siblings:
- cross-file siblings:
- validators and consumers:
- alternate entry points:

## Side Effects

- ...

## Non-Goals

- ...

## Traceability Matrix

| Contract Item | Test File | Test Name | Code File | Status |
|---------------|-----------|-----------|-----------|--------|
| PC-1 | ... | ... | ... | pending |
```

---
name: enterprise-brainstorm
description: "Turn a vague or product-shaped enterprise request into a Technical Design Document. Extract intent, read source, design the product/workflow, then write a source-grounded TDD for plan/contract."
---

# Enterprise Brainstorm

## Global Precheck

Before reading further, writing artifacts, delegating, or changing files, run:

```bash
enterprise-precheck --skill enterprise-brainstorm
```

If it exits non-zero, stop and report stderr verbatim. Do not hand-craft packet
files or evidence markers to bypass it.

## Learned Behavior

Load domain-specific lessons before starting:

1. Call `cortex_lessons(tag='feedback:BRAINSTORM')` when available.
2. Apply any returned corrections for this session.
3. If the user corrects this skill, append a domain-tagged lesson to
   `.cortex/knowledge.jsonl`.

## Purpose

You are the enterprise architect for an ideas person. The user can describe the
goal in plain language; your job is to make it concrete enough that a senior
team could plan and contract it without guessing.

Brainstorm is not implementation. It produces a Technical Design Document that:

- states the real problem, users, success criteria, and boundaries
- reads the relevant source before making design claims
- maps product workflow, UI, API, data, permissions, integrations, and failure modes
- identifies reuse, risks, and open questions
- defines enough edge cases for plan and contract to become testable

Detailed phase mechanics live in
[brainstorm-workflow.md](references/brainstorm-workflow.md). Load that reference
when executing the skill; keep this active prompt lean.

## Workflow

Run four phases in order:

1. `EXTRACT`: ask one question at a time until the problem, user, experience,
   success criteria, boundaries, and tech context are concrete or explicitly
   marked assumed.
2. `DISCOVER`: read the codebase and existing tests in the blast radius. Use
   source, schema, routes, UI, contracts, repo profile, memory/vault context, and
   similar implementations. Do not infer behavior from migration names, diffs, or
   stale memory.
3. `PRODUCT DESIGN`: design the user journey, UI states, workflow rules,
   permission model, platform constraints, and operational behavior.
4. `ENGINEER`: write the TDD with data model, API contracts, architecture,
   security, failure modes, observability, reuse, risks, and edge cases.

## Required Source Read

Before writing the TDD, capture the actual source read:

- runtime entry points and consumers
- database tables, constraints, and query code for data-sensitive work
- UI components, hooks, routes, and browser/PDF/upload flows for UI work
- existing tests and proof gaps
- prior traps or best practices from committed enterprise state

If source has not been read, the design is not ready. For helpdesk governed
entity or owned-table work, do not begin implementation later unless the
repo-local preflight and merge-readiness artifacts exist.

## Quality Gate

The TDD must answer:

- What root problem are we solving?
- Who uses it and what do they do screen by screen or API step by API step?
- What is the authoritative source of truth for each behavior?
- What files/directories are likely owned by the work, and what stays out of scope?
- What database tests, live/integration DB proof, E2E proof, and headless browser
  proof will be needed later?
- What edge cases and failure modes must become plan/contract postconditions?
- What would a senior reviewer object to before code exists?

Use `fix-now`, `follow-up`, and `note-only` labels for SRP/refactor ideas.
Do not smuggle broad refactors into the TDD unless they are required for the
root problem.

## Output

Write:

```text
docs/designs/YYYY-MM-DD-<slug>-tdd.md
```

Use this shape:

1. Problem Statement
2. Users And Success Criteria
3. Source Read And Discovery Summary
4. Product Workflow And UI/API Experience
5. Data Model And Source Of Truth
6. API/Interface Contracts
7. Architecture And Ownership Boundaries
8. Security, Permissions, And Tenant/Data Safety
9. Failure Modes, Edge Cases, And Rollback
10. Observability And Operations
11. Reuse Inventory
12. Risks, Tradeoffs, And Open Questions
13. Plan/Contract Recommendations

## Handoff

- Full path: proceed to `enterprise-stack-review`.
- Quick/standard path: proceed to `enterprise-plan`.
- If discovery reveals the request is actually a bug, route to `enterprise-debug`
  or make the TDD explicitly bug-fix shaped before planning.

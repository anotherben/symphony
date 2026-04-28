# Brainstorm Workflow Reference

This reference holds the detailed mechanics for `enterprise-brainstorm`. The
active `SKILL.md` stays lean; load this file when you are actually executing the
brainstorm stage.

## Phase 1: Extract

Goal: understand what the user wants and why, not how to code it.

Ask one question per turn until these dimensions are concrete:

| Dimension | Bedrock Looks Like | Not Bedrock |
| --- | --- | --- |
| Problem | Specific pain point with an example | "needs improvement" |
| User | Named persona and workflow | "users" |
| Experience | Screen/API walkthrough | "make it easy" |
| Success | Measurable or observable outcome | "works well" |
| Boundaries | Explicit exclusions/constraints | silent scope creep |
| Tech Context | Known integrations/platforms | "whatever works" |

Questioning rules:

- ask one question, then wait
- drill vague words until they become observable behavior
- check contradictions instead of smoothing them over
- for solution-first requests, ask what pain remains if the proposed feature did
  not exist
- if the user says "just go", mark unresolved items as assumptions and keep them
  visible in the TDD

## Phase 2: Discover

Goal: research everything the idea touches and surface implications the user may
not know to ask about.

Read source before conclusions:

- runtime entry points
- services and shared helpers
- schema, constraints, indexes, query code, and seed/migration assumptions
- API routes, middleware, request/response contracts
- UI components, hooks, state management, and routing
- existing tests and fixture patterns
- repo profile, traps, best practices, and recent relevant vault/memory context
- similar working features

Connection map template:

```text
SYSTEM: <name>
Current state: <what it does now>
Impact: <how this request affects it>
Risk: <what could break>
Dependency: <whether this blocks or is blocked by the feature>
```

Surface back:

- key source findings
- systems affected
- "have you considered" product/workflow implications
- reuse opportunities
- risks and assumptions
- open decisions that need user input

## Phase 3: Product Design

Design the product, not only the code:

- personas and journeys
- primary, empty, loading, error, permission-denied, and recovery states
- admin/operator/customer differences
- keyboard/mobile/accessibility expectations when UI is involved
- business rules and state transitions
- audit/history behavior
- notification, reporting, search, sync, and support implications
- platform constraints such as Shopify, REX, PDF processing, upload limits, and
  browser-only behavior

For UI/PDF/upload work, call out that later verify must include headless browser
or E2E proof. For schema/query/data-sensitive work, call out that later contract
and verify need live or integration DB proof, not mocks.

## Phase 4: Engineer The TDD

The TDD should be concrete enough for `enterprise-plan` to produce tasks without
inventing requirements.

Include:

- data model: new tables, changed tables, constraints, indexes, ownership, and
  no-migration rationale when relevant
- API/interface contracts: method, path, auth, payload, responses, errors,
  idempotency, compatibility
- architecture: data flow, module ownership, directories, SRP boundaries, import
  seams, and public/private module boundaries
- security: auth, permissions, tenant/data isolation, input validation, abuse
  cases, secret handling
- failure modes: partial state, retries, rollback, stale data, external service
  errors, concurrency
- observability: logs, metrics, trace identifiers, operator diagnostics
- edge cases: each must be suitable for a future postcondition or invariant
- reuse: existing modules and tests to build on
- risk disposition: fix-now, follow-up, or note-only

## TDD Quality Checklist

Before handoff, verify:

- every major claim cites source read or is labelled assumption
- the design names ownership boundaries and directories
- source of truth is explicit for each persisted behavior
- database behavior is not based only on migrations or diffs
- UI behavior includes expected headless verification
- edge cases are testable
- the scope is tight enough for contract
- unresolved decisions are few and visible

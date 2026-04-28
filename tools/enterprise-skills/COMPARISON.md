# Enterprise Skills Comparison

This suite is not a replacement for the existing Codex skill stack. It is an orchestration layer that composes the existing skills into a controlled enterprise workflow and adds the missing controls that the baseline stack does not provide by itself.

## Short Version

- `using-superpowers` enforces skill discipline.
- skills like `brainstorming`, `writing-plans`, `test-driven-development`, `code-reviewer`, and `verification-before-completion` each solve one stage well.
- `enterprise-*` connects those stages into one lane with routing, gates, artifacts, portability, and explicit proof boundaries.

## Comparison To Existing Skills

| Existing skill | What it already does well | What `enterprise-*` adds on top |
|---|---|---|
| `using-superpowers` | Forces skill lookup and skill-first behavior before acting. | Adds a full workflow model, path routing, artifact expectations, and downstream completion control. |
| `brainstorming` | Forces design before implementation for creative work. | Makes design one stage in a larger governed lane instead of the whole operating model. |
| `writing-plans` | Produces detailed implementation plans and task breakdowns. | Adds path selection, contract gating, proof-scope rules, and repo-portable state around the plan. |
| `test-driven-development` | Enforces red-green-refactor during implementation. | Makes TDD contract-driven and stage-gated so build cannot start without upstream artifacts. |
| `code-reviewer` / `requesting-code-review` | Provides structured review of completed work. | Splits review into spec-compliance then code-quality, classifies drift, and feeds findings back into forge or verify. |
| `verification-before-completion` | Requires fresh verification evidence before success claims. | Ties verification to contract traceability, proof-scope verdicts, report artifacts, and agent-bound stage history. |
| `systematic-debugging` | Gives a disciplined root-cause process for bugs. | Extends debugging into blast-radius scanning, proof-bound fixes, and forced re-entry into contract/build/review/verify. |
| `using-git-worktrees` | Helps isolate work safely. | Does not overlap much; `enterprise-*` can use worktrees, but its main concern is lifecycle control, not workspace isolation. |
| `subagent-driven-development` / `executing-plans` | Helps execute plans task-by-task or in parallel. | Adds agent-local gates so multiple agents can work in the same repo without sharing workflow state or falsely satisfying each other’s gates. |

## Gaps The Enterprise Suite Fills

The baseline skills are strong stage tools, but they leave several enterprise gaps:

1. Cross-stage workflow control  
The baseline stack has good local discipline, but no single operating model that decides whether work should go through `DISCOVER_ONLY`, `QUICK`, `STANDARD`, `FULL`, `DEBUG`, or `STAGE_ONLY`.

2. Repo bootstrap and portability  
The baseline stack does not create a portable repo profile, machine-local state, repo-local overlays, or a repeatable setup commit. `enterprise-discover` does.

3. Agent-bound enforcement  
The baseline skills do not separate workflow state per agent. `enterprise-*` keeps in-flight state in `.codex/enterprise-state/agent-sessions/<agent-id>.json`, so 4-5 agents can work in the same repo without sharing gates.

4. Contract-first execution  
The baseline stack has planning and TDD, but it does not require a locked contract with postconditions, invariants, blast radius, consumer mapping, and traceability before build.

5. Proof-scope discipline  
The baseline stack can prove a command passed, but it does not force a final scope label such as `function-level`, `slice-level`, `domain-level`, or `full-system`.

6. Fail-closed governance for risky work  
The baseline stack does not by itself force downstream tracing, return-leg checks, or enterprise claim downgrades when evidence is incomplete.

7. Adversarial recycle loop  
The baseline stack does not have a distinct post-review forge stage. `enterprise-forge` exists to break optimistic assumptions before final verification.

8. Final ship gate  
The baseline stack has verification, but not a separate `harness` stage for final merge or release-level checks.

9. Institutional knowledge capture  
The baseline stack does not give a formal post-verification `compound` stage that captures the lesson while preserving the verified proof boundary.

## Current Hardening For Gaps 1-7

- Gap 1: cross-stage workflow control is guarded by `enterprise-precheck`, path routing, agent-session gates, and repo-local overlays.
- Gap 2: repo bootstrap and portability live in `tools/enterprise-skills`, `.codex/enterprise-state/`, and generated `.codex/repo-skills/` overlays.
- Gap 3: agent-bound enforcement uses `.codex/enterprise-state/agent-sessions/<agent-id>.json` and stage gates instead of shared `.claude` state.
- Gap 4: contract-first execution now requires source reads, consumer mapping, real DB/schema grounding for schema work, and file/module/SRP architecture before build.
- Gap 5: proof-scope discipline is enforced in verify and harness through PC-level trace proof rather than suite-level test counts.
- Gap 6: fail-closed governance requires repo gate matrix evidence, live DB proof where relevant, headless browser proof for UI/PDF/file flows, and stale-evidence invalidation after code pivots.
- Gap 7: adversarial recycle is strengthened in review and forge with schema/data, code execution, E2E/workflow, security/tenant, and headless UI attack lenses, plus compound learning after PR review failures.

## What The Suite Is Really For

Use `enterprise-*` when the goal is not just "write code correctly" but:

- take a vague prompt and route it into the right delivery path
- bootstrap a repo once and commit portable project knowledge
- keep multi-agent work from contaminating each other's gates
- prevent silent scope growth during build
- make completion claims evidence-backed and scope-bounded
- leave behind reusable repo-local workflow overlays

## Honest Positioning

Good claim:

> The enterprise suite turns a set of strong standalone Codex skills into a portable, gated, evidence-driven delivery workflow.

Bad claim:

> The enterprise suite replaces the core Codex skill stack.

That would be false. The enterprise suite depends on the core stack. Its value is coordination, governance, portability, and proof discipline.

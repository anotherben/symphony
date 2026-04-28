# Workflow Routing

## Path Matrix

| Path | Use When | Required Stages | Completion Standard |
|------|----------|-----------------|---------------------|
| `DISCOVER_ONLY` | new repo, new computer, missing repo profile, or portability refresh is the task | discover | committed repo profile plus generated repo-local overlay |
| `QUICK` | 1-2 file changes, low ambiguity, low blast radius | inline contract -> build -> verify | verified local proof only |
| `STANDARD` | clear feature or bugfix with a moderate blast radius | contract -> build -> review -> verify | verified slice-level or domain-level proof |
| `FULL` | architecture-bearing work, enterprise hardening, or ambiguous multi-layer changes | discover -> brainstorm -> plan -> contract -> build -> review -> forge -> verify -> compound | explicit proof scope plus current artifacts |
| `DEBUG` | failing tests, regressions, or unexplained behavior | discover if needed -> debug -> contract -> build -> review -> verify -> compound | root cause and regression proof |
| `STAGE_ONLY` | upstream artifacts already exist and the task is entering a specific stage mid-pipeline | the named stage only, then normal downstream continuation | inherits the broader program path; do not re-triage from scratch |

## Artifact Gates

| Stage | Requires |
|------|----------|
| `discover` | none |
| `brainstorm` | repo context, repo profile if unfamiliar |
| `plan` | approved design |
| `contract` | current agent session has a written plan recorded |
| `build` | current agent session has a locked contract recorded |
| `review` | current agent session has implemented build work recorded |
| `forge` | current agent session has a completed review artifact recorded |
| `verify` | current agent session has completed the required build/review path |
| `compound` | current agent session has completed verify |

## Proof Scope Labels

| Label | Meaning |
|------|---------|
| `function-level` | one function or one local behavior proven |
| `slice-level` | one end-to-end slice proven inside a bounded path |
| `domain-level` | a coherent domain or subsystem proven |
| `full-system` | all required paths, return legs, and downstream consumers proven |

Never upgrade the label by implication. If a leg is missing, name the smaller label.

## Mid-Pipeline Entry

If design, plan, or contract artifacts already exist and the user asks what to do next, prefer `STAGE_ONLY` over re-running top-level triage. Examples:

- repo bootstrap or portability refresh is the task -> `DISCOVER_ONLY`
- approved design exists -> `plan`
- locked contract exists -> `build`
- build is done -> `review`
- review is done -> `forge` or `verify`
- verified work exists -> `compound`

Upstream stage checks are always per-agent. Another agent working in the same repo does not satisfy your gate.

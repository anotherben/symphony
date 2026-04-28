---
name: enterprise-dev
description: "DEPRECATED redirect only. Do not use for new work. If this skill matches, immediately route to the repo-local enterprise overlay or the modular enterprise skill family instead."
---

# Enterprise Dev Deprecated

## Global Precheck

Before reading further, writing artifacts, delegating, or changing files, run:

```bash
enterprise-precheck --skill enterprise-dev
```

If it exits non-zero, stop and report stderr verbatim. Do not hand-craft packet files or evidence markers to bypass it.


This legacy monolithic skill is retired. It is intentionally kept as a tiny redirect so old prompt text cannot pull agents back into stale worktree-state paths, migration-diff-only, or single-agent review behavior.

## Required Behavior

1. Do not execute this skill body as a workflow.
2. If the repo has a local overlay, use that overlay first, for example `helpdesk-enterprise` in Helpdesk.
3. Otherwise use the modular enterprise family: `enterprise`, then the needed stage skill.
4. Preserve the current GPT-5.5 baseline: outcome-first, current-code grounded, live DB proof for schema/query work, headless E2E/browser proof for UI workflows, and adversarial review/forge/verify.

## Stop Rule

If no modular enterprise skill is available, stop and say the enterprise runtime is missing instead of reviving this deprecated workflow.

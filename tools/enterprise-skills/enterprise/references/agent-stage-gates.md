# Agent Stage Gates

Gate enforcement is agent-bound, not repo-bound.

Before a gated stage starts, run:

```bash
python3 tools/enterprise-skills/enterprise/scripts/agent_session.py check-stage --agent-id <agent-id> --stage <stage>
```

After a stage writes its artifact, record the handoff:

```bash
python3 tools/enterprise-skills/enterprise/scripts/agent_session.py record-stage --agent-id <agent-id> --stage <stage> --artifact kind=path
```

Minimum upstream requirements by stage:

- `contract`: recorded `plan`
- `plan`: recorded `brainstorm` and recorded `design`; FULL lanes also require recorded `stack-review` and recorded `stack_decisions`
- `build`: recorded `plan`, recorded `contract`, and contract file is `LOCKED`
- `review`: recorded `build`, recorded `plan`, recorded `contract`
- `forge`: recorded `review`, recorded `plan`, recorded `contract`, recorded `review` artifact
- `verify`: recorded `build`, recorded `plan`, recorded `contract`, and review evidence unless the path is `QUICK`
- `harness`: recorded `verify` and recorded `verification` artifact
- `compound`: recorded `verify` and recorded `verification` artifact
- `pr-review`: no upstream enterprise stage required; before resolving threads, record PR snapshot, live unresolved thread matrix, current head SHA, and verification evidence

Recommended artifact keys:

- `design`
- `stack_decisions`
- `plan`
- `contract`
- `postconditions`
- `review`
- `forge_report`
- `verification`
- `pc_trace`
- `pr_snapshot`
- `pr_review_learning`
- `solution`

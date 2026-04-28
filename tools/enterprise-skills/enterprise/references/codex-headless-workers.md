# Codex Headless Workers

Use Codex headless as the default automation runtime when enterprise work needs
parallel or delegated workers outside the lead chat session.

## Default Runtime

- Prefer `codex exec` workers for build slices, review lenses, forge lenses, and verification lenses.
- Do not use cmux panes, OpenCode, Kimi, or other pane/CLI runtimes as the primary enterprise automation path unless MCP, skills, repo policy, and output parity have been proven for that runtime in the current repo.
- Keep cmux panes for optional supervision or debugging only. They are not proof that a stage ran.
- All worker runs must remain headless. No manual browser, GitHub UI, or interactive terminal step may be required for stage completion.

## Preflight

Before dispatching workers, capture the runtime state:

```bash
mkdir -p .codex/enterprise-state/dispatch/<slug>
codex mcp list --json > .codex/enterprise-state/dispatch/<slug>/codex-mcp-list.json
```

Prefer the repo helper so preflight and dispatch metadata are written in a
consistent shape:

```bash
python3 tools/enterprise-skills/enterprise/scripts/codex_worker_dispatch.py \
  --slug <slug> \
  --stage <stage> \
  --worker-id <worker-id> \
  --prompt-file .codex/enterprise-state/dispatch/<slug>/<stage>/<worker-id>.prompt.md \
  --worktree . \
  --model gpt-5.4
```

Fail closed if required MCP servers are missing for the task:

- `skills-index` for policy and skill bundles
- `vault-index` for task state and recovery
- `cortex-engine` for code intelligence before source reads
- `github` for PR state, conversations, and review readiness
- `playwright` or repo-approved headless browser tooling for UI/PDF/file flows

## Launch Shape

Use compact packet files, not the full chat transcript:

```bash
codex exec \
  --cd <worktree> \
  --model gpt-5.4 \
  --dangerously-bypass-approvals-and-sandbox \
  --json \
  --output-last-message .codex/enterprise-state/dispatch/<slug>/<worker-id>.out.md \
  - < .codex/enterprise-state/dispatch/<slug>/<worker-id>.prompt.md \
  > .codex/enterprise-state/dispatch/<slug>/<worker-id>.events.jsonl
```

Only use `--dangerously-bypass-approvals-and-sandbox` inside a trusted local
worktree or externally sandboxed environment. If a repo requires stricter
sandboxing, use `--full-auto`, but do not fall back to interactive approval.

## Worker Packet

Every worker prompt must include:

- slug and current enterprise stage
- plan, contract, postcondition registry, and repo profile paths
- assigned PC ids or attack-lens ids
- owned files/directories
- forbidden files/directories
- exact commands to run
- proof type required: unit, integration, live DB, E2E, headless browser, repo gate
- expected receipt or artifact paths
- stop rules and escalation conditions

Worker prompts must explicitly say the worker is not alone in the codebase and
must not revert or overwrite changes outside its owned scope.

## Worker Result Contract

Each worker result file must contain:

- worker id, runtime, model, worktree, and head SHA
- assigned PC ids or lens ids
- changed files, or `read-only` for review/forge/verify lenses
- commands run with PASS/FAIL status and receipt ids when used
- proof artifacts produced
- PC/lens verdict
- blockers, risks, and files that still need lead integration

Use this structured block inside the worker result:

```json
{
  "enterprise_worker_result": {
    "worker_id": "builder-1",
    "runtime": "codex-headless",
    "model": "gpt-5.4",
    "worktree": "/repo/worktree",
    "head_sha": "<git-sha>",
    "stage": "build",
    "status": "PASS",
    "assigned_ids": ["PC-1"],
    "commands": [
      {
        "command": "npm test -- tests/example.test.js",
        "status": "PASS",
        "receipt_id": "<receipt-id>"
      }
    ],
    "evidence": "What passed and where the proof lives."
  }
}
```

Validate worker outputs before counting them as stage evidence:

```bash
python3 tools/enterprise-skills/enterprise/scripts/validate_worker_artifacts.py \
  --dispatch-root .codex/enterprise-state/dispatch/<slug> \
  --expected-head "$(git rev-parse HEAD)"
```

The lead agent remains responsible for integration, combined checks,
postcondition status, final review, and final verification. A worker PASS is
evidence, not completion.

# Build Status Tracking

Use `.codex/enterprise-state/agent-sessions/<agent-id>-<slug>-postconditions.json` to track contract items for the current agent lane.

Suggested shape:

```json
[
  {
    "id": "PC-1",
    "type": "postcondition",
    "status": "pending",
    "test_name": "",
    "test_file": "",
    "code_file": "",
    "notes": ""
  }
]
```

Status progression:

- `pending`
- `red`
- `green`
- `verified`

Never delete entries. Amend by appending.

Record the resulting file path in the current agent session under the `postconditions` artifact key.

# Solution Template

```markdown
---
title: ""
date: YYYY-MM-DD
type: bug-fix | feature | architecture | gotcha | integration
severity: low | medium | high | critical
tags: []
files: []
related: []
---

# <Title>

## Problem

## Investigation Or Decision Context

## Root Cause Or Rationale

## Solution

## Blast Radius

## Prevention

## Review Failure Prevention

Use this section when the lane involved a failed PR review, unresolved conversation, Copilot finding, or merge-blocking review thread.

| Finding | Root Cause | Should Have Caught At | Prevention Upgrade | Status |
|---|---|---|---|---|
|  |  | plan / contract / build / review / forge / harness / verify | trap / gate / script / invariant / postcondition / plan rule / eval | implemented / follow-up / blocked |

Machine-readable prevention records are required whenever this section is used:

```json
{
  "enterprise_prevention_records": [
    {
      "id": "review-finding-1",
      "finding": "what the reviewer found",
      "root_cause": "why the pipeline missed it",
      "should_have_caught_at": "plan | contract | build | review | forge | harness | verify",
      "prevention_upgrade": "trap | gate | script | invariant | postcondition | plan-rule | eval",
      "status": "implemented | tracked-follow-up | gate-added | eval-added | blocked-with-reason",
      "blocked_reason": ""
    }
  ]
}
```
```

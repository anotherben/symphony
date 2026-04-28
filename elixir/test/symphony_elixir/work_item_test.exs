defmodule SymphonyElixir.WorkItemTest do
  use SymphonyElixir.TestSupport

  alias SymphonyElixir.WorkItem

  test "work item exposes the source-neutral orchestration shape" do
    item = %WorkItem{
      id: "vault-item-1",
      identifier: "BUG-123",
      title: "Invoice PDF fails to attach",
      description: "PDF processor cannot resolve product rows.",
      priority: 2,
      state: "open",
      branch_name: "fix/bug-123",
      url: "obsidian://open?path=BUG-123.md",
      assignee_id: "codex",
      labels: ["bug", "invoice"],
      blocked_by: ["BUG-100"],
      assigned_to_worker: true
    }

    assert item.id == "vault-item-1"
    assert item.identifier == "BUG-123"
    assert item.title == "Invoice PDF fails to attach"
    assert item.assigned_to_worker
  end

  test "work item preserves issue helper behavior" do
    item = %WorkItem{identifier: "BUG-123", labels: ["bug"], blocked_by: ["BUG-100"]}

    assert WorkItem.label_names(item) == ["bug"]
    assert WorkItem.blocked?(item)
    assert WorkItem.branch_name(item) == "BUG-123"
    refute WorkItem.blocked?(%WorkItem{blocked_by: []})
  end
end

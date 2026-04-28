defmodule SymphonyElixir.Vault.BugTest do
  use SymphonyElixir.TestSupport

  alias SymphonyElixir.Vault.Bug
  alias SymphonyElixir.WorkItem

  test "vault bug maps indexed items to work items" do
    vault_item = %{
      "id" => "vault-1",
      "path" => "01-Bugs/BUG-123.md",
      "title" => "Invoice PDF fails to attach",
      "status" => "open",
      "body_excerpt" => "Processor cannot resolve product rows.",
      "branch" => "fix/bug-123",
      "owner_instance" => nil,
      "blocked_by" => ["BUG-100"],
      "tags" => ["invoice", "bug"],
      "created" => "2026-04-28T00:00:00Z",
      "updated" => "2026-04-28T01:00:00Z"
    }

    bug = Bug.from_vault_item(vault_item)
    item = Bug.to_work_item(bug)

    assert %WorkItem{} = item
    assert item.id == "vault-1"
    assert item.identifier == "BUG-123"
    assert item.title == "Invoice PDF fails to attach"
    assert item.description == "Processor cannot resolve product rows."
    assert item.state == "open"
    assert item.branch_name == "fix/bug-123"
    assert item.labels == ["invoice", "bug"]
    assert item.blocked_by == ["BUG-100"]
    assert item.assigned_to_worker
    assert %DateTime{} = item.created_at
    assert %DateTime{} = item.updated_at
  end

  test "vault bug uses deterministic fallbacks for sparse items" do
    item =
      %{"path" => "01-Bugs/Missing Title.md"}
      |> Bug.from_vault_item()
      |> Bug.to_work_item()

    assert item.id == "01-Bugs/Missing Title.md"
    assert item.identifier == "Missing Title"
    assert item.title == "Missing Title"
    assert item.description == ""
    assert item.state == "open"
    assert item.labels == []
    assert item.blocked_by == []
  end

  test "vault bug treats indexed null markers as absent values" do
    item =
      %{
        "path" => "01-Bugs/BUG-NULL.md",
        "owner_instance" => "null",
        "owner_family" => "n/a",
        "branch" => "n/a",
        "blocked_by" => ["null", "BUG-100"],
        "tags" => "smoke,null"
      }
      |> Bug.from_vault_item()
      |> Bug.to_work_item()

    assert item.assignee_id == nil
    assert item.branch_name == nil
    assert item.blocked_by == ["BUG-100"]
    assert item.labels == ["smoke"]
  end

  test "vault bug reads metadata returned by get_vault_item" do
    item =
      %{
        "path" => "01-Bugs/BUG-META.md",
        "metadata" => %{
          "id" => "bug_meta",
          "status" => "symphony-smoke",
          "title" => "Metadata bug",
          "owner_instance" => "null",
          "tags" => ["vault"]
        },
        "content" => "# Metadata bug\n\nBody text."
      }
      |> Bug.from_vault_item()
      |> Bug.to_work_item()

    assert item.id == "bug_meta"
    assert item.identifier == "BUG-META"
    assert item.title == "Metadata bug"
    assert item.state == "symphony-smoke"
    assert item.description =~ "Body text."
    assert item.assignee_id == nil
    assert item.labels == ["vault"]
  end
end

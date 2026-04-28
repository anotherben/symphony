defmodule SymphonyElixir.Vault.AdapterTest do
  use SymphonyElixir.TestSupport

  alias SymphonyElixir.Tracker
  alias SymphonyElixir.Vault.Adapter
  alias SymphonyElixir.WorkItem

  setup do
    previous_client = Application.get_env(:symphony_elixir, :vault_client_module)
    Application.put_env(:symphony_elixir, :vault_client_module, __MODULE__.FakeVaultClient)

    on_exit(fn ->
      if previous_client do
        Application.put_env(:symphony_elixir, :vault_client_module, previous_client)
      else
        Application.delete_env(:symphony_elixir, :vault_client_module)
      end
    end)

    :ok
  end

  test "fetch candidates filters foreign claims" do
    write_workflow_file!(
      Workflow.workflow_file_path(),
      tracker_kind: "vault",
      tracker_project: "helpdesk",
      tracker_folder: "01-Bugs",
      tracker_type: "bug",
      tracker_owner_family: "symphony",
      tracker_owner_instance: "runner-1",
      tracker_active_states: ["open"]
    )

    assert {:ok, [%WorkItem{} = item]} = Adapter.fetch_candidate_issues()
    assert item.id == "bug_123"
    assert item.identifier == "BUG-123"

    assert_received {:vault_list, %{project: "helpdesk", folder: "01-Bugs", type: "bug", status: "open"}}
  end

  test "claim heartbeat and complete call vault operations" do
    write_workflow_file!(
      Workflow.workflow_file_path(),
      tracker_kind: "vault",
      tracker_owner_family: "symphony",
      tracker_owner_instance: "runner-1"
    )

    item = %WorkItem{id: "bug_123", identifier: "BUG-123", branch_name: "fix/bug-123"}

    assert :ok = Adapter.claim_issue(item, workspace_path: "/tmp/symphony/BUG-123")
    assert :ok = Adapter.heartbeat_issue(item)
    assert :ok = Adapter.complete_issue(item, "done")

    assert_received {:vault_claim, %{item_id: "bug_123", owner_instance: "runner-1"}}
    assert_received {:vault_heartbeat, %{item_id: "bug_123", owner_instance: "runner-1"}}
    assert_received {:vault_complete, %{item_id: "bug_123"}}
  end

  test "vault tracker kind is supported" do
    write_workflow_file!(
      Workflow.workflow_file_path(),
      tracker_kind: "vault",
      tracker_owner_family: "symphony",
      tracker_owner_instance: "runner-1"
    )

    assert Config.settings!().tracker.kind == "vault"
    assert Tracker.adapter() == Adapter
  end

  test "vault tracker requires a non-empty owner instance" do
    write_workflow_file!(
      Workflow.workflow_file_path(),
      tracker_kind: "vault",
      tracker_owner_family: "symphony",
      tracker_owner_instance: " "
    )

    assert {:error, :missing_vault_owner_instance} = Config.validate!()
  end

  defmodule FakeVaultClient do
    def list_vault(args) do
      send(self(), {:vault_list, args})

      {:ok,
       [
         %{
           "id" => "bug_123",
           "path" => "01-Bugs/BUG-123.md",
           "title" => "Claimable bug",
           "status" => "open",
           "owner_instance" => "null"
         },
         %{
           "path" => "01-Bugs/BUG-999.md",
           "title" => "Foreign owned bug",
           "status" => "open",
           "owner_instance" => "someone-else"
         }
       ]}
    end

    def claim_item(args) do
      send(self(), {:vault_claim, args})
      :ok
    end

    def heartbeat_item(args) do
      send(self(), {:vault_heartbeat, args})
      :ok
    end

    def complete_item(args) do
      send(self(), {:vault_complete, args})
      :ok
    end
  end
end

defmodule SymphonyElixir.Vault.Adapter do
  @moduledoc """
  Vault-backed tracker adapter for bug notes.
  """

  @behaviour SymphonyElixir.Tracker

  alias SymphonyElixir.{Config, WorkItem}
  alias SymphonyElixir.Vault.{Bug, Client}

  @spec fetch_candidate_issues() :: {:ok, [WorkItem.t()]} | {:error, term()}
  def fetch_candidate_issues do
    fetch_issues_by_states(Config.settings!().tracker.active_states)
  end

  @spec fetch_issues_by_states([String.t()]) :: {:ok, [WorkItem.t()]} | {:error, term()}
  def fetch_issues_by_states(states) when is_list(states) do
    states
    |> Enum.map(&fetch_issues_for_state/1)
    |> Enum.reduce_while({:ok, []}, fn
      {:ok, items}, {:ok, acc} -> {:cont, {:ok, acc ++ items}}
      {:error, reason}, _acc -> {:halt, {:error, reason}}
    end)
  end

  @spec fetch_issue_states_by_ids([String.t()]) :: {:ok, [WorkItem.t()]} | {:error, term()}
  def fetch_issue_states_by_ids(issue_ids) when is_list(issue_ids) do
    issue_ids
    |> Enum.map(&fetch_issue_by_id/1)
    |> Enum.reduce_while({:ok, []}, fn
      {:ok, item}, {:ok, acc} -> {:cont, {:ok, [item | acc]}}
      {:error, reason}, _acc -> {:halt, {:error, reason}}
    end)
    |> case do
      {:ok, items} -> {:ok, Enum.reverse(items)}
      error -> error
    end
  end

  @spec create_comment(String.t(), String.t()) :: :ok | {:error, term()}
  def create_comment(_issue_id, _body), do: {:error, :vault_comments_unsupported}

  @spec update_issue_state(String.t(), String.t()) :: :ok | {:error, term()}
  def update_issue_state(issue_id, state_name) do
    tracker = Config.settings!().tracker
    client_module().complete_item(%{item_id: issue_id, owner_instance: tracker.owner_instance, note: "Symphony requested state #{state_name}"})
  end

  @spec claim_issue(WorkItem.t(), keyword()) :: :ok | {:error, term()}
  def claim_issue(%WorkItem{} = item, opts \\ []) do
    client_module().claim_item(claim_args(item, opts))
  end

  @spec heartbeat_issue(WorkItem.t()) :: :ok | {:error, term()}
  def heartbeat_issue(%WorkItem{} = item) do
    tracker = Config.settings!().tracker
    client_module().heartbeat_item(%{item_id: item.id, owner_instance: tracker.owner_instance})
  end

  @spec complete_issue(WorkItem.t(), String.t()) :: :ok | {:error, term()}
  def complete_issue(%WorkItem{} = item, status) when is_binary(status) do
    tracker = Config.settings!().tracker
    client_module().complete_item(%{item_id: item.id, owner_instance: tracker.owner_instance, note: "Symphony completed with state #{status}"})
  end

  defp fetch_issues_for_state(state) do
    args =
      Config.settings!().tracker
      |> list_args()
      |> Map.put(:status, state)

    with {:ok, items} <- client_module().list_vault(args) do
      {:ok,
       items
       |> Enum.map(&Bug.from_vault_item/1)
       |> Enum.filter(&claimable?/1)
       |> Enum.map(&Bug.to_work_item/1)}
    end
  end

  defp fetch_issue_by_id(issue_id) when is_binary(issue_id) do
    case client_module().list_vault(%{item_id: issue_id, limit: 1}) do
      {:ok, [item | _]} ->
        {:ok, item |> Bug.from_vault_item() |> Bug.to_work_item()}

      {:ok, []} ->
        with {:ok, item} <- client_module().get_vault_item(%{path: issue_id}) do
          {:ok, item |> Bug.from_vault_item() |> Bug.to_work_item()}
        end

      {:error, reason} ->
        {:error, reason}
    end
  end

  defp list_args(tracker) do
    %{}
    |> maybe_put(:project, tracker.project)
    |> maybe_put(:folder, tracker.folder)
    |> maybe_put(:type, tracker.type)
  end

  defp claim_args(%WorkItem{} = item, opts) do
    tracker = Config.settings!().tracker

    %{
      item_id: item.id,
      owner_family: tracker.owner_family,
      owner_instance: tracker.owner_instance,
      branch: WorkItem.branch_name(item),
      worktree_path: Keyword.get(opts, :workspace_path)
    }
    |> Enum.reject(fn {_key, value} -> is_nil(value) end)
    |> Map.new()
  end

  defp claimable?(%Bug{owner_instance: nil}), do: true
  defp claimable?(%Bug{owner_instance: ""}), do: true

  defp claimable?(%Bug{owner_instance: owner_instance}) do
    owner_instance == Config.settings!().tracker.owner_instance
  end

  defp client_module do
    Application.get_env(:symphony_elixir, :vault_client_module, Client)
  end

  defp maybe_put(map, _key, nil), do: map
  defp maybe_put(map, _key, ""), do: map
  defp maybe_put(map, key, value), do: Map.put(map, key, value)
end

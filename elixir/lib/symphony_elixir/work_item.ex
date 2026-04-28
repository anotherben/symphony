defmodule SymphonyElixir.WorkItem do
  @moduledoc """
  Source-neutral work item representation used by the orchestrator.
  """

  defstruct [
    :id,
    :identifier,
    :title,
    :description,
    :priority,
    :state,
    :branch_name,
    :url,
    :assignee_id,
    blocked_by: [],
    labels: [],
    assigned_to_worker: true,
    created_at: nil,
    updated_at: nil
  ]

  @type t :: %__MODULE__{
          id: String.t() | nil,
          identifier: String.t() | nil,
          title: String.t() | nil,
          description: String.t() | nil,
          priority: integer() | nil,
          state: String.t() | nil,
          branch_name: String.t() | nil,
          url: String.t() | nil,
          assignee_id: String.t() | nil,
          blocked_by: [String.t()],
          labels: [String.t()],
          assigned_to_worker: boolean(),
          created_at: DateTime.t() | nil,
          updated_at: DateTime.t() | nil
        }

  @spec label_names(t()) :: [String.t()]
  def label_names(%__MODULE__{labels: labels}) when is_list(labels), do: labels
  def label_names(%__MODULE__{}), do: []

  @spec blocked?(t()) :: boolean()
  def blocked?(%__MODULE__{blocked_by: blockers}) when is_list(blockers), do: blockers != []
  def blocked?(%__MODULE__{}), do: false

  @spec branch_name(t()) :: String.t() | nil
  def branch_name(%__MODULE__{branch_name: branch_name}) when is_binary(branch_name) and branch_name != "" do
    branch_name
  end

  def branch_name(%__MODULE__{identifier: identifier}) when is_binary(identifier) and identifier != "" do
    identifier
  end

  def branch_name(%__MODULE__{}), do: nil
end

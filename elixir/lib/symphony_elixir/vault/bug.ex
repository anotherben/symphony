defmodule SymphonyElixir.Vault.Bug do
  @moduledoc """
  Normalized Vault bug note representation.
  """

  alias SymphonyElixir.WorkItem

  defstruct [
    :id,
    :path,
    :identifier,
    :title,
    :description,
    :status,
    :branch,
    :owner_family,
    :owner_instance,
    :created,
    :updated,
    blocked_by: [],
    tags: [],
    raw: %{}
  ]

  @type t :: %__MODULE__{
          id: String.t() | nil,
          path: String.t() | nil,
          identifier: String.t() | nil,
          title: String.t() | nil,
          description: String.t(),
          status: String.t(),
          branch: String.t() | nil,
          owner_family: String.t() | nil,
          owner_instance: String.t() | nil,
          blocked_by: [String.t()],
          tags: [String.t()],
          created: DateTime.t() | nil,
          updated: DateTime.t() | nil,
          raw: map()
        }

  @spec from_vault_item(map()) :: t()
  def from_vault_item(item) when is_map(item) do
    item = merge_metadata(item)
    path = string_field(item, "path")
    identifier = first_present([string_field(item, "identifier"), identifier_from_path(path), string_field(item, "id")])

    %__MODULE__{
      id: string_field(item, "id"),
      path: path,
      identifier: identifier,
      title: first_present([string_field(item, "title"), identifier, path, "Vault bug"]),
      description:
        first_present([
          string_field(item, "body_excerpt"),
          string_field(item, "description"),
          string_field(item, "body"),
          string_field(item, "content")
        ]) || "",
      status: first_present([string_field(item, "status"), "open"]),
      branch: first_present([string_field(item, "branch"), string_field(item, "branch_name")]),
      owner_family: string_field(item, "owner_family"),
      owner_instance: string_field(item, "owner_instance"),
      blocked_by: string_list_field(item, "blocked_by"),
      tags: string_list_field(item, "tags") ++ string_list_field(item, "labels"),
      created: parse_datetime(first_present([string_field(item, "created"), string_field(item, "created_at")])),
      updated: parse_datetime(first_present([string_field(item, "updated"), string_field(item, "updated_at")])),
      raw: item
    }
  end

  @spec to_work_item(t()) :: WorkItem.t()
  def to_work_item(%__MODULE__{} = bug) do
    %WorkItem{
      id: bug.id || bug.path,
      identifier: bug.identifier,
      title: bug.title,
      description: bug.description || "",
      priority: priority_from_bug(bug),
      state: bug.status || "open",
      branch_name: bug.branch,
      url: obsidian_url(bug.path),
      assignee_id: bug.owner_instance,
      blocked_by: bug.blocked_by,
      labels: Enum.uniq(bug.tags),
      assigned_to_worker: true,
      created_at: bug.created,
      updated_at: bug.updated
    }
  end

  defp priority_from_bug(%__MODULE__{raw: raw}) do
    raw
    |> string_field("priority")
    |> parse_priority()
  end

  defp merge_metadata(item) do
    case Map.get(item, "metadata") || Map.get(item, :metadata) do
      metadata when is_map(metadata) -> Map.merge(metadata, item)
      _metadata -> item
    end
  end

  defp parse_priority(nil), do: nil

  defp parse_priority(value) when is_binary(value) do
    case Integer.parse(value) do
      {priority, ""} -> priority
      _ -> nil
    end
  end

  defp parse_priority(value) when is_integer(value), do: value
  defp parse_priority(_value), do: nil

  defp string_field(map, key) when is_map(map) and is_binary(key) do
    case Map.get(map, key) || Map.get(map, String.to_atom(key)) do
      value when is_binary(value) -> non_blank(value)
      value when is_integer(value) -> Integer.to_string(value)
      _ -> nil
    end
  end

  defp string_list_field(map, key) do
    case Map.get(map, key) || Map.get(map, String.to_atom(key)) do
      values when is_list(values) ->
        values
        |> Enum.map(&to_string/1)
        |> Enum.reject(&blank?/1)

      value when is_binary(value) ->
        value
        |> String.split(",", trim: true)
        |> Enum.map(&String.trim/1)
        |> Enum.reject(&blank?/1)

      _ ->
        []
    end
  end

  defp first_present(values) when is_list(values) do
    Enum.find_value(values, &non_blank/1)
  end

  defp identifier_from_path(path) when is_binary(path) do
    path
    |> Path.basename()
    |> Path.rootname()
    |> non_blank()
  end

  defp identifier_from_path(_path), do: nil

  defp parse_datetime(nil), do: nil

  defp parse_datetime(value) when is_binary(value) do
    case DateTime.from_iso8601(value) do
      {:ok, datetime, _offset} -> datetime
      _ -> nil
    end
  end

  defp obsidian_url(path) when is_binary(path) and path != "" do
    "obsidian://open?path=#{URI.encode(path)}"
  end

  defp obsidian_url(_path), do: nil

  defp non_blank(value) when is_binary(value) do
    value
    |> String.trim()
    |> case do
      "" -> nil
      trimmed -> if placeholder?(trimmed), do: nil, else: trimmed
    end
  end

  defp non_blank(_value), do: nil

  defp blank?(value) when is_binary(value), do: is_nil(non_blank(value))
  defp blank?(nil), do: true
  defp blank?(_value), do: false

  defp placeholder?(value) do
    value
    |> String.downcase()
    |> then(&(&1 in ["null", "n/a", "na", "none"]))
  end
end

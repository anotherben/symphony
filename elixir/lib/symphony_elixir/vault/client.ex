defmodule SymphonyElixir.Vault.Client do
  @moduledoc """
  Small JSON-RPC client for the local vault-index daemon.
  """

  alias SymphonyElixir.Config

  @default_socket "~/.vault-index/daemon.sock"
  @timeout_ms 5_000

  @spec list_vault(map()) :: {:ok, [map()]} | {:error, term()}
  def list_vault(args), do: tool_call("list_vault", args) |> normalize_list_response()

  @spec get_vault_item(map()) :: {:ok, map()} | {:error, term()}
  def get_vault_item(args), do: tool_call("get_vault_item", args)

  @spec claim_item(map()) :: :ok | {:error, term()}
  def claim_item(args), do: tool_call("claim_item", args) |> normalize_ok_response()

  @spec heartbeat_item(map()) :: :ok | {:error, term()}
  def heartbeat_item(args), do: tool_call("heartbeat_item", args) |> normalize_ok_response()

  @spec complete_item(map()) :: :ok | {:error, term()}
  def complete_item(args), do: tool_call("complete_item", args) |> normalize_ok_response()

  @spec release_item(map()) :: :ok | {:error, term()}
  def release_item(args), do: tool_call("release_item", args) |> normalize_ok_response()

  @spec tool_call(String.t(), map()) :: {:ok, term()} | {:error, term()}
  def tool_call(operation, args) when is_binary(operation) and is_map(args) do
    socket_path = vault_socket_path()

    request = %{
      "jsonrpc" => "2.0",
      "id" => System.unique_integer([:positive]),
      "method" => "toolCall",
      "params" => %{"name" => operation, "args" => args}
    }

    case :gen_tcp.connect({:local, socket_path}, 0, [:binary, active: false], @timeout_ms) do
      {:ok, socket} ->
        try do
          with :ok <- :gen_tcp.send(socket, Jason.encode!(request) <> "\n"),
               {:ok, line} <- recv_line(socket, ""),
               {:ok, response} <- Jason.decode(line) do
            decode_rpc_response(response)
          else
            {:error, reason} -> {:error, {:vault_rpc_failed, reason}}
            reason -> {:error, {:vault_rpc_failed, reason}}
          end
        after
          :gen_tcp.close(socket)
        end

      {:error, reason} ->
        {:error, {:vault_rpc_failed, reason}}
    end
  end

  defp recv_line(socket, acc) do
    case :gen_tcp.recv(socket, 0, @timeout_ms) do
      {:ok, chunk} ->
        data = acc <> chunk

        case String.split(data, "\n", parts: 2) do
          [line, _rest] -> {:ok, line}
          [_partial] -> recv_line(socket, data)
        end

      {:error, :closed} when acc != "" ->
        {:ok, acc}

      {:error, reason} ->
        {:error, reason}
    end
  end

  defp vault_socket_path do
    configured =
      try do
        Config.settings!().tracker.vault_socket
      rescue
        _ -> nil
      end

    (configured || System.get_env("VAULT_INDEX_DAEMON_SOCK") || @default_socket)
    |> Path.expand()
  end

  defp decode_rpc_response(%{"error" => error}), do: {:error, error}
  defp decode_rpc_response(%{"result" => result}), do: {:ok, decode_tool_result(result)}
  defp decode_rpc_response(response), do: {:ok, response}

  defp decode_tool_result(%{"content" => [%{"text" => text} | _]}) when is_binary(text) do
    case Jason.decode(text) do
      {:ok, decoded} -> decoded
      _ -> text
    end
  end

  defp decode_tool_result(result), do: result

  defp normalize_list_response({:ok, values}) when is_list(values), do: {:ok, values}
  defp normalize_list_response({:ok, %{"items" => values}}) when is_list(values), do: {:ok, values}
  defp normalize_list_response({:ok, %{"results" => values}}) when is_list(values), do: {:ok, values}
  defp normalize_list_response({:ok, %{"data" => values}}) when is_list(values), do: {:ok, values}
  defp normalize_list_response({:ok, other}), do: {:error, {:unexpected_vault_list_response, other}}
  defp normalize_list_response({:error, reason}), do: {:error, reason}

  defp normalize_ok_response({:ok, _response}), do: :ok
  defp normalize_ok_response(:ok), do: :ok
  defp normalize_ok_response({:error, reason}), do: {:error, reason}
end

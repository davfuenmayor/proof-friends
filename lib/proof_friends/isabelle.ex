defmodule ProofFriends.Isabelle do
  alias IsabelleClient, as: Client
  alias IsabelleClient.{Result, Task}

  @timeout 120_000

  def endpoint, do: ProofFriends.endpoint("ISABELLE_URL", "ISABELLE_PASSWORD")

  def status do
    case with_client(&Client.help/1) do
      {:ok, _commands} -> :ready
      {:error, reason} -> {:error, elem(failure(reason), 2)}
    end
  end

  def check(file, source) do
    case with_client(&check_in_session(&1, file, source)) do
      {:error, reason} -> failure(reason)
      report -> report
    end
  end

  defp check_in_session(client, file, source) do
    with {:ok, session, _} <- Client.start_session(client, [session: "HOL"], @timeout) do
      try do
        with {:ok, path} <- Client.write_file(session, file, source) do
          case Client.check_file(session, path, [], @timeout) do
            {_, %Task{} = task} -> report(task, source)
            {:error, _} = error -> error
          end
        end
      after
        Client.stop_session(session, 30_000)
      end
    end
  end

  defp report(%Task{result: result} = task, source) do
    diagnostics = (Map.get(result, "errors", []) ++ Result.diagnostics(task)) |> Enum.uniq()

    diagnostics =
      Enum.filter(diagnostics, &(&1["kind"] in ["error", "warning"] or is_nil(&1["kind"])))

    cond do
      result["ok"] != true ->
        {:rejected, diagnostics, result["message"]}

      Regex.match?(~r/\bsorry\b/u, source) ->
        {:incomplete, diagnostics, "The theory contains ‘sorry’. Review for admitted proofs."}

      true ->
        {:accepted, diagnostics, result["message"]}
    end
  end

  defp with_client(fun) do
    with {:ok, url, password} <- endpoint(),
         {:ok, client} <-
           ProofFriends.ready(fn -> Client.connect(password, url: url, timeout: 15_000) end) do
      try do
        fun.(client)
      after
        Client.close(client)
      end
    end
  end

  defp failure({:authentication_failed, _}),
    do: {:authentication_failed, [], "Isabelle login failed. Check the current server password."}

  defp failure(:timeout), do: {:timed_out, [], "Isabelle timed out"}
  defp failure(reason) when is_binary(reason), do: {:infrastructure_error, [], reason}

  defp failure(%Task{result: result}),
    do: {:infrastructure_error, [], result["message"] || "Isabelle could not start HOL"}

  defp failure(reason),
    do: {:infrastructure_error, [], "Isabelle request failed: #{inspect(reason)}"}
end

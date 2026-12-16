defmodule ProofFriends.Lean do
  @timeout_seconds 180

  def endpoint, do: ProofFriends.endpoint("LEAN_URL", "LEAN_API_KEY")

  def status do
    case request(:get, "/health") do
      {:ok, %{"status" => "ok"}} -> :ready
      {:ok, _} -> {:error, "Unexpected Kimina health response"}
      {:error, :timeout} -> {:error, "Kimina health request timed out"}
      {:error, {:authentication_failed, _}} -> {:error, "Kimina rejected access"}
      {:error, reason} -> {:error, reason}
    end
  end

  def check(file, source) do
    payload = %{
      snippets: [%{id: file, code: source}],
      timeout: @timeout_seconds
    }

    with :ready <- ProofFriends.ready(&status/0),
         {:ok, %{"results" => [%{"id" => ^file} = result]}} <-
           request(:post, "/api/check", JSON.encode!(payload)) do
      report(result)
    else
      {:ok, _} ->
        {:infrastructure_error, [], "Unexpected Kimina response"}

      {:error, {:authentication_failed, _}} ->
        {:authentication_failed, [], "Kimina rejected the worker API key"}

      {:error, :timeout} ->
        {:timed_out, [], "Kimina request timed out. The result is unknown."}

      {:error, reason} ->
        {:infrastructure_error, [], reason}
    end
  end

  defp report(%{"error" => error}) when is_binary(error) do
    outcome = if String.contains?(error, "timed out"), do: :timed_out, else: :crashed
    {outcome, [], error}
  end

  defp report(%{"response" => %{"message" => message}}), do: {:crashed, [], message}

  # Kimina omits empty diagnostics for successful checks.
  defp report(%{"response" => %{"env" => env} = response}) when is_number(env) do
    verdict(Map.get(response, "messages", []), Map.get(response, "sorries", []))
  end

  defp report(_), do: {:infrastructure_error, [], "Kimina returned no Lean result"}

  defp verdict(diagnostics, sorries) when is_list(diagnostics) and is_list(sorries) do
    outcome =
      cond do
        Enum.any?(diagnostics, &(&1["severity"] == "error")) ->
          :rejected

        sorries != [] ->
          :incomplete

        Enum.any?(diagnostics, &String.contains?(&1["data"] || "", "declaration uses 'sorry'")) ->
          :incomplete

        true ->
          :accepted
      end

    {outcome, diagnostics, if(outcome == :incomplete, do: "Lean reported a proof hole")}
  end

  defp verdict(_, _), do: {:infrastructure_error, [], "Invalid Kimina diagnostics"}

  defp request(method, route, body \\ nil) do
    with {:ok, url, key} <- endpoint() do
      address = String.to_charlist(String.trim_trailing(url, "/") <> route)
      headers = [{~c"authorization", String.to_charlist("Bearer " <> key)}]

      request =
        if body, do: {address, headers, ~c"application/json", body}, else: {address, headers}

      timeout = if method == :get, do: 10_000, else: 2 * @timeout_seconds * 1000 + 10_000

      opts = [
        ssl: :httpc.ssl_verify_host_options(true),
        autoredirect: false,
        connect_timeout: 10_000,
        timeout: timeout
      ]

      case :httpc.request(method, request, opts, body_format: :binary) do
        {:ok, {{_, 200, _}, _, json}} ->
          case JSON.decode(json) do
            {:ok, value} -> {:ok, value}
            {:error, _} -> {:error, "Kimina returned invalid JSON"}
          end

        {:ok, {{_, code, _}, _, _}} when code in [401, 403] ->
          {:error, {:authentication_failed, code}}

        {:ok, {{_, code, _}, _, _}} ->
          {:error, "Kimina returned HTTP #{code}"}

        {:error, :timeout} ->
          {:error, :timeout}

        {:error, reason} ->
          {:error, "Kimina request failed: #{inspect(reason)}"}
      end
    end
  end
end

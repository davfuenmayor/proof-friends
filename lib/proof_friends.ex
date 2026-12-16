defmodule ProofFriends do
  @moduledoc "Check a single file on a configured BYOM worker and retain the submitted revision."

  alias ProofFriends.{Isabelle, Lean}
  @engines %{lean: Lean, isabelle: Isabelle}

  def status(probe? \\ false) do
    Map.new(@engines, fn {engine, worker} ->
      state =
        case worker.endpoint() do
          {:ok, _, _} when probe? -> worker.status()
          {:ok, _, _} -> :configured
          :missing -> :not_configured
          :partial -> {:error, "Incomplete #{engine} credentials"}
        end

      {engine, state}
    end)
  end

  def endpoint(url_var, key_var) do
    case {System.get_env(url_var, ""), System.get_env(key_var, "")} do
      {"", ""} -> :missing
      {"", _} -> :partial
      {_, ""} -> :partial
      {url, key} -> {:ok, url, key}
    end
  end

  # Only retry a connection or health check. A submitted proof may already be running.
  def ready(open, retries \\ 5) do
    case open.() do
      {:error, {:authentication_failed, _}} = error ->
        error

      {:error, _} when retries > 0 ->
        Process.sleep(2_000)
        ready(open, retries - 1)

      result ->
        result
    end
  end

  def check(engine, path) do
    worker = Map.fetch!(@engines, engine)
    started = System.monotonic_time(:millisecond)

    with {:ok, _, _} <- worker.endpoint(),
         {:ok, source} <- File.read(path),
         true <- String.valid?(source) do
      digest = :crypto.hash(:sha256, source) |> Base.encode16(case: :lower)
      {outcome, diagnostics, detail} = worker.check(Path.basename(path), source)

      report = %{
        engine: engine,
        file: path,
        execution: :remote,
        source_sha256: digest,
        destination: System.get_env(String.upcase(to_string(engine)) <> "_DESTINATION"),
        provider: System.get_env(String.upcase(to_string(engine)) <> "_PROVIDER"),
        worker_release: System.get_env(String.upcase(to_string(engine)) <> "_RELEASE"),
        outcome: outcome,
        diagnostics: diagnostics,
        detail: detail,
        elapsed_ms: System.monotonic_time(:millisecond) - started
      }

      archive(report, source)
    else
      :missing -> error(engine, path, :not_configured, "No #{engine} worker is configured")
      :partial -> error(engine, path, :not_configured, "Incomplete #{engine} credentials")
      false -> error(engine, path, :input_error, "Expected UTF-8 source text")
      {:error, reason} -> error(engine, path, :input_error, to_string(:file.format_error(reason)))
    end
  end

  defp error(engine, path, outcome, detail),
    do: %{engine: engine, file: path, outcome: outcome, diagnostics: [], detail: detail}

  # The editor may have changed the file while the worker was checking it.
  defp archive(report, source) do
    directory = Path.join(Path.dirname(report.file), ".pf/checks")
    path = Path.join(directory, "#{System.system_time(:nanosecond)}-#{report.source_sha256}.json")
    record = Map.put(report, :source, source)

    with :ok <- File.mkdir_p(directory),
         :ok <- File.write(path, JSON.encode!(record), [:exclusive]) do
      Map.put(report, :record, path)
    else
      {:error, reason} -> Map.put(report, :save_error, to_string(:file.format_error(reason)))
    end
  end
end

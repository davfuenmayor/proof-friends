defmodule ProofFriends.CLI do
  def main(["_chat_key"]) do
    case ProofFriends.ChatKey.install(IO.read(:stdio, :eof)) do
      :ok ->
        :ok

      {:error, message} ->
        IO.puts(:stderr, message)
        System.halt(1)
    end
  end

  def main(args) do
    {flags, args} = Enum.split_with(args, &(&1 == "--json"))

    exit_code =
      case ProofFriends.Connections.select(args) do
        {:ok, ["overview"], entries} ->
          overview(entries, flags != [])

        {:ok, args, _} ->
          run(args, flags != [])

        {:error, reason} ->
          IO.puts(:stderr, reason)
          2
      end

    if exit_code != 0, do: System.halt(exit_code)
  end

  defp run(args, json?) do
    case args do
      ["status"] -> status(json?, false)
      ["status", "--probe"] -> status(json?, true)
      ["lean", "check", file] -> check(:lean, ".lean", file, json?)
      ["isabelle", "check", file] -> check(:isabelle, ".thy", file, json?)
      ["--help"] -> usage(:stdio, 0)
      [] -> usage(:stdio, 0)
      _ -> usage(:stderr, 2)
    end
  end

  defp check(engine, extension, file, json?) do
    if Path.extname(file) == extension do
      check(engine, file, json?)
    else
      IO.puts(:stderr, "Expected a #{extension} source file")
      2
    end
  end

  defp check(engine, file, json?) do
    report = ProofFriends.check(engine, file)

    if json? do
      IO.puts(JSON.encode!(report))
    else
      IO.puts("#{report.file}: #{report.outcome}")
      Enum.each(report.diagnostics, &print_diagnostic(file, &1))
      if report.detail, do: IO.puts(report.detail)
      if report[:record], do: IO.puts("Saved #{report.record}")
    end

    if report[:save_error], do: IO.puts(:stderr, "Could not save check: #{report.save_error}")

    case report.outcome do
      :accepted -> 0
      outcome when outcome in [:rejected, :incomplete] -> 1
      _ -> 2
    end
  end

  defp print_diagnostic(file, diagnostic) do
    pos = diagnostic["pos"] || %{}
    location = [file, pos["line"], pos["column"]] |> Enum.reject(&is_nil/1) |> Enum.join(":")
    severity = diagnostic["severity"] || diagnostic["kind"] || "error"
    message = diagnostic["data"] || diagnostic["message"]
    IO.puts("#{location}: #{severity}: #{message}")
  end

  # Only disclose known labels. Opening chat must never wake a worker.
  defp overview(entries, json?) do
    rows =
      Map.new(ProofFriends.status(), fn {engine, state} ->
        {engine, ProofFriends.Connections.overview(engine, state, entries)}
      end)

    local = ProofFriends.Local.paths()

    if json? do
      IO.puts(JSON.encode!(Map.put(rows, :local, local)))
    else
      for {tool, paths} <- local, do: IO.puts("Local #{tool}: #{Enum.join(paths, ", ")}")

      for {engine, row} <- rows do
        IO.puts("Remote #{engine}: #{row.connection}")
      end
    end

    0
  end

  defp status(json?, probe?) do
    status = ProofFriends.status(probe?)

    rows =
      Map.new(status, fn
        {engine, {:error, reason}} -> {engine, to_string(reason)}
        {engine, state} -> {engine, state}
      end)

    if json? do
      IO.puts(JSON.encode!(rows))
    else
      Enum.each(rows, fn {engine, state} -> IO.puts("#{engine}: #{state}") end)
    end

    if Enum.any?(status, fn {_, state} -> match?({:error, _}, state) end), do: 2, else: 0
  end

  defp usage(device, exit_code) do
    IO.puts(device, """
    Usage:
      pf-guest overview [--json]
      pf-guest status [--probe] [--json]
      pf-guest [--via NAME] lean check FILE.lean [--json]
      pf-guest [--via NAME] isabelle check FILE.thy [--json]
    """)

    exit_code
  end
end

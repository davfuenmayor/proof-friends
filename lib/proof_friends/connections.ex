defmodule ProofFriends.Connections do
  @moduledoc "Choose a BYOM endpoint for this invocation without changing the saved selection."

  defp config(name) do
    root = System.get_env("XDG_CONFIG_HOME") || Path.expand("~/.config")
    Path.join([root, "proof-friends", name])
  end

  def select(args) do
    path = System.get_env("PF_DESTINATIONS") || config("destinations.json")

    case File.read(path) do
      {:ok, data} ->
        with {:ok, entries} when is_list(entries) <- JSON.decode(data),
             true <- Enum.all?(entries, &valid?/1) do
          select(args, entries)
        else
          _ -> {:error, "Invalid destination list. Ask the host to refresh it."}
        end

      {:error, :enoent} ->
        select(args, [])

      {:error, _} ->
        {:error, "Cannot read proof destinations."}
    end
  end

  defp valid?(%{"engine" => engine, "name" => name, "url" => url, "secret" => secret}) do
    engine in ["lean", "isabelle"] and
      Enum.all?([name, url, secret], &(is_binary(&1) and &1 != ""))
  end

  defp valid?(_), do: false

  defp select(["--via", name, engine, "check" | _] = args, entries)
       when engine in ["lean", "isabelle"] do
    case Enum.find(entries, &(&1["engine"] == engine and &1["name"] == name)) do
      nil ->
        {:error, "Unknown destination for #{engine}. Run pf-guest overview."}

      entry ->
        set(engine, entry)
        {:ok, Enum.drop(args, 2), entries}
    end
  end

  defp select(args, entries) do
    for engine <- ["lean", "isabelle"] do
      if entry = Enum.find(entries, &(&1["engine"] == engine)), do: set(engine, entry)
    end

    {:ok, args, entries}
  end

  defp set(engine, entry) do
    prefix = String.upcase(engine) <> "_"
    key = if engine == "lean", do: "API_KEY", else: "PASSWORD"

    for {suffix, field} <- [
          {"URL", "url"},
          {key, "secret"},
          {"PROVIDER", "provider"},
          {"RELEASE", "release"},
          {"DESTINATION", "name"}
        ] do
      if is_binary(entry[field]),
        do: System.put_env(prefix <> suffix, entry[field]),
        else: System.delete_env(prefix <> suffix)
    end
  end

  def overview(engine, state, entries) do
    names =
      for %{"engine" => e, "name" => name} <- entries, e == to_string(engine), do: name

    provider = System.get_env(String.upcase(to_string(engine)) <> "_PROVIDER")

    connection =
      cond do
        state == :not_configured -> "no connection configured"
        state != :configured -> "incomplete connection settings"
        names != [] -> "configured on " <> Enum.join(names, ", ")
        provider in ["fly", "hetzner", "hpc"] -> "configured (#{provider})"
        true -> "configured"
      end

    versions =
      for %{"engine" => e, "name" => name, "version" => version} <- entries,
          e == to_string(engine) and is_binary(version) and version != "",
          into: %{},
          do: {name, version}

    %{connection: connection, destinations: names, versions: versions}
  end
end

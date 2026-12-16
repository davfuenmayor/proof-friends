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
          _ -> {:error, "Invalid destination list. Ask the provisioner to refresh it."}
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
        {:error, "Unknown destination for #{engine}. Run pf overview."}

      entry ->
        set(engine, entry)
        {:ok, Enum.drop(args, 2), entries}
    end
  end

  defp select(args, entries) do
    for engine <- ["lean", "isabelle"] do
      path = config(engine <> ".json")

      if File.exists?(path) do
        # A queued or disconnected personal worker must never fall back to another destination.
        entry =
          with {:ok, data} <- File.read(path), {:ok, row} when is_map(row) <- JSON.decode(data) do
            %{
              "url" => row["url"],
              "secret" => row[if(engine == "lean", do: "api_key", else: "password")]
            }
          else
            _ -> %{}
          end

        set(engine, entry)
      else
        if entry = Enum.find(entries, &(&1["engine"] == engine)), do: set(engine, entry)
      end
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
    personal = File.exists?(config("#{engine}.json"))

    names =
      for %{"engine" => e, "name" => name} <- entries, e == to_string(engine), do: name

    provider = System.get_env(String.upcase(to_string(engine)) <> "_PROVIDER")
    root = Path.expand("~/.local/lib/proof-friends/#{engine}-byom")

    clients =
      for p <- ~w(hpc hetzner fly), File.regular?("#{root}/providers/#{p}/lifecycle.sh"), do: p

    connection =
      cond do
        personal and state == :configured -> "personal connection configured"
        personal -> "personal connection pending or disconnected"
        state == :not_configured -> "no connection configured"
        state != :configured -> "incomplete provisioner settings"
        names != [] -> "provisioned on " <> Enum.join(names, ", ")
        provider in ["fly", "hetzner", "hpc"] -> "configured by provisioner (#{provider})"
        true -> "configured by provisioner"
      end

    %{connection: connection, destinations: names, personal_clients: clients}
  end
end

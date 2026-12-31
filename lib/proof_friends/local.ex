defmodule ProofFriends.Local do
  @moduledoc "Discover local tool paths without starting runtimes or downloading toolchains."

  def paths(home \\ System.user_home!()) do
    share = Path.join(home, ".local/share")
    data = Path.join(share, "proof-friends")
    config = Map.merge(settings(share, "User"), settings(share, "Machine"))
    elan = System.get_env("ELAN_HOME", Path.join(home, ".elan"))
    rocq = executable(config["vsrocq.path"]) || executable("vsrocqtop")
    agda = List.last(List.wrap(config["agdaMode.connection.paths"]))

    tools = %{
      isabelle: [
        under(config["isabelle.home"], "bin/isabelle"),
        "isabelle" | Path.wildcard("#{data}/Isabelle*/bin/isabelle")
      ],
      lean: ["lean", "#{elan}/bin/lean" | Path.wildcard("#{elan}/toolchains/*/bin/lean")],
      hol4: [
        under(config["hol4-mode.holdir"], "bin/Holmake"),
        under(System.get_env("HOLDIR"), "bin/Holmake"),
        "Holmake" | Path.wildcard("#{data}/hol-*/bin/Holmake")
      ],
      rocq: [
        rocq && Path.join(Path.dirname(rocq), "rocq"),
        "rocq",
        "coqc" | Path.wildcard("#{data}/opam/*/bin/rocq")
      ],
      agda: [
        if(is_binary(agda) and Path.basename(agda) != "als", do: agda),
        "agda" | Path.wildcard("#{data}/agda-*")
      ],
      sage: [
        "sage",
        under(config["sagemath-for-vscode.sage.condaEnvPath"], "bin/sage"),
        "#{data}/sage/bin/sage"
      ],
      julia: [
        config["julia.executablePath"],
        "julia",
        "#{home}/.local/bin/julia" | Path.wildcard("#{data}/julia-*/bin/julia")
      ],
      python: ["python3"],
      elixir: ["elixir"]
    }

    projects =
      [config["julia.environmentPath"], "#{data}/oscar", File.cwd!()]
      |> Enum.filter(&oscar?/1)
      |> Enum.uniq()

    tools
    |> Map.new(fn {tool, candidates} ->
      {tool, candidates |> Enum.map(&executable/1) |> Enum.reject(&is_nil/1) |> Enum.uniq()}
    end)
    |> Map.put(:oscar_projects, projects)
    |> Map.reject(fn {_, paths} -> paths == [] end)
  end

  defp settings(share, scope) do
    file = Path.join([share, "code-server", scope, "settings.json"])

    with {:ok, body} <- File.read(file),
         {:ok, map} when is_map(map) <- JSON.decode(body) do
      map
    else
      {:error, :enoent} ->
        %{}

      _ ->
        IO.warn("Check #{file} manually. Local tool discovery may be incomplete.", [])
        %{}
    end
  end

  defp under("/" <> _ = root, child), do: Path.join(root, child)
  defp under(_, _), do: nil

  defp executable(name) when is_binary(name) and name != "", do: System.find_executable(name)
  defp executable(_), do: nil

  defp oscar?(root) do
    with path when is_binary(path) <- under(root, "Project.toml"),
         {:ok, text} <- File.read(path) do
      Regex.match?(~r/^\s*Oscar\s*=/m, text)
    else
      _ -> false
    end
  end
end

defmodule ProofFriends.CheckTest do
  use ExUnit.Case, async: false

  alias ProofFriends.Connections

  @keys ~w(XDG_CONFIG_HOME PF_DESTINATIONS LEAN_URL LEAN_API_KEY LEAN_RELEASE LEAN_DESTINATION
           LEAN_PROVIDER ISABELLE_URL ISABELLE_PASSWORD ISABELLE_PROVIDER ISABELLE_RELEASE ISABELLE_DESTINATION)
  @moduletag :tmp_dir

  setup %{tmp_dir: dir} do
    saved = Map.take(System.get_env(), @keys)
    Enum.each(@keys, &System.delete_env/1)

    on_exit(fn ->
      Enum.each(@keys, &System.delete_env/1)
      System.put_env(saved)
    end)

    System.put_env("XDG_CONFIG_HOME", dir)
    file = Path.join(dir, "Example.lean")
    File.write!(file, "example : True := by trivial")
    %{path: file}
  end

  test "an environment connection does not assume the host configured it" do
    System.put_env("LEAN_PROVIDER", "hpc")
    assert Connections.overview(:lean, :configured, []).connection == "configured (hpc)"

    assert Connections.overview(:lean, :incomplete, []).connection ==
             "incomplete connection settings"
  end

  test "a named space destination applies to one check", %{tmp_dir: dir} do
    config = Path.join(dir, "proof-friends")
    File.mkdir_p!(config)

    rows =
      for label <- ["Fly", "HPC@FAU"] do
        %{name: label, engine: "lean", url: "https://worker.invalid", secret: "private"}
      end

    rows = List.update_at(rows, 0, &Map.put(&1, :version, "4.26.0"))
    File.write!(Path.join(config, "destinations.json"), JSON.encode!(rows))
    assert {:ok, _, entries} = Connections.select(["overview"])
    assert System.get_env("LEAN_DESTINATION") == "Fly"
    overview = Connections.overview(:lean, ProofFriends.status().lean, entries)
    assert overview.versions == %{"Fly" => "4.26.0"}
    assert overview.destinations == ["Fly", "HPC@FAU"]
    refute JSON.encode!(overview) =~ ~r/private|worker.invalid/

    args = ["lean", "check", "Example.lean"]
    assert {:ok, ^args, _} = Connections.select(["--via", "HPC@FAU" | args])
    assert System.get_env("LEAN_DESTINATION") == "HPC@FAU"
    assert {:error, _} = Connections.select(["--via", "unknown" | args])
    Connections.select(args)
    assert System.get_env("LEAN_DESTINATION") == "Fly"
  end

  test "invalid destination data never appears in errors", %{path: path} do
    System.put_env("PF_DESTINATIONS", path)

    for data <- ["private", ~s([{"name":"private"}])] do
      File.write!(path, data)
      assert {:error, message} = Connections.select(["overview"])
      refute message =~ "private"
    end
  end

  test "inventory is passive and engines are independently optional", %{path: path} do
    assert ProofFriends.check(:lean, path).outcome == :not_configured
    System.put_env("LEAN_URL", "http://127.0.0.1:1")
    assert {:error, _} = ProofFriends.status().lean
    System.put_env("LEAN_API_KEY", "unused")
    assert ProofFriends.status() == %{lean: :configured, isabelle: :not_configured}
    assert ProofFriends.check(:lean, path <> "missing").outcome == :input_error
  end

  test "a concurrent edit cannot change the submitted proof or saved record", %{path: path} do
    source = File.read!(path)

    serve(fn request ->
      assert request =~ source
      File.write!(path, "-- edited")
      {200, result(%{env: 0})}
    end)

    report = ProofFriends.check(:lean, path)
    assert report.outcome == :accepted
    assert report.execution == :remote
    record = File.read!(report.record) |> JSON.decode!()
    assert record["source"] == source
    assert record["source_sha256"] == Base.encode16(:crypto.hash(:sha256, source), case: :lower)
    assert record["worker_release"] == "slim"
    refute File.read!(report.record) =~ "worker-secret"
  end

  test "malformed replies, proof holes, rejection and auth failure remain distinct", %{path: path} do
    for {outcome, reply} <- [
          incomplete: {200, result(%{env: 1, messages: [], sorries: [%{line: 1}]})},
          rejected: {200, result(%{env: 1, messages: [%{severity: "error", pos: %{line: 3}}]})},
          infrastructure_error: {200, result(%{})},
          infrastructure_error: {200, result(%{env: 1, messages: "broken"})},
          authentication_failed: {401, %{}}
        ] do
      serve(fn _ -> reply end)
      assert ProofFriends.check(:lean, path).outcome == outcome
    end

    assert length(Path.wildcard(Path.join(Path.dirname(path), ".pf/checks/*.json"))) == 5
  end

  defp result(response), do: %{results: [%{id: "Example.lean", response: response, time: 0.1}]}

  # Loopback Kimina fixture. Read headers and body separately as TCP can split them.
  defp serve(check) do
    {:ok, listener} =
      :gen_tcp.listen(0, [:binary, ip: {127, 0, 0, 1}, active: false, packet: :line])

    {:ok, port} = :inet.port(listener)

    System.put_env(%{
      "LEAN_URL" => "http://127.0.0.1:#{port}",
      "LEAN_API_KEY" => "worker-secret",
      "LEAN_RELEASE" => "slim"
    })

    spawn_link(fn ->
      for method <- ["GET /health", "POST /api/check"] do
        {:ok, socket} = :gen_tcp.accept(listener, 5_000)
        {:ok, request} = :gen_tcp.recv(socket, 0, 5_000)
        assert String.starts_with?(request, method)

        headers =
          Stream.repeatedly(fn ->
            {:ok, line} = :gen_tcp.recv(socket, 0, 5000)
            line
          end)
          |> Enum.take_while(&(&1 != "\r\n"))
          |> Enum.join()

        {code, body} =
          if method == "GET /health" do
            {200, %{status: "ok"}}
          else
            [_, size] = Regex.run(~r/content-length: *(\d+)/i, headers)
            :ok = :inet.setopts(socket, packet: :raw)
            {:ok, body} = :gen_tcp.recv(socket, String.to_integer(size), 5000)
            check.(body)
          end

        payload = JSON.encode!(body)

        :ok =
          :gen_tcp.send(socket, [
            "HTTP/1.1 #{code} OK\r\nConnection: close\r\nContent-Length: #{byte_size(payload)}\r\n\r\n",
            payload
          ])

        :gen_tcp.close(socket)
      end

      :gen_tcp.close(listener)
    end)
  end
end

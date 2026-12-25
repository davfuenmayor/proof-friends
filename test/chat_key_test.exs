defmodule ProofFriends.ChatKeyTest do
  use ExUnit.Case, async: false
  @moduletag :tmp_dir

  setup %{tmp_dir: dir} do
    previous = System.get_env("XDG_CONFIG_HOME")
    System.put_env("XDG_CONFIG_HOME", dir)
    File.mkdir_p!(Path.join(dir, "proof-friends"))
    File.write!(Path.join([dir, "proof-friends", "browser-password"]), "secret\n")
    File.mkdir_p!(Path.join(dir, "opencode"))

    File.write!(
      Path.join([dir, "opencode", "opencode.json"]),
      ~s({"agents":{"build":{"permissions":[]}}})
    )

    on_exit(fn ->
      if previous,
        do: System.put_env("XDG_CONFIG_HOME", previous),
        else: System.delete_env("XDG_CONFIG_HOME")
    end)

    :ok
  end

  test "configures provider, model and Bedrock region without exposing the key" do
    {:ok, listener} = :gen_tcp.listen(0, [:binary, active: false, reuseaddr: true])
    {:ok, port} = :inet.port(listener)
    parent = self()

    server =
      Task.async(fn ->
        for index <- 1..6 do
          {:ok, socket} = :gen_tcp.accept(listener)
          {:ok, data} = :gen_tcp.recv(socket, 0, 5_000)
          [headers | rest] = String.split(data, "\r\n\r\n", parts: 2)

          length =
            case Regex.run(~r/content-length: (\d+)/i, headers) do
              [_, n] -> String.to_integer(n)
              _ -> 0
            end

          body = List.first(rest) || ""

          body =
            if byte_size(body) < length do
              {:ok, more} = :gen_tcp.recv(socket, length - byte_size(body), 5_000)
              body <> more
            else
              body
            end

          send(parent, {:request, headers, body})

          {status, response} =
            cond do
              index == 1 ->
                {"404 Not Found", ""}

              index == 4 ->
                {"200 OK", ~s({"data":[]})}

              String.starts_with?(headers, "GET ") ->
                {"200 OK", ~s({"data":[{"providerID":"amazon-bedrock","id":"model"}]})}

              true ->
                {"204 No Content", ""}
            end

          :gen_tcp.send(
            socket,
            "HTTP/1.1 #{status}\r\nContent-Type: application/json\r\nConnection: close\r\nContent-Length: #{byte_size(response)}\r\n\r\n#{response}"
          )

          :gen_tcp.close(socket)
        end
      end)

    input = JSON.encode!(%{model: "amazon-bedrock/model", key: "private", region: "us-east-1"})
    assert :ok = ProofFriends.ChatKey.install(input, base: "http://127.0.0.1:#{port}")
    assert_receive {:request, headers, auth}
    assert headers =~ "POST /api/integration/amazon-bedrock/connect/key"
    assert headers =~ "Basic " <> Base.encode64("opencode:secret")
    assert JSON.decode!(auth) == %{"key" => "private"}
    assert_receive {:request, "POST /api/integration/amazon-bedrock/connect/key" <> _, _}, 3_000
    assert_receive {:request, "POST /api/location/reload" <> _, _}
    assert_receive {:request, "GET /api/model" <> _, ""}
    assert_receive {:request, "GET /api/model" <> _, ""}, 3_000
    assert_receive {:request, "PATCH /api/experimental/config" <> _, settings}
    assert JSON.decode!(settings)["agents"]["build"]["model"] == "amazon-bedrock/model"

    saved =
      Path.join([System.fetch_env!("XDG_CONFIG_HOME"), "opencode", "opencode.json"])
      |> File.read!()
      |> JSON.decode!()

    assert saved["providers"]["amazon-bedrock"]["settings"]["region"] == "us-east-1"
    assert saved["agents"]["build"]["permissions"] == []
    Task.await(server)
    :gen_tcp.close(listener)
    assert {:error, message} = ProofFriends.ChatKey.install("not-json private")
    refute message =~ "private"
  end
end

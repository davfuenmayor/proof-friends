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

  defp install(input, replies) do
    {:ok, listener} = :gen_tcp.listen(0, [:binary, active: false, reuseaddr: true])
    {:ok, port} = :inet.port(listener)
    parent = self()

    server =
      Task.async(fn ->
        for {status, response} <- replies do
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

          :gen_tcp.send(
            socket,
            "HTTP/1.1 #{status}\r\nContent-Type: application/json\r\nConnection: close\r\nContent-Length: #{byte_size(response)}\r\n\r\n#{response}"
          )

          :gen_tcp.close(socket)
        end
      end)

    assert :ok = ProofFriends.ChatKey.install(input, base: "http://127.0.0.1:#{port}")
    Task.await(server)
    :gen_tcp.close(listener)

    Path.join([System.fetch_env!("XDG_CONFIG_HOME"), "opencode", "opencode.json"])
    |> File.read!()
    |> JSON.decode!()
  end

  test "configures provider, model and Bedrock region without exposing the key" do
    input = JSON.encode!(%{model: "amazon-bedrock/model", key: "private", region: "us-east-1"})
    empty = {"204 No Content", ""}

    saved =
      install(input, [
        {"404 Not Found", ""},
        empty,
        empty,
        {"200 OK", ~s({"data":[]})},
        {"200 OK", ~s({"data":[{"providerID":"amazon-bedrock","id":"model"}]})},
        empty
      ])

    assert_receive {:request, headers, auth}
    assert headers =~ "POST /api/integration/amazon-bedrock/connect/key"
    assert headers =~ "Basic " <> Base.encode64("opencode:secret")
    assert JSON.decode!(auth) == %{"key" => "private"}
    assert_receive {:request, "POST /api/integration/amazon-bedrock/connect/key" <> _, _}, 3_000
    assert_receive {:request, "POST /api/location/reload" <> _, _}
    assert_receive {:request, "GET /api/model" <> _, ""}
    assert_receive {:request, "GET /api/model" <> _, ""}, 3_000
    assert_receive {:request, "POST /api/location/reload" <> _, ""}

    assert saved["model"] == "amazon-bedrock/model"
    assert saved["providers"]["amazon-bedrock"]["settings"]["region"] == "us-east-1"
    assert saved["agents"]["build"]["permissions"] == []
    assert {:error, message} = ProofFriends.ChatKey.install("not-json private")
    refute message =~ "private"
  end

  test "selects defaults from the connected provider's available models" do
    cases = [
      {"sk-or-example", "openrouter", ["openai/gpt-6.9-terra", "~openai/gpt-terra-latest"],
       "~openai/gpt-terra-latest"},
      {"sk-or-example", "openrouter", ["openai/gpt-6.9-terra", "openai/gpt-6.10-terra"],
       "openai/gpt-6.10-terra"},
      {"sk-example", "openai", ["gpt-6.2-terra", "gpt-6.10-terra"], "gpt-6.10-terra"},
      {"sk-ant-example", "anthropic", ["claude-sonnet-5-6", "claude-sonnet-5-10"],
       "claude-sonnet-5-10"},
      {JSON.encode!(%{provider: "openai", key: "example"}), "openai", ["gpt-7-terra"],
       "gpt-7-terra"},
      {JSON.encode!(%{model: "other/specific", key: "example"}), "other", ["specific"],
       "specific"}
    ]

    for {input, provider, models, expected} <- cases do
      catalog =
        JSON.encode!(%{
          data:
            Enum.map(models, &%{providerID: provider, id: &1}) ++
              [%{providerID: provider, id: "gpt-999-terra", enabled: false}]
        })

      settings = install(input, [{"200 OK", ""}, {"200 OK", catalog}, {"200 OK", ""}])
      assert_receive {:request, "POST /api/integration/" <> _, _}
      assert_receive {:request, "GET /api/model" <> _, _}
      assert_receive {:request, "POST /api/location/reload" <> _, ""}

      assert settings["model"] == provider <> "/" <> expected
      assert settings["agents"]["build"]["model"] == settings["model"]
      assert settings["agents"]["build"]["permissions"] == []
    end

    assert {:error, _} =
             ProofFriends.ChatKey.install(JSON.encode!(%{provider: "unknown", key: "secret"}))

    assert {:error, _} =
             ProofFriends.ChatKey.install(
               JSON.encode!(%{provider: "openai", model: "other/model", key: "secret"})
             )
  end
end

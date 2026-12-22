defmodule ProofFriends.ChatKeyTest do
  use ExUnit.Case, async: false
  @moduletag :tmp_dir

  setup %{tmp_dir: dir} do
    previous = System.get_env("XDG_CONFIG_HOME")
    System.put_env("XDG_CONFIG_HOME", dir)
    File.mkdir_p!(Path.join(dir, "proof-friends"))
    File.write!(Path.join([dir, "proof-friends", "browser-password"]), "secret\n")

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
        for _ <- 1..4 do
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

          response =
            if String.starts_with?(headers, "GET "),
              do: ~s({"all":[{"id":"amazon-bedrock","models":{"model":{}}}]}),
              else: "true"

          :gen_tcp.send(
            socket,
            "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\nContent-Length: #{byte_size(response)}\r\n\r\n#{response}"
          )

          :gen_tcp.close(socket)
        end
      end)

    input = JSON.encode!(%{model: "amazon-bedrock/model", key: "private", region: "us-east-1"})
    assert :ok = ProofFriends.ChatKey.install(input, "ada", base: "http://127.0.0.1:#{port}")
    assert_receive {:request, "GET /provider" <> _, ""}
    assert_receive {:request, "PUT /auth/amazon-bedrock" <> _, auth}
    assert JSON.decode!(auth) == %{"type" => "api", "key" => "private"}
    assert_receive {:request, "PATCH /global/config" <> _, settings}

    assert JSON.decode!(settings)["provider"]["amazon-bedrock"]["options"]["region"] ==
             "us-east-1"

    assert_receive {:request, "POST /instance/dispose" <> _, _}
    Task.await(server)
    :gen_tcp.close(listener)
    assert {:error, message} = ProofFriends.ChatKey.install("not-json private", "ada")
    refute message =~ "private"
  end
end

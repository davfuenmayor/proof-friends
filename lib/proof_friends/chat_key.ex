defmodule ProofFriends.ChatKey do
  @moduledoc false

  @defaults ~w(openrouter openai anthropic)

  def bootstrap do
    {:ok, _} = Application.ensure_all_started(:inets)
    input = IO.read(:stdio, :eof)

    case install(input, host: true) do
      :ok -> IO.puts("connected")
      :manual -> IO.puts("manual")
      _ -> System.halt(1)
    end
  end

  def install(input, opts \\ []) do
    config = System.get_env("XDG_CONFIG_HOME") || Path.expand("~/.config")
    password_file = Path.join([config, "proof-friends", "browser-password"])
    base = Keyword.get(opts, :base, "http://127.0.0.1:4096")

    with {:ok, credential} <- parse(input, opts),
         {:ok, password} <- File.read(password_file),
         auth = "Basic " <> Base.encode64("opencode:" <> String.trim(password)),
         provider = credential["provider"],
         {:ok, _} <-
           request(
             :post,
             base <> "/api/integration/" <> URI.encode(provider) <> "/connect/key",
             auth,
             %{
               key: credential["key"]
             },
             30,
             true
           ),
         :ok <- configure_region(config, credential, provider, base, auth),
         :ok <- select_default(config, credential, provider, base, auth) do
      :ok
    else
      :manual ->
        :manual

      _ ->
        {:error,
         "Could not configure AI provider. Check the credential, model and OpenCode service."}
    end
  end

  defp select_default(config, credential, provider, base, auth) do
    if credential["model"] || provider in @defaults do
      with {:ok, model} <- await_model(base, auth, credential) do
        update_settings(config, base, auth, fn settings ->
          id = provider <> "/" <> model
          settings |> Map.put("model", id) |> put_in(["agents", "build", "model"], id)
        end)
      end
    else
      :manual
    end
  end

  defp parse(input, opts) do
    value = String.trim(input)

    result =
      cond do
        String.starts_with?(value, "sk-or-") ->
          {:ok, %{"provider" => "openrouter", "key" => value}}

        String.starts_with?(value, "sk-ant-") ->
          {:ok, %{"provider" => "anthropic", "key" => value}}

        String.starts_with?(value, "sk-") ->
          {:ok, %{"provider" => "openai", "key" => value}}

        true ->
          JSON.decode(value)
      end

    with {:ok, %{"key" => key} = credential} <- result,
         true <- is_binary(key) and Regex.match?(~r/^\S+$/, key),
         true <- is_nil(credential["region"]) or is_binary(credential["region"]),
         {:ok, provider, model} <- provider_model(credential, opts) do
      {:ok, credential |> Map.put("provider", provider) |> Map.put("model", model)}
    else
      _ -> :error
    end
  end

  defp provider_model(%{"model" => model} = credential, _opts) when is_binary(model) do
    case String.split(model, "/", parts: 2) do
      [provider, id] when id != "" ->
        if Regex.match?(~r/^[a-zA-Z0-9_-]+$/, provider) and
             credential["provider"] in [nil, provider],
           do: {:ok, provider, id},
           else: :error

      _ ->
        :error
    end
  end

  defp provider_model(%{"provider" => provider}, opts) when is_binary(provider) do
    if provider in @defaults or
         (opts[:host] == true and Regex.match?(~r/^[a-zA-Z0-9_-]+$/, provider)),
       do: {:ok, provider, nil},
       else: :error
  end

  defp provider_model(_, _), do: :error

  defp configure_region(_config, %{"region" => nil}, _provider, _base, _auth), do: :ok

  defp configure_region(_config, credential, _provider, _base, _auth)
       when not is_map_key(credential, "region"), do: :ok

  defp configure_region(config, credential, provider, base, auth) do
    update_settings(config, base, auth, fn settings ->
      put_in(
        settings,
        [
          Access.key("providers", %{}),
          Access.key(provider, %{}),
          Access.key("settings", %{}),
          "region"
        ],
        credential["region"]
      )
    end)
  end

  defp update_settings(config, base, auth, edit) do
    path = Path.join([config, "opencode", "opencode.json"])

    with {:ok, content} <- File.read(path),
         {:ok, settings} when is_map(settings) <- JSON.decode(content),
         :ok <- File.write(path <> ".tmp", JSON.encode!(edit.(settings))),
         :ok <- File.rename(path <> ".tmp", path),
         {:ok, _} <- request(:post, base <> "/api/location/reload", auth, nil) do
      :ok
    end
  end

  defp await_model(base, auth, credential, attempts \\ 6) do
    with {:ok, response} <- request(:get, base <> "/api/model", auth, nil),
         {:ok, catalog} <- JSON.decode(response),
         {:ok, model} <- choose_model(catalog["data"] || [], credential) do
      {:ok, model}
    else
      _ when attempts > 1 ->
        Process.sleep(1000)
        await_model(base, auth, credential, attempts - 1)

      _ ->
        :error
    end
  end

  defp choose_model(models, %{"provider" => provider, "model" => model}) do
    available =
      models
      |> Enum.filter(&(&1["providerID"] == provider and &1["enabled"] != false))
      |> Enum.map(& &1["id"])
      |> Enum.filter(&is_binary/1)

    selected =
      cond do
        is_binary(model) ->
          if hd(String.split(model, "#", parts: 2)) in available, do: model

        provider == "openrouter" and "~openai/gpt-terra-latest" in available ->
          "~openai/gpt-terra-latest"

        provider == "openrouter" ->
          latest(available, ~r/^openai\/gpt-(\d+)(?:\.(\d+))?-terra$/)

        provider == "openai" ->
          latest(available, ~r/^gpt-(\d+)(?:\.(\d+))?-terra$/)

        provider == "anthropic" ->
          latest(available, ~r/^claude-sonnet-(\d+)(?:-(\d+))?$/)

        true ->
          nil
      end

    if selected, do: {:ok, selected}, else: :error
  end

  defp latest(ids, pattern) do
    ids
    |> Enum.flat_map(fn id ->
      case Regex.run(pattern, id, capture: :all_but_first) do
        [major, minor] -> [{String.to_integer(major), String.to_integer(minor), id}]
        [major] -> [{String.to_integer(major), 0, id}]
        _ -> []
      end
    end)
    |> Enum.max(fn -> nil end)
    |> case do
      {_, _, id} -> id
      nil -> nil
    end
  end

  defp request(method, url, auth, body, attempts \\ 6, retry_not_found \\ false) do
    headers = [{~c"authorization", String.to_charlist(auth)}]
    target = String.to_charlist(url)

    request =
      if method == :get,
        do: {target, headers},
        else: {target, headers, ~c"application/json", if(body, do: JSON.encode!(body), else: "")}

    case :httpc.request(method, request, [timeout: 20_000], body_format: :binary) do
      {:ok, {{_, status, _}, _, response}} when status in 200..299 ->
        {:ok, response}

      {:ok, {{_, status, _}, _, _}}
      when attempts > 1 and (status in [502, 503, 504] or (status == 404 and retry_not_found)) ->
        Process.sleep(1000)
        request(method, url, auth, body, attempts - 1, retry_not_found)

      {:error, _} when attempts > 1 ->
        Process.sleep(1000)
        request(method, url, auth, body, attempts - 1, retry_not_found)

      _ ->
        :error
    end
  end
end

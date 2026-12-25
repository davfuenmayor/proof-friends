defmodule ProofFriends.ChatKey do
  @moduledoc false

  def install(input, opts \\ []) do
    config = System.get_env("XDG_CONFIG_HOME") || Path.expand("~/.config")
    password_file = Path.join([config, "proof-friends", "browser-password"])
    base = Keyword.get(opts, :base, "http://127.0.0.1:4096")

    with {:ok, credential} <- parse(input),
         {:ok, password} <- File.read(password_file),
         auth = "Basic " <> Base.encode64("opencode:" <> String.trim(password)),
         [provider, model] <- String.split(credential["model"], "/", parts: 2),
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
         :ok <- await_model(base, auth, provider, model),
         {:ok, _} <-
           request(:patch, base <> "/api/experimental/config", auth, %{
             agents: %{build: %{model: credential["model"]}}
           }) do
      :ok
    else
      _ ->
        {:error,
         "Could not configure AI provider. Check the credential, model and OpenCode service."}
    end
  end

  defp parse(input) do
    value = String.trim(input)

    result =
      if String.starts_with?(value, "sk-or-"),
        do: {:ok, %{"model" => "openrouter/~openai/gpt-terra-latest", "key" => value}},
        else: JSON.decode(value)

    with {:ok, %{"model" => model, "key" => key} = credential} <- result,
         true <- is_binary(model) and Regex.match?(~r/^[a-zA-Z0-9_-]+\/.+$/, model),
         true <- is_binary(key) and Regex.match?(~r/^\S+$/, key),
         true <- is_nil(credential["region"]) or is_binary(credential["region"]) do
      {:ok, credential}
    else
      _ -> :error
    end
  end

  defp configure_region(_config, %{"region" => nil}, _provider, _base, _auth), do: :ok

  defp configure_region(_config, credential, _provider, _base, _auth)
       when not is_map_key(credential, "region"), do: :ok

  defp configure_region(config, credential, provider, base, auth) do
    path = Path.join([config, "opencode", "opencode.json"])

    with {:ok, content} <- File.read(path),
         {:ok, settings} when is_map(settings) <- JSON.decode(content),
         providers = Map.get(settings, "providers", %{}),
         current = Map.get(providers, provider, %{}),
         options = Map.put(Map.get(current, "settings", %{}), "region", credential["region"]),
         settings =
           Map.put(
             settings,
             "providers",
             Map.put(providers, provider, Map.put(current, "settings", options))
           ),
         :ok <- File.write(path, JSON.encode!(settings)),
         {:ok, _} <- request(:post, base <> "/api/location/reload", auth, nil) do
      :ok
    end
  end

  defp await_model(base, auth, provider, model, attempts \\ 6) do
    id = model |> String.split("#", parts: 2) |> hd()

    with {:ok, response} <- request(:get, base <> "/api/model", auth, nil),
         {:ok, catalog} <- JSON.decode(response),
         true <-
           Enum.any?(catalog["data"] || [], &(&1["providerID"] == provider and &1["id"] == id)) do
      :ok
    else
      _ when attempts > 1 ->
        Process.sleep(1000)
        await_model(base, auth, provider, model, attempts - 1)

      _ ->
        :error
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

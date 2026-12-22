defmodule ProofFriends.ChatKey do
  @moduledoc false

  def install(input, username, opts \\ []) do
    config = System.get_env("XDG_CONFIG_HOME") || Path.expand("~/.config")
    password_file = Path.join([config, "proof-friends", "browser-password"])
    base = Keyword.get(opts, :base, "http://127.0.0.1:4096")

    with {:ok, credential} <- parse(input),
         {:ok, password} <- File.read(password_file),
         auth = "Basic " <> Base.encode64(username <> ":" <> String.trim(password)),
         [provider, model] <- String.split(credential["model"], "/", parts: 2),
         {:ok, response} <- request(:get, base <> "/provider", auth, nil),
         {:ok, catalog} <- JSON.decode(response),
         true <-
           Enum.any?(
             catalog["all"] || [],
             &(&1["id"] == provider and is_map(&1["models"]) and Map.has_key?(&1["models"], model))
           ),
         {:ok, _} <-
           request(:put, base <> "/auth/" <> URI.encode(provider), auth, %{
             type: "api",
             key: credential["key"]
           }),
         settings = settings(credential, provider),
         {:ok, _} <- request(:patch, base <> "/global/config", auth, settings),
         {:ok, _} <- request(:post, base <> "/instance/dispose", auth, nil) do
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
        do: {:ok, %{"model" => "openrouter/openai/gpt-6.1-sol", "key" => value}},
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

  defp settings(credential, provider) do
    base = %{model: credential["model"]}

    if credential["region"],
      do: Map.put(base, :provider, %{provider => %{options: %{region: credential["region"]}}}),
      else: base
  end

  defp request(method, url, auth, body, attempts \\ 6) do
    headers = [{~c"authorization", String.to_charlist(auth)}]
    target = String.to_charlist(url)

    request =
      if method == :get,
        do: {target, headers},
        else: {target, headers, ~c"application/json", if(body, do: JSON.encode!(body), else: "")}

    case :httpc.request(method, request, [timeout: 20_000], body_format: :binary) do
      {:ok, {{_, status, _}, _, response}} when status in 200..299 ->
        {:ok, response}

      {:error, _} when attempts > 1 ->
        Process.sleep(1000)
        request(method, url, auth, body, attempts - 1)

      _ ->
        :error
    end
  end
end

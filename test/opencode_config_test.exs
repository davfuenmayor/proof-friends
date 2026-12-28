defmodule ProofFriends.OpenCodeConfigTest do
  use ExUnit.Case, async: true

  test "the build agent can work without approval while optional tools stay disabled" do
    config = "config/opencode-v2.json" |> File.read!() |> JSON.decode!()
    assert config["model"] == "opencode/big-pickle"
    agents = config["agents"]
    rules = agents["build"]["permissions"]

    effect = fn action ->
      rules
      |> Enum.filter(&(&1["action"] in ["*", action] and &1["resource"] == "*"))
      |> List.last()
      |> Map.fetch!("effect")
    end

    for action <- ~w(read edit glob grep shell external_directory question),
        do: assert(effect.(action) == "allow")

    for action <- ~w(webfetch websearch skill task), do: assert(effect.(action) == "deny")
    for agent <- ~w(plan general explore), do: assert(agents[agent]["disabled"])
  end
end

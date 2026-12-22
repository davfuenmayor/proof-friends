defmodule ProofFriends.MixProject do
  use Mix.Project

  def project do
    [
      app: :proof_friends,
      version: "0.1.0",
      elixir: "~> 1.20",
      escript: [main_module: ProofFriends.CLI, path: "bin/pf-guest"],
      deps: [
        {:isabelle_elixir,
         github: "davfuenmayor/isabelle_elixir", ref: "99cfa0516497c3832ed8ee84989fc9843134f3f2"}
      ]
    ]
  end

  def application, do: [extra_applications: [:crypto, :inets, :ssl]]
end

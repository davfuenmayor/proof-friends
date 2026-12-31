defmodule ProofFriends.LocalTest do
  use ExUnit.Case, async: true
  @moduletag :tmp_dir

  defp write(path, content) do
    File.mkdir_p!(Path.dirname(path))
    File.write!(path, content)
    path
  end

  defp binary(path) do
    write(path, "#!/bin/sh\nexit 1\n")
    File.chmod!(path, 0o755)
    path
  end

  test "finds Editor installations outside PATH and managed toolchains", %{tmp_dir: home} do
    share = "#{home}/.local/share"
    editor = "#{share}/code-server"
    custom = "#{home}/custom tools"
    isabelle = binary("#{custom}/bin/isabelle")
    hol = binary("#{custom}/bin/Holmake")
    rocq = binary("#{custom}/bin/rocq")
    sage = binary("#{custom}/bin/sage")
    agda = binary("#{custom}/agda")
    julia = binary("#{custom}/julia")
    lean = binary("#{home}/.elan/toolchains/fixture/bin/lean")
    write("#{custom}/Project.toml", "[deps]\nOscar = \"example\"")

    write(
      "#{editor}/User/settings.json",
      JSON.encode!(%{
        "isabelle.home" => custom,
        "vsrocq.path" => binary("#{custom}/bin/vsrocqtop"),
        "hol4-mode.holdir" => custom,
        "sagemath-for-vscode.sage.condaEnvPath" => custom,
        "julia.environmentPath" => custom,
        "unrelated" => "private"
      })
    )

    write(
      "#{editor}/Machine/settings.json",
      JSON.encode!(%{
        "agdaMode.connection.paths" => [agda],
        "julia.executablePath" => julia
      })
    )

    local = ProofFriends.Local.paths(home)
    assert isabelle in local.isabelle
    assert hol in local.hol4
    assert rocq in local.rocq
    assert agda in local.agda
    assert sage in local.sage
    assert julia in local.julia
    assert custom in local.oscar_projects
    assert lean in local.lean
    refute JSON.encode!(local) =~ "private"
  end

  test "stale settings do not hide managed installations", %{tmp_dir: home} do
    share = "#{home}/.local/share"
    write("#{share}/code-server/User/settings.json", JSON.encode!(%{"isabelle.home" => home}))
    write("#{home}/bin/isabelle", "incomplete")
    prover = binary("#{share}/proof-friends/Isabelle2026/bin/isabelle")
    local = ProofFriends.Local.paths(home)
    assert prover in local.isabelle
    refute "#{home}/bin/isabelle" in local.isabelle
  end
end

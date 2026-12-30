# Interactive proof setup

Work on the guest Sprite. Ask what the guest wants to see only if unclear.
Offer to do the setup, mention large builds and disk use first, and give the
guest one relevant upstream link. Use **Editor** for live goals. For repeated
whole-file checks, offer BYOM for Lean and Isabelle only. It can run a series
of independent files without installing a local prover. It cannot provide
the editor's live session or verify a multi-file build in one request.

## Before installing

1. Inspect project pins, existing binaries and `code-server --list-extensions --show-versions`.
   Check disk and memory. Reuse compatible installations.
2. For Lean or Isabelle, read `pf-guest overview --json`. Match the selected
   destination's `versions` entry exactly. It's host-supplied. If absent,
   confirm the release with the host before claiming parity. If project and
   worker disagree, preserve the project and suggest a compatible worker
   or local-only verification. Check libraries and session imports too.
3. Use absolute paths in code-server's user settings under
   `~/.local/share/code-server/User/settings.json`. Merge only the needed
   settings. A shell export alone won't reach a running editor. Ask the
   guest to run **Developer: Reload Window** after changes.
4. Check a tiny proof locally. Ask the guest to confirm live goals if you
   cannot see the editor. For a requested remote comparison, check the
   same saved file on the selected worker and report both outcomes.

## Lean

Follow [Lean setup](https://lean-lang.org/install/) and the
[Lean extension](https://github.com/leanprover/vscode-lean4). Use Elan.
Respect `lean-toolchain` and `lake-manifest.json`. For a new project pin
`leanprover/lean4:vVERSION` in its own `lean-toolchain`. Confirm with
`lake env lean --version` in a Lake project or `lean --version` otherwise.
Match Mathlib's revision and confirm required imports on both sides.
Open a `.lean` file and check the Infoview inside a proof.

## Isabelle

Install the [matching release](https://isabelle.in.tum.de/) and follow
[Isabelle/PIDE for VS Code](https://github.com/real-yfprojects/vscode-isabelle).
Set `isabelle.home` to the distribution root containing `bin/isabelle`.
Run that executable with `version`. Check the project's ROOT and session
dependencies. Open a `.thy` file importing Main and check the proof state.
The standard BYOM session is HOL. Extra sessions need separate preparation.

## Rocq

Follow [Rocq setup](https://rocq-prover.org/install) and
[VsRocq](https://github.com/rocq-prover/vsrocq#installing-vsrocq).
Check `_CoqProject`, dune and opam files. Use the project's opam switch
or create an isolated one with a compatible Rocq release. Install
`vsrocq-language-server.VERSION` with opam, matching the **extension**
version exactly. Set `vsrocq.path` to the absolute path from
`opam exec -- which vsrocqtop` in that switch. For a missing server or
version mismatch use **Rocq: Troubleshooting: Show setup**. Open a `.v`
file and step through a proof to see the goals.

## HOL4

Follow the [HOL4 build guide](https://github.com/HOL-Theorem-Prover/HOL#installation)
and [HOL4 extension guide](https://github.com/HOL-Theorem-Prover/hol4-vscode).
Use Poly/ML and a HOL revision with the [required language server](https://github.com/HOL-Theorem-Prover/HOL/blob/develop/tools-poly/lsp/README.md).
Build in its final location with `poly --script tools/smart-configure.sml`
then `bin/build`. Verify `bin/hol` supports the `lsp` subcommand and
`bin/Holmake` works. Set `hol4-mode.holdir` to the absolute HOL root,
including when prompted for HOLDIR. Open a `*Script.sml` file and use
**HOL: Toggle HOL Goals pane**. Check the LSP output if goals are missing.

## Agda

Follow [agda-mode](https://github.com/banacorn/agda-mode-vscode#connecting-to-agda).
Check the project’s `.agda-lib` and library versions. Reuse a compatible
[Agda installation](https://agda.readthedocs.io/en/latest/getting-started/installation.html)
(2.7.0 or later). If Agda is outside PATH, add its absolute executable path
to `agdaMode.connection.paths` in the remote settings. Without Agda, the
extension can offer Agda Language Server. Open an `.agda` file and run
**Agda: Load** (Ctrl+C, Ctrl+L). Check that a hole shows its expected type.

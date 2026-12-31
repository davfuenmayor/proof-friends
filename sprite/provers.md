# Local mathematical tools in Editor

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
3. If the matching tool is already prepared, open the project directly.
   For setup or repair, run the matching installer below in the project
   directory. Preserve existing settings. If a custom path is
   missing after restore, confirm before clearing it. Ask the guest to
   run **Developer: Reload Window** after changes.
4. Check a tiny proof or calculation locally. For proof assistants, ask the guest to confirm live goals if you
   cannot see the editor. For a requested remote comparison, check the
   same saved file on the selected worker and report both outcomes.

If setup disconnects, check the guest process and build log before retrying.
The job may still be running. Reuse the same installer after it exits. Do
not recreate the guest or remove project files.

## Lean

Follow [Lean setup](https://lean-lang.org/install/) and the
[Lean extension](https://github.com/leanprover/vscode-lean4). Use Elan.
From the project directory run `~/.local/lib/proof-friends/provers/lean`.
It checks a proof with Std. Elan respects project pins and existing defaults.
With neither, the installer sets the first configured Lean worker's version
or 4.26.0 after the check passes. If the project is pinned to another version,
keep it and explain the difference. Check project dependencies separately.
Respect `lean-toolchain` and `lake-manifest.json`. For a new project pin
`leanprover/lean4:vVERSION` in its own `lean-toolchain`. Confirm with
`lake env lean --version` in a Lake project or `lean --version` otherwise.
Match Mathlib's revision and confirm required imports on both sides.
Open a `.lean` file and check the Infoview inside a proof.

## Isabelle

Run `~/.local/lib/proof-friends/provers/isabelle`. It reuses `isabelle.home`
or an installation on PATH. The default [Isabelle2026](https://isabelle.in.tum.de/)
download is 1.4 GB. It checks a HOL proof before setting the editor path.
Check ROOT and session dependencies separately. In a theory importing Main,
run **Isabelle: Show Infoview** on the lemma. See the [extension guide](https://github.com/real-yfprojects/vscode-isabelle).

## Rocq

Check `_CoqProject`, dune and opam files. Run
`~/.local/lib/proof-friends/provers/rocq` with the project's switch active
if applicable. It reuses `vsrocq.path` or `vsrocqtop` on PATH. Otherwise
it builds [Rocq](https://rocq-prover.org/install) 9.3.1 with Stdlib 9.2.0
and [VsRocq](https://github.com/rocq-prover/vsrocq#installing-vsrocq)
2.6.1 in an isolated switch. Allow many minutes and follow the build log.
The server must match the extension. Check **Rocq: Troubleshooting: Show setup**
if needed. Move into the proof body to see goals. Continuous mode is the
default for a fresh setup. Respect manual stepping if already configured.

## HOL4

Check project requirements and existing `hol4-mode.holdir` first. Use
`~/.local/lib/proof-friends/provers/hol4` on the guest. Pass `--root /path/to/HOL`
to check an existing recent checkout without building. Respect project
pins. The default installs a pinned [HOL4](https://github.com/HOL-Theorem-Prover/HOL)
base and reuses it on later runs. A cold source build can take many minutes.
Run it once and relay progress from the reported build log. Use `-j N`
only to override automatic concurrency.

Wait for the saved state, language-server handshake and Holmake checks
before opening a script. The installer sets `hol4-mode.holdir` after these pass.
Reload Editor, open a `*Script.sml` and check the goal inside a proof.
Use **HOL: Toggle HOL Goals pane** if the pane is hidden. Check the [extension guide](https://github.com/HOL-Theorem-Prover/hol4-vscode)
if goals are missing. Check the project's imports separately. For missing
theories build only the required library with Holmake where possible.
For example, build `sortingTheory.uo` with `../../bin/Holmake sortingTheory.uo`
from HOL's `src/sort`. Include `$(HOLDIR)/src/sort` in the project's
Holmakefile `INCLUDES` alongside existing entries. Recheck the project.
A full build requires `bin/build --fullbuild` from the HOL root.

## Agda

Check the project's `.agda-lib` and library versions first. Run
`~/.local/lib/proof-friends/provers/agda` for native [Agda](https://agda.readthedocs.io/en/latest/getting-started/installation.html).
It reuses the configured binary or installs 2.9.0 and checks a small proof.
Keep any custom [agda-mode connection](https://github.com/banacorn/agda-mode-vscode#connecting-to-agda)
in remote Machine settings. Open an `.agda` file, run **Agda: Load**
(Ctrl+C, Ctrl+L) and check a hole's expected type.

## Computer algebra

Use the same preparation and Welcome examples as for proof assistants.
Elixir, Python and Julia are installed. Run the requested installer once,
then use the prepared environment directly. Both installations need several
GB. Give the guest the file and computed result. These tools run locally.

- [SageMath](https://doc.sagemath.org/html/en/tutorial/) uses
  `~/.local/lib/proof-friends/provers/sage`. Open **Rings.sage** and press
  **F5**. Check for 10/21. In a terminal run `sage -c 'load("Rings.sage")'`
  from the example directory or use `sage` interactively. Keep the private
  Sage Python environment separate from ordinary Python projects. For
  notebooks use the SageMath (ProofFriends) Jupyter kernel. Set the
  notebook language to `sagemath` so cells use the Editor language ID.
- [OSCAR](https://docs.oscar-system.org/stable/) uses
  `~/.local/lib/proof-friends/provers/oscar`. Run **Groups.jl** with
  **Julia: Execute File in REPL**. Expect 24. From its folder run
  `julia --project="$HOME/.local/share/proof-friends/oscar" Groups.jl`.
  Check `Base.active_project()` if imports fail. Respect an existing Julia
  project. Use **Julia: Change Current Environment** for the example.
  For notebooks use the Julia extension’s kernel. If it is missing, open
  a `.jl` file and return to the notebook before choosing **Select Kernel**.

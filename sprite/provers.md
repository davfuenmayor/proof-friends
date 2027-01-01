# Local mathematical tools in Editor

Work on the guest Sprite. Ask what the guest wants to see only if unclear.
Offer to do the setup, mention large builds and disk use first, and give the
guest one relevant upstream link. Use **Editor** for live goals. For repeated
whole-file checks, offer BYOM for Lean and Isabelle only. It can run a series
of independent files without installing a local prover. It cannot provide
the editor's live session or verify a multi-file build in one request.

## Personal HPC

For a guest's own Slurm account, run the matching BYOM CLI on the guest
Sprite. Use the [Lean](https://github.com/davfuenmayor/lean-byom/blob/main/providers/hpc/README.md)
or [Isabelle](https://github.com/davfuenmayor/isabelle-byom/blob/main/providers/hpc/README.md)
HPC guide for prerequisites, SSH access, image and resource choices. Ask for
the cluster details and the guest's key when needed. Explain that the host can
administer this workspace. Keep the key and endpoint out of shared files.

Let BYOM create and start the worker. Keep its start command and SSH tunnel
running in a durable guest terminal session. The printed loopback URL is
usable only on this Sprite. To check a file, put the URL and credential in a
separate JSON file containing an entry with `engine`, `name`, `url`, `secret`
and `provider` set to `hpc`. Set `PF_DESTINATIONS` to that file and use
`pf-guest --via NAME` for the chosen check. This temporarily selects the
personal worker without changing the host's shared destinations. A closed
tunnel does not stop the job. Use BYOM to reconnect or stop and destroy it.

## Before installing

1. Run `pf-guest overview --json` from the project. Check `local` against
   project pins. Verify the selected executable directly. For example, run
   the reported Isabelle path with `version`. Elan may only be a launcher.
   For OSCAR use the reported Julia with `--project=DIR -e 'import Oscar'`
   for the relevant `oscar_projects` entry. If discovery is inconclusive,
   check the project's .vscode/settings.json, the relevant setting in
   ~/.local/share/code-server/{User,Machine}/settings.json and project
   environments. Report uncertainty if you cannot verify a setup.
   Check disk and memory before installing.
2. For Lean or Isabelle, match the selected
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
click a proof step and check the **Isabelle** tab below. Reopen it via **F1 → Isabelle: Show Infoview**. See the [extension guide](https://github.com/real-yfprojects/vscode-isabelle).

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
  `~/.local/lib/proof-friends/provers/sage`. Open **Fibonacci.ipynb** with
  the SageMath (ProofFriends) Jupyter kernel and choose **Run All**.
  Expect periods 8, 20 and 10 modulo 3, 5 and 11 respectively. Use
  `sagemath` as the notebook language. For standalone `.sage` files use
  **F5** to see printed results in **Terminal**, or `sage -c 'load("file.sage")'`. Keep the Sage environment
  separate from ordinary Python projects.
- [OSCAR](https://docs.oscar-system.org/stable/) uses
  `~/.local/lib/proof-friends/provers/oscar`. Run **Groups.jl** with
  **Julia: Execute File in REPL**. Expect orders 24 → 12 → 4 → 1 for S₄
  and 120 → 60 for S₅. From its folder run
  `julia --project="$HOME/.local/share/proof-friends/oscar" Groups.jl`.
  Check `Base.active_project()` if imports fail. Respect an existing Julia
  project. Use **Julia: Change Current Environment** for the example.
  For notebooks use the Julia extension’s kernel. If it is missing, open
  a `.jl` file and return to the notebook before choosing **Select Kernel**.

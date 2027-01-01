# ProofFriends guest guide

1. Open your link in a browser and enter the username and password from
   your invitation. Keep the invitation private.
2. The welcome page shows who invited you and which remote provers are
   configured. Choose **Open chat**. Your next visit goes straight to OpenCode.
   Select the **ProofFriends logo** to revisit Welcome without losing your chat.
3. Tell the assistant what you want to do. If you’re curious about what
   your host set up, ask *“What can you check for me here?”*

## Choose an AI provider

Use the model selector in chat to connect a provider or switch models.
If your host supplied a key, a model is already selected for you.
Follow OpenCode’s instructions to sign in. Your workspace
saves the connection. Your provider bills your account for paid usage.
If you have no key, chat starts with Big Pickle when available.
For a host-provided key, ProofFriends suggests the latest available GPT Terra
on OpenRouter or OpenAI, or Claude Sonnet on Anthropic.

## Explore solvers

Choose **Explore solvers** on the welcome page or open **Explore**
in the toolbar. Choose a question under **Logic solvers**.

- **Open in Livebook** creates your own notebook in `examples/logic/`.
  Run the setup cell to reveal the [Loge](https://github.com/jcschuster/loge)
  Smart Cells. Edit and evaluate a Logic Source cell, then run the Elixir
  cells below it to query the solver.
  Reopening the example keeps your saved changes.
- **Ask assistant** copies the question and opens chat. Paste it, adjust it
  if you like and send it.
- **Original notebook** links to the underlying Elixir library’s examples.

Try [graph colouring](../examples/logic/colouring.livemd) in ASP and Prolog,
or [compare two schemas](../examples/logic/rdf.livemd) on the same RDF graph.
The first run downloads packages. The built-in experiments run locally.

[Try two investigations](../examples/README.md#mathematical-investigations)
even if your host hasn’t connected a prover. With Isabelle, you can also
check the general arguments behind them.

## Work in a notebook

**Terminal**, **Editor** and **Livebook** each open in a new tab and share your
project files. Choose **Livebook** to start a notebook.
Choose **Open in Livebook** for imported notebooks in **Files** or top-level
notebooks in **Space**. For nested notebooks, open `shared/` in Livebook. You can also ask chat to prepare a notebook.

Cells run on your guest workspace with access to your files. Review unfamiliar
code before running it. Save your notebooks, then choose **Shut Down** on
Livebook’s home page to end all your notebook sessions.

## Try a mathematical tool

Your workspace supports solvers including Isabelle, Lean, Agda, Rocq, HOL4,
OSCAR and SageMath. Ask your assistant which are ready or request a solver
you need. Open **Editor** and choose one in its welcome guide to try an
example. **Explore** offers further solvers for logic experiments in Livebook.

For example, if Lean is available, ask in chat.

> Bring in the broken Lean example and check it. Explain the error,
> fix a copy and show me both results.

For Isabelle, ask for the broken Isabelle example. Ask to see the saved
verdict to confirm what was checked. The [examples](../examples/README.md)
also include logic experiments and remote proof checks.

## Work with your files

Attach an image or document in chat when you want the assistant to look at it.
To work with files in your workspace, choose **Files → Import files** (up to
50 MiB each), then tell the assistant what to do. Imports go directly into
`uploads/`. Duplicate names get numbered copies, such as `my (2).pdf`.
Select a filename under **Files** to open it. Under **Space → Shared files**,
choose **Open in Editor** for source files or select a document's name.
PDFs and other documents open in the browser or download if it cannot display
them. Imports stay private unless you
[share a copy](#share-files).

The first time you open **Editor** without a file, choose a tool in
the welcome guide. Opening an example saves it in `examples/` and keeps
any edits you make. Select **ProofFriends** in the bottom status bar to
reopen the guide. You can also use **F1 → ProofFriends: Welcome**.

To see goals in your own file, follow the steps for your prover.

| Prover | In Editor |
| --- | --- |
| [Lean](https://lean-lang.org/install/) | Put the cursor before a tactic to see the goal in Infoview. |
| [Isabelle](https://github.com/real-yfprojects/vscode-isabelle) | Click a proof step. The **Isabelle** tab below shows goals and messages. Click **Isabelle Infoview** in the status bar to reopen it. |
| [Rocq](https://github.com/rocq-prover/vsrocq) | Move into the proof body to see the current goal. |
| [HOL4](https://github.com/HOL-Theorem-Prover/hol4-vscode) | Click inside a proof in a `*Script.sml` file to see the Goals pane. |
| [Agda](https://github.com/banacorn/agda-mode-vscode) | Run **Agda: Load** in a file with a hole. |

For computer algebra, open an example from the same welcome guide.

| Tool | In Editor |
| --- | --- |
| [SageMath](https://doc.sagemath.org/html/en/tutorial/) | Open `Fibonacci.ipynb` and compare Fibonacci periods modulo 3, 5 and 11. Choose the kernel below and click **Run All**. |
| [OSCAR](https://docs.oscar-system.org/stable/) | Open `Groups.jl`, press **F1** and choose **Julia: Execute File in REPL**. Compare the derived series of S₄ and S₅. |

Elixir, Python and Julia are already available. If a tool is missing, ask
your assistant to prepare it and reload Editor. A first installation can
take several minutes.

Editor uses Expert for Elixir, BasedPyright for Python and the Julia
extension for Julia. Expert checks for its latest stable release when used
and may download it on first use.

For a **.sage** file, click **▶ Run SageMath in Terminal** in the status bar
or press **F5**. The **Terminal** panel opens automatically. Use
`print(factor(2^64 - 1))` to see a result. In a notebook, results appear
directly below each cell.

For a notebook, open an `.ipynb` in Editor and click **Select Kernel**.

- For SageMath, choose **Jupyter Kernel → SageMath (ProofFriends)**.
- For OSCAR, choose **Julia**. If it’s missing, open `Groups.jl`, then
  return to the notebook and try again.

Click **Run All**. A notebook can save results. Rerun its cells after
restarting the kernel to recreate the variables.

For a batch of independent **Lean or Isabelle** files, ask the assistant
to check them on a separate machine connected by your host. This is called
Bring Your Own Machine (BYOM). Each file is checked separately. You can skip local
installation or use the same prover version for interactive work.

The assistant can edit files and run commands without permission prompts.
Other guests see only the files you publish to the space. Your host can
administer your workspace.

## Share files

1. In **Files**, choose **Share** beside an import or share the latest batch.
   Confirm who can see it. Everyone in the space can read and edit the copy.
   If a name is taken, **Keep both** numbers the new copy. **Replace** is
   available only when the existing file has no local edits.
2. Choose **View shared copy** to work on it. The original in `uploads/`
   stays private. Edits to either file stay local until you share again.
3. In **Space**, choose **Publish changes** beside an edited shared file.
   Other guests choose **Refresh shared files** to get the latest version.

Sharing and refreshing can wake the host. Opening **Space** alone does
not. Ask the assistant to help with folders or conflicting edits.

**Space** shows top-level folders and files. Folder counts include nested
files and flag changes to your local copy. Open `shared/` in OpenCode’s file
browser to browse and download files, or in **Editor** to edit them.

## Return to your work

Bookmark your link and reopen it to resume your conversation. Your workspace
sleeps automatically when idle. Opening chat resumes the most recently
updated conversation in your workspace, including on another device. The first check after a break may take longer
while the prover wakes up.

## Keep your workspace

Save your work, then choose **Help → Download workspace**. Your ZIP includes
projects, Git history, saved chat and settings. Download your
own copy before leaving the space. The host’s ZIP omits your private files.

Saved logins, SSH keys and prover credentials stay on the workspace.
The ZIP still contains any secrets in files, settings, Git history or chat.
You can open the `projects/` folder in any ZIP viewer.

To bring your work back, choose **Help → Restore workspace** and select
your ZIP. Use your own guest ZIP. Matching
project folders, settings and chat will be replaced. Reload your tabs
afterwards. Your current browser login stays the same. The ZIP does not
include installed solvers. On a new workspace, ask your assistant to prepare
the ones your projects need.

If something fails, tell your host what you tried and what appeared.
Leave passwords and keys out of screenshots.

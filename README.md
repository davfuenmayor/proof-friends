# ProofFriends

<img src="examples/assets/ProofFriends.png" alt="ProofFriends" width="320">

ProofFriends lets you explore mathematics with an AI assistant in your
browser. If your host has connected Lean or Isabelle, the assistant can
check proofs and show you exactly what the prover verified.

[**I have an invitation**](#i-have-an-invitation) · [**I want to host a space**](#i-want-to-host-a-space)

## I have an invitation

1. Open your link in a browser and enter the username and password from
   your invitation. Keep the invitation private.
2. The welcome page shows who invited you and which remote provers are
   configured. Choose **Open chat**. Your next visit goes straight to OpenCode.
   Select the **ProofFriends logo** to revisit Welcome without losing your chat.
   Use its model selector to choose a model and connect an AI provider if needed. Providers include
   OpenRouter, OpenAI, Anthropic and others. If your host supplied a key,
   a model is selected for you. You can choose another model.
3. Tell the assistant what you want to do. If you’re curious about what
   your host set up, ask *“What can you check for me here?”*

For provider sign-in, follow OpenCode’s instructions. Your workspace
saves the connection. Your provider bills your account for paid usage.

### Explore mathematical tools

Choose **Explore mathematical tools** on the welcome page or open **Space**
later. Pick a question, copy it into chat and ask the assistant to try it.
Clingo searches for finite solutions, Egglog rewrites expressions, SWI-Prolog
explores relations and Rudof queries knowledge graphs. Your workspace downloads
each tool on first use.

[Try two investigations](examples/README.md#mathematical-investigations)
even if your host hasn’t connected a prover. With Isabelle, you can also
check the general arguments behind them.

### Work in a notebook

**Terminal**, **Editor** and **Livebook** each open in a new tab and share your
project files. Choose **Livebook** to start a notebook.
For an imported or shared `.livemd` file, choose **Open in Livebook** in
**Files** or **Space**. You can also ask chat to prepare a notebook.

Cells run on your guest workspace with access to your files. Review unfamiliar
code before running it. Save your notebooks, then choose **Shut Down** on
Livebook’s home page to end all your notebook sessions.

### Try a proof

Your workspace starts empty. If Lean is available, ask in chat.

> Bring in the broken Lean example and check it. Explain the error,
> fix a copy and show me both results.

For Isabelle, ask for the broken Isabelle example. Ask to see the saved
verdict to confirm what was checked. You can also [try more examples](examples/README.md).

### Work with your files

Attach an image or document in chat when you want the assistant to look at it.
To work with files in your workspace, choose **Files → Import files** (up to
50 MiB each), then tell the assistant what to do. Imports go directly into
`uploads/`. Duplicate names get numbered copies, such as `my (2).pdf`.
Select a filename under **Files** or **Space → Shared files** to open your
copy in **Editor**. Ask the assistant to publish edits to shared files.

For live proof goals, ask your assistant to set up [Lean](https://lean-lang.org/install/),
[Isabelle](https://github.com/real-yfprojects/vscode-isabelle),
[Rocq](https://github.com/rocq-prover/vsrocq) or
[HOL4](https://github.com/HOL-Theorem-Prover/hol4-vscode). The editor
extensions are installed. Your assistant can install the matching prover
in your workspace and help you check that it works.

For a batch of independent **Lean or Isabelle** files, ask for a remote
BYOM check. Each file goes to a worker separately. You can skip local
installation or use the same prover version for interactive work.

The assistant can edit files and run commands without permission prompts.
Your files stay private until you ask the assistant to publish them.

**Space** lists everyone in the space and the remote provers configured
for you. Opening it leaves sleeping workers alone. Choose **Refresh shared
files** to fetch published changes. This can wake the host. If edits conflict,
ask the assistant to help merge them.

**Download** saves a file to your device. For shared files with local edits,
you can download your copy or the last published copy separately. Everyone in
the space can read and change published files.

Bookmark your link and reopen it to resume your conversation. Your workspace
sleeps automatically when idle. The first check after a break may take longer
while the prover wakes up.

### Keep your workspace

Save your work, then choose **Help → Download workspace**. Hosts and guests
each get one ZIP with projects, Git history, saved chat, settings and credentials.
Hosts also get space settings, invitations and the shared repository.
Each guest keeps their own private files.

**Anyone with the ZIP can read the credentials inside it.** Keep it private.
You can open the `projects/` folder in any ZIP viewer.

To bring your work back, choose **Help → Restore workspace** and select
your ZIP. Use a host ZIP on a host and a guest ZIP on a guest. Matching
project folders, settings and chat will be replaced. Reload your tabs
afterwards. Your current browser login stays the same.
See [host recovery](docs/PROVISIONING.md#recovery-and-retirement) if the original host is gone.

## I want to host a space

**Bootstrap:** use a computer once to create the space.
**Administration:** use the host Sprite in a browser to invite guests,
add or remove provers and manage the space whenever needed, including on
mobile. Each guest gets a separate workspace.
**Invite yourself as a guest to do mathematics.** Your host login gives
you administrative access, so keep it private.

You can start without a paid AI subscription. Guests choose their own AI
access or the host can provide an AI key. Fly charges for the computers
that run the space (Sprites). Shared provers cost extra and can be added later.

### Create the space

On Linux or macOS, have Git, Python 3.10+, Bash, tar and a recent
[Fly CLI](https://fly.io/docs/flyctl/install/) ready.

A **Sprites token** lets ProofFriends create and manage the Sprites for
your space. To get one, sign in to [Fly.io](https://fly.io/dashboard),
choose your organization and open **Sprites → Tokens**. Create a token
with access to manage Sprites, services and grants, then copy it. You can
also run `fly auth login` and `fly tokens create sprites` in a terminal. Your
organization must have Sprites 2 enabled. A full-access token can manage
all Sprites in that organization, so share it only with someone you trust.
See the [Fly Sprites guide](https://docs.fly.io/sprites/quickstart) if you
need help setting up your organization.

Clone the repository if you have not already, then start bootstrap:

```sh
git clone https://github.com/davfuenmayor/proof-friends.git
cd proof-friends
bin/pf-host bootstrap
```

Enter a space name, your Sprites token and your name when prompted. Paste the
token on one line; extra spaces are fine. You can optionally connect an AI
provider and save a Fly or Hetzner credential now, or add them later in the
host interface. A saved prover credential does not create a worker.

Your name becomes your host login (for example, Chris → `chris`, Ada Lovelace
→ `adal`) and is shared with your guests’ assistants. The space name is
also the host Sprite name. New guest links include the space and guest names;
Sprites adds a short organization identifier. Use 1–50 lowercase letters,
digits or hyphens, starting and ending with a letter or digit. The name must
be available in your Fly organization.

Setup can take several minutes. If interrupted, repeat the command on
the same computer with the same space name.

**Save your host link, username and password.** Your space name is also
the host Sprite name.

### Invite yourself first

Open your host link and sign in. **Tokens** lists the credentials you gave
during bootstrap. OpenRouter and OpenAI use the latest available GPT Terra,
Anthropic uses the latest Claude Sonnet. Without a key, hosts and guests start with Big Pickle when available.

When you invite someone, the assistant asks before sharing your AI key.
Guests who receive it can spend its credits. They can also use their own
provider. Try this in chat, replacing Ada with your name.

> Invite me as Ada with my own AI access. Test my
> workspace. Ask me before creating anything billable.

1. Follow setup progress in **Space**. Under **Invitations**, select your
   name and username. Copy the full invitation or just the link, username
   or password. Try the guest link in a private browser window to stay
   signed in as host.
2. [Try chat and upload a file](#i-have-an-invitation). If you want
   proof checks, [add a prover](#add-a-prover) and [try a proof](#try-a-proof).
3. Ask the host assistant to invite your friends. Send each person only
   their own invitation. It includes their password.

### Add a prover

Ask the host assistant to set up Lean or Isabelle on Fly or Hetzner.
For example, *“Set up Lean on Fly. Tell me what you need, then test
Ada’s workspace.”* Use **Tokens** to save and label credentials. Tell the assistant which provider or label to use. Removing a saved entry removes only that inbox copy.

See [provider setup](docs/PROVISIONING.md#configure-proof-engines) for
the provider account and image. Bootstrap installs the BYOM tools. The host can fetch missing tools later.

### Update an existing space

From the updated checkout on your setup computer, run
`bin/pf-host update space-name`. [Schedule this when everyone has saved
their work](docs/PROVISIONING.md#update-a-space). It wakes the host and
guests and restarts their browser services.

### Back up or close the space

[Download your host workspace](#keep-your-workspace) before closing the
space. Ask each guest to download theirs before you remove their workspace.

To close the space, ask the assistant to retire it and report what
remains billable. [Delete the host](docs/PROVISIONING.md#recovery-and-retirement)
from your computer to finish.

## About this beta

Use non-sensitive examples with trusted collaborators. Hosts can
administer guest workspaces. The AI provider receives the conversation
and any files the assistant shares with it.

Lean and Isabelle have been tested in a space on Fly and Hetzner. A guest
used OpenCode with OpenRouter to check an Isabelle proof on Fly. Personal
Slurm access is experimental; shared HPC is not yet available. Recovery has
been tested for an empty space, but not yet with guests and workers. Restoring
shared projects needs manual steps.

If something fails, tell your host what you tried and what appeared.
Leave passwords and keys out of screenshots.

[Technical reference](docs/PROVISIONING.md) · [MIT license](LICENSE)

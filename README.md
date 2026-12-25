# ProofFriends

<img src="examples/assets/ProofFriends.png" alt="ProofFriends" width="320">

ProofFriends lets you explore mathematics with an AI assistant in your
browser. If your host has connected Lean or Isabelle, the assistant can
check proofs and show you exactly what the prover verified.

[**I have an invitation**](#i-have-an-invitation) · [**I want to host a space**](#i-want-to-host-a-space)

## I have an invitation

1. Open your link in a browser and enter the username and password from
   your invitation. Keep the invitation private.
2. Chat opens in OpenCode. Use its model selector to choose a model;
   connect an AI provider in OpenCode if needed. Providers include
   OpenRouter, OpenAI, Anthropic and others. If your host supplied a key,
   a model is selected for you. You can choose another model.
3. Tell the assistant what you want to do. If you’re curious about what
   your host set up, ask *“What can you check for me here?”*

For provider sign-in, follow OpenCode’s instructions. Your workspace
saves the connection. Your provider bills your account for paid usage.

### Try a proof

If Lean is available, paste this into chat.

> Check `examples/lean/Broken.lean`. Explain the error, fix a copy and
> show me both results.

For Isabelle, use `examples/isabelle/Broken.thy`. Ask to see the saved
verdict to confirm what was checked. You can also [try more examples](examples/README.md).

### Work with your files

Attach an image or document in chat when you want the assistant to look at it.
To work with files in your workspace, choose **Files → Import files** (up to
50 MiB each), then tell the assistant what to do. Start with a self-contained
file. Open **Editor** to view and edit the same workspace files, including
Lean and Isabelle files. Their extensions may ask you to install or locate a
local prover for interactive work. To check a proof with a configured remote
prover, ask the assistant. Each proof check sends one source file, so projects
with extra dependencies may need more setup.

The assistant can edit files and run commands without permission prompts.
Your files stay in your workspace. If sharing is enabled, ask the assistant
to publish selected files or fetch someone else’s work. Other guests can
edit shared copies and keep what they download. **Space** shows who is here
and the published files. Guests see their last checked view and can ask the
assistant to fetch the latest. Shared projects live on the host Sprite;
accessing them wakes it when needed. Everyone in the space can see them.

Bookmark your link and reopen it to resume your conversation. Your workspace
sleeps automatically when idle. The first check after a break may take longer
while the prover wakes up.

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

**Save the host link, username, password and recovery password** before
closing the terminal. The host Sprite name is your space name. The recovery
password unlocks encrypted space backups and separately exported projects;
it is not your browser login password. To recover a lost host, give the
backup and recovery password to the assistant on a replacement host.

### Invite yourself first

Open the host administration link, sign in and use the suggested lightweight
model or choose another in OpenCode. Connect an AI provider in the chat if
you did not do so during bootstrap. Try this in chat, replacing Ada
with your name.

> Invite me as Ada with my own AI access. Enable sharing and test my
> workspace. Ask me before creating anything billable.

1. Open **Invitations** and select your guest username. Try the guest
   link in a private browser window so you can stay signed in as host.
2. [Try chat and upload a file](#i-have-an-invitation). If you want
   proof checks, [add a prover](#add-a-prover) and [try a proof](#try-a-proof).
3. Ask the host assistant to invite your friends. Send each person only
   their own invitation. It includes their password.

### Add a prover

Ask the host assistant to set up Lean or Isabelle on Fly or Hetzner.
For example, *“Set up Lean on Fly. Tell me what you need, then test
Ada’s workspace.”* Use **Tokens** to save and label credentials, then give the assistant the
reference. Removing a saved entry removes only that inbox copy.

See [provider setup](docs/PROVISIONING.md#configure-proof-engines) for
the provider account and image. The BYOM management tools are installed
on the host during bootstrap.

### Back up or close the space

After changes, ask the host assistant to create a backup, then download the
encrypted file under **Help**. Bootstrap also prints commands for creating and
downloading it from your computer. Keep the backup outside the space.
**Projects need a separate export.** Ask the assistant to export them and
download the files before removing guests.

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

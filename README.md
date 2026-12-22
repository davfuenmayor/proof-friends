# ProofFriends

<img src="examples/assets/ProofFriends.png" alt="ProofFriends" width="320">

ProofFriends lets you explore mathematics with an AI assistant in your
browser. If your host has connected Lean or Isabelle, the assistant can
check proofs and show you exactly what the prover verified.

[**I have an invitation**](#i-have-an-invitation) · [**I want to host a space**](#i-want-to-host-a-space)

## I have an invitation

1. Open your link in a browser and enter the username and password from
   your invitation. Keep the invitation private.
2. If chat opens, you’re ready. Otherwise choose **Try free via OpenCode**
   if available, sign in with your AI provider, or enter its API key.
   Providers include ChatGPT, Claude and others.
3. Tell the assistant what you want to do. If you’re curious about what
   your host set up, ask *“What can you check for me here?”*

For provider sign-in, follow the instructions shown and return to your
workspace. You can switch later under **Help → Change AI provider**.
The workspace saves your connection. Your provider bills your account for paid usage.

### Try a proof

If Lean is available, paste this into chat.

> Check `examples/lean/Broken.lean`. Explain the error, fix a copy and
> show me both results.

For Isabelle, use `examples/isabelle/Broken.thy`. Ask to see the saved
verdict to confirm what was checked. You can also [try more examples](examples/README.md).

### Work with your files

Choose **Upload files** (up to 50 MiB each), then tell the assistant what
to do with them. Start with a self-contained file. Each proof check sends
one source file to the prover, so projects with extra dependencies may
need more setup.

Your files stay in your workspace. If sharing is enabled, ask the assistant
to publish selected files or fetch someone else’s work. Other guests can
edit shared copies and keep what they download.

Bookmark your link. Choose **Disconnect** when you finish to let your
workspace sleep. Reopen the link or choose **Reconnect** to resume.
The first check after a break may take longer while the prover wakes up.

## I want to host a space

You’ll use a computer once to create the space. Then you can invite
guests and manage it in a browser. Each guest gets a separate workspace.
**Invite yourself as a guest to do mathematics.** Your host login gives
you administrative access, so keep it private.

You can start without a paid AI subscription. Guests choose their own AI
access by default. Fly charges for the computers that run the space
(Sprites). Shared provers cost extra and can be added later.

### Create the space

On Linux or macOS, have Python 3.10+, Bash, tar and a recent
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

Open a terminal in the `proof-friends` folder. Run this command and enter
a space name and your Sprites token when prompted. The space name is also
the host Sprite name. Use 1–50 lowercase letters, digits or hyphens,
starting and ending with a letter or digit. The name must be available
in your Fly organization.

```sh
bin/pf-host bootstrap
```

Setup can take several minutes. If interrupted, repeat the command on
the same computer with the same space name.

**Save the host link, username, password and recovery password** before
closing the terminal. The host Sprite name is your space name.

### Invite yourself first

Open the host link, sign in and choose the free AI option if available
or the suggested lightweight model. Try this in chat, replacing Ada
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
Ada’s workspace.”* Use **Save token** for credentials and give the
assistant the reference.

See [provider setup](docs/PROVISIONING.md#configure-proof-engines) for
the matching BYOM folder, provider account and image.

### Back up or close the space

After changes, download the encrypted backup under **Help** and keep it
outside the space. **Projects need a separate export.** Ask the assistant
to export them and download the files before removing guests.

To close the space, ask the assistant to retire it and report what
remains billable. [Delete the host](docs/PROVISIONING.md#recovery-and-retirement)
from your computer to finish.

## About this beta

Use non-sensitive examples with trusted collaborators. Hosts can
administer guest workspaces. The AI provider receives the conversation
and any files the assistant shares with it.

We tested Lean on Fly and Isabelle on Hetzner together. The full provider
browser sign-in and paid API requests still need testing. Personal Slurm
access is experimental. Shared HPC is unavailable.

If something fails, tell your host what you tried and what appeared.
Leave passwords and keys out of screenshots.

[Technical reference](docs/PROVISIONING.md) · [MIT license](LICENSE)

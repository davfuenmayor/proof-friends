# Invite a friend to ProofFriends

**We recommend setting up by chat.** You can start with just your friend’s
first name. The assistant can also help you change an existing setup.
[Manual instructions](#manual-setup) are available if you prefer them.

## Start here

1. On Linux or macOS, open the ProofFriends folder in Codex or Claude Code
   with permission to run local commands. If you’re reading this on GitHub,
   use **Code → Download ZIP**, unzip it and open the folder containing
   `AGENTS.md`.
2. Start a new chat there and paste the request below. Replace Alice with
   your friend’s name.
3. Answer in everyday language. “I don’t know, please recommend something”
   is fine.

```text
I want to invite Alice to ProofFriends. Please handle the setup for me.
Check what I already have and ask me one question at a time.
Explain what will cost money and wait for my approval before spending.
Once I approve, set it up, test it and draft Alice’s invitation.
```

## What you’ll need to do

- **Sign in when prompted.** Each friend needs a private computer called
  a Sprite. You’ll need a Fly.io account with Sprites 2 access. The assistant
  can guide you through missing tools and accounts as you go.
- **Decide who pays for chat.** For the easiest first visit, give each
  friend a separate OpenRouter key with a spending limit. Alternatively,
  they can use their own key or eligible ChatGPT account. Hosting and proof
  checks can incur separate charges.
- **Approve the plan.** The assistant will recommend where to check proofs
  and explain any ongoing costs or connections you need to keep running.
  Enter secrets privately when prompted. Never paste passwords or keys in chat.
- **Try the invitation.** Open the link in a private browser window, enter
  the supplied login and look for the chat or sign-in prompt. Send the
  draft invitation yourself and share the password separately.

## Come back to the same folder for help

You can start another chat with the [provisioning assistant](AGENTS.md).
For example, *“Alice can’t reach Isabelle. Check what’s wrong and keep her
files and login intact.”* Or *“Show me what’s still costing money for Ben.
Don’t change anything yet.”*

## Manual setup

Each friend gets a personal Sprites 2 workstation. Choose Slurm, Hetzner
or Fly independently for Lean and Isabelle. The examples pair Isabelle
on Slurm with Lean on Hetzner. Keep each friend’s workstation, worker
resources and private files separate.

The provisioner runs the following commands from this repository on Linux or
macOS with Bash, tar, curl, jq and a signed-in Fly CLI with Sprites 2 access.
Clone the selected `lean-byom` or `isabelle-byom` repositories alongside this
one. Each BYOM repository documents the prerequisites for its provider.
Provider credentials stay on the provisioner's machine.

### Install directly on a private Sprite

Use a fresh **Sprites 2** workstation per friend. Use Fly CLI 0.5.35 or later.
The installer uses native Sprites services and the default Ubuntu image.
The Fly CLI accepts a signed-in session or `SPRITE_TOKEN`. When set, the
token determines the organization regardless of `-o`.

The default image supplies Codex, Elixir, Mix and Git. Installation adds
Caddy, ttyd, tmux and Livebook, builds `pf` and copies the examples.
Run it before handing over the workspace. Use the refresh command below
for subsequent worker changes.

```sh
ORG=your-organization
FRIEND=ada
fly sprites create -o "$ORG" "$FRIEND" --skip-console
./sprite/install "$ORG" "$FRIEND"
```

## Choose workers

Follow just the provider sections you need. For each engine, run
`sprite/worker` with its matching image or Slurm config. It writes a
private shell file when ready. You can also [supply existing endpoints](sprite/endpoints.env.example)
or install a [personal client](#personal-accounts) for the friend's account.

Keep each friend’s endpoint files together outside the repository. Set
this path in the shell where you defined `ORG` and `FRIEND`.

```sh
WORKERS="$HOME/.config/proof-friends/$FRIEND"
mkdir -p "$WORKERS"
```

### Slurm with a provisioner account

Use a provisioner host that can reach both the cluster and the Sprite.
Check site policy for forwarding work to an external workstation. Configure
the BYOM login and compute-node SSH aliases, shared work directory, SIF or
pinned image and job limits as described in the engine's
`providers/hpc/README.md`. Use a separate work directory per friend.

Install OpenSSH once on the fresh Sprite and disable the package listener. The bridge
uses an authenticated command stream and needs no public SSH listener.

```sh
fly sprites exec -o "$ORG" -s "$FRIEND" -- bash -ec '
  sudo apt-get install -y --no-install-recommends openssh-server
  sudo systemctl disable --now ssh.socket ssh.service'
```

The following command stages the configured image, starts or reuses the
job and forwards it into the Sprite. Wait for `Ready`. **Keep it running**
and continue in a second terminal with the same `ORG`, `FRIEND` and `WORKERS`.
Use a separate terminal for each Slurm worker.

```sh
./sprite/worker isabelle "$WORKERS/isabelle.env" hpc "$HOME/isabelle.conf" "$ORG" "$FRIEND"
```

The cluster key stays on the runner. BYOM forwards the job to the runner's
loopback interface. [OpenSSH](sprite/worker) forwards that socket over
`fly sprites exec` to the Sprite's loopback interface on port 17882
for Isabelle or 17881 for Lean. No public compute-node port is required.
The connection can keep the Sprite awake.

Ctrl+C disconnects the tunnel. **The Slurm allocation continues** until
cancellation or walltime. Use the same config to inspect or stop the job.

```sh
../isabelle-byom/byom hpc --config "$HOME/isabelle.conf" status
../isabelle-byom/byom hpc --config "$HOME/isabelle.conf" stop
```

### Hetzner

Use a dedicated project per friend. Save its read/write token on the runner
and install `hcloud` and OpenSSH. Keep BYOM's generated SSH key and
`.known_hosts` file across runs. Supply an amd64 image pinned by digest
on first setup. BYOM creates a VM, stages the Podman service and configures
HTTPS or WSS through Caddy using automatic sslip.io DNS. For a private
registry, follow the engine's `providers/hetzner/README.md`.

```sh
IMAGE='REGISTRY/lean-byom@sha256:DIGEST' \
  ./sprite/worker lean "$WORKERS/lean.env" hetzner "$HOME/hetzner.token"
```

Omit `IMAGE` to start an existing VM. Stop it with the matching BYOM
CLI. Hetzner continues billing for an allocated VM until you destroy it.

### Fly

Use an existing app per friend with an app-scoped deploy token. Set
`IMAGE` on first creation. Each engine has its own Machine and can wake
independently. Omit `IMAGE` to start an existing Machine.

```sh
IMAGE='REGISTRY/lean-byom@sha256:DIGEST' \
  ./sprite/worker lean "$WORKERS/lean.env" fly your-app "$HOME/fly.token"
```

### Personal accounts

To let a friend use a personal cloud account, install the provider CLI
on the Sprite first. Run `./sprite/client "$ORG" "$FRIEND" isabelle hetzner`
for Hetzner with hcloud, or replace `hetzner` with `fly` for flyctl.
The friend supplies their own credentials privately to BYOM. Personal
deployment still requires access to the matching worker image.

A personal BYOM start result in `~/.config/proof-friends/lean.json` or
`isabelle.json` overrides that engine's provisioned endpoint. Keep these
files private. Empty the file on disconnect to prevent unintended fallback.
Remove it to restore the provisioned endpoint.

#### Slurm with the friend's own account

If site policy permits SSH from the Sprite, install the standalone BYOM
client for each selected engine after `sprite/install`. The client includes
its own setup guide. Isabelle also needs websocat, which this command
installs on the default x86_64 image.

```sh
./sprite/client "$ORG" "$FRIEND" isabelle hpc
./sprite/client "$ORG" "$FRIEND" lean hpc
```

With only personal accounts, run `./sprite/provision "$ORG" "$FRIEND"`
without endpoint files. This enables chat before any prover is connected.
The friend can then ask chat to guide setup. BYOM owns the cluster profile,
allocation and tunnel. The provisioner should supply site documentation
and the location of an accessible worker image. Check a proof after login.

## Hand over the workstation

For the easiest beta experience, give each friend a separate OpenRouter
key with a spending limit. Save the raw key in a private file. The command
below validates it and stores it on that friend’s Sprite. Anyone with
workspace access can read it. The friend needs only the URL and password.
Chat requests use `openai/gpt-5.4-mini` through OpenRouter. To select another
model, put its OpenRouter ID in `~/.config/proof-friends/model` on the Sprite
before first chat.

Omit `OPENROUTER_KEY_FILE` on a fresh workstation to let the friend enter
their own key or use ChatGPT. Pass all selected endpoint files together.
For a single prover omit the other file. Use only trusted endpoint files
because `sprite/destinations` sources them as shell code. Provisioning checks a real proof on each worker from the Sprite before
replacing the active settings. It registers browser services and checks
access before printing the URL, username and password.

```sh
OPENROUTER_KEY_FILE="$HOME/ada.openrouter.key" ./sprite/provision "$ORG" "$FRIEND" "$WORKERS/isabelle.env" "$WORKERS/lean.env"
```

### Multiple destinations for one prover

Give each endpoint file a short name. The first entry per prover is the
default. Each destination is checked before the new list is activated.
For two Isabelle workers, the handover command could look like this.

```sh
./sprite/provision "$ORG" "$FRIEND" Fly="$WORKERS/fly.env" HPC@FAU="$WORKERS/fau.env"
```

Chat reads `pf overview --json`. Asking to use HPC@FAU runs
`pf --via HPC@FAU isabelle check FILE.thy` for that check. Refresh with
the complete list in the same order. Only name destinations you prepared.

### Refresh connections

After a lost tunnel or changed Isabelle password, rerun the affected
`worker` command, then refresh with the **complete** selection. This keeps
the browser login, services and projects in place. If setup failed after
creating resources, inspect them with the relevant BYOM CLI. ProofFriends
never destroys workers automatically.

```sh
REFRESH_ONLY=1 ./sprite/provision "$ORG" "$FRIEND" "$WORKERS/isabelle.env" "$WORKERS/lean.env"
```

From the workstation, `pf status` shows configuration without contacting
workers. `pf status --probe` tests connectivity and can wake workers.
A Kimina health check alone cannot verify the API key. Use a real example
to test end to end.

## Invite the friend

Open the printed URL in a private browser window. Check that the password
works and the chat or sign-in prompt appears. Close the window without
signing in. Send each friend only their URL, username and browser password
using the [invitation](INVITATION.md). Adapt the invitation if they supply their own key.
The provisioner has administrative access to the workstation.

To check the configured provers from the actual workstation, run this
from the ProofFriends repository. It submits three examples per engine.

```sh
fly sprites exec -o "$ORG" -s "$FRIEND" --no-port-forward --stdin -- bash -s <test/smoke
```

## Read a check result

| Exit code | Meaning |
| --- | --- |
| `0` | The prover accepted the file. |
| `1` | The prover rejected the file or the check found a proof hole. |
| `2` | The command, input, or worker failed. |

Use `--json` for source positions where available, the source SHA-256, elapsed
time, and the outcome. Lean reports proof holes through Kimina. Isabelle's
interactive server accepts `sorry`, so the CLI marks an otherwise accepted
theory containing that word as incomplete, even in a comment. Review the
axioms and formal statement separately.

ProofFriends checks one file per request. Isabelle starts a HOL session, uploads
the theory, and stops the session after the check. Lean uses Kimina's
`/api/check` API and the worker's pinned Mathlib. The workers are for trusted
users because prover input can execute code.

## Back up the project directory

The commands below export everything under `/workspace/projects`, including
notebooks, Git history, and saved reports. Restore that archive on a
provisioned Sprite. Keep the archive wherever you keep your project backups.

```sh
fly sprites exec -o YOUR-ORG -s YOUR-SPRITE --no-stdin -- tar -C /workspace -czf - projects > projects.tar.gz
fly sprites exec -o YOUR-ORG -s NEW-SPRITE --stdin -- tar -C /workspace -xzf - < projects.tar.gz
```

## Develop and test

The [chat instructions](sprite/chat.md) become `/workspace/projects/AGENTS.md`
on the Sprite. [The launcher](bin/pf-chat) supplies a first name and a
passive inventory on a fresh chat. The Elixir CLI selects an endpoint
on each invocation. BYOM owns remote worker creation and lifecycle.

Build with Elixir 1.20, OTP 28+, Hex and Git. The provider test uses
stand-ins for the cloud commands and real loopback SSH forwarding. It
requires Bash, jq, curl, OpenSSH client and server, Python 3 and free
ports 17881 and 17883. On Linux, ensure the OpenSSH runtime directory exists.

```sh
mix deps.get --check-locked
mix format --check-formatted
mix test
MIX_ENV=prod mix escript.build
./test/providers
```

For live checks, export a trusted endpoint file and run the smoke test
for the configured engines. A Slurm endpoint must be reachable from the
host running this test. Each check can consume worker resources.

```sh
set -a
. "$WORKERS/lean.env"
set +a
PATH="$PWD:$PATH" ./test/smoke examples
```

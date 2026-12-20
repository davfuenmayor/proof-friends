# Invite a friend to ProofFriends

**We recommend setting up by chat.** You can start with just your friend’s
first name. The assistant can also help you change an existing setup.
[Manual instructions](#manual-setup) are available if you prefer them.

## Start here

Use a computer you trust and a private terminal session. If you paste
a credential into chat, anyone with access to the saved conversation
may be able to use it.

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

- **Connect your account.** Each friend needs a private computer called
  a Sprite. The assistant checks for existing Sprites 2 access first.
  If you need to sign in, it gives you a Fly link to open in your browser.
  You can ask to use a Sprites token instead if you prefer narrower access.
- **Decide who pays for chat.** For the easiest first visit, give each
  friend a separate OpenRouter key with a spending limit. Alternatively,
  they can use their own OpenRouter key. Hosting and proof
  checks can incur separate charges.
- **Approve the plan.** The assistant will recommend where to check proofs
  and explain any ongoing costs or connections you need to keep running.
- **Try the invitation.** Open the link in a private browser window, enter
  the supplied login and look for the chat or sign-in prompt. Send the
  draft directly to your friend. It includes the browser password.

## Credential guidance

If you already saved a token, tell the assistant where to find it.
Otherwise ask it to prepare a file you can open in your text editor.
Paste the token there and save.

- **A temporary token for one disposable Fly app** can still start paid
  machines or change that app. If you accept that risk and the token expires
  soon, you can paste it into the provisioning chat. Revoke it after setup.
- **A Sprites token covering several workspaces or a Hetzner project token
  with write access** can affect other people’s work. Keep these private,
  even if they expire soon.
- **An OpenRouter key** lets someone spend your credit. Use a separate
  capped key per friend and keep it active while they need chat.
  If you accept the risk of chat history, you can paste a dedicated
  low-budget key directly into the provisioning chat. A recurring limit
  renews the amount available to spend.
- **Passwords, SSH private keys and recovery codes** belong outside chat.
  A public SSH key is fine to share.

If you’re unsure, tell the assistant where you created the token and what
permissions you selected. It can advise you without seeing the value.

## Come back to the same folder for help

You can start another chat with the [provisioning assistant](../AGENTS.md).
For example, *“Alice can’t reach Isabelle. Check what’s wrong and keep her
files and login intact.”* Or *“Show me what’s still costing money for Ben.
Don’t change anything yet.”*

## Manual setup

The provisioner assistant runs [bin/pf](../bin/pf) on Linux or macOS.
Use the same commands yourself if you prefer. The separate `pf` inside
the Sprite checks proofs. It cannot administer workstations.

You need Python 3.10+ (standard library), Bash, tar, curl, jq and Fly CLI
with Sprites 2 access. Use a recent Fly CLI with JSON inventory and labels
(tested for discovery with 0.5.38). A Fly login or `SPRITE_TOKEN` works.
The token determines the organization even with `-o`. In Podman, pass an
exported token with `-e SPRITE_TOKEN` and **persist the configuration
directory** between runs. A disposable container loses the manifest
unless you mount that directory.

Clone the current `lean-byom` or `isabelle-byom` alongside ProofFriends
for the engines you manage. Use versions supporting `status --inventory`
and `BYOM_OWNER`. Follow their provider guides for prerequisites. PF
uses existing Fly apps, Hetzner projects and cluster accounts.

### Describe the workspace

Prepare a JSON file outside the repository. Use absolute paths to files
on the runner. The example uses an existing Fly app for Lean and a Slurm
profile for Isabelle. Replace the placeholders, including the complete
image digest, and omit anything you don’t need.

```json
{
  "org": "your-sprites-organization",
  "openrouter_key": "/home/me/ada.key",
  "workers": {
    "lean": {
      "provider": "fly",
      "app": "ada-provers",
      "token": "/home/me/ada-fly.token",
      "image": "registry.example/lean-byom@sha256:REPLACE_WITH_64_HEX_DIGITS"
    },
    "isabelle": {
      "provider": "hpc",
      "config": "/home/me/ada-slurm.conf"
    }
  }
}
```

Choose one managed worker per engine. You can also supply existing
connections and personal clients. The order of connections determines
the default for each prover.

- **Fly** uses an app-scoped deploy token and pinned image. Both engines
  can share the app. Each gets its own Machine.
- **Hetzner** uses `"provider": "hetzner"` with `token` and `image`. Omit
  `app`. Use a project per friend and install hcloud and OpenSSH. Keep
  BYOM's generated SSH key and known hosts on the runner. BYOM uses sslip.io.
- **Slurm** uses `"provider": "hpc"` and `config`. Give each friend a
  separate shared work directory. Follow site rules for SSH forwarding.
  Install tmux and OpenSSH on the runner. PF keeps the bridge in a detached
  tmux session. Leave the runner online. Closing the browser or losing
  the runner does not cancel the allocation. If `status` reports a disconnected
  bridge, rerun `bin/pf start FRIEND` while the job is active. BYOM reuses
  that job. Once it expires, starting again may allocate a new one.
  For Isabelle, install websocat on the runner. Each BYOM checkout
  has a `providers/hpc/README.md` and an FAU example beside it.
- **Existing workers** go in a top-level list such as
  `"endpoints": ["Fly=/home/me/fly.env", "HPC@FAU=/home/me/fau.env"]`.
  These [trusted shell files](../sprite/endpoints.env.example) are sourced
  locally. PF checks their connections but never stops or destroys them.
  Managed connections come first. Use unique labels per engine.
- **Personal accounts** use a top-level field such as
  `"clients": {"isabelle": "hpc"}`. The friend completes setup from chat.
  For personal Fly or Hetzner clients the provider CLI must already be on
  the Sprite. PF does not control the friend’s allocations. A personal
  endpoint takes precedence. An empty override prevents fallback.
- **Chat** uses a dedicated OpenRouter key file if supplied. Anyone with
  workspace access can use the key. Omit it to let the friend enter
  their own key in the browser. OpenRouter validates it and OpenCode
  saves it on the Sprite.
  To replace a provisioned key, update the same file and run
  `bin/pf start FRIEND --refresh`. This restarts OpenCode.
- **Models** are restricted to GPT-5.4, DeepSeek V4 Pro and Gemini 3.1 Pro
  Preview via OpenRouter. All support reasoning and tool calls.
- **Livebook** is optional. Add `"livebook": true` to install it.
  The Sprite needs npm for OpenCode’s pinned plugin. The provisioner
  doesn’t need Node or npm.

### Create and start

Pass the friend’s name in quotes to `create`. ProofFriends uses the first
name and the last surname’s initial for the Sprite, browser login and
private directory. Chris becomes `chris` and Gottlob Frege becomes
`gottlobf`. Use the printed username for later commands. If it’s taken,
supply a unique username such as `gottlobf2` instead.

Creation installs the workstation
and stages the managed workers. Starting it checks the connections from
the Sprite and enables password-protected browser access. Both can incur
charges. Run from the repository root.

```sh
bin/pf create "Ada" --config "$HOME/ada.json"
bin/pf start ada
bin/pf status ada
```

Keep `~/.config/proof-friends/ada/` private and backed up. PF honors
`XDG_CONFIG_HOME`. The manifest stores the plan, ownership markers,
identifiers and progress. Adjacent files hold credentials and login
details. Protect those files like shell access. Keep the runner’s
separate SSH configuration and provider token files available too.

In a new session, use the same name and configuration directory. Retry an
interrupted command. PF will refuse to adopt a workspace by name alone.
The recorded plan is fixed for this beta. Do not edit the manifest.
Use a fresh name after retirement. Older workspaces without a manifest
cannot be managed through this CLI.

### Maintain a workspace

`status` reads provider inventories without probing proof servers.
`stop` preserves data. Requests can wake a stopped Sprite. Stopped
Hetzner VMs remain billable. Use `start` to resume work.

```sh
bin/pf stop ada
bin/pf start ada
```

After a lost connection, changed Isabelle password or key rotation,
replace any changed file at its original path and force a fresh check.
This may wake workers. Failed endpoint checks leave the previous
selection in place.

```sh
bin/pf start ada --refresh
```

## Invite the friend

Open the link from the login file in a private browser window. Check
that the password works and chat or the OpenRouter key field appears. Close the window without
sending a message. Include the URL, username and browser password together in
the [invitation](templates/invitation.md). Adapt the sign-in instructions if the
friend supplies their own key.
The provisioner has administrative access to the workstation.

Leave the workspace started after sending the invitation. Sprites and
Fly workers can sleep and wake on demand. An explicit `bin/pf stop` pauses
workers and can prevent automatic wake. The Fly deployment token can
expire before the friend arrives. Keep the OpenRouter key active.

For Slurm, check that the allocation and bridge will still be available
when the friend starts. Arrange a time together if the job is short.
Hetzner continues billing while the server exists.

To check the configured provers from the actual workstation, run this
from the ProofFriends repository. Set `ORG` and `FRIEND` to the organization
and Sprite name first. It submits three examples per engine.

```sh
fly sprites exec -o "$ORG" -s "$FRIEND" --no-port-forward --stdin -- bash -s <test/smoke
```

## Retire a workspace

Confirm which work to back up and whether the friend has personal jobs
that need stopping before losing access. Check the inventory first.

```sh
bin/pf status ada
```

To remove just the managed Isabelle worker and retain other connections,
use the engine selector.

```sh
bin/pf destroy ada --engine isabelle
```

To permanently delete the entire workspace, including the friend’s files
and all remaining managed workers, run the following command.

```sh
bin/pf destroy ada
```

PF delegates each worker to BYOM and verifies removal before deleting
the Sprite. If teardown fails, preserve the runner files, fix the problem
and repeat the same command. Keep the manifest as a record. External
endpoints, parent apps, projects, provider keys and tools stay in place.
Review remaining charges and revoke unused dedicated credentials separately.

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

The [chat instructions](../sprite/chat.md) become `/workspace/projects/AGENTS.md`
on the Sprite. On the first message OpenCode chooses a name and runs
`pf overview --json` without waking workers. The Elixir CLI selects an endpoint
on each invocation. BYOM owns remote worker creation and lifecycle.

Build with Elixir 1.20, OTP 28+, Hex and Git. The provider test uses
stand-ins for the cloud commands and real loopback SSH forwarding. It
requires Bash, jq, curl, tmux, OpenSSH client and server, Python 3 and free
ports 17881 and 17883. On Linux, ensure the OpenSSH runtime directory exists.

```sh
mix deps.get --check-locked
mix format --check-formatted
mix test
MIX_ENV=prod mix escript.build
./test/providers
./test/lifecycle
python3 test/uploads.py
```

For live checks, export a trusted endpoint file and run the smoke test
for the configured engines. A Slurm endpoint must be reachable from the
host running this test. Each check can consume worker resources.

```sh
set -a
. "$HOME/.config/proof-friends/ada/managed-lean.env"
set +a
PATH="$PWD:$PATH" ./test/smoke examples
```

### Test a browser invitation

Use a disposable workspace with a configured prover. For personal sign-in,
set `OPENROUTER_KEY_FILE` to a test key file. Otherwise provision the key
ahead of time.
The [browser test](../test/browser.cjs) submits a paid chat request, uploads
two examples and checks for both saved verdicts after reconnecting.
It requires Node and Playwright only on the test machine. Run it from
the repository root with the private login file. Replace `lean` with
`isabelle` for Isabelle.

```sh
npm install --prefix tmp/browser playwright@1.66.1
tmp/browser/node_modules/.bin/playwright install chromium
NODE_PATH="$PWD/tmp/browser/node_modules" node test/browser.cjs ~/.config/proof-friends/ada/login lean
```

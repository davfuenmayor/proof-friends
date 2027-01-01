# ProofFriends host guide

[Bootstrap](../README.md#1-bootstrap-your-space) creates the space on Fly.
After that, use your host link in a browser to manage it. Each guest gets a
separate workspace. Invite yourself as a guest for your own mathematical work.

## Administer your space

### Invite yourself first

Open your host link and sign in. **Tokens** lists the credentials you gave
during bootstrap. See [chat credentials](#chat-credentials) for model defaults and provider options.

When you invite someone, the assistant asks before sharing your AI key.
Guests who receive it can spend its credits. They can also use their own
provider. Try this in chat, replacing Ada with your name.

> Invite me as Ada with my own AI access. Test my
> workspace. Ask me before creating anything billable.

1. Follow setup progress in **Space**. Under **Invitations**, select your
   name and username. Copy the full invitation or just the link, username
   or password. Try the guest link in a private browser window to stay
   signed in as host.
2. [Try chat and upload a file](GUEST.md). Ask your assistant to prepare
   the solvers you want and try them in Editor or Explore.
3. Ask the host assistant to invite your friends. Send each person only
   their own invitation. It includes their password.

For a guest who uses several tools, ask for a [resource recommendation](#guest-resources)
when inviting them. For example, *“Chris uses Isabelle and OSCAR. Suggest RAM
and CPU limits before creating the workspace.”*

### Prepare solvers

Guests can use solvers in Editor, including Isabelle, Lean, Agda, Rocq,
HOL4, OSCAR and SageMath. Explore also offers logic solvers in Livebook.
Tell the host assistant which ones to prepare before you send the invitation.
Guests can add others later. Allow a few GiB for Lean or Isabelle and
extra time for the Isabelle download and the HOL4 and Rocq builds.

### Add a remote prover

For Lean and Isabelle, you can also share a separate machine for checking proof files.
This is called Bring Your Own Machine (BYOM). Ask the host assistant to set
one up on Fly or Hetzner.
For example, *“Set up Lean on Fly. Tell me what you need, then test
Ada’s workspace.”* Use **Tokens** to save and label credentials. Tell the assistant which provider or label to use. Removing a saved entry removes only that inbox copy.

See [provider setup](#configure-proof-engines) for
the provider account and image. Bootstrap installs the BYOM tools. The host can fetch missing tools later.

### Update or close the space

Use your setup computer to [update the space](#update-a-space). To close it,
ask the host assistant to retire the space and report what remains billable.
[Delete the host](#recovery-and-retirement) from your computer to finish.

## Beta status

Lean and Isabelle have been tested in a space on Fly and Hetzner. A guest
used OpenCode with OpenRouter to check an Isabelle proof on Fly. Personal
Slurm access is experimental; shared HPC is not yet available. Recovery has
been tested for an empty space, but not yet with guests and workers. Restoring
shared projects needs manual steps.

## Bootstrap options

Your Fly organization needs [Sprites 2](https://docs.fly.io/sprites/quickstart).
You can also get a token from the [Fly dashboard](https://fly.io/dashboard).
Choose your organization and open **Sprites → Tokens**. Give the token
permission to manage Sprites, services and grants. The host needs admin
rights to configure browser access. [Scoped Sprites tokens](https://docs.fly.io/sprites/sprites-2/scoped-tokens)
limited to a space's Sprites cannot change URL settings. Use a dedicated
organization to isolate a space. Anyone with host shell access can read
the token and administer the organization's Sprites.

Your space name doubles as the host Sprite name. Choose an available name
in your organization using 1–50 lowercase letters, digits or hyphens.
Start and end with a letter or digit. Guest links include the space and
guest names plus a short organization identifier.

Run `bin/pf-host bootstrap "space-name"` on the setup computer. Supply
the Sprites token at the prompt, with `--token FILE` or via `SPRITE_TOKEN`.
Paste it on one line at the prompt; token files and environment variables may
contain spaces or line breaks.
Use `--host-name "Ada Lovelace"` to supply your name in advance.
The host username is derived from it, just like guest usernames.
Chris becomes `chris` and Ada Lovelace becomes `adal`. Guests’ assistants also receive your name.
Bootstrap lists all supplied credentials under **Tokens**. It connects the
host AI key using the [same defaults as guests](#chat-credentials). Without
a key, host chat starts with Big Pickle when available. For other
providers or incomplete setup, choose the provider and model in chat.
Saving a Fly or Hetzner token does not create a worker. Each guest configures
personal HPC access.

Bootstrap saves your login in `output/<space-name>/host/login` and the setup
record in `output/<space-name>/manifest.json` inside the checkout. If interrupted,
repeat the command from this checkout with the same space name. The first
use of an older setup moves its record and login here automatically.

Git ignores `output/`. **Deleting the checkout deletes your local login and
setup record.** To move to another computer, copy the space’s folder into
the new checkout’s `output/`. Use separate checkouts for spaces with the
same name in different Fly organizations.

## Guest notebooks

Guest setup builds Livebook 0.19.13 alongside the editor. Updates reuse the
installed version. Opening a notebook starts one loopback server per guest,
behind the existing browser login at `/livebook/`. It shares the guest’s
project files and can invoke `pf-guest`. Closing a tab leaves sessions running.
Save work and use Livebook’s **Shut Down** before updating the space.

## Update a space

In the checkout containing the space’s `output/` folder, pull the latest code and run
`bin/pf-host update space-name`. Use the same Sprites token options as
bootstrap. The local setup record identifies the host. The host checks
guest ownership before updating each workspace.

Ask guests to save their work and finish terminal jobs first. The update
wakes each Sprite and restarts browser services. It keeps projects, logins,
AI settings, editor preferences and prover connections. Workers stay as
they are. If interrupted, repeat the command. Reload open tabs afterwards.

## Reading Space

**Space** shows the last recorded setup. **Configured** means a guest has
completed setup or a prover has connection details. **Pending** means setup
is unfinished. **Unavailable** can indicate a stopped prover, missing
credentials or a resource missing at the last inventory check. Ask the
assistant to check status or test a guest for a live result.

Open **Space** during provisioning to follow progress. Guests see their own
configured destinations and the versions supplied by the host. Opening the
panel uses local metadata. **Refresh shared files** runs `pf-share get` on
the guest and may wake the host. Publishing remains explicit.

## Host commands

Run these commands **on the host**. The host agent uses `pf-host` from
`~/proof-friends/bin`. Guests use `pf-guest overview` to discover local tools
and remote destinations, and `pf-guest` to check files remotely. Inspect
`pf-host status` before making changes. It reads provider inventory without
sending proofs. Reuse resources whose ownership matches the manifest.

| Request | Command |
| --- | --- |
| Invite using the shared key, or personal sign-in if none | `pf-host invite "Ada Lovelace"` |
| Invite and prepare the guest’s preferred tools | `pf-host invite Chris --prepare lean agda` |
| Choose resources for a new guest | `pf-host invite Ada --prepare isabelle oscar --ram 16 --cpus 4` |
| Check configured limits without waking a guest | `pf-host status ada` |
| Change only the RAM limit | `pf-host resize ada --ram 16` |
| Give a guest’s assistant context the host wants to share | `pf-host invite "Ada" --about "Interested in number theory"` |
| Use a dedicated key or require personal sign-in at invitation | `pf-host invite Chris --key FILE` or `pf-host invite Chris --personal` |
| Prepare local tools after inviting a guest | `pf-host prepare USERNAME lean hol4` |
| Check login, OpenCode, sharing and all active proof destinations from a guest | `pf-host test adal` |
| Prepare shared workers from a JSON plan | `pf-host configure FILE` |
| Start workers and apply settings to guests | `pf-host start` or `pf-host start lean` |
| Refresh credentials and rerun checks | `pf-host start --refresh` |
| Pause compute or remove one deployment | `pf-host stop`, `pf-host stop lean` or `pf-host destroy lean` |
| Remove a guest and delete their private files | `pf-host remove adal` |
| Save or restore your workspace | **Help → Download workspace** or **Restore workspace** |

The workspace test may wake workers. It checks guest login, OpenCode, installed editor extensions,
shared repository access and each active proof destination. PF sets up
the shared repository automatically on the first invitation.
Expect each prover to accept a valid proof, reject a false one and flag
an unfinished one. Without a worker, proof checks are skipped.

### Guest resources

Tell the host assistant what your guest works on. It can suggest tools
and resources in the same conversation. New guests get an **8 GiB RAM
limit and 4 vCPUs**. Fly sets the disk default. Increase resources when
the guest’s workload needs them. The host Sprite and remote provers are
sized separately.

Use `--ram` (GiB), `--cpus` (vCPUs) and `--disk` (GiB) with `invite` or
`resize`. Omitted limits stay unchanged on resize. Disk can only grow.
[Fly applies changes at the next cold start](https://docs.fly.io/flyctl/cmd/fly_sprites_config_update).
Active sessions continue. Let the Sprite sleep before trying the new limits.
[Fly bills RAM by usage up to 16 GiB](https://fly.io/blog/sprites-2/).
Above that, it bills reserved RAM while the Sprite runs.

### Preparing local tools

Choose from `lean`, `isabelle`, `rocq`, `hol4`, `agda`, `sage` and `oscar`.
SageMath and OSCAR each need several GB of disk space. [OSCAR](https://www.oscar-system.org/install/)
also needs 6 GB of **available RAM** to install. A configured limit is
not a reading of free RAM. If the limit is adequate, let other heavy tasks
finish. An installation failure leaves the invitation valid. Retry only
the affected tool with `pf-host prepare ada oscar`.

Editor includes support for the solvers listed above. The guest can ask chat to
[install a tool](../sprite/provers.md) later. Editor and chat share
`/workspace/projects` on the guest Sprite and use the same browser login.

New workspaces start empty. Guests can open examples in Editor, import
files into `uploads/` or fetch the space’s shared work into `shared/`.

Adding or removing a shared worker updates existing guest workspaces.
Guests keep their link, login and conversation.

Offer an archive before deleting data. Use the generated username for
removal. PF lowercases the first name and adds the surname initial when
provided. Ada Lovelace becomes `adal`. If status shows an unfinished
invitation, retry the same invite with the original name and key choice.
Run installations in a durable terminal session if a chat tool
has a short timeout. A command in progress holds a lock. Retry after it
finishes. Never bypass PF with destructive provider commands.

### Chat credentials

For individual sign-in, leave the key out. If no free model is available,
the host can still open **Terminal** in the browser and run
`pf-host invite "Ada" --personal`. The invitation appears under **Invitations**.
This creates a billable guest Sprite.

Guests can use the free option, sign in with a supported AI provider or
use an API key. OpenCode supplies the provider and model lists. Start
with the suggested model.
Choose Anthropic for Claude or Alibaba for Qwen. For Amazon Bedrock,
use a Bedrock API key, the AWS region and a model available there.
Services requiring extra setup such as AWS profiles need separate configuration.

Ask before sharing a saved key with a guest. Pass its **AI provider** inbox
file directly to `--key`. PF stores a copy with the guest’s setup on the
host, outside the ZIP. Deleting the inbox entry leaves that copy in use.
PF checks both personal and shared key files before forwarding them.
Keep management tokens separate from AI keys.

For host-funded access, use `--key FILE` per guest or set `chat_key` to
an absolute file path in the space plan. Both accept a plain
OpenRouter, OpenAI or Anthropic key. PF selects the latest available GPT Terra
for OpenRouter and OpenAI, or Claude Sonnet for Anthropic. Guests without a
host key start with `opencode/big-pickle` when available and can connect their
own provider. Free model availability may change.

For another provider or a specific model, use a JSON file, for example
`{"model":"openai/gpt-6.1-terra","key":"YOUR_KEY"}`. Bedrock also accepts
`"region":"us-east-1"`. Choose an available model from OpenCode's catalog.
Confirm access with a chat message; the workspace test sends no model requests.

### Configure proof engines

Bootstrap installs the BYOM management tools on the host Sprite.
If needed, `pf-host configure` installs the matching tools again. It downloads
a tested revision from the public BYOM repository and reuses a compatible
existing checkout.
No access to the bootstrap computer is needed. If the download fails,
check the host's network access and retry. Building an image requires a
full BYOM checkout and the relevant provider's build tools. The installed
checkout is on the host; follow the BYOM build guide there if no suitable
image exists. Fly builds remotely. Ask the host only for the necessary
provider access and decisions.

Keep provider tokens, endpoint files and model keys inside
`~/.config/proof-friends/space/` and save them separately for recovery.
Use absolute paths. For worker credentials, confirm the purpose and copy the matching file from
`~/.config/proof-friends/inbox/<reference>.token` to its intended location
without displaying the value.

For an existing Fly app, run the following in a terminal signed in to
Fly. Replace `byom` with the app name. The token grants access to all
Machines in that app for four hours. Copy the full output, including
`FlyV1 `, into **Tokens** on the host. Tell the assistant the app
name and token reference. Renew it when you next need to manage workers
after expiry. Guest proofs use separate credentials.

```sh
fly tokens create deploy --app byom --expiry 4h
```

If you do not have an app, sign in with `fly auth login` and create one with
`fly apps create APP --org ORG`, using an available app name and your Fly
organization. Use one app per space. Four hours is the suggested window
for setup. Extend it only if needed. Fly defaults to 20 years without `--expiry`.

To build an image, follow the [Lean build guide](https://github.com/davfuenmayor/lean-byom/blob/main/providers/fly/README.md)
or [Isabelle build guide](https://github.com/davfuenmayor/isabelle-byom/blob/main/providers/fly/README.md)
in the corresponding checkout. Use an existing app with public addresses.
Keep the full registry reference including `@sha256:` and the digest.
Also record the prover `version` from that build. The pinned BYOM sources
use Lean `4.26.0` and `Isabelle2026`. Check custom images separately.
Guests see these labels by destination in `pf-guest overview --json` and
can pin the same release locally. Omit an unknown version until confirmed.
Replace expired credentials at the same private file path.

The following example adds a Fly worker. Replace the image digest and
token path. One space can manage a Lean and an Isabelle worker. They can
run on different providers. Workers on the same provider share an app
or project. Supply an existing app token or a
project token with write access. For Hetzner use provider `hetzner` and
omit `app`. The host assistant can install hcloud and OpenSSH if needed. Hetzner charges for stopped
VMs. Caddy on the VM handles guest traffic. For a private registry,
set `BYOM_REGISTRY_AUTH_FILE` on the host for `pf-host configure`. Point it to
a registry auth file. Large images can take several minutes to download.
Keep HPC access personal. PF cannot provision shared Slurm workers.

```json
{
  "workers": {
    "lean": {
      "provider": "fly",
      "app": "byom",
      "version": "4.26.0",
      "token": "/home/sprite/.config/proof-friends/space/fly.token",
      "image": "registry.fly.io/byom@sha256:REPLACE_WITH_64_HEX_DIGITS"
    }
  }
}
```

For existing workers supply `"endpoints": ["Lab=/absolute/path/worker.env"]`.
Supply `LEAN_VERSION` or `ISABELLE_VERSION` for each known release.
Use trusted [endpoint files](../sprite/endpoints.env.example) only. They
are sourced as shell code. Use HTTPS for Lean or WSS for Isabelle. A
loopback endpoint from a local Slurm tunnel cannot work on other Sprites.
PF never manages borrowed workers. Supply the entire external list on
replacement. Use an empty list to detach all. Run `pf-host start` to apply.

Each changed destination list is tested on the guest’s workstation before replacing
the old one. A restarted Isabelle worker can change its password. Refresh
the external file if applicable and run `pf-host start --refresh`. Confirm a
real proof on each destination before saying it works. Keep compute
available for delayed invitations. Never keep a host terminal open just
to support guests.

## Recovery and retirement

**Help → Download workspace** creates a fresh ZIP on demand. Save work and
pause edits, sharing and setup first. The ZIP is readable without a password.
It includes projects, Git history, chat, settings, the space manifest and
shared repository. Secrets pasted into chat, files or settings remain readable.
Each guest downloads their own ZIP before removal.

**Save access details separately.** The ZIP excludes the token inbox,
Sprites and cloud tokens, SSH keys, saved provider logins, worker credentials
and guest invitations. Keep copies of any keys you cannot reissue. Older
ZIPs with credential files are rejected on restore.

**Help → Restore workspace** accepts the same role's ZIP. Matching top-level
project folders are replaced as a whole. Other top-level projects remain.
The current login, Sprite identity, membership and active Sprites token
stay in place. Restore does not publish guest edits. Installed tools, links
to other locations, running processes and unsaved buffers are outside the ZIP.
Restart open sessions after restore. Expired tokens still need renewal.

To replace a lost host, bootstrap a fresh host in the same Fly organization.
Restore the host ZIP there. Ask the assistant to check which credential
files the space manifest references. Supply the required keys, tokens and
external endpoint files at those paths. Ask host chat to run `pf-host status` and check
the surviving guests and workers. After review, run
`pf-host resume --confirm "original-space-name"` and `pf-host start` to
reconnect sharing and refresh guest access. A missing resource blocks resume.
Keep the replacement host's URL and login.

For permanent removal, download the workspaces first. On the host run
`pf-host retire --confirm "space-name"`. This deletes guests and managed engines,
and disables access to shared files. The shared repository remains on the host
until the host is deleted. Parent apps, projects, borrowed endpoints and keys
remain. If a deletion is pending, repeat the same command. PF checks
progress before retrying. To remove the last host from outside it, use
`bin/pf-host delete-host "space-name"` on the bootstrap computer or supply
the host Sprite name from another computer. Use `--token FILE`
or `SPRITE_TOKEN`, or enter the token when prompted. PF checks retirement first.

## Development checks

From the repository root, install Elixir dependencies with `mix deps.get`,
then run the local checks. The lifecycle test uses simulated provider
commands; it does not create cloud resources. It also needs Python, Bash,
`jq` and tar.

```sh
mix test
mix format --check-formatted
python3 test/byom_install
python3 test/lifecycle
test/update
test/hol4
test/lean
test/provers
python3 test/uploads.py
python3 test/workspace.py
shellcheck sprite/{bootstrap,destinations,install,personalize,provision,service,share} test/smoke test/update test/hol4 test/lean test/provers
```

To check the [mathematical tools guide](../sprite/tools.md), run
`python3 test/tools.py` from the checkout. This downloads Clingo, Egglog,
SWI-Prolog and Rudof on first use. It runs four Elixir examples
and both investigation scripts in temporary directories. Guest setup
copies the guides and examples,
including the [Loge](https://github.com/jcschuster/loge)
[notebooks](../examples/README.md#logic-engines).
The notebooks fetch their dependencies on first use.

To check the examples and their formal proofs on a guest with Isabelle, run
the following from the checkout on your computer. Replace `GUEST` with
the guest Sprite name. This can wake the guest and its Isabelle worker.

```sh
fly sprites exec -s GUEST --no-port-forward --stdin -- bash -c \
  'python3 - "$HOME/.local/lib/proof-friends/tools.md" --isabelle' < test/tools.py
```

With Playwright and Chromium, `node test/interface.cjs` checks both mobile
and desktop layouts locally without credentials.

With Caddy installed, `python3 test/caddy.py` checks browser authentication
and access to Livebook Smart Cell assets using a local mock server.

For a live space, `pf-host test USERNAME` checks its guest workspace and
configured provers. This can wake workers; it does not send a chat message.
The browser tests need Playwright and Chromium on the test computer. Supply
private files containing the host login printed by bootstrap and the guest invitation. The first
test emulates a mobile browser and uses the guest username; the second sends
a model request and may incur charges. The third imports and evaluates a notebook
and shuts down Livebook. The fourth checks Loge Smart Cells and downloads their
dependencies on first use. The last publishes a test file shared between two
guests. Use a disposable space for these tests.

```sh
node test/mobile.cjs HOST_LOGIN_FILE GUEST_USERNAME
node test/browser.cjs GUEST_INVITATION_FILE
node test/livebook.cjs GUEST_INVITATION_FILE
node test/smartcell.cjs GUEST_INVITATION_FILE
node test/sharing.cjs HOST_LOGIN_FILE GUEST1_INVITATION_FILE GUEST2_INVITATION_FILE
```

# ProofFriends host reference

## Bootstrap options

Run `bin/pf-host bootstrap "space-name"` on the setup computer. Supply
the Sprites token at the prompt, with `--token FILE` or via `SPRITE_TOKEN`.
Paste it on one line at the prompt. Token files and environment variables may
contain spaces or line breaks. Supply your name with `--host-name "Ada Lovelace"`
or enter it when asked. Interactive setup skips optional keys by default.
Scripted setup skips those prompts entirely.
The host username is derived from it, just like guest usernames.
Bootstrap lists all supplied credentials under **Tokens**. It connects the
host AI key using the [same defaults as guests](#chat-credentials). For other
providers or incomplete setup, choose the provider and model in chat.
Fly and Hetzner setup can wait until you need a prover. Each guest configures
personal HPC access.
The retry record and login live under
`~/.config/proof-friends/bootstrap/` (or `XDG_CONFIG_HOME`).

## Guest notebooks

Guest setup builds Livebook 0.19.13 alongside the editor. Updates reuse the
installed version. Opening a notebook starts one loopback server per guest,
behind the existing browser login at `/livebook/`. It shares the guest’s
project files and can invoke `pf-guest`. Closing a tab leaves sessions running.
Save work and use Livebook’s **Shut Down** before updating the space.

## Update a space

On the computer that bootstrapped the space, pull the latest code and run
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
`~/proof-friends/bin`. The guest’s `pf-guest` checks proofs only. Inspect
`pf-host status` before making changes. It reads provider inventory without
sending proofs. Reuse resources whose ownership matches the manifest.

| Request | Command |
| --- | --- |
| Invite using the shared key, or personal sign-in if none | `pf-host invite "Ada Lovelace"` |
| Give a guest’s assistant context the host wants to share | `pf-host invite "Ada" --about "Interested in number theory"` |
| Use a dedicated key or require personal sign-in at invitation | `pf-host invite Chris --key FILE` or `pf-host invite Chris --personal` |
| Check login, OpenCode, sharing and all active proof destinations from a guest | `pf-host test adal` |
| Prepare shared workers from a JSON plan | `pf-host configure FILE` |
| Start workers and apply settings to guests | `pf-host start` or `pf-host start lean` |
| Refresh credentials and rerun checks | `pf-host start --refresh` |
| Pause compute or remove one deployment | `pf-host stop`, `pf-host stop lean` or `pf-host destroy lean` |
| Remove a guest and delete their private files | `pf-host remove adal` |
| Download an encrypted project snapshot | `pf-host export --shared` or `pf-host export --name adal` |
| Export administrative state | `pf-host backup` |

The workspace test may wake workers. It checks guest login, OpenCode, installed editor extensions,
shared repository access and each active proof destination. PF sets up
the shared repository automatically on the first invitation.
Expect each prover to accept a valid proof, reject a false one and flag
an unfinished one. Without a worker, proof checks are skipped.

Guest code-server includes Lean, Isabelle, VsRocq and HOL4 extensions.
See the [interactive setup guide](../sprite/provers.md). The editor and assistant share `/workspace/projects`;
the editor runs on the guest Sprite behind the same browser login. Local
prover setup is optional. BYOM checks currently support Lean and Isabelle only.

New workspaces start empty. Guests can ask for starter examples, import
files into `uploads/` or fetch the space’s shared work into `shared/`.

Adding or removing a prover updates existing guest workspaces. Guests keep their
link, login and conversation; there is no need to resend their invitations.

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
file directly to `--key`. PF saves a copy with the guest’s setup in the
encrypted backup. Deleting the inbox entry leaves that copy in use.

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
`~/.config/proof-friends/space/` so they travel with the encrypted backup.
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
organization. The command above is suitable for a short test; choose a longer
`--expiry` for ongoing administration. Fly defaults to 20 years if it is omitted.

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

Download the latest automatic backup under **Help → Backups**. From your computer, sign in with `fly auth login` or set
`SPRITE_TOKEN`, then run (replace the organization and space names):

```sh
fly sprites exec -o ORG -s SPACE --no-port-forward --no-stdin -- pf-host backup
fly sprites file pull -o ORG -s SPACE /workspace/downloads/space.gpg ./space.gpg
```

The encrypted archive covers the space directory, manifests, login files
and managed Hetzner SSH keys. It excludes host access, chat history and
guest and shared project data. With consent, use `pf-host export` for each
project snapshot. These are encrypted tar archives using the same recovery
password. They contain the personal projects folder or the shared Git
repository stored on the host Sprite. Sharing wakes the host on access; everyone
in the space can read and change shared files. Download exports before retiring anyone. A copy on the host
will disappear when the host is deleted.

If the host is lost, bootstrap a replacement with a new name in the same
organization. This avoids reusing the lost host’s local retry record.
Import the archive through **Files → Import files** and use **Tokens** for the
original recovery password. Have the assistant run `pf-host restore ARCHIVE --password-file FILE`
on the empty replacement. Remove that password file after use. Inspect
`pf-host status`, check surviving identities and missing credentials, then run
`pf-host resume --confirm "Original space name"` and `pf-host start`. Save a new backup
with the replacement host’s recovery password. Restoring the separate shared-project
export and reconnecting its grant to a replacement host are not yet automated;
shared files may be unavailable after host loss.

For permanent removal, export first. On the host run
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
`jq`, tar and GnuPG.

```sh
mix test
mix format --check-formatted
python3 test/byom_install
python3 test/lifecycle
test/update
python3 test/uploads.py
shellcheck sprite/{bootstrap,destinations,install,personalize,provision,service,share} test/smoke test/update
```

To check the [mathematical tools guide](../sprite/tools.md), run
`python3 test/tools.py` from the checkout. This downloads Clingo, Egglog,
SWI-Prolog and Rudof on first use. It runs the guide’s examples and both investigations
in temporary directories. Guest setup installs only the guide. The assistant
loads each library on demand.

To check the examples and their formal proofs on a guest with Isabelle, run
the following from the checkout on your computer. Replace `GUEST` with
the guest Sprite name. This can wake the guest and its Isabelle worker.

```sh
fly sprites exec -s GUEST --no-port-forward --stdin -- bash -c \
  'python3 - "$HOME/.local/lib/proof-friends/tools.md" --isabelle' < test/tools.py
```

With Playwright and Chromium, `node test/interface.cjs` checks the mobile
interface locally without credentials.

For a live space, `pf-host test USERNAME` checks its guest workspace and
configured provers. This can wake workers; it does not send a chat message.
The browser tests need Playwright and Chromium on the test computer. Supply
private files containing the host login and the guest invitation. The first
test emulates a mobile browser and uses the guest username; the second sends
a model request and may incur charges. The third imports and evaluates a notebook
and shuts down Livebook. Use a disposable guest for that test.

```sh
node test/mobile.cjs HOST_LOGIN_FILE GUEST_USERNAME
node test/browser.cjs GUEST_INVITATION_FILE
node test/livebook.cjs GUEST_INVITATION_FILE
```

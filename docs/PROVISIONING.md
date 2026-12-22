# Host a ProofFriends space

For your first trial, invite yourself as a guest. Your host login manages
the space. Each guest gets a separate workspace for mathematics. You can
start with chat and file sharing, then add a prover whenever you like.

**You can host without a paid AI subscription.** Start with just a
Sprites token. In the browser, tap **Try free via OpenCode** if offered.
The button names the model that will receive your messages. Availability
and usage limits can change. Guests choose their own AI access by default.
Sprites and proof workers still cost money.

## 1. Prepare on a computer

Use a trusted Linux or macOS computer with Python 3.10+, Bash, tar, jq,
curl and a recent [Fly CLI](https://fly.io/docs/flyctl/install/) with
Sprites 2 support. Open a terminal in the ProofFriends folder.

Have a Sprites 2 organization token that can manage Sprites, services
and grants. You can add [proof engines](#configure-proof-engines) later.

**For managed workers, keep the beta folders together.** Bootstrap
copies the tools from `lean-byom` and `isabelle-byom` beside
`proof-friends`. The current public BYOM branches lack features this
beta requires. Chat and file sharing work with ProofFriends alone.

Anyone with the host login can use its management access. Keep it private.

## 2. Create the host

Run the following command once per space. It prompts for the space name
and Sprites token, creates a billable host Sprite and opens a
password-protected browser service. The first install can take several
minutes. If interrupted, repeat with the same name on the same computer.

```sh
bin/pf bootstrap
```

Bootstrap uses no AI. You can also supply the Sprites token with
`--token FILE` or `SPRITE_TOKEN`.

**Save the host link, username, password, Sprite name and recovery
password.** Keep the recovery password separate from backups. The
computer keeps a retry record and login under
`~/.config/proof-friends/bootstrap/` (or `XDG_CONFIG_HOME`). You can now
close the terminal.

## 3. Try the space from your phone

Open the host link and sign in. Try the free option or keep the suggested
lightweight model for administration. Guests get separate model choices
for mathematics. ChatGPT sign-in selects GPT-6.1 Terra for the host
and GPT-6.1 Sol for guests. Replace Ada with your name.

> Invite me as Ada with my own AI access. Enable sharing and test my
> workspace. Ask me before creating anything billable.

1. Tap **Invitations** and select your guest username. Open your link
   in a private browser window. Try chat and upload a small file.
2. **Optional proof test.** Ask the host assistant to set up Lean on Fly.
   Give it the app name and slim image digest. Tap **Save token** and
   share the reference to your [app token](#configure-proof-engines).
   Ask **“Test Ada’s workspace.”** Each prover should accept a valid proof,
   reject a false one and flag an unfinished one. This can wake workers.
3. Tap **Disconnect** on the host. As a guest, try the [example proof](../README.md#try-a-proof)
   if you connected a prover. Reconnect as host when you’re ready to invite
   friends. Send each person only their invitation. It includes their password.
4. Under **Help**, download the encrypted backup after changes. Keep
   it outside the space. If it looks stale, request a fresh backup.

For a sharing test, ask one guest to publish a file and another to
retrieve it. Invite trusted collaborators. Guests can submit executable
prover input and retain shared files and keys after removal.

## When the trial ends

Ask the host assistant to export any projects you want to keep. Download
them before removing guests. To end the trial, ask it to retire the
space and report what remains billable. The final host deletion runs
from a computer. See [recovery and retirement](#recovery-and-retirement).

## Reference for the host assistant

Run these commands **on the host**. The host agent uses `pf` from
`~/proof-friends/bin`. The guest’s `pf` checks proofs only. Inspect
`pf status` before making changes. It reads provider inventory without
sending proofs. Reuse resources whose ownership matches the manifest.

| Request | Command |
| --- | --- |
| Enable the private Git service for this space | `pf sharing` |
| Invite using the shared key, or personal sign-in if none | `pf invite "Ada Lovelace"` |
| Use a dedicated key or require personal sign-in at invitation | `pf invite Chris --key FILE` or `pf invite Chris --personal` |
| Check login, OpenCode, sharing and all active proof destinations from a guest | `pf test adal` |
| Prepare shared workers from a JSON plan | `pf configure FILE` |
| Start workers and apply settings to guests | `pf start` or `pf start lean` |
| Refresh credentials and rerun checks | `pf start --refresh` |
| Pause compute or remove one deployment | `pf stop`, `pf stop lean` or `pf destroy lean` |
| Remove a guest and delete their private files | `pf remove adal` |
| Download an encrypted project snapshot | `pf export --shared` or `pf export --name adal` |
| Export administrative state | `pf backup` |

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
`pf invite "Ada" --personal`. The invitation appears under **Invitations**.
This creates a billable guest Sprite.

Guests can use the free option, their own ChatGPT account or an API key. OpenCode
supplies the provider and model lists. Start with the suggested model.
Choose Anthropic for Claude or Alibaba for Qwen. For Amazon Bedrock,
use a Bedrock API key, the AWS region and a model available there.
Services requiring extra setup such as AWS profiles need separate configuration.

For host-funded access, use `--key FILE` per guest or set `chat_key` to
an absolute file path in the space plan. Both accept a plain
OpenRouter key or a JSON file with an OpenCode model ID and API key.
For example, use `{"model":"openai/gpt-6.1-sol","key":"YOUR_KEY"}`.
Bedrock also accepts `"region":"us-east-1"`. Use a separate credential
for guests. A saved key can be copied. Confirm access with a chat
message. The workspace test itself sends no model requests.

### Configure proof engines

Keep provider tokens, endpoint files and model keys inside
`~/.config/proof-friends/space/` so they travel with the encrypted backup.
Use absolute paths. For **Save token**, confirm the purpose and move the matching file from
`~/.config/proof-friends/inbox/<reference>.token` to its intended location
without displaying the value.

For an existing Fly app, run the following in a terminal signed in to
Fly. Replace `byom` with the app name. The token grants access to all
Machines in that app for four hours. Copy the full output, including
`FlyV1 `, into **Save token** on the host. Tell the assistant the app
name and token reference. Renew it when you next need to manage workers
after expiry. Guest proofs use separate credentials.

```sh
fly tokens create deploy --app byom --expiry 4h
```

If you need to create an app or build an image, follow the [Lean build guide](https://github.com/davfuenmayor/lean-byom/blob/main/providers/fly/README.md)
or [Isabelle build guide](https://github.com/davfuenmayor/isabelle-byom/blob/main/providers/fly/README.md)
in the corresponding checkout. Use an existing app with public addresses.
Keep the full registry reference including `@sha256:` and the digest.
Replace expired credentials at the same private file path.

The following example adds a Fly worker. Replace the image digest and
token path. One space can manage a Lean and an Isabelle worker. They can
run on different providers. Workers on the same provider share an app
or project. Supply an existing app token or a
project token with write access. For Hetzner use provider `hetzner`, omit
`app`, and install hcloud and OpenSSH on the host. Hetzner charges for stopped
VMs. Caddy on the VM handles guest traffic. For a private registry,
set `BYOM_REGISTRY_AUTH_FILE` on the host for `pf configure`. Point it to
a registry auth file. Large images can take several minutes to download.
Keep HPC access personal. PF cannot provision shared Slurm workers.

```json
{
  "workers": {
    "lean": {
      "provider": "fly",
      "app": "byom",
      "token": "/home/sprite/.config/proof-friends/space/fly.token",
      "image": "registry.fly.io/byom@sha256:REPLACE_WITH_64_HEX_DIGITS"
    }
  }
}
```

Before creating a worker, check the matching BYOM CLI under the
host’s home directory for `--inventory` and `BYOM_OWNER` support.
If missing, rerun bootstrap from the original computer with the same
space name and the beta folders together. Use a complete BYOM checkout
for image builds.

For existing workers supply `"endpoints": ["Lab=/absolute/path/worker.env"]`.
Use trusted [endpoint files](../sprite/endpoints.env.example) only. They
are sourced as shell code. Use HTTPS for Lean or WSS for Isabelle. A
loopback endpoint from a local Slurm tunnel cannot work on other Sprites.
PF never manages borrowed workers. Supply the entire external list on
replacement. Use an empty list to detach all. Run `pf start` to apply.

Each changed destination list is tested on the guest’s workstation before replacing
the old one. A restarted Isabelle worker can change its password. Refresh
the external file if applicable and run `pf start --refresh`. Confirm a
real proof on each destination before saying it works. Keep compute
available for delayed invitations. Never keep a host terminal open just
to support guests.

## Recovery and retirement

The encrypted archive covers the space directory, manifests, login files
and managed Hetzner SSH keys. It excludes host access, chat history and
guest and shared project data. With consent, use `pf export` for each
project snapshot. These are encrypted tar archives using the same recovery
password. They contain the personal projects folder or the shared Git
repository. Download them before retiring anyone. A copy on the host
will disappear when the host is deleted.

If the host is lost, bootstrap a replacement with a new name in the same
organization. This avoids reusing the lost host’s local retry record.
Upload the archive and use **Save token** for the original recovery
password. Have the assistant run `pf restore ARCHIVE --password-file FILE`
on the empty replacement. Remove that password file after use. Inspect
`pf status`, check surviving identities and missing credentials, then run
`pf resume --confirm "Original space name"` and `pf start`. Save a new backup
with the replacement host’s recovery password.

For permanent removal, export first. On the host run
`pf retire --confirm "Space name"`. This deletes guests, shared files
and managed engines. Parent apps, projects, borrowed endpoints and keys
remain. If a deletion is pending, repeat the same command. PF checks
progress before retrying. To remove the last host from outside it, use
`bin/pf delete-host "Space name"` on the bootstrap computer or supply
the host Sprite name from another computer. Use `--token FILE`
or `SPRITE_TOKEN`, or enter the token when prompted. PF checks retirement first.

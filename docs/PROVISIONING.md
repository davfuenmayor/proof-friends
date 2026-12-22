# ProofFriends host reference

## Bootstrap options

Run `bin/pf-host bootstrap "Space name"` on the setup computer. Supply
the Sprites token at the prompt, with `--token FILE` or via `SPRITE_TOKEN`.
The retry record and login live under
`~/.config/proof-friends/bootstrap/` (or `XDG_CONFIG_HOME`).

## Host commands

Run these commands **on the host**. The host agent uses `pf-host` from
`~/proof-friends/bin`. The guest’s `pf-guest` checks proofs only. Inspect
`pf-host status` before making changes. It reads provider inventory without
sending proofs. Reuse resources whose ownership matches the manifest.

| Request | Command |
| --- | --- |
| Enable the private Git service for this space | `pf-host sharing` |
| Invite using the shared key, or personal sign-in if none | `pf-host invite "Ada Lovelace"` |
| Use a dedicated key or require personal sign-in at invitation | `pf-host invite Chris --key FILE` or `pf-host invite Chris --personal` |
| Check login, OpenCode, sharing and all active proof destinations from a guest | `pf-host test adal` |
| Prepare shared workers from a JSON plan | `pf-host configure FILE` |
| Start workers and apply settings to guests | `pf-host start` or `pf-host start lean` |
| Refresh credentials and rerun checks | `pf-host start --refresh` |
| Pause compute or remove one deployment | `pf-host stop`, `pf-host stop lean` or `pf-host destroy lean` |
| Remove a guest and delete their private files | `pf-host remove adal` |
| Download an encrypted project snapshot | `pf-host export --shared` or `pf-host export --name adal` |
| Export administrative state | `pf-host backup` |

The workspace test may wake workers. It checks guest login, OpenCode,
shared repository access when enabled and each active proof destination.
Expect each prover to accept a valid proof, reject a false one and flag
an unfinished one. Without a worker, proof checks are skipped.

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

For host-funded access, use `--key FILE` per guest or set `chat_key` to
an absolute file path in the space plan. Both accept a plain
OpenRouter key or a JSON file with an OpenCode model ID and API key.
For example, use `{"model":"openai/gpt-6.1-sol","key":"YOUR_KEY"}`.
Bedrock also accepts `"region":"us-east-1"`. Use a separate credential
for guests. A saved key can be copied. Confirm access with a chat
message. The workspace test itself sends no model requests.

### Configure proof engines

For a managed worker, put `lean-byom` or `isabelle-byom` beside
`proof-friends` on the setup computer. Bootstrap copies the management
tools to the host. Use a checkout supporting `--inventory` and
`BYOM_OWNER`. To add the tools later, repeat bootstrap on the original
computer with the same space name. Build images from the full checkout.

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
set `BYOM_REGISTRY_AUTH_FILE` on the host for `pf-host configure`. Point it to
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

For existing workers supply `"endpoints": ["Lab=/absolute/path/worker.env"]`.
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

The encrypted archive covers the space directory, manifests, login files
and managed Hetzner SSH keys. It excludes host access, chat history and
guest and shared project data. With consent, use `pf-host export` for each
project snapshot. These are encrypted tar archives using the same recovery
password. They contain the personal projects folder or the shared Git
repository. Download them before retiring anyone. A copy on the host
will disappear when the host is deleted.

If the host is lost, bootstrap a replacement with a new name in the same
organization. This avoids reusing the lost host’s local retry record.
Upload the archive and use **Save token** for the original recovery
password. Have the assistant run `pf-host restore ARCHIVE --password-file FILE`
on the empty replacement. Remove that password file after use. Inspect
`pf-host status`, check surviving identities and missing credentials, then run
`pf-host resume --confirm "Original space name"` and `pf-host start`. Save a new backup
with the replacement host’s recovery password.

For permanent removal, export first. On the host run
`pf-host retire --confirm "Space name"`. This deletes guests, shared files
and managed engines. Parent apps, projects, borrowed endpoints and keys
remain. If a deletion is pending, repeat the same command. PF checks
progress before retrying. To remove the last host from outside it, use
`bin/pf-host delete-host "Space name"` on the bootstrap computer or supply
the host Sprite name from another computer. Use `--token FILE`
or `SPRITE_TOKEN`, or enter the token when prompted. PF checks retirement first.

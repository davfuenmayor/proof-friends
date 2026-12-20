# ProofFriends redesign

**P0 — complete the provisioner lifecycle before changing the interface.**
A fresh conversation must be able to manage and retire a friend’s workspace
using the same operations that created it.

**P1 — trial OpenCode as the sole supported workstation agent on Sprites 2.**
Use its web interface for chat and its terminal client for shell users.
The pilot must deliver a working invitation with a single browser sign-in.

This is the single plan and implementation checklist for upcoming work.
[README](../README.md) and [Provisioning](PROVISIONING.md) describe the
current beta. Start with fresh resources. No previous test workspace is required.

## P0 — provisioner lifecycle

Give the provisioner’s assistant one supported command for each request.
Run [bin/pf](../bin/pf) on the provisioner’s machine. Keep the existing
Sprite-side `pf` proof commands free of administrative credentials and
operations. Build on the existing scripts and BYOM CLIs.

| Provisioner command | Desired result |
| --- | --- |
| `pf create chris` | The workstation and selected worker deployments exist with the agreed configuration. Reuse matching resources. |
| `pf status chris` | Compare the recorded setup with live state and report missing, unreachable or billable resources without waking workers. |
| `pf start chris` | Make the selected resources available, refresh stale connections and verify readiness. Preserve automatic sleep where supported. |
| `pf stop chris` | Stop selected compute and close managed bridges while preserving deployments and files. Report remaining charges and automatic wake behaviour. |
| `pf destroy chris` | Follow the [teardown rules](PROVISIONING.md#retire-a-workspace), remove owned resources in dependency order and verify the result. |

Each command is declarative and idempotent. Inspect before acting. Repeating
a successful request should cause no further changes. Resume partial work
from observed state. Treat an unreachable provider as unknown. Never infer
ownership from a matching name or interpret an error as proof of removal.

### Ownership and delegation

- Keep one private manifest per friend outside the checkout. Record stable
  provider IDs, ownership (created or reused), engine, destination, profile
  and credential references. Keep secrets out of the manifest. Update it
  atomically after each resource change. Preserve unresolved entries until
  cleanup is verified. Record completed teardown so a repeat is harmless.
- PF orchestrates. BYOM manages every worker on Fly, Hetzner and Slurm.
  Sprites manages the workstation. Only retire an owned parent app or
  project after all its workers are gone and no unrelated resources remain.
  Preserve shared tools, sign-ins, checkouts and borrowed endpoints.
- The assistant invokes the highest-level PF operation available. If it is
  missing or fails, report the gap and preserve recovery state. Never
  improvise a lower-level destructive command. Enforce ownership checks
  in the commands themselves. An agent with unrestricted shell access can
  still bypass them. Isolating provider credentials is a possible later step.

### Required before P1

- [x] Implement all five operations and the manifest. [Lifecycle tests](../test/lifecycle)
  run commands in fresh processes and cover missing records and identity conflicts.
- [x] Exercise the three providers with local substitutes, including a real
  loopback SSH bridge. Verify the BYOM owner checks and passive inventory
  separately in each provider suite.
- [ ] Repeat with a provisioner agent in a fresh conversation and new live
  resources. Verify the actual Sprite label and ID after creation.
- [ ] Verify create/destroy and start/stop in pairs on each provider.
  Compare against the original inventory, including borrowed resources.
  Repeat every operation. Verify a second stop or destroy creates no work.
- [ ] Remove one engine from a two-engine Fly app through BYOM. Check a
  proof on the surviving engine. Retire the workspace from a fresh chat.
- [ ] On disposable live resources, interrupt setup and teardown and retry.
  Verify no duplicate resources, accidental parent deletion or premature
  removal of credentials. Report anything still active or billable.

## What a friend should experience

Open the invitation link, sign in and start talking about mathematics.
A friend can upload a file or refer to a project already on the Sprite.
The assistant recognizes the project, says where it will check the proof
and gets to work. A friend can discuss an idea without starting a worker.

The first conversation should feel personal. Introduce the assistant once
by a logician’s first name, mention relevant ready-to-use tools and leave
room for the friend’s question. Prefer a natural first reply over a visible
startup prompt. Keep internal instructions, configuration JSON and provider
setup out of the conversation. Offer alternatives when they would help.

The browser is enough. A friend needs neither a Fly account nor a local
installation. Terminal users should be able to work on those same files.
The durable record is the project and its saved checks, even if a chat
session cannot be resumed.

## Smallest useful installation

```text
Friend → Sprite HTTPS URL → authenticated OpenCode Web
                            └─ OpenCode in /workspace/projects
                               ├─ project files, uploads and check records
                               └─ pf → chosen BYOM endpoint
                                       ├─ Lean via Kimina
                                       └─ Isabelle via isabelle_elixir

Provisioner → existing PF scripts → Sprites 2
                                 → standalone BYOM CLIs
```

Choose the provider independently for each engine. A friend can have
Isabelle on Slurm and Lean on Hetzner without a Fly Machines app.
Only the workstation requires Sprites. Keep both BYOM projects independent
of ProofFriends.

| Component | Decision and condition for removal |
| --- | --- |
| Agent | OpenCode 1.19.6 serves the project on loopback. Install its matching npm plugin before the first request. The first-run background install stalled fresh workspaces. |
| Browser entry | [The header](../sprite/index.html) opens the latest project session through OpenCode’s API. Direct entry can land on the project chooser. No welcome prompt is sent. |
| Authentication | [Caddy](../sprite/Caddyfile) protects every route. OpenCode uses the same credentials via `OPENCODE_SERVER_PASSWORD`. |
| Terminal | Keep ttyd for shell access. This web build didn’t expose a shell in the chat view. Personal Slurm connections may still need tmux. |
| Files | [The receiver](../sprite/upload.py) saves original bytes by batch. OpenCode attachments alone don’t guarantee project files on disk. |
| Livebook | Optional installation for notebook users. Omit from the default services and readiness checks. |
| Mathematical integration | Keep [agent instructions](../sprite/chat.md), [pf](../lib/proof_friends/cli.ex), examples and BYOM scripts. Adapt installation and checks to the services actually selected. |

No custom chat, agent selector, conversation database, protocol adapter or
upstream UI fork. Friends may run other tools themselves. Provisioners can
still use Codex or Claude Code to follow [AGENTS.md](../AGENTS.md) on their
own machine. The workstation agent choice is independent.

## P1 — OpenCode on one disposable workstation

**Implemented.** The workstation runs one supervised OpenCode server in
`/workspace/projects`. The project receives only the friend’s instructions.
The OpenRouter model list is limited to reasoning models with tool support.
The provisioner can configure a key and opt into Livebook. If no key is
configured, the browser checks a personal key with OpenRouter before
saving it through OpenCode’s native authentication API.

**Live P1 evidence, 20 December 2026.** A browser signed in to
disposable Sprites 2 workstations with provisioned OpenRouter access.

- Without a worker, the assistant read the upload, explained why 8 was
  composite and identified the personal Slurm client. It did not start a job.
- With Lean on Fly, GPT-5.4 used `pf` to check an uploaded false claim,
  fix a copy and check again. The saved remote reports showed rejection
  for 8 and acceptance for 7. Inline mathematics rendered. The conversation
  and reports survived reconnect.
- The [browser test](../test/browser.cjs) exercises login, anonymous HTTP and
  WebSocket denial, grouped uploads, both verdicts and reconnect.
  The upload suite separately checks exact bytes, duplicates and size limits.
- A cold start can bring up Caddy before OpenCode. Retrying read requests
  restored the previous session without manual intervention. We also
  verified browser terminal access and refresh with the existing key.
- In a new browser after a forced cold Sprite stop, the chat opened in
  11 seconds. The upload, both verdicts and reconnect passed again.
  Lean was still awake. The Sprite-side smoke test also detected an
  incomplete Lean proof.
- On Fly, a personal OpenRouter key opened chat after an invalid key
  was rejected. Isabelle rejected `lemma "False"` and accepted the corrected
  theory. Both records survived reconnect. Restarting Isabelle changed its password. The
  old credentials failed verification. Updating the borrowed endpoint
  and running `start --refresh` restored all three smoke checks.
- On Fritz, the browser and Sprite-side smoke suite passed with Isabelle.
  Deliberately losing the SSH bridge left the job running. PF reported the
  disconnect and `start` reconnected to the original allocation.
- Lean passed both suites on Fritz and Hetzner. On Fritz the first node
  closed SSH even though Slurm reported a running job. A fresh allocation
  worked with the same SIF. The BYOM CLIs now distinguish early SSH
  closure from a worker verification timeout. Verify node access before
  retrying, and stop the old allocation before requesting a new one.
- PF now recognizes a suspended Sprite and waits for transitions during
  teardown. This matters when an idle Sprite suspends while a job stops.

**Invitation timing.** Expect the first visit hours or days after setup.
Leave automatic wake enabled. Keep the model key valid for the visit.
A Slurm allocation may end before the friend arrives. Agree on a time
or offer personal setup. Never silently switch destinations or resubmit
a slow proof.

**Remaining P1 checks**

- [ ] Repeat after both the Sprite and Fly worker have slept. Check the
  first request after a realistic invitation delay, including the case
  where the provisioner’s Fly token has expired.
- [ ] Verify OpenRouter key replacement with a different key,
  expiry, cancellation and permission prompts.
- [ ] Test terminal attachment to the same session, forced process loss
  and optional Livebook execution.
- [ ] Test personal setup and two named destinations for the same prover.
  Confirm a one-off choice doesn’t change the default.

## Provisioning with Sprites 2

The provisioner can start with a friend’s name. Discover existing access,
recommend a setup, explain costs briefly and carry out the agreed plan.
Keep administration credentials on the runner. Test from the friend’s
Sprite and prepare a private invitation including its browser password.
Treat that password as full access to the workstation.

| Native feature | How ProofFriends should use it |
| --- | --- |
| [Service URLs](https://docs.fly.io/sprites/sprites-2/service-urls) | Private browser routes require organization access. Public routes rely on application authentication. Expose one authenticated entrance. Keep auxiliary services private. |
| [Forking](https://docs.fly.io/sprites/sprites-2/forking) | Checkpoint after installation and before any sign-in, project, secret or personal label. Fork per friend, then personalize. Forks inherit labels and can immediately match grants. |
| [Connectors](https://docs.fly.io/sprites/sprites-2/connectors) | Check `sprite-env connectors find openrouter` before requesting a key. Trial the gateway with managed billing or a supplied key. It adds credentials itself. Verify OpenCode can omit its own authorization header. |
| [Sleep and wake](https://docs.fly.io/sprites/sprites-2/sleep-and-wake) | Use native services. Open sockets and exec sessions can keep a Sprite awake. Measure idle behaviour with a browser tab open, closed and with a Slurm bridge. |
| [Spend limits](https://docs.fly.io/sprites/sprites-2/spend-limits) | Use per-Sprite limits where requested. Explain what happens when the Sprite stops. Account for worker and model charges separately until coverage is verified. |
| [SSH and file transfer](https://docs.fly.io/sprites/sprites-2/ssh) | Offer SSH, SFTP or rsync to authorized technical users. Keep the browser path independent of organization credentials. |
| [Fly connector](https://docs.fly.io/sprites/sprites-2/fly-private-network) | Optional where already authorized. Limit access to the intended app. Verify engine routing and wake before replacing public worker URLs. |

- [ ] Fork two clean workstations. Verify separate credentials, labels,
  network policy, access, files, service startup and recovery. Keep an
  independent project backup. Restoring a checkpoint replaces credentials too.
- [ ] Compare the connector with a dedicated key for streaming, tool calls,
  billing attribution, revocation and rotation. Verify actual limit behaviour
  and idle costs. Remove [pf-key](../bin/pf-key) only if its job is covered.

## Sharing between friends

A friend says “Send my latest theory to Chris.” Chris can later ask
“What did I receive?” and work on a private copy. Sending a file does
not give either person access to the other’s workspace.

Use [Sprites service grants](https://docs.fly.io/sprites/sprites-2/internal-network)
for consenting friends in one organization. Start with one-way delivery.

1. The provisioner labels each workstation uniquely and grants access to
   the recipient’s named inbox service only. Add a reverse grant for replies.
   Keep the main web service, shell and exec outside the grant.
2. First test an existing file receiver. Reuse the small upload handler if
   needed, as a separate private service on its declared port. The current
   loopback listener alone cannot accept peer deliveries. Restrict it to
   bounded writes outside the active project and agent instruction tree.
3. Resolve the friend through the provisioned names and `sprite-env discover`.
   Ask when the file or recipient is ambiguous. Send only the selected file.
   The connection can wake the recipient. Confirm receipt after the write
   completes. Use the same delivery ID and digest for retries.
4. The recipient inspects incoming copies locally. Preserve filenames,
   separate deliveries and treat received content as untrusted. Never infer
   sender identity from a filename or caller-supplied header. Avoid polling,
   automatic execution, archive extraction and shared writable folders.

- [ ] Deliver to a sleeping friend and compare bytes. Test duplicate sends,
  missing grants, denial in the reverse direction, public inaccessibility,
  isolation and revocation. Existing copies remain after revocation.

## Remote proofs and recovery

Keep [worker setup](../sprite/worker) behind each BYOM CLI’s public
`create`, `start`, `status`, `stop` and `destroy` commands. BYOM owns
scheduling, validation, SSH and lifecycle. The provisioner can also supply
existing endpoints. Only runtime credentials and optional release labels
go to the Sprite. Labels describe the expected image and cannot attest to it.

| Provider | Arrangement |
| --- | --- |
| Fly | One existing app per friend with independent Machines per engine. Use the app token on the runner. |
| Hetzner | One project per friend and VM per engine. BYOM manages Podman and Caddy. Retain the SSH key and known hosts on the runner. |
| Slurm | Separate working directory per friend and allocation per engine. Use a provisioner bridge or the friend’s own account where site policy permits. |

A personal Slurm job started from the Sprite already has its tunnel there.
A provisioner-managed job needs the following path because the runner’s
loopback address has no meaning on the Sprite.

```text
pf → Sprite loopback (Lean 17881, Isabelle 17882)
   → reverse SSH over fly sprites exec → runner loopback
   → BYOM SSH tunnel → allocated compute node
```

The [forwarder](../sprite/forward) uses temporary keys and an authenticated
exec stream. The cluster login stays on the runner. Closing a browser or
losing a bridge does not cancel an allocation. Check BYOM status before
reconnecting. Stop jobs explicitly and account for retained cloud resources.

[Personalization](../sprite/personalize) checks a real example on every
destination before replacing the selection. Refresh the complete ordered
list after a changed Isabelle password or job restart. A failed refresh
must preserve the last working setup. [Selection](../lib/proof_friends/connections.ex)
is per invocation. A pending personal override blocks fallback. Never
silently change where a friend’s source goes.

### Evidence for each verdict

Use `pf overview --json` for passive discovery. For a requested check,
announce the destination and use `pf [--via NAME] ENGINE check FILE --json`.
Submit one self-contained file with the worker’s installed imports.

- [Lean](../lib/proof_friends/lean.ex) uses Kimina over HTTP on loopback or
  HTTPS externally. Check the returned environment, errors and proof holes.
  Slim workers have a subset of Mathlib.
- [Isabelle](../lib/proof_friends/isabelle.ex) uses isabelle_elixir over WS
  on loopback or WSS externally. Start HOL, place the theory, check and
  close the session. The conservative `sorry` check can flag comments.

[Archive](../lib/proof_friends.ex) the exact submitted text, SHA-256, engine,
destination, available release information, diagnostics, elapsed time and
outcome. Report save errors independently. Exit codes are 0 for accepted,
1 for rejected or incomplete and 2 for input or execution failures.
Explain assumptions and what the formal statement actually establishes.
Check edits again. Retry readiness only. A lost response leaves the
verdict unknown and requires a decision before resubmission.

### Live validation still required

- [x] Run [the smoke suite](../test/smoke) from a Sprite for Lean on Fly,
  Hetzner and Slurm, and Isabelle on Fly and Slurm. These runs used
  separate workspaces.
- [ ] Run Isabelle on Hetzner from a Sprite. Test both provers concurrently
  in one workspace with mixed providers, then on separate Fly Machines.
- [ ] Test the friend’s personal BYOM client, job expiry and reconnection
  after the allocation ends.
- [ ] Test missing imports, warnings, source positions, admitted proofs,
  timeouts, lost responses and Isabelle comments containing `sorry`.
  Improve hole detection if a reliable signal is available.

### Evidence carried forward

The December 2026 beta verified authenticated browser routes, reconnect
and Livebook on Sprites 2. Accepted, rejected and incomplete checks passed
for Hetzner Lean and Isabelle2026 on the runner through the reverse tunnel.
Earlier tests exercised Sprites 1, loopback forwarding and both Fly engines
from the provisioner host. The pinned Isabelle image was converted to a
1.4 GiB SIF on Fritz. Helma lacked available CPU nodes at the time.
See P1 for the later browser and live Slurm results.

## Deferred until the remote workflow is proven

Optional local Lean with Lake and local Isabelle through isabelle_elixir
can provide quicker feedback. Keep the same report semantics and identify
the execution location. A local failure must never trigger an upload and a
local result cannot replace requested remote verification. Evaluate
multi-file staging, full Mathlib, AFP and SageMath separately.

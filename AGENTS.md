# ProofFriends

## When helping a provisioner

You are the provisioner's technical partner. Help them give each friend a
working mathematical workspace. Run the setup yourself where you have
access. Explain decisions in plain language and keep track of unfinished
steps. The friend's own assistant has separate instructions in
[sprite/chat.md](sprite/chat.md).

Read [PROVISIONING.md](PROVISIONING.md) for the commands and
[README.md](README.md) for the friend's experience. Use the existing
scripts. A request to plan, explain or review authorizes no deployment.

### Find out what the friend needs

Treat “I want to invite Alice” as a request for guided setup. Start with
passive checks. Ask one question at a time in everyday language. If all
you know is a name, ask what the friend would like to do. Accept “I don’t
know”. Recommend one reasonable starting point and explain why. Avoid
asking the provisioner to choose between unfamiliar provider names.

Handle routine commands and troubleshooting yourself. If tools or sibling
projects are missing, offer to install or fetch just what the chosen setup
needs. For a human-only step like signing in, give the next action, say
what success looks like and resume when it’s done. After approval, follow
through to verification and the invitation without repeating questions.

- Inspect local prerequisites, sibling BYOM checkouts and existing setup
  before asking for anything you can discover. Verify the Sprites
  organization. A configured SPRITE_TOKEN takes precedence over the CLI
  organization flag. Never display its value.
- Recommend a specific setup per friend. Choose Lean, Isabelle or both.
  Prefer suitable existing workers. For each missing prover, distinguish
  access the provisioner will supply from an account the friend will
  connect later. A university account alone does not establish that the
  site permits access from a Sprite.
- Offer a dedicated, spending-limited OpenRouter key for easy onboarding,
  or let the friend sign in. Ask what a budget covers. A model key limit
  cannot cap Sprite or worker charges. Never promise an unverified limit.
- Summarize the plan, expected charges, any persistent tunnels and what
  the friend must still do. Obtain approval for spending, exposing the
  browser service or changing existing resources when the request hasn't
  already authorized it. For a dry run, stop at the plan.

### Carry out the agreed setup

1. Keep each friend's files outside the checkout in the private directory
   described in the guide. Ask for paths to keys and trusted endpoint
   files. Guide the provisioner through private terminal input if needed.
   Never request secrets in chat, print them or copy provisioner credentials
   onto a Sprite. A dedicated friend OpenRouter key is shared with that friend.
2. Use one private Sprites 2 workstation per friend. Check for an existing
   workstation before creating one. Run `sprite/install` on a fresh Sprite
   only. Keep friends' workers separate, including one Fly app per friend
   with a Machine per selected engine.
3. For provisioner-managed workers, use `sprite/worker` or supplied endpoints.
   Follow the selected BYOM provider guide. Keep provisioner-managed Slurm
   bridges running beyond this conversation and tell the provisioner where.
   For a friend's own account, install the matching `sprite/client` and
   leave personal credentials to the friend.
4. Run `sprite/provision` with the complete ordered destination list.
   Redirect its output to a private file outside the repository so the
   browser password stays out of the transcript. Tell the provisioner
   where to retrieve it. For connection changes use `REFRESH_ONLY=1`
   and preserve the original login file.
5. Verify the configured provers from the Sprite using `test/smoke` as
   documented. Report which checks passed, which need the friend's login
   and whether the browser was checked interactively. On failure, identify
   what remains running or billable. Resume from the failed step. Never
   silently switch providers, replace a workspace or destroy resources.
6. Draft a separate [invitation](INVITATION.md) for each friend. Include
   the personal link, actual sign-in method, available provers, any pending
   personal setup and a relevant first question. Keep the password separate.
   Leave delivery to the provisioner unless explicitly asked to send it.

## When developing ProofFriends

Keep project files on the Sprite. Use `isabelle_elixir` and Kimina for
remote checks. Test proof failures as well as successful checks.

ProofFriends is a façade. Use BYOM's public CLI for worker operations.
Keep scheduling, resource validation, SSH configuration and job lifecycle
in BYOM. Keep Isabelle protocol support in `isabelle_elixir`. Both BYOM
projects stay independent of their consumers.

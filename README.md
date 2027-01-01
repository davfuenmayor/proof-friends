# ProofFriends

<img src="examples/assets/ProofFriends.png" alt="ProofFriends" width="320">

Explore mathematics with an AI assistant in your browser and share projects
with friends. Work with solvers, including the interactive theorem provers
Isabelle, Lean, Agda, Rocq and HOL4, the computer algebra systems OSCAR and
SageMath, and tools for logic programming and constraint solving.
Your host can prepare solvers for you, and you can also request them later.
For Isabelle and Lean, hosts can connect a separate machine to check proof
files remotely (BYOM, short for Bring Your Own Machine).

A **space** brings friends together around shared files and solvers.
Each guest has a private workspace.

| Role | What you do | What you need |
| --- | --- | --- |
| [**Guest**](docs/GUEST.md) | Work on mathematics | A browser and an invitation |
| [**Host · Bootstrap**](#1-bootstrap-your-space) | Create a space once | A computer and a Fly.io account |
| [**Host · Administration**](docs/HOST.md) | Invite guests and manage the space | A browser and your host login |

## I'm a guest

Open the link in your invitation, sign in with the username and password
provided, and choose **Open chat**. Tell your assistant what you'd like to do.

Open **Editor** to work with your proof assistants and computer algebra systems,
or **Explore** to try logic experiments in Livebook. Use **Files** to import
and share your work.
If needed, connect your own AI provider in chat.

[**Guest guide**](docs/GUEST.md) · [Examples](examples/README.md)

## I'm a host

### 1. Bootstrap your space

ProofFriends runs workspaces on Fly.io Sprites, so hosts need a
[Fly.io account](https://fly.io/app/sign-up?s=sprites). New accounts include
free trial credit for Sprites. No credit card is required to sign up.

On Linux or macOS, you'll need Git, Python 3.10+, Bash, tar and the
[Fly CLI](https://fly.io/docs/flyctl/install/).

Choose a [Fly.io organization with Sprites 2 enabled](https://docs.fly.io/sprites/quickstart).
The host can manage every Sprite in that organization. Choose a separate
organization if you need isolation. Copy the Sprites token for the next step.

```sh
fly auth login
fly tokens create sprites
```

Clone ProofFriends and run the setup wizard.

```sh
git clone https://github.com/davfuenmayor/proof-friends.git
cd proof-friends
bin/pf-host bootstrap
```

Enter a space name, your Sprites token and your name. AI and prover
credentials are optional. Your **host link, username and password** are
saved in `output/<space-name>/host/login` inside this checkout.

### 2. Administer your space

Open your host link in a browser and tell your assistant what you'd like to arrange.

> Invite Chris. He's interested in Isabelle and will use his own AI account.

> Set up a shared Lean prover on Hetzner.

Follow progress in **Space**, manage credentials in **Tokens** and send
each guest their message from **Invitations**. It includes their password.

**Want to do mathematics yourself?** Ask the assistant to invite you as a guest.

[**Host guide**](docs/HOST.md) · [Bootstrap options](docs/HOST.md#bootstrap-options) · [Beta limitations](docs/HOST.md#beta-status)

## Costs and privacy

Fly charges for hosting. Remote provers can cost extra. A paid AI
subscription is optional. Guests can use their own credentials or a key
you provide.

Use this beta with trusted collaborators and non-sensitive material.
Hosts can administer guest workspaces. Your AI provider receives the
conversation and any files the assistant shares with it.

[MIT license](LICENSE)

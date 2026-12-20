# ProofFriends

<img src="examples/assets/ProofFriends.png" alt="ProofFriends" width="320">

Welcome to the beta! Ask a maths question in plain language. Your chat
assistant can turn an idea into a precise statement and ask Lean or
Isabelle to check the proof.

**Received an invitation?** [Open your workspace](#your-first-visit) in a browser.

**Inviting someone?** As the provisioner, you can set everything up by
chat. On a computer you trust, open the ProofFriends folder in Codex
or Claude Code and say

> I want to invite Alice. Please handle the setup and ask me before spending anything.

The assistant checks what you already have, recommends a setup and drafts
the invitation. [Start guided setup](docs/PROVISIONING.md) even if you don’t
know which tools your friend needs.

## Your first visit

1. Open the **personal link** in your invitation on a laptop or desktop.
   Enter the username and password from your invitation. If your workspace has
   been asleep, give it a moment to open your project.
2. If you see **OpenRouter key**, paste your key there and click **Connect**.
   The workspace saves it for future visits. If chat is already open,
   your provisioner took care of this step.
3. Tell the assistant what you’d like to work on. Press **Enter**.
   In its first reply it will introduce itself and explain what’s available.

For example, ask *“Can two primes add up to an odd number? Explain why,
then check an example with my available prover.”*

## Working on a project

Click **Upload files** above the chat to select one or more files
(up to 50 MiB each). Once the upload finishes, tell the assistant what
you’d like to do with your latest upload. Files stay on your workstation
until you delete them. Uploading alone doesn’t start a proof check.

Try *“Fix the TODOs in folder XYZ and check the proofs.”* Replace XYZ
with a folder in your workspace. ProofFriends will inspect the project
and tell you where it plans to check your changes. If setup is missing,
it will walk you through your choices. Ask *“Show my setup”* at any time.

## Using a university cluster

If your provisioner arranged access, just ask for a proof check.
To use your own account, try *“Help me connect Isabelle to my university
cluster. Show me the available options before starting a job.”*
Chat will ask for the details it needs. Keep private keys and passphrases
out of chat. Ask to stop the job when you finish. Closing the tab leaves
the allocation running.

## Coming back

Bookmark your link. It reopens your latest conversation. If the chat
disconnects, click **Reconnect**. The first proof check after a break
can take longer while the prover wakes up.
Your files and proof results stay in your workspace. Ask the assistant
to show you the last checked statement or pick up a saved proof.

Keep your login private. The provisioner who invited you can administer
the workspace. Proof checks send the selected file to a remote prover.
Your AI provider receives the conversation and any project content the
assistant shares with it. Use non-sensitive examples during the beta.

If you get stuck, tell your provisioner what you tried and what appeared.
Leave passwords and sign-in codes out of screenshots.

[More examples](examples/README.md) · [MIT license](LICENSE)

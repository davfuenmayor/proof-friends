# ProofFriends

<img src="examples/assets/ProofFriends.png" alt="ProofFriends" width="320">

Welcome to the beta! Ask a maths question in plain language. Your chat
assistant can turn an idea into a precise statement and ask Lean or
Isabelle to check the proof.

**Received an invitation?** [Open your workspace](#your-first-visit) in a browser.

**Inviting someone?** As the provisioner, you can set everything up by
chat. Open the ProofFriends folder in Codex or Claude Code and say

> I want to invite Alice. Please handle the setup and ask me before spending anything.

The assistant checks what you already have, recommends a setup and drafts
the invitation. [Start guided setup](PROVISIONING.md) even if you don’t
know which tools your friend needs.

## Your first visit

1. Open the **personal link** in your invitation on a laptop or desktop.
   Enter `friend` and the password you received.
2. If your invitation says **OpenRouter is ready**, you’re signed in.
   If a folder prompt appears, trust your personal project folder.
   If you received a separate key, follow the instructions below.
3. ProofFriends introduces the provers set up for you. Click inside chat,
   type a question and press **Enter**. You can also use **Copy prompt**.

> Can two primes add up to an odd number? Explain why, then check an example with my available prover and show me the result.

Try asking *“What did the prover actually establish? Does that settle the
general case?”* A checked example and a general proof answer different questions.

## If you’re asked to sign in

- **OpenRouter key** — Press Enter, then paste the key at the hidden
  prompt and press Enter again. Nothing appears while you paste.
  Never send a key as a chat message.
- **ChatGPT with Codex access** — Type `2` and press Enter. Click **Sign in
  with ChatGPT**, enter the displayed code in the new tab and return here.

## Working on a project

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

Bookmark your link. If the chat disconnects, click **Reconnect**.
Your files and proof results stay in your workspace. Ask the assistant
to show you the last checked statement or pick up a saved proof.

Keep your login private. The provisioner who invited you can administer
the workspace. Proof checks send the selected file to a remote prover.
Your AI provider receives the conversation and any project content the
assistant shares with it. Use non-sensitive examples during the beta.

If you get stuck, tell your provisioner what you tried and what appeared.
Leave passwords and sign-in codes out of screenshots.

[More examples](examples/README.md) · [MIT license](LICENSE)

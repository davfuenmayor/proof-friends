# ProofFriends

<img src="examples/assets/ProofFriends.png" alt="ProofFriends" width="320">

ProofFriends is a browser workspace for exploring mathematics with an AI
assistant. When your host connects Lean or Isabelle, you can ask the
assistant to check a proof and show you exactly what the prover verified.

**Hosting a space?** Follow the [host guide](docs/PROVISIONING.md) to set
up from a computer, then invite guests from a phone. You can host
without a paid AI subscription.

## I have an invitation

1. Open your personal link in a browser. Enter the username and password
   in your invitation. Give the workspace a moment to wake up.
2. If chat opens, you’re ready. Otherwise tap **Try free via OpenCode**
   if offered, **Sign in with ChatGPT**, or choose your AI provider
   and enter its API key. The workspace saves your connection. Your
   account pays for any usage on that connection.
3. Tell the assistant what you want to do. You can start with a question
   or ask *“What can you check for me here?”*

You only need a browser. Keep your invitation private. To switch later,
open **Help → Change AI provider**. Use **Sign in with ChatGPT** for a
subscription. Enter the code on the OpenAI page and return here.

For harder proofs, the API key menu suggests a reasoning model that
can use tools. Check the selection against your plan before sending a
message. The free option is useful for trying the workflow.

## Try a proof

If Lean is available, try this in chat.

> Check `examples/lean/Broken.lean`. Explain the error, fix a copy and
> show me both results.

For Isabelle, use `examples/isabelle/Broken.thy`. Without a prover you
can still discuss the argument and work on files. Ask to see the saved
verdict whenever you want to confirm a proof was actually checked.

## Work with your files

Tap **Upload files**, select one or more files (up to 50 MiB each), then
tell the assistant what to do with them. A proof check sends a single
source file to the selected prover. Start with a self-contained example.
Projects with extra dependencies may need a different environment.

Your files stay on your workstation until you or the host delete them.
If your space has sharing enabled, ask the assistant to publish selected
files or fetch the latest shared work. Other guests can edit shared
copies and keep files they download.

## Come back later

Bookmark your link. Tap **Disconnect** when you finish to let your
workspace sleep. Reopen the link or tap **Reconnect** to resume. The
first proof after a break may take longer while the prover wakes up.

If something fails, tell your host which file you tried, what you asked
and what appeared. Leave passwords and keys out of screenshots.

## About this beta

We tested a guest using Lean on Fly and Isabelle on Hetzner in the
same space. The free DeepSeek model checked uploads with both provers.
We tested the start of ChatGPT sign-in. Account approval and paid
provider requests still need testing.
Personal Slurm access is experimental and requires separate setup.
Shared HPC is unavailable.

Use non-sensitive examples. Your host can administer your workstation.
Your AI provider receives the conversation and any content the assistant
shares with it.

[More examples](examples/README.md) · [MIT license](LICENSE)

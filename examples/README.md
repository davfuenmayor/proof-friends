# ProofFriends starter project

<img src="assets/ProofFriends.png" alt="ProofFriends logo with illustrated mathematical symbols" width="360">

Ask your assistant to copy the starter project into your workspace for
the terminal and Livebook exercises. For a single example, try this in chat.

> Bring in `examples/lean/Broken.lean`. Explain why it fails. Ask Lean to
> check it, then change the statement on a copy and show me both verdicts.

For Isabelle, try the same exercise with `examples/isabelle/Broken.thy`.
Ask for the exact statement and any assumptions the corrected proof uses.
Each check saves the submitted text and result under `.pf/checks/` beside
the file. The examples below use both engines. Skip any that your host hasn’t configured.

If you run Livebook separately on the guest Sprite, you can also use
[Remote proof checks](Checks.livemd) and [Save proof reports](SaveReports.livemd).
The standard browser workspace includes chat and a terminal.

## Mathematical investigations

Open **Space → Mathematical tools** and copy an investigation question into
chat. The assistant can bring in just that example. To run it yourself, open
**More tools → Terminal** and run the commands below from `examples/`.
Each script fetches its own dependencies. The final Isabelle step is optional.

### Can a function that undoes itself lose information?

[Clingo and Egglog](investigations/involutions.exs) explore functions for
which applying the function twice returns the input. On three points, there
are four such functions. None maps two different inputs to the same output.
Why should that hold on an infinite set too?

Egglog uses the undo rule on both sides of a hypothetical collision.
[The Isabelle proof](investigations/Involutions.thy) checks injectivity on
any type. Try removing the rewrite rule in a copy of the script and see
which check fails.

```sh
elixir investigations/involutions.exs
pf-guest isabelle check investigations/Involutions.thy
```

### Can a course require itself indirectly?

[Rudof and SWI-Prolog](investigations/prerequisites.exs) trace two paths from
topology to sets. Assign each course a level. The script checks that each
edge in this graph goes downhill. [The Isabelle proof](investigations/Prerequisites.thy)
shows why that condition rules out cycles in any graph.

Try adding `:sets :needs :topology .` inside the graph string in a copy.
The level check catches the new edge before the recursive search starts.

```sh
elixir investigations/prerequisites.exs
pf-guest isabelle check investigations/Prerequisites.thy
```

## From the browser terminal

Run these commands from `/workspace/projects/examples`. Both accepted proofs
exit with code `0`.

```sh
pf-guest overview
pf-guest isabelle check isabelle/Example.thy
pf-guest lean check lean/Example.lean
```

The [broken Isabelle theory](isabelle/Broken.thy) tries to prove `False` by
simplification. The [broken Lean file](lean/Broken.lean) asks `decide` to
prove that eight is prime. Run either command to see the prover's diagnostic.
Both commands exit with code `1`.

```sh
pf-guest isabelle check isabelle/Broken.thy
pf-guest lean check lean/Broken.lean --json
```

Try asking the assistant to explain the diagnostic from `lean/Broken.lean`, suggest
a correction, and rerun the check on a copy.

The next two examples use `sorry`. The CLI marks each as incomplete and
exits with code `1`. Remove the placeholder by supplying a proof and check
the file again.

```sh
pf-guest isabelle check isabelle/Incomplete.thy
pf-guest lean check lean/Incomplete.lean
```

## Save a report

Redirect JSON output into the project. You can give the report to the assistant
alongside the source file or commit it with your notes.

```sh
mkdir -p reports
pf-guest lean check lean/Example.lean --json > reports/lean.json
pf-guest isabelle check isabelle/Example.thy --json > reports/isabelle.json
```


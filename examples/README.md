# ProofFriends starter project

<img src="assets/ProofFriends.png" alt="ProofFriends logo with illustrated mathematical symbols" width="360">

For interactive solver examples, open **Editor** and choose a tool in its
welcome guide. These include Isabelle, Lean, Agda, Rocq, HOL4, OSCAR and
SageMath. **Explore** offers more solvers in Livebook.

Ask your assistant to copy the starter project into your workspace for
the terminal and Livebook exercises below. The proof-checking examples use
remote Isabelle and Lean workers. For a single example, try this in chat.

> Bring in `examples/lean/Broken.lean`. Explain why it fails. Ask Lean to
> check it, then change the statement on a copy and show me both verdicts.

For Isabelle, try the same exercise with `examples/isabelle/Broken.thy`.
Ask for the exact statement and any assumptions the corrected proof uses.
Each check saves the submitted text and result under `.pf/checks/` beside
the file. The examples below use both engines. Skip any that your host hasn’t configured.

After copying the starter project, choose **Livebook → Open**.
In `examples/`, open [Remote proof checks](Checks.livemd) or
[Save proof reports](SaveReports.livemd). Evaluate the cells in order.

## Logic engines

In **Explore**, choose **Open in Livebook** for a personal copy. Run setup
to load [Loge](https://github.com/jcschuster/loge) and its Smart Cells.
Edit and evaluate a Logic Source cell. The Elixir cells below it pass
its `.text` directly to the solver and display the results.

| Question | Experiment |
| --- | --- |
| [Datalog and equality saturation with egglog](logic/datalog.livemd) | Compute transitive closure and simplify a boat reservation query by equality saturation. |
| [Prolog with SWI-Prolog](logic/prolog.livemd) | Trace unification and backtracking, construct paths and reason about inherited permissions. |
| [Which feasible sets are preferable?](logic/preferences.livemd) | Compare inclusion and cardinality in ASP. |
| [How can egglog optimize matrix expressions?](logic/egglog.livemd) | Compare scaling costs and use inferred invertibility to guard inverse cancellation. |
| [Which Kripke frames distinguish two principles?](logic/provers.livemd) | Search for countermodels to excluded middle and prelinearity in Prolog. |
| [Does a schema migration preserve conformance?](logic/rdf.livemd) | Validate Turtle data with ShEx and SHACL. |
| [How many colours does an odd wheel need?](logic/colouring.livemd) | Compare ASP and Prolog with SMT-LIB when Z3 is installed. |
| [Why does exponent two imply commutativity?](logic/groups.livemd) | Derive the identity using egglog. Compare with a local proof when E is installed. |
| [Can an involution lose information?](logic/involutions.livemd) | Move from finite ASP models to equational reasoning. |
| [Which prerequisites are entailed?](logic/prerequisites.livemd) | Ground first-order clauses and check the negated conclusion with SAT. |

## Mathematical investigations

Open **Explore** and copy an investigation question into
chat. The assistant can bring in just that example. To run it yourself, open
**Terminal** and run the commands below from `examples/`.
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


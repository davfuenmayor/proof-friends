# Mathematical experiments

Use a tool when it answers a concrete question. Explain the search space,
assumptions and result in the guest’s terms. Save a reproducible script with
the guest’s work when useful. Cite the input and any limits in your answer.

For the direct library examples, run **one block per script** with `elixir experiment.exs`
on the guest Sprite. `Mix.install` downloads and caches dependencies on first use.
Use a fresh directory outside any Mix project. Keep solver runs bounded. A setup failure or timeout
says nothing about the mathematics.

## Notebooks

Livebook opens in `/workspace/projects`. For a repeatable experiment, put
`Mix.install` in the notebook setup cell and keep the computation in separate
cells. Use `examples/Checks.livemd` and `examples/SaveReports.livemd` with
their companion proof files for remote checks. If startup fails, inspect
`~/.config/proof-friends/livebook.log`.

## Loge Smart Cells

Offer **Explore → Open in Livebook** for interactive logic experiments.
The guest's copies are in `examples/logic/`. Consult the bundled
`~/.local/lib/proof-friends/examples/README.md` for topics. Use the same
source and solver as the notebook when investigating a result in chat.
Use Logic Source cells only for editing. Pass their `.text` to the solver
in separate Elixir cells, as in `datalog.livemd` and `prolog.livemd`.
Preserve the Smart Cell metadata. For changes to the formulas, guide the
guest to the Smart Cell editor. Editing only its generated Elixir leaves
the stored editor text unchanged.

State what each translation preserves. Equi-satisfiability alone does
not supply a model of the original problem. Ask before sending any source
or derivation to an external service. The default notebooks run locally.
Use the direct library examples below for finer control.

## Guided investigations

The two investigations in **Explore** have companion scripts and theories
in `~/.local/lib/proof-friends/examples/investigations/`. Copy the
requested pair into a fresh workspace folder. Run its script, explain the
result, then check the corresponding theory with `pf-guest` if requested
and configured. Otherwise use the local Isabelle installation if available.
Label the proof unchecked until a prover accepts it.

- **Involutions** uses `involutions.exs` and `Involutions.thy`. Clingo
  enumerates three-point cases. Egglog applies the undo law to a hypothetical
  collision. Isabelle checks injectivity on any type.
- **Prerequisites** uses `prerequisites.exs` and `Prerequisites.thy`. Rudof
  reads direct edges. Prolog follows two paths. To apply the theorem, assign
  levels 2 to topology, 1 to algebra and analysis, and 0 to sets. Check that
  every edge descends. The formal theorem assumes this condition.

## Clingo · finite search and counterexamples

Try [answer set programming](https://github.com/davfuenmayor/clingo_elixir/blob/main/livebooks/intro.livemd)
for constraints, optimal choices and finite models. Can a triangle be coloured
with two colours? Compare with the path obtained by dropping one edge.

```elixir
Mix.install([{:clingo_elixir, "== 0.1.0"}])

path = """
edge(1,2). edge(2,3).
1 { colour(X,1..2) } 1 :- X=1..3.
:- edge(X,Y), colour(X,C), colour(Y,C).
#show colour/2.
"""

[witness | _] = Clingo.solve!(path).models
3 = length(witness.shown)
[] = Clingo.solve!(path <> "edge(3,1).").models
IO.inspect(witness.shown, label: "Path colouring")
```

Check a witness against the original problem. Exhausting a finite domain
only rules out solutions in that domain under the encoded constraints.

## Egglog · equational reasoning

Use [equality saturation](https://github.com/davfuenmayor/egglog_elixir/blob/main/livebooks/index.livemd)
to explore equivalent expressions under explicit rules. Here both occurrences
of the additive identity can be removed.

```elixir
Mix.install([{:egglog_elixir, "== 0.3.0"}])

rules = """
(datatype Expr (Num i64) (Add Expr Expr))
(rewrite (Add x (Num 0)) x)
"""
input = """
(let expr (Add (Add (Num 7) (Num 0)) (Num 0)))
(run 3)
"""
"(Num 7)" = Egglog.Program.with_program(rules, fn program ->
  Egglog.Program.extract!(program, input, "expr")
end)
IO.puts("Extracted 7")
```

Justify each rule in the intended algebra. The extracted term depends on
the rules, run budget and cost model. Failure to merge terms cannot establish
inequality.

## SWI-Prolog · relations and proof search

Use [Prolog](https://github.com/davfuenmayor/swi_elixir/blob/main/livebooks/intro.livemd)
when the same relation should run in several directions. Try the
[proof search](https://github.com/davfuenmayor/swi_elixir/blob/main/livebooks/02_provers.livemd)
or [rule learning](https://github.com/davfuenmayor/swi_elixir/blob/main/livebooks/05_metagol.livemd)
notebooks for more advanced tasks. Start with the separate Port process.

```elixir
Mix.install([{:swi_elixir, "== 0.1.2"}])

{:ok, swi} = SWI.start_link(backend: :port)
try do
  splits = SWI.query(swi, "append(Left, Right, [a,b,c])") |> Enum.to_list()
  4 = length(splits)
  IO.inspect(splits, label: "All prefix and suffix pairs")
after
  SWI.stop(swi)
end
```

A learned rule is a hypothesis. Test new cases and distinguish failure
to find a derivation from a refutation.

## Rudof · linked data

Use [RDF and SPARQL](https://github.com/davfuenmayor/rudof_elixir/blob/main/livebooks/rudof-tutorial/intro.livemd)
to query a dependency graph, or ShEx and SHACL to check its structure.
This Git revision includes the native Linux x86-64 bundle (glibc 2.39+).

```elixir
Mix.install([{:rudof_elixir, github: "davfuenmayor/rudof_elixir",
  ref: "b9f5f4f8ae61d0d7f790fab800ace7be7db0785b"}])

data = """
@prefix : <https://example.org/> .
:theorem :uses :lemma .
:lemma :uses :axiom .
"""
query = """
PREFIX : <https://example.org/>
SELECT ?dependency WHERE { :theorem :uses ?dependency }
"""
{:ok, %{kind: :select, rows: [row]}} = Rudof.query(data, query)
["<https://example.org/lemma>"] = row
IO.inspect(row, label: "Direct dependency")
```

An edge records an assertion. Verifying a graph’s structure does not prove
the theorems it describes.

## Isabelle · formal proof checks

Use the existing `pf-guest` client for [Isabelle](https://github.com/davfuenmayor/isabelle_elixir/blob/main/livebooks/byom/Remote.livemd).
Check `pf-guest overview --json` first. If a remote Isabelle worker is configured, save this as
`Identity.thy` in a fresh directory and run `pf-guest isabelle check Identity.thy --json`.
This contacts the selected worker and may wake it.

```isabelle
theory Identity
  imports Main
begin
lemma "((x :: nat) + 0) + 0 = x"
  by simp
end
```

This checks a general natural-number identity related to the Egglog example.
Report the exact statement, assumptions and verdict. Inspect the theory for
admitted proofs. For interactive goals consult the adjacent `provers.md`.

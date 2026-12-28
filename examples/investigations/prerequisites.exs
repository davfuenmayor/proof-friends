# A course can require another course through several different routes.
Mix.install([
  {:rudof_elixir,
   github: "davfuenmayor/rudof_elixir", ref: "b9f5f4f8ae61d0d7f790fab800ace7be7db0785b"},
  {:swi_elixir, "== 0.1.2"}
])

graph = """
@prefix : <https://courses.example/> .
:topology :needs :analysis, :algebra .
:analysis :needs :sets .
:algebra :needs :sets .
"""

query = """
PREFIX : <https://courses.example/>
SELECT ?course ?prerequisite WHERE { ?course :needs ?prerequisite }
"""

{:ok, %{rows: rows}} = Rudof.query(graph, query)

# Pass only the simple course names from this example to Prolog.
name = fn iri ->
  [_, atom] = Regex.run(~r{^<https://courses\.example/([a-z]+)>$}, iri)
  atom
end

# Check the hypothesis used by Prerequisites.thy on every recorded edge.
levels = %{"topology" => 2, "analysis" => 1, "algebra" => 1, "sets" => 0}
edges = for [x, y] <- rows, do: {name.(x), name.(y)}

for {x, y} <- edges do
  unless Map.fetch!(levels, y) < Map.fetch!(levels, x) do
    raise "#{x} requires #{y}, but #{y} is not at a lower level. Check the ranking before searching."
  end
end

IO.puts("Every prerequisite has a lower level than its course.")

{:ok, swi} = SWI.start_link(backend: :port)

try do
  for {course, prerequisite} <- edges do
    {:ok, true} = SWI.call(swi, "assertz(needs(#{course},#{prerequisite}))")
  end

  # Enumerate paths in this acyclic graph. A cyclic graph needs a visited set.
  {:ok, true} = SWI.call(swi, "assertz((path(X,Y,[X,Y]) :- needs(X,Y)))")
  {:ok, true} = SWI.call(swi, "assertz((path(X,Y,[X|T]) :- needs(X,Z), path(Z,Y,T)))")
  routes = SWI.query(swi, "path(topology,sets,Route)") |> Enum.to_list()
  2 = length(routes)
  IO.inspect(routes, label: "Routes from topology to sets")
  {:ok, false} = SWI.call(swi, "path(topology,topology,_)")
after
  SWI.stop(swi)
end

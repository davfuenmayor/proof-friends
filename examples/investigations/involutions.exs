# Can applying a function twice undo it even if two inputs share an output?
Mix.install([{:clingo_elixir, "== 0.1.0"}, {:egglog_elixir, "== 0.3.0"}])

# Choose exactly one output per input and require f(f(x)) = x.
rules = """
point(1..3).
1 { f(X,Y) : point(Y) } 1 :- point(X).
:- f(X,Y), not f(Y,X).
#show f/2.
"""

models = Clingo.solve!(rules, models: :all).models
4 = length(models)
Enum.each(models, fn model -> IO.inspect(Enum.sort(model.shown), label: "Involution") end)

# Try to force a collision. This rules one out on three points only.
collision = """
same :- f(X,Z), f(Y,Z), X < Y.
:- not same.
"""

[] = Clingo.solve!(rules <> collision).models
IO.puts("No collision on three points.")

# Drop the size bound. If F(A) = F(B), applying F again recovers both inputs.
theory = """
(datatype Term (A) (B) (F Term))
(rewrite (F (F x)) x)
"""

experiment = """
(union (F (A)) (F (B)))
(let left (F (F (A))))
(let right (F (F (B))))
(run 3)
(check (= (A) (B)))
"""

Egglog.Program.with_program(theory, fn program ->
  IO.puts(
    "A and B merged. A representative is " <> Egglog.Program.extract!(program, experiment, "left")
  )
end)

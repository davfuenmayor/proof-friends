Theory Classes
Ancestors pred_set

(* Two equivalence classes that meet must coincide.
   Which part of the proof actually needs reflexivity? *)
Theorem intersecting_classes:
  (!x y. R x y ==> R y x) /\
  (!x y z. R x y /\ R y z ==> R x z) /\
  (?z. R a z /\ R b z) ==>
  {x | R a x} = {x | R b x}
Proof
  rw [EXTENSION] >>
  metis_tac []
QED

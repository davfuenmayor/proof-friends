From Stdlib Require Import Lia.

(* A full binary tree can be arbitrarily unbalanced. Does its shape
   affect the difference between its leaf and branch counts? *)
Inductive tree : Type :=
| leaf
| fork (left right : tree).

Fixpoint leaves (t : tree) : nat :=
  match t with
  | leaf => 1
  | fork l r => leaves l + leaves r
  end.

Fixpoint branches (t : tree) : nat :=
  match t with
  | leaf => 0
  | fork l r => 1 + branches l + branches r
  end.

Theorem one_more_leaf (t : tree) : leaves t = S (branches t).
Proof.
  induction t as [| l IHl r IHr].
  - reflexivity.
  - simpl. lia.
Qed.

(* Try adding a unary constructor. Where does the proof break? *)

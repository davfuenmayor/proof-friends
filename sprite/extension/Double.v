From Stdlib Require Import List.

Theorem twice (xs : list nat) :
  rev (rev xs) = xs.
Proof.
  apply rev_involutive.
Qed.

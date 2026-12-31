import Std

example (xs : List Nat) :
    xs.reverse.reverse = xs := by
  simp

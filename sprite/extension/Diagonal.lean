import Std

-- Cantor's diagonal argument, with subsets represented by predicates.
-- Suppose f lists every subset of α, including the diagonal subset.
theorem cantor {α : Type} (f : α → α → Prop) :
    ¬ (∀ S : α → Prop, ∃ a, f a = S) := by
  intro covers
  let D : α → Prop := fun x => ¬ f x x
  obtain ⟨a, ha⟩ := covers D
  have diagonal : f a a ↔ ¬ f a a := Iff.of_eq (congrFun ha a)
  have outside : ¬ f a a := fun h => diagonal.mp h h
  exact outside (diagonal.mpr outside)

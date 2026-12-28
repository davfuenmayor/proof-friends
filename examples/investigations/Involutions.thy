theory Involutions
  imports Main
begin

lemma involution_injective:
  fixes f :: "'a ⇒ 'a"
  assumes undo: "⋀x. f (f x) = x"
  shows "inj f"
proof (rule injI)
  fix a b
  assume "f a = f b"
  hence "f (f a) = f (f b)" by simp
  thus "a = b" by (simp only: undo)
qed

end

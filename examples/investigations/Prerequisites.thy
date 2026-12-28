theory Prerequisites
  imports Main
begin

lemma no_prerequisite_cycle:
  fixes needs :: "('a × 'a) set" and level :: "'a ⇒ nat"
  assumes lower: "⋀x y. (x,y) ∈ needs ⟹ level y < level x"
  shows "(a,a) ∉ needs^+"
proof -
  have descends: "level b < level a" if "(a,b) ∈ needs^+" for b
    using that by (induction rule: trancl_induct) (auto dest: lower intro: less_trans)
  show ?thesis using descends by fastforce
qed

end

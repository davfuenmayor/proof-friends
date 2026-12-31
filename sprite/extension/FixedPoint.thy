theory FixedPoint imports Main begin

text \<open>Intersect every set closed under F. Why is the result a fixed point,
  even when F need not preserve intersections?\<close>

theorem least_closed_set:
  fixes F :: "'a set \<Rightarrow> 'a set"
  assumes step: "\<And>A B. A \<subseteq> B \<Longrightarrow> F A \<subseteq> F B"
  defines "L \<equiv> \<Inter>{A. F A \<subseteq> A}"
  shows "F L = L"
proof
  show closed: "F L \<subseteq> L"
  proof (unfold L_def, rule Inter_greatest)
    fix A
    assume A: "A \<in> {A. F A \<subseteq> A}"
    have "F (\<Inter>{A. F A \<subseteq> A}) \<subseteq> F A"
      by (rule step, rule Inter_lower, rule A)
    also have "... \<subseteq> A" using A by simp
    finally show "F (\<Inter>{A. F A \<subseteq> A}) \<subseteq> A" .
  qed
  have "F (F L) \<subseteq> F L" by (rule step[OF closed])
  hence "F L \<in> {A. F A \<subseteq> A}" by simp
  thus "L \<subseteq> F L" unfolding L_def by (rule Inter_lower)
qed

end

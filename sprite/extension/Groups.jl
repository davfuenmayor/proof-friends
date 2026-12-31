import Oscar

# Why is the general quintic different from the quartic?
# Each step replaces a group by its commutator subgroup.
for n in (4, 5)
    G = Oscar.symmetric_group(n)
    series = Oscar.derived_series(G)
    orders = Oscar.order.(series)
    println("S", n, "   ", join(orders, " → "))
    println("Last subgroup: ", last(series))
    @assert (last(orders) == 1) == Oscar.is_solvable(G)
end

# Try alternating_group instead. Which initial step disappears?
# For a specific quintic, what would you need to know about its Galois group?

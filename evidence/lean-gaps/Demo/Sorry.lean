-- Constructed demo for the Lean gap guides (parts 31-32).
axiom magicAdd : Nat → Nat → Nat

def total (xs : List Nat) : Nat :=
  xs.foldl magicAdd 0

theorem total_empty : total [] = 0 := sorry

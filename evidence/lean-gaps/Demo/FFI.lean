-- Constructed demo for the Lean gap guides (parts 31-32).
@[extern "demo_shuffle"]
opaque shuffle : Array Nat → Array Nat

def deal (deck : Array Nat) : Array Nat :=
  shuffle deck

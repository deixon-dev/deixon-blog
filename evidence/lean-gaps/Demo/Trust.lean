-- Constructed demo for the Lean gap guides (parts 31-32).
unsafe def fastHead : List Nat → Nat
  | x :: _ => x
  | [] => 0

partial def spinForever : Nat → Nat
  | 0 => 0
  | n + 1 => spinForever n

def decideSmall (n : Nat) : Bool :=
  native_decide (n < 1000000)

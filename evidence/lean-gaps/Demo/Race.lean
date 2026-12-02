-- Constructed demo for the Lean gap guides (parts 31-32).
def bumpTwo (r : IO.Ref Nat) : IO Unit := do
  let a ← r.get
  let b ← r.get
  r.set (a + b + 1)

def race : IO Nat := do
  let r ← IO.mkRef 0
  let t ← IO.asTask (bumpTwo r)
  bumpTwo r
  t.get
  r.get

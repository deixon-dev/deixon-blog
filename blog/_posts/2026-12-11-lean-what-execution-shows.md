---
title: "What Lean's kernel leaves open — and why only execution shows it"
description: "Six aspects a checked proof leaves open, sorted by which reader can see them: the file's text, or the environment Lean builds when it elaborates the file. Tested only (no real-world use reported yet) — for Lean, deixon can propose a candidate but never confirm one."
layout: post
series: deixon
part: 36
date: 2026-12-11
---

*Part 36 of 40 in a series on deixon. Six aspects a checked proof leaves open, sorted by who can see them: the file's text, or the elaborated environment. Tested only (no real-world use reported yet) — for Lean, deixon can propose a candidate but never confirm one.*

The kernel establishes exactly one thing: a proof term checks against a statement, relative to its definitions and axioms. Everything else is someone else's problem — whether the statement is the one you wanted, whether its hypotheses can hold, whether the code the statement names is the code that runs, whether any schedule behaves the way the proof assumes, whether most of the code has a theorem at all. [Part 32]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-trust-base %}) drew that boundary from the top. This post sorts what is left over by *which reader can see it*, because the two readers differ in a way that is easy to miss.

A file's text says what was written. The elaborated environment says what Lean *understood*: macros expanded, names resolved to declarations, implicit arguments and types inferred, and the axiom set each theorem actually rests on ([elaboration and compilation](https://lean-lang.org/doc/reference/4.36.0/Elaboration-and-Compilation/)). Most of the list below lives in that distance. A `sorry` spliced in by a macro template is a word in a template and nothing at the theorem. A vacuous hypothesis looks exactly like a load-bearing one. A type too weak to say what you wanted looks exactly like a type.

"Execution" here means running Lean on the file, not running the code: what comes back is an environment, not a behaviour. That distinction is the spine of everything below, and it is why the fifth aspect on the list needs something else entirely.

## The six, sorted by who can see them

| Aspect | Text alone | Elaborated environment |
|---|---|---|
| Binding to code (`@[extern]`, `implemented_by`) | the attribute and its symbol string, as written | the signature as inferred — arity and types a seam check could compare. The C side stays trusted; nobody verifies it |
| Holes the kernel accepts (`sorry`, `axiom`, `unsafe`, `partial`, `native_decide`) | the keyword at a line, and users by name-resolved spelling | the axiom set per theorem: which declarations transitively depend on it, `#print axioms`-shaped, not name-guessed |
| Vacuity | hypotheses, as written | whether the hypotheses can be satisfied at all, and whether the conclusion says anything about a value that can exist |
| Weak types | `Nat`, `Bool`, a name | the relation that was never written, and the goal the proof never opened |
| Schedules, FFI calls, IO | `IO`, `Task`, `@[extern]` in the signature | nothing. No environment describes an interleaving; this needs a model, and the model needs the same facts |
| Coverage | which declarations have a theorem and which do not | the same, resolved — including declarations a macro or an attribute generated |

Two rows are worth reading as the pair they make. The first is trusted by neither reader: text shows the attribute, the environment shows the Lean side, and the C function on the other end is met at runtime or not at all. The fifth is invisible to the environment by nature, which is the subject of [part 35]({{ site.baseurl }}{% post_url 2026-12-02-models-meet-proofs %}) and the reason a proof and a model complement rather than compete.

## Why this matters for a temporal and structural tool

The sorting above is not a taxonomy for its own sake. deixon's subject is *temporal and structural* behaviour, and both live below the surface of a file. A structural check — of the shape of the data a definition carries — rests on resolved types, bodies and axiom sets: whether this property is bound to this definition, this proof rests on this axiom, this type is strong enough to carry the property claimed. A temporal claim — this timeout races this publication, this state machine cannot commit twice — is a statement about order over time, checked over a model built from those definitions and bodies within stated bounds. Reading the sources supplies neither.

So the difference between the two readers is one of **kind, not degree**:

| what is read | what the tool can do |
|---|---|
| the sources | **propose** a candidate, and refuse to confirm it, because the term a confirmation would rest on is not in hand |
| the elaborated environment | **could decide** — confirm or refuse with a reason, because the term, its axioms and its seams are in hand |

That is why today's Lean findings are proposals and are labelled as such, and why the elaborated read would decide rather than a nicer version of the first proposing.

## Three shapes, constructed

Each example is written for this post, not lifted from a package.

**A `sorry` behind a macro.** The statement below is false — `[1].foldl Nat.add 0` is 1, not 0 — and the kernel accepts it, correctly, because it checks the term it is handed.

```lean
macro "close_goal" : tactic => `(tactic| sorry)

theorem total_zero (xs : List Nat) : xs.foldl Nat.add 0 = 0 := by
  close_goal
```

Text shows a theorem whose proof is one word and, somewhere above, a macro whose template contains a `sorry`. What it cannot do is join them: whether this use of `close_goal` expanded into a `sorry` term, and so whether `total_zero` and everything downstream of it rest on `sorryAx`. Macro template lines are among the silent misses a text read already documents ([part 34]({{ site.baseurl }}{% post_url 2026-12-02-lean-trust-triage %})), so this is not a hypothetical edge — it is a named blind spot. The environment answers it directly, in the one currency that cannot be spoofed: the axiom set.

What deixon could report from there: the shape its `sorry` row already has — declaration, line, and the declarations that depend on it — but attributed through expansion instead of inferred from spelling.

**A hypothesis that cannot hold.** This one is true and says nothing: no pair of `Nat`s satisfies both hypotheses, so there is no overflow case it rules out.

```lean
theorem never_overflows (cap used : Nat) (h : used ≤ cap) (hbig : cap < used) :
    used = cap := by
  omega
```

In text, `used ≤ cap` and `cap < used` sit beside each other like any two hypotheses. In the environment, both resolve to the same ordering on `Nat`, with `<` unfolding into `≤` on a successor, which is what makes the question askable at all: try to satisfy the hypothesis set, and if nothing does, the theorem is decoration. What deixon could report: *"no witness for this hypothesis set within the tested bound — treat the theorem as possibly vacuous."* A proposal, deliberately, because failing to find a witness is not a proof that none exists, and a hypothesis set a checker cannot reach still looks load-bearing from the outside.

**A `Boolean` where a bound mattered.** The proof passes; the statement is not the one you wanted.

```lean
def withinCap (used cap : Nat) : Bool := decide (used ≤ cap)

def reserve (used cap : Nat) : Option Nat :=
  if withinCap used cap then some (used.succ) else none

theorem reserve_isSome (used cap : Nat) (h : withinCap used cap = true) :
    (reserve used cap).isSome = true := by
  simp [reserve, withinCap, h]
```

`reserve` still hands back `used.succ` when that number is over the cap, and `withinCap used cap = true` is a fact about a `Bool` from which `used ≤ cap` does not follow without a bridging lemma the file does not contain. In text: a definition, a hypothesis, a theorem, a green check. In the environment the types are explicit — conclusion an equality in `Bool`, hypothesis an equality in `Bool`, and the bound you care about a `Prop` over `Nat` that the proof never opens. Had `withinCap` returned `Prop`, the same theorem would have said the thing you wanted. What deixon could report: *"conclusion is a `Bool` equation; no hypothesis carries a relation the caller's bound can be derived from"* — a weak-type proposal, and the word proposal is doing work, because whether a type is too weak depends on what the caller needs, and the caller is the person.

## What this reader cannot do

Two limits. The first is permanent; the second is today's.

**It cannot check the kernel.** Nothing here says *the proof is right*; that would mean auditing the kernel, the elaborator, the toolchain and the axioms, which is [part 32]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-trust-base %})'s trust base and not a blog tool's job. The claim has exactly one shape: *Lean proved this; here is what the proof does not cover.* If a kernel accepted a false statement, every aspect above would be beside the point, and no amount of reading fixes that.

**It reads Lean as text today.** So every line above is a proposal: aspect names, lines, spellings, gaps inferred from shape — never confirmations. The elaborated environment is the door that would turn proposals into confirmations; it is planned and being built, with no published date. Until it is here, the behaviour already in place is: the seam check on `@[extern]` refuses for want of exported extern rows rather than passing an empty pairing ([part 33]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-gaps %})). A refusal is the product working.

## Coverage, the aspect text can answer

One item on the list needs no environment. Coverage is visible in the text, and it is what makes "verified" misleading: a codebase can be honest proof by proof — no hole, no vacuity, no weak type — and still leave most of itself untouched. A text read can say which declarations have no theorem; what it cannot say is which of those mattered, and that is a person's judgement, not a checker's. Coverage is also the cheapest thing to report, which is exactly why it should never be the only thing reported. A list of trust markers with no denominator reads like a survey of the code; it is a survey of the theorems.

Read with [part 32]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-trust-base %}) (what a proof covers), [part 33]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-gaps %}) (the gap map this sorts), [part 34]({{ site.baseurl }}{% post_url 2026-12-02-lean-trust-triage %}) (the triage), and [part 35]({{ site.baseurl }}{% post_url 2026-12-02-models-meet-proofs %}) (what models add where no environment reaches).

## Sources

Lean language and reference: [elaboration and compilation](https://lean-lang.org/doc/reference/4.36.0/Elaboration-and-Compilation/) (macro expansion, elaboration results, the kernel); [validating a proof](https://lean-lang.org/doc/reference/4.36.0/ValidatingProofs/) (`sorry`, `#print axioms`, the built-in axioms); [declaration modifiers](https://lean-lang.org/doc/reference/4.36.0/Definitions/Modifiers/) (`partial`, `unsafe`); [notations and macros](https://lean-lang.org/doc/reference/4.36.0/Notations-and-Macros/); [foreign function interface](https://lean-lang.org/doc/reference/4.36.0/Run-Time-Code/Foreign-Function-Interface/); [IO](https://lean-lang.org/doc/reference/4.36.0/IO/) and [tasks](https://lean-lang.org/doc/reference/4.36.0/IO/Tasks-and-Threads/).

{% include series.html %}

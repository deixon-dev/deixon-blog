---
title: "What your Lean proof doesn't cover"
description: "Proofs cover logic. Trust markers, concurrency, foreign code, and the shipped artifact need a different reader: the gap map, walked against a four-file demo package."
layout: post
series: deixon
part: 33
date: 2026-12-02
---

*Part 33 of 40 in a series on deixon. A decision guide for Lean team leads: the gaps a proof leaves, what goes wrong visibly, and what deixon reports. Readiness, in plain words: tested only (no real-world use reported yet), reading the file's text rather than Lean's checked meanings, and weak in the sense that it can propose a candidate but never confirm one against the code.*

New to Lean? Start with [part 32]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-trust-base %}), then come back.

A Lean proof says the logic holds. It says nothing about the `sorry` that stands in for a proof, the axiom it trusts, the `partial` definition that may hang, the `unsafe` block the checker cannot see, the oracle behind `native_decide`, the interleavings of `IO.Ref` and `Task`, the C behind `@[extern]`, or whether the artifact that ships is the model that was proved. The table below maps each gap to what goes wrong and to what deixon reports on a text read of the package. The same table lives in [the user manual](https://github.com/deixon-dev/deixon/blob/main/docs/user-manual/lean-audit.md#what-a-lean-proof-doesnt-cover), which is the reference copy.

Read the last column with three verbs in mind: **spotted** means a name and line found in the source text; **proposed** means a slice or candidate offered for model checking; **needs facts** means deixon refuses until a person supplies elaborated facts from their own toolchain. A text read is intentionally weak — it proposes, never confirms.

| Gap | Visible consequence | Deixon on a text read |
|---|---|---|
| `sorry` (an admitted hole) | anything downstream ungrounded; wrong behavior if the warning is missed | spotted: file, line, declaration, and its transitive users |
| Axioms (trusted assumptions) | a wrong axiom voids every proof that uses it | spotted: declaration and users, [over-approximated]({{ site.baseurl }}/#glossary) through name-resolved calls |
| `partial` (maybe-nonterminating) | definitions that may hang | spotted by keyword; whether a particular call terminates is not checked |
| `unsafe` (exempt from kernel checking) | unchecked operations crash or miscompute | spotted by keyword; the unchecked body is not checked |
| `native_decide` (a kernel-trusted oracle) | a wrong one means false confidence | spotted: file, line, declaration; the oracle's answer is not verified |
| `IO.Ref`/`Task` interleavings (shared refs, spawned tasks) | lost updates, races, deadlocks | race slices proposed from receiver-name spelling; joins are not rows and there are no [happens-before]({{ site.baseurl }}/#glossary) edges on a text read |
| `@[extern]` C code (foreign functions) | segfaults, ABI breakage | declaration and symbol spotted; the seam check refuses on text and needs exported facts |
| Proved model vs shipped code | the proof holds of a model the artifact drifted from | slices proposed from the shipped sources; confirmation needs exported facts |

## One row, walked end to end

The demo package is four tiny files under `evidence/lean-gaps` in this repository. Its sorry file ([Sorry.lean](https://github.com/deixon-dev/deixon-blog/blob/main/evidence/lean-gaps/Demo/Sorry.lean)):

```lean
axiom magicAdd : Nat → Nat → Nat

def total (xs : List Nat) : Nat :=
  xs.foldl magicAdd 0

theorem total_empty : total [] = 0 := sorry
```

deixon reports `sorry` at line 7 in `total_empty`, the axiom `magicAdd` at line 2, and both `total` and `total_empty` as users of that axiom. That is the shape of a text read: names and lines to act on, never a verdict the text cannot support.

## What deixon refuses

Seam checks, confirmation, and drift need elaborated facts — a person-exported file that does not exist yet — so on text reads they refuse out loud instead of passing quietly. The seam check on the demo's `@[extern]` says so directly: the facts were read as text, and it needs elaborated extern rows. A refusal is the product working: the alternative is a vacuous pass.

Putting it together: on Lean text, deixon checks stated temporal and structural properties over modelled behaviours within stated bounds where it can slice a model, and is otherwise a reading aid for the gaps a proof leaves open. It can surface the places to look, propose models for the concurrency and structure it can slice, and refuse checks whose inputs it does not have. It does not verify the Lean kernel, the proof's statement, or the behavior of arbitrary effects.

[Part 34]({{ site.baseurl }}{% post_url 2026-12-02-lean-trust-triage %}) runs the triage: what to do about each spot, and what the reader cannot see. [Part 36]({{ site.baseurl }}{% post_url 2026-12-11-lean-what-execution-shows %}) asks the same six gaps a different question: which a file's text can settle, and which only the elaborated environment can.

## Sources

Lean language and reference: [lean-lang.org](https://lean-lang.org/); [validating a proof](https://lean-lang.org/doc/reference/4.36.0/ValidatingProofs/) (`sorry`, axioms); [declaration modifiers](https://lean-lang.org/doc/reference/4.36.0/Definitions/Modifiers/) (`partial`, `unsafe`); [foreign function interface](https://lean-lang.org/doc/reference/4.36.0/Run-Time-Code/Foreign-Function-Interface/); [IO](https://lean-lang.org/doc/reference/4.36.0/IO/) and [tasks](https://lean-lang.org/doc/reference/4.36.0/IO/Tasks-and-Threads/). Proof boundaries: [CompCert manual](https://compcert.org/man/manual001.html), [seL4 assumptions](https://www.sel4.systems/Verification/assumptions.html). Model checking: [AWS in CACM](https://cacm.acm.org/research/how-amazon-web-services-uses-formal-methods/), [Alloy tutorial](https://alloytools.org/tutorials/online/maintext-FS-1.html), [TLA+ home](https://lamport.azurewebsites.net/tla/tla.html), [TLA+ tutorial](https://conf.tlapl.us/2023/tutorial-merz.pdf).

{% include series.html %}

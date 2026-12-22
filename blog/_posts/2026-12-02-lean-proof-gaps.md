---
title: "What your Lean proof doesn't cover"
description: "Proofs cover logic. Trust markers, concurrency, foreign code, and the shipped artifact need a different reader: the gap map, walked against a four-file demo package."
layout: post
series: deixon
part: 33
date: 2026-12-02
---

*Part 33 of 40 in a series on deixon. A decision guide for Lean team leads: every gap a proof leaves, what goes wrong visibly, and what deixon reports. Readiness, in plain words: tested only (no real-world use reported yet), reading the file's text rather than Lean's checked meanings, and weak in the sense that it can propose a candidate but never confirm one against the code.*

New to Lean? Start with [part 32]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-trust-base %}), then come back.

A Lean proof says the logic holds. It says nothing about the `sorry` holding it up, the axiom it trusts, the `partial` definition that may hang, the `unsafe` block the checker cannot see, the oracle behind `native_decide`, the interleavings of `IO.Ref` and `Task`, the C behind `@[extern]`, or whether the artifact that ships is the model that was proved. The table below is the whole map; the same table lives in [the user manual](https://github.com/deixon-dev/deixon/blob/main/docs/user-manual/lean-audit.md#what-a-lean-proof-doesnt-cover), which is the reference copy.

| Gap | Visible consequence | Deixon today |
|---|---|---|
| `sorry` (an admitted hole) | anything downstream ungrounded; wrong behavior if the warning is missed | spotted with file, line, declaration, plus transitive users |
| Axioms (trusted assumptions) | a wrong axiom voids every proof that uses it | spotted with users [over-approximated]({{ site.baseurl }}/#glossary) through name-resolved calls |
| `partial` (maybe-nonterminating) | definitions that may hang | spotted by keyword |
| `unsafe` (exempt from kernel checking) | unchecked operations crash or miscompute | spotted by keyword |
| `native_decide` (a kernel-trusted oracle) | a wrong one means false confidence | spotted with file, line, declaration |
| `IO.Ref`/`Task` interleavings (shared refs, spawned tasks) | lost updates, races, deadlocks | race slices proposed (matched by receiver-name spelling); joins not rows, no [happens-before]({{ site.baseurl }}/#glossary) edges |
| `@[extern]` C code (foreign functions) | segfaults, ABI breakage | decl+symbol spotted; seam check refuses on text, needs exported facts |
| Proved model vs shipped code | the proof holds of a model the artifact drifted from | slices propose from the shipped sources; confirmation needs exported facts |

## One row, walked end to end

The demo package is four tiny files under `evidence/lean-gaps` in this repository. Its sorry file ([Sorry.lean](https://github.com/deixon-dev/deixon-blog/blob/main/evidence/lean-gaps/Demo/Sorry.lean)):

```lean
axiom magicAdd : Nat → Nat → Nat

def total (xs : List Nat) : Nat :=
  xs.foldl magicAdd 0

theorem total_empty : total [] = 0 := sorry
```

deixon reports `sorry` at line 7 in `total_empty`, the axiom `magicAdd` at line 2, and both declarations as axiom users. That is the whole shape of a text read: names and lines it can point at, never a verdict it cannot support.

## What deixon refuses

Seam checks, confirmation, and drift need elaborated facts — a person-exported file that does not exist yet — so on text reads they refuse out loud instead of passing quietly. The seam check on the demo's `@[extern]` says so directly: the facts were read as text, and it needs elaborated extern rows. A refusal is the product working: the alternative is a vacuous pass.

[Part 34]({{ site.baseurl }}{% post_url 2026-12-02-lean-trust-triage %}) runs the triage: what to do about each spot, and what the reader cannot see. [Part 36]({{ site.baseurl }}{% post_url 2026-12-11-lean-what-execution-shows %}) asks the same six gaps a different question: which a file's text can settle, and which only the elaborated environment can.

## Sources

Lean language and reference: [lean-lang.org](https://lean-lang.org/); [validating a proof](https://lean-lang.org/doc/reference/4.36.0/ValidatingProofs/) (`sorry`, axioms); [declaration modifiers](https://lean-lang.org/doc/reference/4.36.0/Definitions/Modifiers/) (`partial`, `unsafe`); [foreign function interface](https://lean-lang.org/doc/reference/4.36.0/Run-Time-Code/Foreign-Function-Interface/); [IO](https://lean-lang.org/doc/reference/4.36.0/IO/) and [tasks](https://lean-lang.org/doc/reference/4.36.0/IO/Tasks-and-Threads/). Proof boundaries: [CompCert manual](https://compcert.org/man/manual001.html), [seL4 assumptions](https://www.sel4.systems/Verification/assumptions.html). Model checking: [AWS in CACM](https://cacm.acm.org/research/how-amazon-web-services-uses-formal-methods/), [Alloy tutorial](https://alloytools.org/tutorials/online/maintext-FS-1.html), [TLA+ home](https://lamport.azurewebsites.net/tla/tla.html), [TLA+ tutorial](https://conf.tlapl.us/2023/tutorial-merz.pdf).

{% include series.html %}

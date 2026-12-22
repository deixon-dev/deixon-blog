---
title: "Where models meet proofs"
description: "What bounded model checking adds to the gaps in a Lean proof, how deixon gets from code to a model verdict and a confirmed result, and the limits beside each method."
layout: post
series: deixon
part: 35
date: 2026-12-02
---

*Part 35 of 40 in a series on deixon. Per gap class, what model checking adds over proof — and the limits of each method, stated beside its power.*

A Lean proof closes its logic; [part 33]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-gaps %}) lists what it leaves open. Model checking can help with two kinds of gap and with part of a third. It cannot help with trust markers, and it never closes a gap by itself. The rule to keep beside everything below: **a bounded checker explores every behaviour inside its bound and says nothing beyond it.**

| Gap class | What model checking adds | Limit beside the power |
|---|---|---|
| Concurrency (`IO.Ref`/`Task` interleavings) | A TLA+ spec of the protocol lets TLC explore every reachable interleaving of a finite instance — fixed constants, explicit state constraints, counted states — and print the exact trace that breaks a property ([tutorial](https://conf.tlapl.us/2023/tutorial-merz.pdf)) | The instance is finite, so a clean result covers the checked scope, not every deployment |
| Structure (data shapes, relations, invariants) | Alloy declares the shape and searches every instance in a scope for a violation, automatically; its founding bet is that most checkable errors show up small ([tutorial](https://alloytools.org/tutorials/online/maintext-FS-1.html)) | Alloy "makes no guarantee about the property holding for larger scopes" |
| Trust markers (`sorry`, axioms, `partial`, `unsafe`, `native_decide`, `@[extern]`) | Nothing: models add no check here beyond [part 33]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-gaps %})'s spots — file, line, users | Disposition is process: fix, justify, fence, audit ([part 34]({{ site.baseurl }}{% post_url 2026-12-02-lean-trust-triage %})) |
| Proved model vs shipped code | Static confirmation can place a model-level counterexample in the shipped source step by step — the part of this gap a checker cannot close alone | Unconfirmed findings stay model-level; text reads refuse confirmation, and Lean text reads need exported facts |

**How deixon gets there.** It reads the shipped source and spots trust markers by text (or uses a person's elaborated facts when supplied). It proposes slices — concurrency slices for shared refs and task spawns, structural slices where a shape qualifies — and generates the model skeleton for the slice (TLA+ skeletons generate directly on a Lean text read; Alloy generation refuses until typed fields land). A model checker then returns one of two things: a counterexample trace inside the bound, or a clean result inside it. Deixon's confirmation step reads the trace back against the source and marks a finding **confirmed** only when each step is placed in the code; otherwise it stays **model-level**. On a Lean text read, confirmation is refused until exported facts are supplied.

**The industrial context, briefly.** At AWS, TLA+ found subtle bugs its engineers were sure no other method would have caught, past design review, code review, static analysis, stress testing and fault injection ([CACM](https://cacm.acm.org/research/how-amazon-web-services-uses-formal-methods/)). That is the power; the finite-bound limit above is the price.

**How deixon helps, in one pass.** (1) Read: spot trust markers and report locations and users. (2) Slice: propose the concurrency or structural slice worth checking. (3) Model: check the bounded model and return a trace or a bounded clean result. (4) Confirm: place the trace against shipped source where the facts permit, or label it model-level. (5) Refuse: when the input cannot support a check, say so. Nowhere in that pass does a clean bounded result become a proof.

Read with [part 33]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-gaps %}) (the map) and [part 34]({{ site.baseurl }}{% post_url 2026-12-02-lean-trust-triage %}) (the triage).

{% include series.html %}

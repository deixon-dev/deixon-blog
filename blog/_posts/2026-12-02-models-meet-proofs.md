---
title: "Where models meet proofs"
description: "For each Lean gap class: what TLA+ and Alloy checking add, with each method's limits stated beside its power — bounded checking mitigates, never eliminates."
layout: post
series: deixon
part: 35
date: 2026-12-02
---

*Part 35 of 35 in a series on deixon. The honest centrepiece: per gap class, what model checking adds over proof — and the limits of each method, stated beside its power.*

*Previously part 34 of 35.*

The short version first: bounded checking mitigates every gap below; it eliminates none. A model checker explores behaviours exhaustively *within a bound* and says nothing beyond it. Keep that sentence beside everything that follows.

**Concurrency: TLC earns its keep.** Proofs say nothing about interleavings; a TLA+ spec of the same protocol says nothing else. TLC explores every reachable interleaving of a finite instance — fixed constants, explicit state constraints, counted states (the shape the [official tutorial](https://conf.tlapl.us/2023/tutorial-merz.pdf) walks) — and prints the exact trace that breaks a property. This is the industrial record, not a hope: at AWS, TLA+ found subtle bugs its engineers are sure no other method would have caught, past deep design reviews, code reviews, static analysis, stress testing, and fault-injection testing ([CACM](https://cacm.acm.org/research/how-amazon-web-services-uses-formal-methods/)). The limit beside the power: the instance is finite, so a clean verdict covers the checked scope, not all deployments. (TLA+ itself, in its author's one line, is for "eliminating fundamental design errors, which are hard to find and expensive to correct in code" — [home page](https://lamport.azurewebsites.net/tla/tla.html).)

**Structure: Alloy searches small.** Data shapes, relations, invariants — Alloy declares them and searches every instance within a scope for a violation, fully automatically. Its founding bet is the small scope hypothesis: most checkable errors show up small. The limit beside the power, in the tutorial's own words: Alloy "makes no guarantee about the property holding for larger scopes" ([Alloy tutorial](https://alloytools.org/tutorials/online/maintext-FS-1.html)).

**Trust markers: spotted, never modelled.** `sorry`, axioms, `partial`, `unsafe`, `native_decide`, `@[extern]` — models add nothing here beyond what [part 33]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-gaps %}) reports: the spot, with file, line, and users. Mitigation is process (fix, justify, fence, audit — [part 34]({{ site.baseurl }}{% post_url 2026-12-02-lean-trust-triage %})), not checking. Stating this plainly is the point: a method section that claims everything checks everything is advertising.

**Shipped code: confirmation closes part of the gap.** The proved-model-vs-shipped-code gap narrows exactly where deixon confirms counterexamples against the real source step by step — and only there; unconfirmed findings stay model-level, and text reads never confirm at all.

Read with [part 33]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-gaps %}) (the map) and [part 34]({{ site.baseurl }}{% post_url 2026-12-02-lean-trust-triage %}) (the triage).

{% include series.html %}

---
title: "What a Lean proof covers (and what it trusts)"
description: "A zero-Lean on-ramp: what Lean is, what a machine-checked proof actually covers, and the trust base underneath it — kernel, toolchain, axioms, and foreign code."
layout: post
series: deixon
part: 32
date: 2026-12-02
---

*Part 32 of 39 in a series on deixon. Start here if Lean is new: what the language is, what its proofs cover, and everything they quietly trust. Readiness, in plain words: tested only (no real-world use reported yet) throughout — for Lean, deixon can propose a candidate but never confirm one against the code.*

Lean is an [open-source programming language and proof assistant](https://lean-lang.org/) in one: the same language writes programs and machine-checked proofs about them. A proof in Lean is logic, checked by a small trusted kernel: if the kernel accepts it, the logic holds — *given* everything the proof stands on. That list is longer than newcomers expect, and it is the subject of this arc.

**What the kernel checks.** Every definition and theorem elaborates to Lean's core language, which the kernel type-checks. The reference manual's [validation guide](https://lean-lang.org/doc/reference/4.36.0/ValidatingProofs/) tells honest provers how to audit a proof: run `#print axioms` on a theorem and confirm it depends only on the built-ins (`propext`, `Classical.choice`, `Quot.sound`). If `sorryAx` shows up, the theorem or something it uses contains `sorry` — an admitted hole — and is incomplete. The guide draws the line that matters here: honest attempts need protection against mistakes, while misleading ones need auditing, because the kernel checks logic, not intent.

**What the proof trusts anyway.** Past the kernel: the elaborator that turns surface syntax into core terms; the compiler and toolchain that turn definitions into running code; every axiom beyond the built-ins; and, at the edges, `unsafe` definitions (exempt from kernel checking) and `partial` definitions (termination proofs disabled) ([declaration modifiers](https://lean-lang.org/doc/reference/4.36.0/Definitions/Modifiers/)), natively evaluated decisions (which appear as the `Lean.trustCompiler` axiom), and foreign functions, whose [interface](https://lean-lang.org/doc/reference/4.36.0/Run-Time-Code/Foreign-Function-Interface/) the reference calls out as designed for internal use and unstable. None of this is a flaw in Lean — every verified system has such a list. CompCert's manual states roughly ten percent of its pipeline unverified (elaboration, assembling, linking), with the external toolchain validated separately ([chapter 1](https://compcert.org/man/manual001.html)); seL4 publishes its assumption list (assembly, hardware, boot, DMA, timing) ([assumptions](https://www.sel4.systems/Verification/assumptions.html)). The discipline is the same: write down what the proof does not cover, then check that list by other means.

**Where concurrency lives.** Lean is pure at heart: the reference explains that effect order needs the IO monad precisely because evaluation order is otherwise unspecified ([IO](https://lean-lang.org/doc/reference/4.36.0/IO/)). Threads and tasks (`Task.spawn`, blocking gets, a thread pool) are execution machinery ([Tasks and Threads](https://lean-lang.org/doc/reference/4.36.0/IO/Tasks-and-Threads/)). A proof covers only what it states; nothing in the kernel connects a verified function to the schedule it runs under. That absence is exactly where model checking earns its keep, in [part 35]({{ site.baseurl }}{% post_url 2026-12-02-models-meet-proofs %}).

[Part 33]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-gaps %}) maps each gap to what deixon reports; [part 34]({{ site.baseurl }}{% post_url 2026-12-02-lean-trust-triage %}) works the triage. Read this post first, then those two.

{% include series.html %}

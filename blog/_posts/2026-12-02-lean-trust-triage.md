---
title: "Triage your Lean trust spots"
description: "Run deixon over a Lean package, read the spotted trust markers, and disposition each one: fix the sorry, justify the axiom, fence the partial, audit the rest — plus the known silent misses."
layout: post
series: deixon
part: 34
date: 2026-12-02
---

*Part 34 of 40 in a series on deixon. A worked triage run over a four-file demo package: what each spot means, what to do about it, and what the reader cannot see. Readiness, in plain words: a worked demo on an invented package, tested only (no real-world use reported yet); for Lean, deixon can propose a candidate but never confirm one.*

New to Lean? Start with [part 32]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-trust-base %}).

[Part 33]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-gaps %}) mapped every gap a Lean proof leaves. This one runs the triage: the demo package reports, and each report gets a disposition. The repeatable form lives as a checklist in [the user manual](https://github.com/deixon-dev/deixon/blob/main/docs/user-manual/lean-audit.md#triage-checklist).

## Markers: fix, justify, fence, audit

[Trust.lean](https://github.com/deixon-dev/deixon-blog/blob/main/evidence/lean-gaps/Demo/Trust.lean) reports three spots: `unsafe` on `fastHead`, `partial` on `spinForever`, `native_decide` in `decideSmall` at line 11. Dispositions: audit what the checker cannot see in `fastHead`; bound or fence `spinForever` to inputs that terminate; re-check the `native_decide` call, because the kernel trusts the oracle's answer. The sorry file triages the same way: fix the `sorry` in `total_empty` or fence it, and justify `magicAdd` or remove it — every transitive user (downstream dependent) stays ungrounded until then.

## The extern: confirm the symbol, expect the refusal

[FFI.lean](https://github.com/deixon-dev/deixon-blog/blob/main/evidence/lean-gaps/Demo/FFI.lean) spots `shuffle` with symbol `demo_shuffle` at line 3. Confirm the symbol exists in the C it ships with — then expect the seam check to refuse: on text reads it has names and symbols but no arity or types, and it says so instead of passing an empty pairing.

## The race: read the proposal, mind the absences

[Race.lean](https://github.com/deixon-dev/deixon-blog/blob/main/evidence/lean-gaps/Demo/Race.lean) proposes the race: one `IO.asTask` start targeting `bumpTwo` at line 9. Read it against the code — and mind what is absent: join facts are not rows on text reads, closures and multi-line actions miss, so absence from the list proves nothing.

## What the reader cannot see

Ref types in parentheses (in `(...)` binders), skipped lines (macro templates, antiquotations — Lean's macro-splicing syntax), closures and multi-line spawn actions, anonymous blocks and metacommands, generated code. Check all of these by hand; the triage is complete only with them.

{% include series.html %}

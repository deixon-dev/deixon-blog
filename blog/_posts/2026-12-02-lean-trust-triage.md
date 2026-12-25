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

[Part 33]({{ site.baseurl }}{% post_url 2026-12-02-lean-proof-gaps %}) mapped the gaps a Lean proof leaves. This part turns a deixon report over the four-file demo package into a list of decisions. A text read gives locations — file, line, declaration or symbol, and sometimes the users — not a verdict. Four dispositions cover what it spots: **fix**, **justify**, **fence**, **audit**. The repeatable form lives as a checklist in [the user manual](https://github.com/deixon-dev/deixon/blob/main/docs/user-manual/lean-audit.md#triage-checklist).

| What deixon reports | What it gives you | Usual disposition |
|---|---|---|
| `sorry` ([Sorry.lean](https://github.com/deixon-dev/deixon-blog/blob/main/evidence/lean-gaps/Demo/Sorry.lean)) | file, line, declaration, transitive users | fix it, or fence it; every downstream user stays ungrounded until then |
| axiom `magicAdd` (Sorry.lean) | declaration and its users | justify it with a written argument, or remove it |
| `unsafe` `fastHead`, `partial` `spinForever` ([Trust.lean](https://github.com/deixon-dev/deixon-blog/blob/main/evidence/lean-gaps/Demo/Trust.lean)) | keyword and declaration | audit the unsafe body by hand; bound or fence `spinForever` to inputs that terminate |
| `native_decide` in `decideSmall` at line 11 (Trust.lean) | file, line, declaration | re-check what the oracle decides — the kernel trusts its answer |
| `@[extern]` `shuffle`, symbol `demo_shuffle` at line 3 ([FFI.lean](https://github.com/deixon-dev/deixon-blog/blob/main/evidence/lean-gaps/Demo/FFI.lean)) | declaration and symbol | confirm the symbol exists in the C it ships with; the seam check refuses on text because it lacks arity and types |
| one `IO.asTask` start targeting `bumpTwo` at line 9 ([Race.lean](https://github.com/deixon-dev/deixon-blog/blob/main/evidence/lean-gaps/Demo/Race.lean)) | a proposed race slice | read it against the code; joins are not rows, and closures and multi-line actions miss |

## What deixon helps with — and what stays yours

deixon can turn a Lean package into a short list of places to decide about (tested; no real-world use reported yet), and it refuses a check whose input cannot support an answer (for example, the seam check needs elaborated facts, not a text read). It does not tell you whether an `unsafe` block is correct, whether an axiom is justified, or whether an `IO.Ref` race is reachable; those are your decisions.

## What the reader cannot see

Some shapes are outside the text reader's reach: `Ref` types passed in parenthesised binders (`(...)`), skipped lines (macro templates and antiquotations — Lean's macro-splicing syntax), closures and multi-line spawn actions, anonymous blocks and metacommands, and generated code. Check all of these by hand; a clean list is not a proof, and the triage is complete only with them.

{% include series.html %}

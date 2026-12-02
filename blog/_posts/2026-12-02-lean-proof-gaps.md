---
title: "What your Lean proof doesn't cover"
description: "Proofs cover logic. Trust markers, concurrency, foreign code, and the shipped artifact need a different reader: the gap map, walked against a four-file demo package."
layout: post
series: deixon
part: 31
date: 2026-12-02
---

*Part 31 of 32 in a series on deixon. A decision guide for Lean team leads: every gap a proof leaves, what goes wrong visibly, and what deixon reports — text-read, weak: proposes, never confirms.*

A Lean proof says the logic holds. It says nothing about the `sorry` holding it up, the axiom it trusts, the `partial` definition that may hang, the `unsafe` block the checker cannot see, the oracle behind `native_decide`, the interleavings of `IO.Ref` and `Task`, the C behind `@[extern]`, or whether the artifact that ships is the model that was proved. The table below is the whole map; the same table lives in [the user manual](https://github.com/deixon-dev/deixon/blob/main/docs/user-manual/lean-audit.md#what-a-lean-proof-doesnt-cover), which is the reference copy.

| Gap | Visible consequence | Deixon today |
|---|---|---|
| `sorry` | anything downstream ungrounded; silently wrong behavior | spotted with file, line, declaration, plus transitive users |
| Axioms | a wrong axiom voids every proof that uses it | spotted with users over-approximated through name-resolved calls |
| `partial` | maybe-nonterminating definitions hang | spotted by keyword |
| `unsafe` | unchecked operations crash or miscompute | spotted by keyword |
| `native_decide` | a trusted oracle; a wrong one means false confidence | spotted with file, line, declaration |
| `IO.Ref`/`Task` interleavings | lost updates, races, deadlocks | race slices proposed (receiver-name spelling); joins not rows, no happens-before edges |
| `@[extern]` C code | segfaults, ABI breakage | decl+symbol spotted; seam check refuses on text, needs exported facts |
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

[Part 32]({% post_url 2026-12-02-lean-trust-triage %}) runs the triage: what to do about each spot, and what the reader cannot see.

{% include series.html %}

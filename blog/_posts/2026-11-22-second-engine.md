---
title: "A second engine for the temporal side"
description: "TLC stays the default; Apalache takes the slices TLC cannot reach — symbolic verdicts at Max=10^9 in under a second, an adoption rule that only takes violations, and a trace handoff matched step-for-step. Plus the spikes that did not make it."
layout: post
series: deixon
part: 20
date: 2026-11-22
---

*Part 20 of 40 in a series on deixon. [Part 28]({{ site.baseurl }}{% post_url 2026-11-20-structural-verdicts %}) closed the Alloy side with measured verdicts. This one opens a second engine on the temporal side: same specs, verdicts where TLC runs out — and the rule that keeps a bounded hold (a hold verdict scoped to a bound — defined below) from ever passing as exhaustive. Evidence: [`evidence/engines/`](https://github.com/deixon-dev/deixon-blog/tree/main/evidence/engines).*

## Where TLC runs out

Take a counter with one data-nondeterministic jump (nondeterministic in the data value) — `x'`, the after-value (see below), anywhere in
`0..Max` — and ask whether the type invariant holds. At Max=1,000, TLC
answers in half a second — faster than Apalache's 1.7, most of it JVM
startup. At Max=10^6, TLC reaches the 300-second cutoff; with it at one billion,
it reaches the cutoff having generated 72 million states against a billion-plus reachable,
queue still growing. Apalache verdicts the 10^9 point in 0.9 s and takes the 10^3 point in 1.7 s:
symbolic integers do not enumerate. The shape is a
crossover, not a uniform win — TLC faster tiny, Apalache reaching
orders beyond (internal measurement on small specs). Induction (base case plus step, per concrete bound) behaves the same way: the invariant's base
and step check in about a second at Max=3 and at Max=10^9 alike.

## The adoption rule

TLC stays the default everywhere. Apalache engages two ways: automatic
escalation when TLC times out on a spec carrying [Snowcat]({{ site.baseurl }}/#glossary) `@type`
annotations, or explicit request (`backend="apalache"` on `module_check`,
with `apalache_length` and `apalache_timeout` budgets). The constant
initializer generates mechanically from the bound configuration; the
annotations are hand-written, 11–21 annotation lines on the measured specs.

One rule governs what comes back: only violations are adopted, with
their traces. Anything else — a bounded hold, a tool error, another
timeout — keeps the original timeout verdict with a note naming what
happened. A hold to depth N is never dressed as exhaustive; it is not
even dressed as a hold.

## The handoff proof

An adopted violation still has to survive confirmation, which walks
TLC-shaped traces. So the adapter converts Apalache's [ITF]({{ site.baseurl }}/#glossary) trace to the
same step list the checker consumes: values rendered as TLA literals,
threads attributed by program-counter delta, actions matched against
primed-variable frames expanded through `INSTANCE` calls — and any
ambiguity refuses instead of guessing. In plain words: values are printed in TLA+ syntax, threads are told apart by whose program counter moved, and actions are matched against after-state (primed-variable) patterns, including patterns reused from other modules (`INSTANCE`). On the shop inventory's lost
update, the converted trace matches TLC's step for step: Read(1),
Read(2), Write(1), Write(2), identical changed sets. Both traces are in
the drawer; the compared step lists are in the design report.

## The siblings that did not make it

The walkthrough that produced this backend preregistered every spike
and shelved most of them. CrossHair found 1 real bug in 14
counterexamples across two spikes — contract checking goes to yearly
revisit (spike reports: `evidence/engines/crosshair-spike1-REPORT.md`, `crosshair-spike2-REPORT.md`, dated 2026-11-21). Alloy 6 temporal checks run end to end but, in the runner used for the spike, return
initial-state snapshots instead of traces — a limitation of that runner, not of Alloy — one runner feature away from usable (`evidence/engines/alloy-temporal-REPORT.md`, 2026-11-21). Tamarin proved secrecy and
injective agreement on an SSH key-exchange model the agent authored —
methods only, no verdicts about any real codebase (`evidence/engines/tamarin-REPORT.md`, 2026-11-21). Apalache is at [github.com/apalache-mc/apalache](https://github.com/apalache-mc/apalache); the versions used in these spikes are recorded in the reports. History checkers
(verdicts from recorded histories) work, and a bridge using TLA+
verdicts as a test oracle is feasible pending one annotation
convention. Capacity needs no tool at all: bounded counters, explicit
loss actions, and exact conservation ghosts (ghost variables tracking
what must be conserved), all checked through the standard path. Each verdict is backed by its report in the run records.

## Limits, stated plainly

Induction holds per concrete bound only — fully symbolic constants are
refused upstream, so each new bound is a one-second re-run, not a
re-proof. Temporal properties and deadlock are out of scope for this
path; liveness stays with TLC. Annotations were measured on small
specs; the block-placement footgun (types floating above the keyword
are silently ignored) is documented, linted later. Escalation re-runs
on confirmation, so a deep timeout gets paid twice. And [z3]({{ site.baseurl }}/#glossary) rides along
as a soft dependency — probed at use, never at install.

What changes for users: nothing, unless a slice times out. Then
annotate it and re-run, or ask for the symbolic engine directly. On
unannotated specs the default path behaves exactly as last week —
the second engine only speaks where the first one falls silent.

{% include series.html %}

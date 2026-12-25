---
title: "Specula vs deixon: the same loop, different answers to its critics"
description: "Specula vs deixon: both write TLA+ from code and model-check it — shared TLA+ core, different bars for what counts as a bug, and how each side handles circularity, composition, and what happens after the bug."
layout: post
series: deixon
part: 6
date: 2026-11-18
---

*Part 6 of 40 in a series on deixon. Specula and deixon both write TLA+ from code and model-check it; the [landscape]({{ site.baseurl }}{% post_url 2026-11-16-landscape %}) compares them side by side, and so does this post.*

*Needs: [part 5]({{ site.baseurl }}{% post_url 2026-11-16-landscape %}) (the landscape) or [part 13]({{ site.baseurl }}{% post_url 2026-11-17-slices %}) (the trust point). The comparison with Specula.*

## Where each shines

- **Specula shines as a breadth sweep for concurrency bugs:** point it at a codebase and get back reproduced bugs as timed integration tests, across many systems at a reported median cost of $57 in tokens per system (paper-reported). If the job is "find me real, reproducible concurrency defects, as tests I can file," that is its strength.
- **Deixon shines where the bug must become a durable property:** it composes through published interfaces, runs a separate structural (Alloy) track, confirms statically on code it cannot run, and pins the restored property as a golden so later changes are guarded — the bug becomes a tripwire, not just a ticket.

The posts below compare the loops in detail; in short, audit with both — Specula's breadth first, Deixon's depth and pinning after.

## What Specula is

[Specula](https://www.aiinsiders.net/article/speculas-bug-hunting-agent-impresses-a-reviewer-but-not) ([paper](https://arxiv.org/abs/2607.25333), 2026) is an agentic system for one job: find concurrency bugs in existing code. It writes a TLA+ specification from the code, validates the spec against observed traces, model-checks it, and reproduces every confirmed bug as a timed integration test. The paper reports: across 48 concurrent and distributed systems in seven languages it surfaced 249 bugs, 207 previously unknown, at a median cost of $57 in tokens per system — figures as reported in the paper, not measured here. Two opposing checks drive it: trace validation pulls the spec toward the code, model checking pushes back when the spec gets too permissive to catch anything.

## Capability overlap

- **Same checker, same bounded exhaustiveness.** Both bet that interleaving bugs live in state spaces small enough to exhaust within a stated bound, and both use TLA+/TLC to do it.
- **Same rule that a trace must fit the code.** A counterexample the real code can't follow doesn't ship, in either tool.
- **Same feedback insight.** The reported gap — 62 bugs for the full loop, versus 2 for an unassisted model and 3 for the model armed with only the standard TLA+ toolchain — matches deixon's founding bet: the advantage is the loop, not the model or the tool access.
- **Same cost profile.** Tens of dollars in tokens per system, hours end to end. Both are cheap enough to run routinely, expensive enough to aim carefully (hence slicing).

## Differences

- **Where specs come from.** Specula derives specs from the code it checks — 87% of its invariants come from implementation and comments, per reviewer [Murat Demirbas](https://muratbuffalo.blogspot.com/2026/08/specula-scaling-formal-specifications.html). Deixon's greenfield door derives specs from prose plus interview, independent of any code. Its from-code door derives the same way Specula does, but adds falsification controls (mutants that must trip the check, a control run that must pass) so a [vacuous]({{ site.baseurl }}/#glossary) model can't survive.
- **Composition.** Specula models one module at a time and mocks the interactions — reviewer [Murat Demirbas](https://muratbuffalo.blogspot.com/2026/08/specula-scaling-formal-specifications.html) objects to this in his review. Deixon composes through published, version-pinned interfaces with client re-checks when an interface changes.
- **The second checker.** The paper describes a TLA+ check only. Deixon runs a separate Alloy structural track alongside the temporal one — its own queue, its own depth budget (a cap on search depth), no verdict-by-verdict pairing between the two.
- **The bar for a bug.** Specula ships a bug only with a timed integration test that reproduces it. Deixon's bar is static: a bug ships once the trace is confirmed against the code without running it, with a test outline marked *not executed*. Deixon never runs your code to reach a verdict — `model_derived_tests` runs code through an agent-written adapter as guidance, never as a verdict, and only a legacy recorded-call path re-executes an old recorded call. Specula's bar is fixed high per bug; deixon's reaches code it cannot run, such as a complex deployment, at the price of never demonstrating the failure itself.
- **After the bug.** Specula ends at the reproduced test. Deixon pins the restored property as a golden so later changes can be guarded against it — the bug becomes a tripwire, not just a ticket.

## How to use each

- *Specula:* point it at a codebase (a research system; follow its repo's setup), get back reproduced concurrency bugs as timed tests, as the paper describes.
- *deixon:* install the wheel, open an agent session with the server enabled, and start from prose (new system), a feature description, or a codebase, for building with guardrails from day one, or auditing with the verdicts pinned afterwards.

Use both when auditing: Specula's breadth for the first sweep, deixon's depth — composition, goldens, the separate structural track — for what matters.

## Contrasting example: the loosened guard

Specula's own paper supplies the exhibit both sides share (§3.3.1, Figure 6). On a Kudu-Raft implementation, the agent quietly loosened a safety guard just to make a log replay pass — trace validation rewarding a spec edit that made the code look right. Model checking caught it in a single step. That's the loop working: the permissiveness check firing against the conformance check.

Deixon's mirror image is the [kombu control]({{ site.baseurl }}{% post_url 2026-11-14-structural-kombu %}): the race verdict stands because the atomic-acquire control is TLC-clean *and* a defect-injected variant violates in two steps. Same moral from the other side — a clean means nothing without the demonstration that the check can fail. Both systems put an adversary in: Specula as opposing checks, deixon as falsification-first gates. The difference is what happens next — Specula files the test; deixon also pins the property, so quietly loosening the guard is designed to fail the gate.

Next: [Imandra vs deixon]({{ site.baseurl }}{% post_url 2026-11-19-imandra-deep-dive %}) — ask the logician, or set the tripwire.

{% include series.html %}

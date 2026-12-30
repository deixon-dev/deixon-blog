---
title: "Imandra vs deixon: ask the logician, or set the tripwire"
description: "A deep comparison with Imandra: shared LLM-proposes-solver-judges shape, and the fork between answering semantic questions and returning verdicts with a review that refuses."
layout: post
series: deixon
part: 7
date: 2026-11-19
---

*Part 7 of 40 in a series on deixon. The [landscape]({{ site.baseurl }}{% post_url 2026-11-16-landscape %}) called Imandra the neurosymbolic kin. This post draws the fork precisely.*

*Needs: [part 5]({{ site.baseurl }}{% post_url 2026-11-16-landscape %}) (the landscape). Answers versus verdicts.*

## Where each shines

- **Imandra shines where the question is semantic and open-ended:** how large is this state space, where is the decision boundary, do these regions overlap, what input reaches this branch — answered exhaustively over an explicit IML model, including unbounded proofs where the model fits. Reach for it when you need to *understand* logic you did not write.
- **Deixon shines where the question is a decision about a change:** does this property still hold, did this diff break behaviour someone relies on, and can that verdict be falsified against the real code? Its output is a verdict with a confirmation, pinned as a golden — not a general answer about the code.

Use Imandra before the change ("what does this actually do?") and deixon across it ("check it still holds, then guard it") — the comparison below draws that fork precisely.

## What Imandra is

[Imandra](https://www.imandra.ai/) builds neurosymbolic reasoning: its CodeLogician agent has LLMs construct explicit formal models of software, and its ImandraX engine reasons over them to answer semantic questions about program logic: state spaces, control flow, decision boundaries, edge cases. Imandra states that ImandraX is deployed in financial markets and safety-critical systems; that deployment claim is the vendor's, not independently verified here. CodeLogician's endpoint is not only answers: it also emits verification goals, region-based test cases and a governance framing for keeping checks in place. Their [paper](https://arxiv.org/abs/2601.11840) introduces code-logic-bench and reports that formal augmentation closes a 41–47 percentage-point accuracy gap over LLM-only reasoning. What the benchmark actually measures, and what its headline does and does not support, is in the reading below.

## Reading the paper

[code-logic-bench](https://arxiv.org/abs/2601.11840) (arXiv:2601.11840, v1 17 Jan 2026, v2 6 Feb 2026) is Imandra's own benchmark, and its headline is vendor-authored: every listed author is at Imandra Inc. The report of 16 December 2026 reads it as follows.

- **Ground truth defined by the tool itself.** §7.2.1 defines the state-space ground truth as "the exact region count produced by CodeLogician's decomposition analysis", and the abstract describes ground truth as "defined via formal modeling and automated decomposition". Since the augmented arm is that same decomposition, it agrees with the ground truth on this metric by construction. The 41–47-point gap therefore measures improvement on counting-style questions about these models — a real effect, since exhaustive enumeration is what solvers are for — rather than defect-finding on production code, which the paper does not claim to measure.
- **What it actually measures.** Fifty state-machine models, each with three questions — state-space estimation, conditional analysis, property verification — across domains such as BGP routing, NPC pathfinding, a warehouse controller, an options market maker, a nuclear-reactor safety system and a TLS handshake (paper §7.1). Seven metrics are scored by LLM judges (paper §7.2, §7.3.2): state-space estimation accuracy, outcome precision, direction accuracy, coverage completeness, control-flow understanding, edge-case detection and decision-boundary clarity. The "41–47 points" is the gap between the LLM-only arms and the augmented arm, described in the paper as "complete coverage".
- **The quoted sentence and "prerequisite".** The abstract's opening sentence — LLMs "fundamentally lack the ability to perform precise, exhaustive mathematical reasoning about program behavior" — is verbatim in the paper (checked against the full HTML text, 2026-12-22); the word "prerequisite" does not appear in it, so any summary using that word is a paraphrase, not a quote.

What the paper does support is the neurosymbolic argument: **LLMs are unreliable at exhaustive enumeration — counting paths and regions is exactly where they are weak — so delegate that enumeration to a solver.** Deixon shares that argument. What the paper does not support: that formal augmentation is a prerequisite for software-correctness work, or that CodeLogician's code-to-IML translation is faithful. The translation is the hard part for any tool in this family, and the report found no mechanism that confirms each model fact against the source (unverified).

## Capability overlap

- **Same architecture.** LLM builds the formal model; automated reasoning judges it. Both systems refuse to let the LLM's word be final about behavior — the solver has the last word.
- **Same diagnosis of the gap.** The code-logic-bench paper motivates the benchmark by noting that engineering benchmarks do not require semantic rigor and theorem-proving benchmarks do not touch real software. Deixon's blinded recall runs exist for the same reason: measure reasoning about real code against ground truth, reproducibly.
- **Same bounded-exhaustiveness claim.** Region decomposition over program logic and state-space exhaustion over interleavings are the same move in different spaces: don't sample behaviors, cover them within a stated bound.

## Differences

- **Answers vs verdicts.** CodeLogician answers semantic questions ("what does this code do at this boundary?"). Deixon returns [verdicts]({{ site.baseurl }}/#glossary): bug / deterministic defect / structural defect / model-level finding, each with its confirmation and evidence bar — and then pins goldens that warn on future changes through an advisory pre-push hook; a review refuses when an approved property newly confirms a defect, blocking neither a push nor a landing. Consultation versus tripwire.
- **Breadth vs specialization.** Imandra reasons about program logic broadly — types, states, relations, control flow. Deixon specializes in two defect families (temporal, structural) and goes deep: fairness conditions, [GIL]({{ site.baseurl }}/#glossary) switch windows, composition interfaces.
- **Question-asking vs gatekeeping.** Imandra's loop centers on the model answering well; deixon's loop centers on the model being *falsifiable* — every check is tried against a deliberately broken mutant that must trip it, the control run must pass, and a property nothing demonstrated ships nothing.
- **After the answer.** A CodeLogician session ends with understanding. A deixon run ends with artifacts that keep working: pinned properties, change guards, scenario digests (recorded digests of accepted scenarios). Understanding is the input; enforcement is the output.

## How to use each

- *Imandra:* sign up for Imandra Universe (their platform, at [universe.imandra.ai](https://universe.imandra.ai/)), point CodeLogician at a codebase, and ask semantic questions — what this function does at edge inputs, where a decision boundary lies, whether two regions overlap, for understanding complex logic before changing it.
- *deixon:* install the wheel, open an agent session, and run verify-then-guard: model the slice, confirm the finding against the code, pin the property, for checking a property holds and keeping it held.

Use Imandra before the change ("what does this actually do?") and deixon across it ("check it still holds, then guard it").

## Contrasting example: the 41-point gap meets the lost wake-up

Imandra's exhibit: across the paper's tested models, LLM-only reasoning about program logic fails where exhaustiveness matters — edge cases, decision boundaries, state coverage — and the augmented arm recovers 41–47 points. As the reading above notes, that gap is measured against Imandra's own region decomposition, so it shows LLMs guess badly at exhaustive enumeration, not that the augmented arm finds bugs in production code.

Deixon's mirror exhibit is the lost wake-up found in the `stomp` messaging library ([part 10]({{ site.baseurl }}{% post_url 2026-11-13-temporal-stomp %})): an LLM reading `__notify` would likely call it correct — notify, release, record, all present. The defect isn't in any line; it's in the interleaving *between* lines 666 and 668, which only exhaustive exploration of the bounded state space finds. A forced-schedule playback that earlier versions of deixon had — since retired, deixon is static-only now — demonstrated it on running code at the time (10 hangs in 3,000 unforced trials). An LLM reading the lines individually has no interleaving to check; a model checker asked "show me every interleaving within the bound" catches the latent hang.

Same moral, both directions: the model proposes, the solver judges — Imandra recovering what guessing misses across program logic, deixon recovering what it misses in interleaving and shape space. Ask the logician to understand; set the tripwire to enforce.

Next: [Harness² vs deixon]({{ site.baseurl }}{% post_url 2026-11-20-harness-deep-dive %}) — improve the agent, or check the work.

*Series note (2026-12-15): two corrections. "blocking only when `golden_run` is asked with `gate` set" above now reads "a review refuses when an approved property newly confirms a defect, blocking neither a push nor a landing" — there is no merge gate, and the pre-push hook stays advisory. And "only a forced-schedule replay demonstrates" now reads as the past-tense demonstration it was: replay is retired and deixon is static-only, so the ten-in-three-thousand figure rests on a tool earlier versions had, not on the current engine.*

{% include series.html %}

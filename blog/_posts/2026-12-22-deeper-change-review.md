---
title: "Deeper change review: instruction–code blends, branch conditions, `@assume`, and behaviour within bounds"
description: "Five review-depth mechanisms at their stated grades: reading one tree as an instruction–code blend, asking selected branch conditions as Alloy properties over the modelled guards only, `@assume` tags anchored to a named callee, behaviour comparison within stated bounds, and refining a change's intent before the gate binds it to falsifiable properties."
layout: post
series: deixon
part: 39
date: 2026-12-22
---

*Part 39 of 40 in a series on deixon. [Part 30]({{ site.baseurl }}{% post_url 2026-11-30-mcp-only-deployment %}) described how the tools are served and where blocking lives — only in `golden_run` with `gate` set, at the requester's explicit asking, never in the hook — and [part 15]({{ site.baseurl }}{% post_url 2026-11-20-code-mode-closes %}) audited the gates around a change review. This post goes one level down: five mechanisms a change review can bring to bear, each stated at the grade it carries (tested; no real-world use reported yet). Nothing here is claimed beyond that grade, and the mechanisms below are described through their tool names; the evidence stays in the product repository's own tests and manual.*

*Needs: the guard from [part 12]({{ site.baseurl }}{% post_url 2026-11-15-drift-kombu-hikari %}) and the gate discipline from [part 15]({{ site.baseurl }}{% post_url 2026-11-20-code-mode-closes %}).*

## Reading one tree as a blend

Some review-roots hold agent instructions and code in one tree: skills and tool declarations alongside the code they steer. One review-root can be read as a blend of agent instructions (skills and tool declarations included) and code (tested; no real-world use reported yet): the instruction share of non-blank lines is measured, both poles are refused with a construct-scope note, and an obligation is reported only against one quoted instruction line and one located code path, with no correspondence between the two to check.

Both poles are refused — a code-only tree is not a blend, and an instruction-only tree is not one either. The refusal carries the measured composition, so the person can see which pole the tree sits at. And no correspondence between an instruction and a code path is claimed or checked: the read reports the two halves and the share between them, and stops there.

## Branch conditions, asked over the modelled guards

Selected branch conditions can be asked as Alloy run/check properties over the modelled guards only (tested; no real-world use reported yet), with abstentions listed and no whole-function cover claimed.

The scope sentence is the point. The question is asked over the guards the model actually carries, abstentions are listed rather than smoothed over, and nothing in the result is presented as cover for the whole function. If a branch is not among the modelled guards, it is not among the conditions asked.

## `@assume`: what a spec action assumes of a callee

An `@assume` tag states what a spec action assumes of a named callee, anchored to the callee's source line. The lint refuses an anchor that does not resolve to exactly that callee, an in-tree callee is checked against its modelled behaviour within stated bounds (a callee not in the tree stays person-declared and is reported unchecked), and a change review flags a touched assumed callee without refusing the review.

That last distinction matters for how a review can proceed: flagging a touched assumed callee puts the assumption in front of the person, and the review itself is not refused for it. The tag states an assumption; it certifies nothing about the callee.

## Behaviour within bounds, never unqualified equivalence

Beside the property verdicts, a paired TLA+ spec whose base and head checks are both modelled can get a behaviour comparison (`equivalence`): whether every head trace stays within the base trace set within the stated bounds — never as unqualified equivalence — with a diverging trace confirmed against both versions' code reported as introduced and an unconfirmed one as model-level only (tested; no real-world use reported yet).

A change review can also report whether every behaviour the head spec allows stays within the base spec's behaviours within stated bounds, a divergence confirmed against both versions' code reported as introduced (tested; no real-world use reported yet). Within stated bounds is part of the verdict, not a footnote to it: drop the bounds and the sentence would claim more than the check established.

## Refining the intent before the gate

Before the gate, the intent itself can be refined: `refine_intent` reads the intent record and reports each statement as a `gap` (a symptom with no invariant, or a feature with no bound), a `contradiction`, `already-true`, `vacuous`, or `unformalizable` (tested; no real-world use reported yet). Each finding goes to the person through `ask_user` in their words; an unanswered `gap` or `contradiction` blocks completion rather than becoming an assumed spec, and an `unformalizable` item counts only with the person's recorded yes.

Each refined item then binds to at least one falsifiable property before the gate, and `gate_change` reports PASS or BLOCK per item from that property's verdict — an item with no binding reads BLOCK `unrefined`. In the review, the three-way comparison (`head ⊆ base ∪ delta`) reports a head behaviour outside base-plus-delta as a `side-effect-candidate` labelled `unrequested change`.

## The grades, stated plainly

None of the five mechanisms above is described here at a grade above the one the sentence carries. Where the wording is "can be read", "can be asked", "can also report" or "can be refined", the claim is that the mechanism is tested and no real-world use has been reported yet. Where the wording is present tense — the lint refuses, the review flags — the sentence names a mechanism the tool carries out, and nothing further. That discipline is the same one [part 28]({{ site.baseurl }}{% post_url 2026-11-30-verification-gates %}) described for the verification gates: a verdict is only worth what its stated scope lets it say.

{% include series.html %}

---
title: "Verification gates: four refusals that keep the models honest"
description: "A spec that checks yesterday's code, a property nobody can read, a verdict over writers the model never saw, an opt-out with no reason given: four gates that refuse each one, and the escape hatch each leaves."
layout: post
series: deixon
part: 16
date: 2026-11-30
---

*Part 16 of 35 in a series on deixon. [Part 14]({{ site.baseurl }}{% post_url 2026-11-20-gate-audit %}) showed that gates move agent behavior where instructions do not. This post walks through four gates I reach for when a model looks too clean: what each refuses, what it accepts instead, and where each still trusts the reader. Evidence: the engine sources named below, in the deixon repository (private for now; ask the author for access).*

*Needs: [part 2]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %}) (the machinery). Four mechanisms, no new verdicts.*

A model is a claim about code, and claims rot four ways: the code moves under them, nobody writes down what they mean, they quietly cover less than they claim, or they opt out of the hard parts without saying so. Each of the four gates below refuses one of those — not warns, refuses — and each leaves exactly one escape hatch, because a gate with no legal way through gets routed around instead.

## 1. Writer coverage: the clean you may not claim

A slice names its writers: every function that writes the sliced state. The spec models some of them. When the checker comes back clean but a writer was never modeled, the verdict means "clean over the part I looked at" and reads as "clean." That is the refusal in `require_scope_covered` (`skeleton/tla.py`): a clean verdict over unmodelled slice writers is refused — "cannot claim clean: slice writers not modelled by the spec" — with the missing writers named.

Three details make it livable rather than brittle. First, violations flow: a found bug reports whatever the coverage is, because a counterexample names its own scope. Only the clean is gated. Second, writers that resolve nowhere are noted, never required: the gate cannot demand you model a function the index cannot find. Third, the escape hatch is a declared narrow scope: write `\* narrow-scope: <why>` in the spec and the clean verdict carries its scope instead of being refused. The skill (`model-slice.md`) says to name the writer left out and why — it runs only before the object is shared, say, or it is dead code — and that write then stands as an assumption of every verdict.

I like this gate because it inverts the default. Silence used to mean "everything covered." Now silence is refused, and the uncovered part arrives labeled.

## 2. The English claim: a property must say what it means

Every invariant or property needs one plain sentence in the comment block directly above its definition, in the reader's terms — what must hold, not a restatement of the formula. The check (`require_claims` in `skeleton/tla.py`) refuses to run a configuration whose properties lack one: "no English claim in the comment block above," with the names listed. Tags do not count as prose; a block of only `@`-tags is still missing its claim. [`TypeOK`]({{ site.baseurl }}/#glossary) is excluded, and a named property the spec never defines is refused as undefined rather than unclaimed.

The same rule guards the golden store one level up. Accepting a property as a blocking baseline goes through `golden_review`, which presents each candidate's claim, its verdict on the current code, and any counterexample — and refuses the accept when a claim is missing (`missing_claims` in `guard/jit.py`), before the person is ever asked. The person is never quoted an unclaimable property and asked to bless it. The change-guard skill states the consequence plainly: a property without a claim can never become a blocking baseline.

This is the cheapest gate of the four and the one I would keep if I could keep only one. A formula I cannot paraphrase is a formula I cannot review, and an unreviewable baseline is a tripwire nobody understands when it fires.

## 3. The revisit gate: the code moved under your model

Specs are regenerated as code changes, and a regeneration that finds code changed under an agent-written element records a `revisit` in `revisits.json` beside the spec (`skeleton/regen.py`). From there the rule is simple: `module_check` refuses while entries stand, or while the mapping's digests show drift the regen has not reported yet. The refusal names the elements and says what to do — regenerate, re-read the code, update the elements, regenerate until the list clears.

The clearing rule is where the care went. An entry clears when its element's block actually changed since the entry was recorded, when the element is gone, or when the code drifted back so nothing differs any more. A whitespace-only touch does not clear. And the already-pending elements are not re-reported on the regen that clears them, which would otherwise wedge the gate shut on stale digests. The mapping keeps pre-drift digests for pending elements precisely so that regenerating without updating never clears the refusal — only an updated element does.

The companion guard is `require_preserved`: a regen that would destroy unmarked work — in-place edits to generated blocks without an `@origin agent` marker — is refused until the work is marked or the person waives that exact state by hash. A waiver spends itself: any later edit changes the hash and needs marking or a new waiver.

## 4. The reason lint: every opt-out must say why

The lints (`lints/tla.py`) accept several explicit opt-outs, and every one of them needs its reason written beside it. A control configuration carries `\* @control <reason>` in the cfg; a bare `@control` with no reason downgrades nothing, and the refusal says so in those words. An obligation left out of the configuration on purpose carries `\* @not-checked <reason>`. On the requirements side, `@inputs none` must say why no step uses anything outside the system, and `@local` must say why its step does — each in the person's own words, each refused without them.

Note what the lint does not do: it does not judge whether the reason is good. "None" with a confident-sounding paragraph passes the lint the same as "none" with a true one — part 14 showed two wrong "none"s sailing through to a bot playing the person, who confirmed both. The lint guarantees the reason exists and is quotable in the question the person answers. Reading it is still the person's job.

## What gates cannot do

These four share one limit, and it is the same limit part 14 ended on: every gate here holds until a checker agrees or the person does, except the one that holds until the person reads. Writer coverage can force the uncovered writer into the open, but the `narrow-scope` reason can still be thin. The claim lint can force a sentence above every property, but the sentence can still misdescribe the formula. The revisit gate can force the re-read, but not attention during it.

That is why each refusal is written to be quoted, not just to stop. The missing writers are named. The unclaimed properties are listed. The drifted elements come with the instruction. A gate that merely says no teaches the agent to try another door; a gate that says exactly what is owed, and to whom, teaches the next draft. The series argued from the start that nothing is called clean until a checker agrees — these four are the part of that argument that runs before the checker ever starts.

{% include series.html %}

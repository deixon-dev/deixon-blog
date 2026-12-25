---
title: "Gating the agent's own words"
description: "The review asks the agent for one sentence per broken or restored property, in the person's words. check_review_report re-runs the review from the trees, verifies each sentence cites its scenario and quotes its claim, and records the pass."
layout: post
series: deixon
part: 18
date: 2026-11-30
---

*Part 18 of 40 in a series on deixon. [Part 12]({{ site.baseurl }}{% post_url 2026-11-15-drift-kombu-hikari %}) added plain-words implications to every break and restore, and the [previous post]({{ site.baseurl }}{% post_url 2026-11-30-skeleton-tripwire %}) covered drift in unmodeled slices. This one closes the last hole in the review: the sentences themselves, and what checks them.*

*Needs: [part 12]({{ site.baseurl }}{% post_url 2026-11-15-drift-kombu-hikari %}) (the guard firing). One gate.*

`review_diff` asks the agent for one sentence per broken or restored property, in the person's domain words, citing its scenario. Until now nothing checked that the sentence exists: the review kept no record of the agent's report, and the skill said so. `check_review_report` is the record and the check.

## What the gate checks

A review report is a small record: which review it answers (`base`, `head`, `service`, `profile` — the reviewed service and run profile) and one entry per broken or restored property — `spec`, `property`, `effect`, `sentence`, `scenario` — plus a sentence per out-of-clone client (clients outside the clone boundary) and the touched-proposal list.

The gate re-runs the review from the roots first. It is hermetic: the agent's copy of the output is never trusted, only a fresh review of the two trees. Then, per entry:

- **The property broke or restored there.** A break or restore with no sentence is listed; so is a sentence for a property the review neither breaks nor restores. Nothing invented, nothing dropped.
- **The scenario quotes exactly.** The entry's scenario must quote the implication's counterexample scenario word for word — head side for a break, base side for a restore. An empty scenario quotes empty; the gate never lets the agent invent one. (Alloy entries carry State / Result scenarios now, so they quote like the rest.)
- **The sentence quotes the claim.** A present claim must appear in the sentence; where the author wrote none, the sentence must say so rather than inventing one. Empty sentences are listed.
- **Every out-of-clone client is named**, with a non-empty sentence — the re-checks handed to whoever holds those modules.
- **The touched list is complete and ordered**: every introduced or touched proposal by id, introduced first, unknown origins anywhere; pre-existing proposals stay in the summary, never in the list. A missing, extra, or misordered id fails the check.

## The record

A passing report is recorded against the review in `reviews.jsonl` under the base root. The review's identity is a hash of what the report owes — implications, breaks, restores, out-of-clone clients — so a changed tree re-reviews to a new id and the old pass cannot cover it. `unpassed` lists the recorded reviews no passing report covers.

The skill flow is a loop, not a suggestion: write the sentence, call `check_review_report`, fix what it lists, call again until it passes.

## The honest half

One limit, kept visible: the gate checks quotation and coverage, by exact-string comparison. It verifies that the sentence cites the scenario and quotes the claim — not that the domain wording is apt. Whether the words are the right words is still the person's call when they read the report. What the gate verifies is narrower and still worth having: every break and restore has its sentence, every sentence is anchored to the review's own output, and the pass is on record.

That closes the arc [part 12]({{ site.baseurl }}{% post_url 2026-11-15-drift-kombu-hikari %}) opened: the guard fires, the tripwire notices what the guard cannot see, and now the report itself is checked. Models check shapes and interleavings within stated bounds, findings are confirmed against the real code or they don't ship, and every sentence the review owes is either written and anchored — or listed as missing.

{% include series.html %}

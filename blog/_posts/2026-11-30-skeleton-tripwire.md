---
title: "The tripwire under the guard"
description: "Goldens guard what was modeled. For everything else: a skeleton tripwire that flags shape drift on both trees, a both-sides differential that judges it, and a queue that graduates it into an approved baseline."
layout: post
series: deixon
part: 17
date: 2026-11-30
---

*Part 17 of 40 in a series on deixon. [Part 12]({{ site.baseurl }}{% post_url 2026-11-15-drift-kombu-hikari %}) showed the guard firing on modeled properties. This post covers the rest of the code: what notices when a change alters a slice nobody modeled, and how that notice becomes a baseline. The [next post]({{ site.baseurl }}{% post_url 2026-11-30-review-report-gate %}) gates the report itself.*

*Needs: [part 2]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %}) (the machinery) and [part 12]({{ site.baseurl }}{% post_url 2026-11-15-drift-kombu-hikari %}) (the guard firing). Three mechanisms, one queue.*

A golden guards a property someone modeled. But only a few slices per change ever get modeled — the rest sit in the proposal lists, screened or unscreened, with no spec and no baseline. A change that alters one's behavior flips no golden, because there is nothing to flip. Three mechanisms cover that gap: a tripwire that flags the drift, a differential that judges it, and a queue that graduates it.

## The tripwire: skeletons regenerated on both trees

Skeleton generation is deterministic and proposal ids are content-stable, so the review stores no baselines. Instead it regenerates every flagged proposal's skeleton on both trees and diffs the two texts. The diff surfaces shape drift the proposal's code hash cannot see — deployment, locks, scaffold inputs (inputs the scaffold supplies) — in spec terms. Only flagged proposals cost anything: untouched, pre-existing proposals regenerate identically by construction.

Each touched entry gets a `skeleton` comparison, and only when there is something to say — silence means identical:

- `drifted`, with a capped unified diff (120 changed lines; the tripwire names drift, it does not print specs);
- `identical`: the code moved but the shape is stable, digest-only drift;
- `new`: no base proposal carries this id.

Structural proposals are skipped: Alloy baselines follow the TLA tripwire. A skeleton that cannot be generated is reported, never fatal.

## The differential: one spec per side

When the change edits the modeled function itself, one spec cannot model both trees faithfully. So the agent completes the slice twice: the head spec for head code, then the same slice authored for base code — copy the head spec and adapt the drifted parts, which the skeleton diff names exactly. Each side's cfg sits next to its spec, same stem. One rule is absolute: never transplant head property text onto a regenerated base skeleton and call that a base check. A base verdict is meaningless unless its spec models base code.

`diff_check_slice` then checks each side against its own tree — the base tree is exported fresh, and verdicts never read across sides — and compares. The verdict is a direction: `breaks`, `restores`, `same`, `pre-existing`, or `unknown` when a side cannot be checked. It refuses a side whose cfg names no properties beyond `TypeOK`: a type invariant alone says nothing about behavior change. The pair stays model-level until confirmed: on `breaks` the head counterexample is confirmed against head code, on `restores` the base one against base code, and only a `confirmed` result is reported as a defect or a fix.

## The queue: graduation for headless runs

A headless session — the post-commit hook, headless CI — has no agent to complete a drifted slice, so its follow-up is mechanical only: collect the tripwire's drifted entries from the review and record them. The report line reads `skeleton drift: N flagged (M queued, K already queued)`.

The queue lives in `slices/drift.jsonl`: one record per drifted slice, ids never duplicated. `pending` lists what still awaits graduation, and a slice with a screening record — chosen, skipped, screened, or lazy-checked (checked only when needed) — is graduated and drops out on its own. Re-drift after graduation surfaces in the review's skeleton entries, not in the queue. Nothing here judges: recording and reading are pure bookkeeping.

An agent drains the queue in a later session: complete both sides, run the differential, confirm the failing side, then graduate the head spec through `golden_review` and `golden_approve` — after which the once-unmodeled slice holds an approved baseline like any other.

## The honest half

Two limits, kept visible:

- **A flag is not a finding.** The tripwire flags shape drift; it never judges. An entry that says `drifted` says the spec text would change, not that a behavior broke. The lazy check is what looks.
- **The queue is owed work, not verdicts.** A long pending list means drift nobody has graduated yet. It says nothing about whether any of it is a bug — that is what graduation is for.

That is the full loop beneath the guard: the tripwire notices, the differential judges, the queue remembers, and graduation pins. The [next post]({{ site.baseurl }}{% post_url 2026-11-30-review-report-gate %}) turns the same treatment on the review's own output: the sentences the agent owes the person, and the gate that checks them.

{% include series.html %}

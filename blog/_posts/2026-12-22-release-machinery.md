---
title: "Release machinery: a publish decision asset, lockstep trailers, and a guard with a wall-clock budget"
description: "How a release is decided and receipted: the publish decision travels as a release asset beside the wheel, claim/evidence lockstep trailers are checked in CI, the background guard carries a wall-clock budget (--budget, 1800 s unless you set one) naming its phase when it stops, the SIM log appends per tree, and the pattern-kind counts close at Python 19, Java 9, Go 5, Node.js 4, Lean 0."
layout: post
series: deixon
part: 40
date: 2026-12-22
---

*Part 40 of 40 in a series on deixon. [Part 39]({{ site.baseurl }}{% post_url 2026-12-22-deeper-change-review %}) described what deeper change review can ask, and [part 30]({{ site.baseurl }}{% post_url 2026-11-30-mcp-only-deployment %}) described how the tools are served — headless callers through the protocol, blocking only in `golden_run` with `gate` set at the requester's explicit asking. This post turns to the machinery behind a release itself: how the decision to publish is recorded, how claims and evidence are kept in step, and how the guard that is set to watch every commit is bounded in time.*

*Needs: the release gate from [part 15]({{ site.baseurl }}{% post_url 2026-11-20-code-mode-closes %}) and the deployment note in [part 30]({{ site.baseurl }}{% post_url 2026-11-30-mcp-only-deployment %}).*

## The publish decision travels with the release

Two checks sit behind the release receipt today. First: the publish decision travels as a release asset beside the wheel, so what was approved is what was published.

That one sentence carries the whole arrangement. The decision is not a conversation that happened on a channel nobody can re-read later; it is an asset attached to the release, beside the artifact it approved. A reader of the release can put the decision and the wheel side by side and check that they belong together, without asking anyone what was agreed.

## Lockstep trailers in CI

Second: claim/evidence lockstep trailers are checked in CI, so a claim row and its evidence do not drift apart silently without the check saying so.

A claim that changes without its evidence changing alongside it is exactly the kind of drift that stays invisible in a diff read casually. The trailer check makes the pairing mechanical: the two land together, or the check says they did not. Nothing in the check judges the claim itself — it holds the pair together so the judgement, when it comes, is made on matched pieces.

## A guard with a wall-clock budget

The background guard run is bounded: the background run carries a wall-clock budget — `--budget`, 1800 s unless you set one — so a runaway check stops instead of running forever. When the budget stops a run, the cut names its phase: the report says where the time went, not merely that time ran out.

An unbounded background check is a tax on every commit after it, paid in waiting. The budget default is stated here in the shape the product documents it — `--budget`, 1800 s unless you set one — and a person who needs a longer run sets a longer one explicitly, rather than the default quietly stretching to fit.

## The SIM log

The SIM log (`sim-log.jsonl`) is append-only per tree, as already documented on the product side: entries are added, not rewritten, so the record of a tree's runs reads in the order they happened. This post adds no new claim about it; it records the shape so the release machinery above sits next to the log that accumulates underneath it.

## The counts, closed in one convention

The pattern tracks by language, in emitted kinds: Python 19, Java 9, Go 5, Node.js 4, Lean 0 pattern kinds.

Java emits nine: eight Java-only kinds plus the lock-order cycle it shares with Python's vocabulary. That is the convention this series now states everywhere it counts: emitted kinds, counted once, with Lean at 0. A count that quietly switched between "kinds in a tuple" and "kinds emitted" would let two honest readers quote different figures from the same page — so the convention is pinned here, in the same sentence as the figures it governs.

{% include series.html %}

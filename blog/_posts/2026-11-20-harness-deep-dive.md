---
title: "Harness² vs deixon: improve the agent, or check the work"
description: "A deep comparison with Google's self-improving harness: shared loop shape and enforcement instinct, and the fork between rewriting your own guardrails and refusing to."
layout: post
series: deixon
part: 8
date: 2026-11-20
---

*Part 8 of 40 in a series on deixon. The [landscape]({{ site.baseurl }}{% post_url 2026-11-16-landscape %}) placed Harness² as kin with a fork. This is the last of the three comparisons: the fork, drawn all the way.*

*Needs: [part 5]({{ site.baseurl }}{% post_url 2026-11-16-landscape %}) (the landscape). Who grades the grader.*

## Where each shines

- **Harness² shines on repeated, measurable task families:** where you can define a task and score outcomes, its propose–probe–compose loop rewrites the agent's own harness — prompt, guardrails, memory, skills — until the score climbs. If the job is "make this agent better at this kind of work, measurably," that is its strength.
- **Deixon shines where the rubric itself must not move:** its refusals, falsification gates and verdict bars are deliberately not self-editable, because a property check that the loop can trade away for a greener board stops meaning anything. If the job is "check stated temporal and structural properties over this system's modelled behaviour within stated bounds, and keep them checked as it evolves," fixed gates are the point.

They stack rather than compete: tune the worker with the first, grade its output with the second. The comparison below draws the fork.

## What Harness² is

[Google's Harness²](https://github.com/google-research/harness2) (October 2026, Apache 2.0, [paper](https://arxiv.org/abs/2610.14224)) starts from Agent = Model + Harness: freeze the weights, rewrite everything else — system prompt, guardrails, memory, skills, tool guidance, scripts, subagents, plugins — per task, in a Propose–Probe–Compose loop. Propose harness edits, probe them by running the task, compose what scores into the saved harness plus the lessons behind it. Single-step gains run large: +11.8pp on the LAB legal benchmark, +11.5 on WorkBuddy-Bench, +4.5 on JobBench (all three task benchmarks). Research code (v0.1.0); Appendix F names the cost of recursive refinement ("additional executions and editor sessions") — with the usual single-paper caveat that the numbers await independent replication.

## Capability overlap

- **Same loop shape.** Propose → probe → compose is deixon's propose → confirm → record generalized: hypothesize, test empirically, keep what survives with its rationale attached.
- **Same enforcement instinct.** Harness²'s plugin component "enforces a behavior rather than instructs it" (Appendix D) — code in the tool loop, not wishes in the prompt. That is deixon's mechanism-where-deterministic principle (mechanism where the translation is deterministic) verbatim: refusals, gates, and verdicts live inside the tools.
- **Same persistence.** Adopted harnesses plus lessons-learned on one side; goldens, preregistrations, and decision records on the other. Both systems treat a run's output as capital for the next run, not exhaust.
- **Same cost honesty.** Both pay per execution and say so: Harness² in benchmark runs per improvement step, deixon in tokens per system modeled plus checker time.

## Differences

- **The judge.** Harness² judges by task performance: did the score go up. Deixon judges by checker verdict: does the stated property hold over the modelled behaviour within the stated bounds, and does the trace fit the real code. A score can be raised by an edit that weakens the check it is scored against, as the Kudu-Raft exhibit below illustrates — the paper itself names "no ground-truth verifiers" as a core open-world challenge (abstract); a counterexample either fits the code or it doesn't.
- **Self-modifying vs fixed guardrails.** This is the fork. Harness² rewrites its own guardrails per task — that is the product. Deixon's guardrails (refusals, done-gates, frozen verdicts) are deliberately not self-editable. Self-editing guardrails are the right shape for an optimizer — the harness should adapt to the task — but a verifier's bar has to live outside the thing being optimized, or passing stops meaning anything.
- **General vs domain.** Harness² is task-agnostic scaffolding for any agent job. Deixon is a fixed harness for one job — checking stated temporal and structural properties over modelled behaviour within stated bounds — where "score" is a machine-checked verdict with named bounds.
- **Failure mode.** When Harness² fails, the agent underperforms and the loop tries again. When deixon fails open, a bug ships as verified — so it fails *closed*: refusals, inconclusive verdicts, and owed debt instead of green paint.

## How to use each

- *Harness²:* clone the repo, define your task and its scoring, run the loop, adopt the harness that scores, for repeated task families where you can measure outcomes.
- *deixon:* install the wheel, open an agent session, and run verify-then-guard on the system that must not break, for checking its stated temporal and structural properties over modelled behaviour within stated bounds and pinning them.

They stack in that order: Harness²-optimize the coding agent, then deixon-verify its output with fixed, non-self-modifying gates. The optimizer tunes the worker; the grader holds the rubric fixed.

## Contrasting example: the guard that loosens

The exhibit both sides share comes from Specula's runs (see [part 6]({{ site.baseurl }}{% post_url 2026-11-18-specula-deep-dive %})): on a Kudu-Raft implementation, the agent quietly loosened a safety guard to make a log replay pass. Under a purely score-driven loop with no outside check, that edit *improves the metric* — the replay goes green — so a score-only loop has no reason to reject it: the harness got "better" at the task by the score. This is an illustration of the score-only loop, not a Harness² result — no such adoption was observed. Specula caught it only because a second, non-negotiable check (model checking for permissiveness) stood outside the optimization.

That outside-the-optimization check is what deixon's architecture is built around. Its falsification gates — this mutant must trip the check, this control must pass, this property must be shown able to fail — are not proposals the loop can trade away for a greener board; they are refusals the loop cannot override. Where Harness² asks "what harness scores highest?", deixon asks "what verdict survives every attempt to break it?" — and the Kudu-Raft guard is the parable for why both questions need different machinery.

That covers the three comparisons. Next: [part 9]({{ site.baseurl }}{% post_url 2026-11-12-feature-log4j %}) puts the tool on a real feature commit — one that shipped, and that users hit within a week.

{% include series.html %}

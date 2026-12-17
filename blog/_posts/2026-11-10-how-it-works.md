---
title: "How it works: two checkers and the loop around them"
description: "Deixon's capabilities in one tour: four doors into one workflow, an Alloy model for shapes and a TLA+ model for interleavings, a confirmed-against-the-code-or-it-isn't-a-bug rule, and change guards that put the models to work."
layout: post
series: deixon
part: 2
date: 2026-11-10
---

*Part 2 of 38 in a series on deixon. [Part 1]({{ site.baseurl }}{% post_url 2026-11-09-what-tests-cannot-see %}) named the gap: tests sample instances, while concurrency and structure bugs hide in interleavings and shapes no test constructs.*

*Needs: [part 1]({{ site.baseurl }}{% post_url 2026-11-09-what-tests-cannot-see %}) (the idea) — or nothing, at a skim. The machinery tour.*

## Four doors into one workflow

The tool meets you where you are. There are four ways to start, one question asked once per project ("What are we doing?"), and every door opens onto the same workflow: requirements and specs, a written hand-off the coding agent sees, a drift check, resolution with you, and a golden copy of curated properties (properties that held when checked, saved so later changes can be re-checked against them) that guards every later change.

1. **A new system.** You describe what you want in plain prose — five lines is enough to start — and the tool interviews you about what the prose leaves open, then builds the specs. The worked example is [part 3]({{ site.baseurl }}{% post_url 2026-11-11-greenfield-pool %}): a connection pool specified before a line of it exists.
2. **A change with stated intent.** A bug report, a capability, a feature for an existing codebase. The tool grounds the delta — the report becomes a requirement and a property — then runs the same stages as a new system. [Part 9]({{ site.baseurl }}{% post_url 2026-11-12-feature-log4j %}) runs a real feature commit through this guard.
3. **Existing code, first use.** You point the tool at a codebase and it hunts latent defects: proposing the riskiest [slices]({{ site.baseurl }}/#glossary), modeling them, and confirming what it finds. [Part 10]({{ site.baseurl }}{% post_url 2026-11-13-temporal-stomp %}) and [part 11]({{ site.baseurl }}{% post_url 2026-11-14-structural-kombu %}) are two catches from this door. The confirmed findings bootstrap the first golden copy.
4. **A check-in.** A commit, a PR, a self-check. The tool reviews the diff against the golden copy — on request, or automatically after every commit through an advisory hook. [Part 12]({{ site.baseurl }}{% post_url 2026-11-15-drift-kombu-hikari %}) shows a guard firing on a real change.

In all four, the specs stay behind the scenes by default and the experience is the same shape. The tool is an [MCP]({{ site.baseurl }}/#glossary) server your coding agent calls; everything below runs behind those calls. Your goal is the implementation; the Alloy and TLA+ models are guardrails around the coding, reviewable whenever you want — a guided tutorial mode walks through a spec section by section, mapping each variable back to the code it constrains. Every finding names its evidence; every decision that disposes something — accepting a property, waiving one, dropping a recovered requirement — waits for your yes, and an agent's say-so is refused. Nothing lands silently: the hook reports and never gates, and the golden copy updates only through your explicit step. One router picks the door from your goal, one skill set walks the stages, one store holds the [goldens]({{ site.baseurl }}/#glossary): learn one door and you know the moves behind the other three.

## The two checkers

Why two modeling languages? Because they see different things:

- **Alloy sees shapes.** You declare the system's relations — which resources are queued, which are checked out — and assert what must always hold: *a resource is never both queued and checked out*. The solver searches for a snapshot that breaks the claim. When it finds one, the counterexample is a single state you can read at a glance. [Part 11]({{ site.baseurl }}{% post_url 2026-11-14-structural-kombu %}) is five such snapshots that overfill a pool.
- **TLA+ sees interleavings.** You declare the system's actions — acquire, release, notify, wait — and the checker (TLC) explores every reachable state: every order in which threads can interleave, at small scope. When a property breaks, the counterexample is the exact trace: thread A paused here, thread B ran there, and now the waiter sleeps forever. [Part 10]({{ site.baseurl }}{% post_url 2026-11-13-temporal-stomp %}) is one of those traces, demonstrated on real code.

The two checkers overlap deliberately. Where both speak about the same defect, they must agree — and their agreement is itself checked. A disagreement between the structural and temporal verdicts would be a finding about the models, not the code.

Small scope deserves a sentence, because it sounds like a cheat. The pool in part 3 is checked with 2 connections and 2 threads, not the real 32 and hundreds. The bet is old and explicit: interleaving bugs are about *shapes of interaction* — two threads racing through one window — and those shapes already appear at the smallest scope that fits them. More threads add states, not shapes.

And size itself is not ignored: the 32-boundary (the real 32 connections) the TLA+ model can't afford is checked at full size in Alloy, where counting is cheap. Each checker carries what it's good at.

## The loop: falsify first

The loop below is the [neurosymbolic](https://arxiv.org/html/2501.05435v1) core of the tool — the verification method, not a class of target: a neural proposer judged by symbolic checkers. The agent proposes the models; real model checkers judge them. A model-level finding is not a bug on its own. It is a hypothesis, and the tool treats it as one. The loop around the checkers exists to falsify hypotheses:

1. **Propose.** Static analysis ranks slices of the system by risk — shared state, lock shapes, history — and the riskiest get modeled first.
2. **Model.** From code, skeleton generators draft the spec's structure; from prose, the agent writes the spec from the numbered requirements. Either way the judgment — what the operations mean, what must hold — is authored, then checked.
3. **Check.** The solvers run. A violation comes back with its counterexample; a clean comes back with the bound it held under.
4. **Confirm.** The counterexample is checked against the real code statically, without running anything: the checker's trace is walked step by step through the source.
    - **Placement.** Every thread switch must fall where the runtime can actually switch, the locks held must match, and each step's writes must be in the code. A trace the code can't follow stays model-level.
    - **Branch tests.** Conditions are checked along the path each step takes. A step that sits on an `if` test over one field (a yes/no value, or a comparison with a constant) is refuted when that test fails in the state the step starts from.
    - **Inside the test.** In Node and Go code, a step further inside such a test is marked uncertain; in Python the same check was switched on after a November calibration read every verdict it flipped and found each flip correct, and Java followed in the same release — on by default on both sides since November 20.
    - **Calls and complex tests.** Tests that call a function are doubted only when the call provably fails in the trace's state — an unmodelled call stays silent rather than guessing. Tests that read several fields or compare against a non-literal are resolved through the names the code actually reads, and a test inside a called function demotes the steps under it when its guard fails.
    - **Demotion, never refutation, for timing.** Loop bodies entered with their condition failing or unknown are demoted too — demoted, never refuted, because another thread's timing can always change the answer. Initial-state steps that contradict what the constructors establish are demoted as well.
    - **Calibration.** A joint calibration over 1,246 filed confirmations (internal measurement, records private) read every one of the twenty-five verdicts the new checks flipped; four were verdicts the old check had gotten wrong.
    - **Replay (retired).** Earlier versions could replay the trace under a deterministic scheduler that forced the exact interleaving, while a *control* interleaving (threads run one after another) had to pass. Those tools are retired: confirmation is static, and no fresh call runs your code. Only the legacy recorded-call path named below can re-execute anything, and it replays a call recorded before the change, never a new one.
5. **Record.** A confirmed counterexample is recorded as a bug, with a test outline in the project's own language — the schedule, setup and assertions taken from the trace — marked *not executed*. Running it is the developer's call. Unrefuted properties — claims the checkers couldn't break but nothing demonstrated either — don't ship as bugs.

That fourth step is the one that matters most. Confirmed-against-the-code is what separates this from a linter with opinions. Static confirmation is the bar for a bug, and the only one: deixon never runs your code to reach a verdict, and running tests against a complex deployment is outside its scope. Two named exceptions, for the record: `model_derived_tests` runs code through an agent-written adapter as guidance, never as a verdict, and a legacy path can re-execute a call recorded before the tool went static-only when the tree's own recorded choice allows it (`DEIXON_REPLAY`; `SECURITY.md` owns that inventory). Some findings in this series were also demonstrated on running code, by the evaluations around the tool (independent adjudicators, and a replay tool earlier versions had); deixon itself does neither now. For example, [the lost wake-up]({{ site.baseurl }}{% post_url 2026-11-13-temporal-stomp %}) hung a real sender ten times in three thousand unforced trials.

## The guard: specs that keep working

A spec written once and never re-checked is documentation with delusions. So every model the tool keeps becomes a tripwire:

- **Change review.** Given the trees before and after a change, the tool diffs the specs in plain words ("changed pred Op_release"), re-checks both sides, and reports what the change *restores* (broken before, holds now — the fix, confirmed) and what it *breaks* (held before, fails now — the regression, caught). For each one it adds what it means: the property's claim, the counterexample from the failing side, the code it runs through, and (for temporal properties) a plain-words scenario and a not-executed test outline in the project's language. [Part 12]({{ site.baseurl }}{% post_url 2026-11-15-drift-kombu-hikari %}) shows the breaks direction firing twice: once temporal, once structural.
- **Golden properties.** Properties that held are pinned. A later change that violates one is reported with a `BLOCKING` verdict, with the property named — advisory in the installed hooks, and blocking only when the person asks for the gate (`golden_run` with `gate` set; see part 30). A post-commit hook runs the same guard on the tool's own repository: 598 guarded commits as of November 2026, none blocking — advisory on every commit, against golden specs stale since 0.2.0 with one refuted property still pinned (no top-3 specs, no merge gate; refresh pending). Part 12 tells that half honestly.

## The methodology that keeps the tool honest

The examples in this series come from internal runs under rules borrowed from experimental science, because the author didn't trust the tool either. The methodology is public; the runs are not public benchmarks:

- **Blinded testers.** The agent modeling a slice works from the code alone: no labels, no fix commits, no hints about where the bug is. What it finds, it finds the way a user would.
- **[Preregistration](https://help.osf.io/article/330-welcome-to-registrations).** Predictions are written down before the checkers run — which properties should fail, which should hold — so a surprising verdict can't be quietly redefined as expected.
- **Frozen verdicts.** Once adjudicated, a verdict doesn't change because a later tool version disagrees. Disagreements become new records, not edits.
- **Adjudication.** An independent pass replays the evidence — re-running confirmations, re-reading the code — and verdicts like *real race, demonstrated* are its words, not the tester's.

Each benchmark run keeps its preregistration, its match table (finding-to-fix matches), and its per-claim adjudication files beside each other. The stomp story in part 10 cites all three.

## What it won't do

The boundary from part 1, sharpened: bounded scope, two defect families, a human in the loop. Add one more: the tool needs something to check against. For existing code it needs the code; for a new system it needs your answers — the interview in part 3 is not ceremony, it's where the spec's content comes from. A vague requirement gets a question, not a guess presented as fact. If you opt in, fresh agents that never saw the interview read the requirements too, and a checker shows where their reading differs from the drafting agent's: an idea borrowed from Google's [Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model), told in [part 5]({{ site.baseurl }}{% post_url 2026-11-16-landscape %}). (Where the tool does draft a guess, it labels it one and asks for approval.)

Enough machinery. [Part 3]({{ site.baseurl }}{% post_url 2026-11-11-greenfield-pool %}) starts from five lines of prose and ends with a checked spec.

*Series note (2026-11-19): the opening section above now reads "Four doors into one workflow". As first published it read "Three doors in" (new system, new capability, existing code); the check-in door and the shared-stages framing landed with the single-workflow release, which also records the per-gate person decisions and the advisory-only hook.*

*Series note (2026-11-21): step 4's window check is now on in Java too — on by default on both sides since the November 20 calibration release — and the guard count above is refreshed to 598.*

*Series note (2026-12-15): the loop's opening sentence now reads "the verification method, not a class of target: a neural proposer judged by symbolic checkers", replacing "neural learning composed with symbolic reasoning", and the agent alone is credited with proposing the models — the generator drafts the skeleton's structure and the judgment is agent-written, as step 2 above says. Terminology correction, not a change of claim: "neurosymbolic" names the verification method, not a kind of target system. The definition and the blend's two poles are in the series [glossary]({{ site.baseurl }}/#glossary).*

{% include series.html %}

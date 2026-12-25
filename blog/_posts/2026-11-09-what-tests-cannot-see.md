---
title: "Beyond testing: checking code, changes, and specs"
description: "Tests check instances: this run, this interleaving, this input. Concurrency and structure bugs live in the interleavings and shapes no test constructs. A series on checking those within stated bounds instead."
layout: post
series: deixon
part: 1
date: 2026-11-09
---

*Part 1 of 40 in a series on deixon (Greek δεῖξον, "show!", said DAYK-son), a tool that turns requirements or code into checkable [Alloy]({{ site.baseurl }}/#glossary) and [TLA+]({{ site.baseurl }}/#glossary) [guardrails]({{ site.baseurl }}/#glossary). Every example links to its evidence.*

*Needs: nothing — start here. The idea in plain words.*

A test suite can pass three thousand times and still miss the bug. In one case below, a messaging library's `send()` hung — but only when two threads interleaved inside a five-line window, which happened in 10 trials out of 3,000. The suite was green. The bug was real. The coverage number is no comfort to a user staring at a frozen connection.

Coding agents write code fast; model checkers judge it precisely. deixon is the MCP (Model Context Protocol — the standard way for an agent to call an external tool) server between them.

deixon is a lightweight neurosymbolic verification and regression-guarding layer for coding agents. Delivered as an
MCP server, it pairs an agent's code-generation speed with real model checkers — TLC for TLA+ and the Alloy Analyzer
for structure, with Apalache as a deeper TLA+ backend — so the agent proposes code and models and the checkers judge
them within stated bounds. A model-level finding (a violation the checker found in the model only, not yet checked against the real code) is a lead until it is confirmed statically against the real source;
nothing is called a bug before that.

What that gives you:

- **Checking before code ships** — you describe what you want in plain prose, and deixon turns it into TLA+ and Alloy specs (precise models a checker can test) and checks them before any code is written, so gaps are questions to you first, not bugs after release.
- **A first pass over existing code** — when you point it at code you already have, it surveys the whole tree, ranks the riskiest parts, models those parts, and checks them, so you start with the places a race or a bad shape is most likely to hide.
- **Guarding later changes** — properties that held when checked are saved as goldens (saved, approved properties) and re-checked when code changes, so a change that breaks one is reported at review time instead of shipping quietly.
- **Reports tied to evidence** — every result names the exact steps or snapshot that breaks the property (a counterexample), and that trace is checked step by step against your real source before anything is called a bug.
- **Requirements refinement** — while your requirements are being turned into specs, gaps (a rule whose trigger nothing causes) and contradictions (two rules that cannot both hold) are put to you as questions and settled with you (tested; no real-world use reported yet).
- **Independent re-reading** — fresh agents that never saw your conversation read the requirements by themselves, and a checker compares their reading with the one built during your conversation; where a sentence can be read two ways, you get a question with a short example (tested; no real-world use reported yet).

That is the gap this series is about. Tests check *instances*: this input, this timing, this interleaving. Two large families of defect live outside any instance you thought to construct:

- **Temporal defects.** Races, deadlocks, lost wake-ups, ordering violations: the bug is not in any one thread's code but in how threads interleave. The interleaving space is combinatorial, so testing samples it and hopes.
- **Structural defects.** Broken shape invariants: a pool holding more than its limit, a resource both queued and checked out, a reference pointing at a deleted row. The bug is a state no test built, usually because building it requires the same unlucky interleaving as above.

The industry's answer has mostly been *more instances*: more tests, stress runs, fuzzers, chaos engineering. All of them sample. Beyond sampling, the [landscape post]({{ site.baseurl }}{% post_url 2026-11-16-landscape %}) (part 5) describes the alternatives and what each checks: from-code verification agents (Specula) that derive specs from the code they check; proof assistants and vericoding — generating code together with a proof that it meets its spec (Coq, Lean, Dafny, Verus; proof generators CoqPilot and AutoVerus); natural-language-to-spec translation (nl2spec, LLM4TLA+); spec-driven development (Spec Kit, Kiro, OpenSpec; prose specs that steer a coding agent); fresh-reader review (Google's Elephant-Goldfish Model, EGM — agents that never saw the design conversation review the document alone, as a stranger would); neurosymbolic question-answering (Imandra); AI code review (Qodo, CodeRabbit, Claude Code Review); LLM-as-judge votes; and guardrail layers (Petra, Bedrock). They differ in what they check (see part 5). The gap deixon attempts is bounded checking of stated temporal and structural properties over modelled behaviours, confirmed against the code, standing guard afterwards. The alternative is to stop sampling and start *exhausting*: write down what the system may do as a precise model, then check every reachable state of that model, at small scope (small bounds), by machine. A model checker does not run your code three thousand times. It examines every interleaving the model allows — tens of thousands of states in seconds — and either reports that the property holds within the bound or hands you the exact trace that breaks it.

That is what deixon does, and this series shows it working. The tool takes requirements in plain prose, or existing code, and builds two models behind the scenes: an Alloy model of the system's *shapes* (what states are legal) and a TLA+ model of its *behavior* (what interleavings are possible). It checks both, has confirmed [counterexamples]({{ site.baseurl }}/#glossary) against the real code, and keeps the models as guardrails: later changes can be re-checked against them, and a change that breaks a guarded property can be flagged at review time. The series reports what was actually run: worked examples and internal measurement, each labeled with what it does and doesn't show.

Deixon does three things with that machinery, and this series states how much evidence stands behind each:

- **Analyze existing code (shown on real code).** It has found temporal and structural defects in open-source Python (18 [pattern kinds]({{ site.baseurl }}/#glossary)) and Java (8 kinds) code, and has confirmed counterexamples against the real code before calling them bugs. A pattern kind is one detectable defect shape: one entry in the engine's `KINDS` lists, called a kind below. Go (4 kinds, 1 worked example) and Node.js (3 kinds, 1 example) have been shown on real code too, but on much less evidence — the same claim, with the thinness stated; Lean (0 kinds) is tested only (no real-world use reported yet) and never confirms a finding. Most of this series is this capability.
- **Check code changes (tested; no real-world use reported yet).** It can review a diff and guard a change against a golden store of accepted properties (properties that held when checked, saved for re-checking). Likely strong — it is built on the first capability — but unmeasured: no real-input evidence yet.
- **Analyze specifications (two parts, at different readiness levels).** From prose requirements it has refined specs and found gaps and contradictions in worked examples shown on real runs; Spec Kit, Kiro, and OpenSpec documents can also be the requirements input, but that reader is tested only (no real-world use reported yet — no run on a real project's specs stands behind it).

The kind counts are the shipped engine's own lists — `KINDS` in `index/patterns.py` (18), `JAVA_KINDS` plus the shared `lock-order-cycle` (8), `facts/go_patterns.py` (4), `facts/node_patterns.py` (3), and no Lean detector module (0), the same five numbers its [README](https://github.com/deixon-dev/deixon/blob/main/README.md) publishes — and the Go and Node worked examples the grades above count are [the Go drawer]({{ site.baseurl }}{% post_url 2026-11-20-go-deep-dive %}) and [the Node drawer]({{ site.baseurl }}{% post_url 2026-11-20-node-deep-dive %}).

Five worked examples follow, each with its evidence, tagged by capability:

- [A pool, specified before it exists]({{ site.baseurl }}{% post_url 2026-11-11-greenfield-pool %}) — five lines of prose in, a checked spec out: the greenfield run, including the questions the tool asked and the acceptance scenarios the user signed (3).
- [The commit that Log4j would have flagged]({{ site.baseurl }}{% post_url 2026-11-12-feature-log4j %}) — a real feature commit, run through the change guard: 40 touched symbols, 31 flags, the bug's flag first. It shipped, and users hit it within a week (2).
- [The lost wake-up]({{ site.baseurl }}{% post_url 2026-11-13-temporal-stomp %}) — a latent race in a messaging library, found by a tester who knew nothing about it, matched exactly to the upstream fix, and demonstrated hanging on real code (1).
- [The pool that overfilled]({{ site.baseurl }}{% post_url 2026-11-14-structural-kombu %}) — a race through the structural lens: an Alloy counterexample you can read as a snapshot instead of a trace (1).
- [The guard that fires]({{ site.baseurl }}{% post_url 2026-11-15-drift-kombu-hikari %}) — two changes that break guarded properties, one temporal and one structural, both flagged at review time (2).

Before those, the next post walks through [how the tool works]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %}): the two checkers, the loop around them, and the methodology that keeps the tool honest — [blinded]({{ site.baseurl }}/#glossary) testers, [preregistered]({{ site.baseurl }}/#glossary) predictions, and a rule that nothing is called a bug until the trace is confirmed against the real code. In reading order the series runs as a funnel: try it (posts 3–4), [the landscape]({{ site.baseurl }}{% post_url 2026-11-16-landscape %}) (post 5: Specula, vericoding, Imandra, and the rest) with deep comparisons (posts 6–8), worked examples (posts 9–12), gates (posts 14–20), the evidence drawer (posts 21–28), and advanced posts (29–38).

Two posts to know by name: [slices]({{ site.baseurl }}{% post_url 2026-11-17-slices %}) (post 13, the trust point — what gets checked and how to watch the gaps) and [the evidence overview]({{ site.baseurl }}{% post_url 2026-11-20-evidence-overview %}) (post 21, every run calibrated with its numbers).

## The honest boundaries

Four limits, stated up front because the rest of the series assumes them:

1. **Bounded, not proven.** The checkers exhaust a small scope — two threads, two connections — not production size. The explicit bet is that interleaving bugs manifest at tiny scope. Each worked example states what its verdict rests on — the bound, the control, the caveats.
2. **Two defect families.** Temporal and structural. The tool has nothing to say about wrong business logic, bad UX, or slow queries; it checks shapes and interleavings.
3. **A human stays in the loop.** The tool asks questions when requirements are ambiguous, and a person accepts the scenarios that become the contract. The models are precise; deciding what they should say is judgment.
4. **Young, not yet deployed.** The tool has not been deployed to any production system — but it behaves as the documentation describes in the runs reported here, at the grades this series states. Everything this series shows comes from internal runs on open-source code, one constructed greenfield run, and the tool guarding its own repository — advisory on every commit, against golden specs stale since 0.2.0 (refresh pending). Read every "does" below as "did, in these runs." Nothing below is measured on a public benchmark, and nothing below was shown on an agentic AI system — both are open gaps.

With that said: the bugs in this series are judged real by blind adjudicators from static reading, the verdicts are the checkers' own, and where a demonstration is constructed rather than found — a deliberate probe, a hand-authored regression — the post says so. On to [the machinery]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %}).

*Series note (2026-12-15): the fourth boundary's "neurosymbolic system" now reads "agentic AI system" — a system whose behaviour is produced by a blend of agent instructions and code, in any proportion. "Neurosymbolic" names the verification method (a neural proposer judged by symbolic checkers), not a class of target system; the definition is in the series [glossary]({{ site.baseurl }}/#glossary). The claim is unchanged: nothing in this series has yet been shown on such a system.*

{% include series.html %}

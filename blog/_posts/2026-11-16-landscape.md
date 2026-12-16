---
title: "The landscape: where deixon fits"
description: "Deixon against its neighbors: Specula's bug-hunting agents, vericoding's proven code, Axiom Math's Lean proofs, Imandra's neurosymbolic reasoning, Google's Elephant-Goldfish Model, AI code review (Qodo, CodeRabbit, Claude Code Review), and more."
layout: post
series: deixon
part: 5
date: 2026-11-11
---

*Part 5 of 36 in a series on deixon. The opening posts built the case from the inside: [the gap]({{ site.baseurl }}{% post_url 2026-11-09-what-tests-cannot-see %}), [the machinery]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %}), [a greenfield run]({{ site.baseurl }}{% post_url 2026-11-11-greenfield-pool %}), and [the conversation]({{ site.baseurl }}{% post_url 2026-11-20-how-to-talk %}). This one steps outside and places the tool among its neighbors — all characterizations as of November 2026, from the linked sources.*

*Needs: [part 1]({{ site.baseurl }}{% post_url 2026-11-09-what-tests-cannot-see %}) and [part 2]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %}) (the idea, the machinery). Thirteen neighboring tools compared on one map.*

Everyone in this post agrees on the premise: AI now writes code faster than humans can check it, and "trust me, the AI wrote it" is not a verification strategy. They differ on what checking means. That difference is the landscape. But first, where the landscape came from.

## Origins: two machines, one synthesis

In 1936, two men answered the same question — what is mechanically computable? — and gave opposite answers that turned out equivalent. [Alonzo Church](https://mathshistory.st-andrews.ac.uk/Biographies/Church/)'s [lambda calculus](https://plato.stanford.edu/entries/lambda-calculus/) says computation is functions-as-values: apply, substitute, reduce. [Alan Turing](https://plato.stanford.edu/entries/turing/)'s [machine](https://plato.stanford.edu/entries/turing-machine/) says computation is state-and-transition: read, write, move, repeat. Same power (the [Church–Turing thesis](https://plato.stanford.edu/entries/church-turing/)), opposite engineering instincts — and [Hilbert](https://mathshistory.st-andrews.ac.uk/Biographies/Hilbert/)'s [Entscheidungsproblem](https://plato.stanford.edu/entries/church-turing/#Ents) got its negative answer along the way: no general procedure decides all truths. That "no" still bounds everything below.

The field inherited both bloodlines. The **Church side** — logic, types, proof — became proof assistants (Coq, Lean) and contract verifiers (Dafny, Verus): vericoding and Axiom Math live here, proving functions correct. The **Turing side** — states, transitions, explicit exploration — became model checking: TLC walks machine configurations the way Turing walked tape; bounded scope is the halting lesson internalized (can't decide in general, so exhaust small scope and name the bound). Alloy straddles the line: relational logic with Church's precision, [SAT]({{ site.baseurl }}/#glossary)-backed bounded search with Turing's honesty about limits.

The **[neurosymbolic synthesis](https://arxiv.org/html/2501.05435v1)** is younger: [neural nets](https://arxiv.org/html/2501.05435v1#S1.SS2) propose (fluent, statistical, unsound) and [symbolic systems](https://arxiv.org/html/2501.05435v1#S1.SS1) check (exact, exhaustive or proven). The pendulum swung from [GOFAI](https://en.wikipedia.org/wiki/GOFAI) — 1950s-style AI as hand-written rules and logic — to [connectionism](https://plato.stanford.edu/entries/connectionism/) — intelligence as neural nets learned from data, culminating in LLMs — and now to this synthesis of the two: neural fluency checked by symbolic rigor. It became economical only when LLMs learned to write formal artifacts cheaply. Its clearest enterprise statement comes from [Dr. Ashwin Rao](https://o9solutions.com/news/o9-appoints-dr-ashwin-rao-evp-next-gen-ai-and-technology) — [o9 Solutions](https://o9solutions.com/)' AI strategy & R&D lead, not the red-teaming researcher of the same name — whose [10-80-10 model](https://www.infoworld.com/article/4243405/how-neurosymbolic-ai-can-transform-enterprise-decision-making.html) flips typical agent architecture. His line: *"The LLM plays a focused role at the interface, while grounded enterprise reasoning carries the majority of the workload."* Neural first and last mile; symbolic middle mile of plans, constraints, and decisions. Deixon is that shape applied to code: interview and scenarios as the neural miles, [TLC](https://lamport.azurewebsites.net/tla/tla.html)/[Alloy](https://alloytools.org/) plus [falsification](https://plato.stanford.edu/entries/popper/#ProbDema) gates as the symbolic middle. [Imandra](https://www.imandra.ai/), [Bedrock's Automated Reasoning](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-automated-reasoning-checks.html), even [Harness²](https://github.com/google-research/harness2)'s enforce-rather-than-instruct middleware are the same synthesis under different rules.

Where deixon stands, then: an engine that checks behavior the way Turing framed computation — state machines explored for violations (see [part 10]({{ site.baseurl }}{% post_url 2026-11-13-temporal-stomp %})) — with the discipline of the Church side: specifications written as precise logical terms (see [part 10]({{ site.baseurl }}{% post_url 2026-11-13-temporal-stomp %}) and [part 11]({{ site.baseurl }}{% post_url 2026-11-14-structural-kombu %})), composed through published interfaces the way modules compose through signatures. An agent loop sits on top, proposing what to check while the checkers judge. Both traditions meet on one rule: trust nothing unverified — seeded defects must be caught, clean controls must stay silent, and claims never subjected to refutation prove nothing.

## Specula: the closest neighbor

[Specula](https://www.aiinsiders.net/article/speculas-bug-hunting-agent-impresses-a-reviewer-but-not) (August 2026) is the nearest thing to deixon's from-code door: an agentic system that writes TLA+ specifications from code, validates them against observed traces, model-checks for concurrency bugs, and reproduces every confirmed bug as a timed integration test. Applied to slices of 48 concurrent and distributed systems — MongoDB, etcd, SONiC, libgomp among them — it surfaced 249 bugs, 207 previously unknown, across seven languages, at a median $57 in tokens per system.

Same core loop, same checker, and the same rule that a counterexample must fit the real code — though Specula demands a reproducing test, and deixon a static confirmation. The informative part is where the two designs diverge, because reviewer [Murat Demirbas's](https://muratbuffalo.blogspot.com/2026/08/specula-scaling-formal-specifications.html) [objections to Specula](https://muratbuffalo.blogspot.com/2026/08/specula-scaling-formal-specifications.html) — on his Metadata blog — read like deixon's requirements list:

- *Circularity.* 87% of Specula's invariants come from the implementation code and its comments, risking encoding an existing bug as intended behavior. Deixon's greenfield door answers by deriving specs from prose plus interview — independent of any code — and its from-code door adds falsification controls (mutants that must trip the check, a control run that must pass) so a vacuous model can't survive.
- *Composition.* Specula builds one model per module and mocks the interactions rather than reasoning about the whole system. Deixon composes module specs through published, version-pinned interfaces, re-checking clients when an interface changes.

Specula proves the from-code loop works at scale; deixon's wager is that the loop needs the two things Specula leaves out — independent requirements and composition — plus a second checker (Alloy) and tripwires afterwards. Closest kin, honest differences.

## Vericoding: proven code from specs

[Vericoding](https://blog.icme.io/vericoding-the-end-of-trust-me-bro-the-ai-wrote-it/) inverts the usual pipeline: instead of generating code and testing it, generate code *with a proof* from a formal specification — in Dafny, Verus, or Lean. The headline numbers are striking (82% success in Dafny with off-the-shelf models), and the [AlgoVeri benchmark](https://arxiv.org/abs/2602.09464v1) adds discipline: 77 classical algorithms under identical contracts across all three languages, where frontier models manage 40.3% in Dafny, 24.7% in Verus, and 7.8% in Lean. Its verdict on the field: "critical capability gaps" remain, with language design shaping what models can repair.

The relation to deixon is complementary, along two axes. First, *what* is proven: vericoding proves functional correctness — this sort sorts, this parser parses — typically of sequential algorithms. Deixon checks temporal and structural properties — no interleaving loses the wake-up, no state overfills the pool — typically of concurrent, stateful systems. Second, *which direction*: vericoding synthesizes code from specs; deixon runs the other way too, extracting checkable models from existing code, and then guards both against future change. A mature pipeline wants both: prove the function correct, then prove the system around it can't misuse it concurrently. Neither subsumes the other.

Two members of the family generate the proofs themselves. [CoqPilot](https://arxiv.org/abs/2410.19605) (2024) is a VS Code extension for Coq: it collects the proof holes a file marks with `admit`, gathers candidate proofs from LLMs and non-machine-learning methods, and keeps a candidate only when Coq checks that it solves the subgoal. [AutoVerus](https://arxiv.org/abs/2409.13082) (2024) generates Verus correctness proofs for Rust with a network of LLM agents arranged the way a proof writer works — preliminary proof, refinement on generic tips, debugging against the verifier's errors — and reports correct proofs on more than 90% of its own 150-task benchmark (a self-reported number, awaiting independent replication). Both keep the loop's division of labour: the model proposes, the proof checker judges.

Same division of labour as deixon, different claim. What CoqPilot and AutoVerus close is a proof obligation — this function meets its contract, for every input, unbounded — inside a proof assistant or Verus. Deixon's checkers are model checkers: its claim is bounded, names its scope, and never reaches for a proof. That is the series' first honesty point ([part 1]({{ site.baseurl }}{% post_url 2026-11-09-what-tests-cannot-see %})) stated as a difference between neighbors: **bounded, not proven**. Deixon also reaches its verdicts statically — a counterexample is confirmed against the real source without running the code — where a proof checker runs on a proof and answers yes or no.

What proof generation leaves out:

- **Interleavings.** A proof says a function meets its contract. The temporal family is exactly what contracts usually leave unwritten: two threads, a lock released in the wrong window, a wake-up lost between them. Deixon models the state cluster and its writers and exhausts the interleaving at small scope.
- **Properties nobody wrote down.** Proof generation starts from a contract or a proof hole someone placed. Deixon's greenfield door starts from prose and an interview, asks about gaps and contradictions, and its from-code door proposes candidate slices from the code itself.
- **A falsification check on the contract itself.** A wrong contract proves the wrong thing cleanly, and a [vacuous]({{ site.baseurl }}/#glossary) model checks cleanly. Deixon pays for its bounded claim with falsification controls — a seeded mutant that must trip the check, a clean control that must pass — while in a proof the contract and the checker carry the soundness. The two tools fail differently, and neither subsumes the other.

A mature pipeline wants both: the proof holds the function to its contract, and deixon checks the system around it, bounded and confirmed, and guards the accepted properties afterwards.

## LLM4TLA+ and nl2spec: prose into a formal spec

[nl2spec](https://arxiv.org/abs/2303.04864) (2023) is the translation step on its own: an LLM turns unstructured natural-language requirements into temporal-logic formulas, and the framework maps subformulas back to the sentences they came from, so a person edits the sub-translations — add, delete, amend — instead of redrafting the whole formula. Its paper is about that editing loop and the ambiguity it is built around, with a user-study dataset and experiments on translation quality. LLM4TLA+ works the TLA+ side of the same step, from natural-language requirements to TLA+ specifications. Both stand in the same neighborhood as deixon's requirements door: the LLM writes the formal artifact.

Same starting point, different finish. In the translation tools the formula is the output; a person reads the sub-translations and accepts the reading. Deixon's requirements door treats the drafted model as a hypothesis from the first line. Prose is numbered into requirements, confirmed in batches, and sliced into features by approval; contradictions, gaps and rules that nothing triggers become questions only a person can answer; a vague requirement gets a question, not a guess presented as fact ([part 2]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %})). Then the models meet the checkers, and the requirements loop does not call a model done until its requirements are falsifiable ([part 13]({{ site.baseurl }}{% post_url 2026-11-17-slices %})). Translation is where the requirements door starts, not where it ends.

What the translation step leaves out:

- **A checker.** A translated formula is a reading of the prose; the translation loop measures or accepts that reading. Nothing in it exhausts the state space or returns a counterexample trace. Deixon refines prose into Alloy and TLA+ models and runs the checkers on them, within stated bounds ([part 2]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %})).
- **Anti-vacuity controls.** Editing sub-translations proves the formula says what the person meant; it does not show the formula can fail. Deixon requires each requirement to be falsifiable, and its from-code door tries every check against a mutant that must trip it and a control run that must pass ([part 11]({{ site.baseurl }}{% post_url 2026-11-14-structural-kombu %})).
- **Confirmation on the record.** Who approved which requirement, in which round, against which text. Deixon records the approval rounds and the answers; a translation tool's output is the formula, and the agreement behind it stays outside the artifact.
- **A guard afterwards.** Nothing pins the translated property to later changes. Deixon's goldens stand over the modeled slice after the run ([part 12]({{ site.baseurl }}{% post_url 2026-11-15-drift-kombu-hikari %})).

Translation is the first step of the requirements door, not the door. These neighbors make the agent a better translator; deixon makes the translated spec answer to a checker, a person's confirmation, and a gate.

## The lightweight tradition

A [1998 CMU survey](https://users.ece.cmu.edu/~koopman/des_s99/formal_methods/) of formal methods — Larch, SML, HOL, Petri nets (four earlier notations) — ends with a conclusion worth quoting in full: heavyweight methods that try to describe *all* of a system have overreached and generally failed, and "the lightweight approach, which provides a compromise between the necessities of engineering and the goals of formal design, provides a good compromise and is the most productive route for future research."

Deixon is that route, 28 years later, with one change the survey couldn't foresee: the models are now written by agents, not by engineers trained in type theory. Alloy is the canonical lightweight method (small scopes, automatic counterexamples); TLA+ is its pragmatic sibling (engineers at AWS and elsewhere check real designs with it). The series' honesty section in part 1 — bounded scope, two defect families, verification *complementing* testing rather than replacing it — is the 1998 conclusion restated as a feature list. The bet is the same; the labor economics finally look viable.

## Spec-driven development: specs as prompts

[Spec-driven development](https://www.stride.page/learn/ai-coding-agents/spec-driven-development) is the dominant AI-coding methodology of 2026: GitHub's Spec Kit (open source, 139,000 stars, v1.0 in August 2026), AWS's Kiro IDE (July 2025, now the Q Developer successor), OpenSpec, Tessl. The workflow runs spec → plan → tasks → implement, with the spec as source of truth. The movement's shorthand is "the spec is the prompt" — [a saying in the AI coding community](https://www.mbakayoko.com/en/blog/spec-driven-development-in-the-ai-era).

That phrase marks the boundary. SDD specs are prose or structured markdown written to be *consumed by an LLM* — they steer generation. Nothing checks them exhaustively; a contradictory or incomplete spec steers the agent into building the wrong thing, with no check to flag the contradiction. Deixon specs are formal models written to be *consumed by solvers* — they verify behavior. SDD answers "what should the agent build?"; deixon answers "does what was planned or built actually hold, in every interleaving and every state?"

They stack rather than compete: SDD upstream (intent → plan → code), deixon as the verification stage and the guardrails afterward. The narrow overlap sits inside Kiro itself, whose workflow includes an [automated-reasoning pass](https://aws.amazon.com/blogs/machine-learning/trust-in-depth-giving-agents-more-autonomy-without-losing-control/) checking plans for contradictions and gaps, plus generated property-based tests — consistency-checking a plan: adjacent to exhaustive property verification, without demonstrated reproductions. Same "specs as artifacts" lineage, opposite ends of the rigor spectrum.

## The Elephant-Goldfish Model: a fresh reader as the referee

[The Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model) (EGM; Google, open-sourced in
[October 2026](https://opensource.googleblog.com/2026/10/introducing-elephant-goldfish-model-plugin.html), Apache 2.0)
grew out of [Dave Rensin's](https://research.google/pubs/elephants-goldfish-and-the-new-golden-age-of-software-engineering/) essay
[*Elephants, Goldfish and the New Golden Age of Software Engineering*](https://research.google/pubs/elephants-goldfish-and-the-new-golden-age-of-software-engineering/).
Its tagline is *"Design with an elephant. Review with a goldfish."* It is a plugin for coding agents:
- **The Elephant** is a long conversation in which the person and an agent build up context and write a design doc
  before any code.
- **The Goldfish** are fresh subagents that see only the doc. If they cannot follow the plan from the page, the doc is
  missing something its author knows.
- **The review** runs several Goldfish against rubrics (comprehension, design critique, implementation readiness,
  YAGNI). A synthesizer gathers their findings; the person triages them and approves, and then code is written.

EGM's own architecture doc calls it an implementation of spec-driven development, so it belongs beside the SDD tools
above, at their careful end: it is the one that tests the spec before anyone builds from it. Its test is a reader's.
Google's launch post says thousands of its engineers use the plugin daily; the repository publishes no measurement of
how many defects its reviews catch, and its test suite checks that the workflow runs on each host. (Compared from its
documentation, 2026-11-14, not from runs.)

The overlap with deixon is the instinct: neither trusts the context that wrote the artifact. The difference is the
referee. A fresh reader removes the author's bias but keeps a model's; a checker removes both but covers only what can
be formalized. EGM asks *can a stranger build from this?*; deixon asks *does what it says hold in every state?*

Deixon had the Elephant's problem without the Goldfish. In its requirements mode, the agent that runs the interview
writes the requirements document and also the spec built from it, so an assumption it never wrote down reaches both,
and no checker can see it. Round EG1
borrows the Goldfish, with the checker kept as referee. Two fresh agents each write the requirements as Alloy facts
from the document alone, and Alloy compares their readings with the drafting agent's model, one requirement at a
time. On "the approver of an expense is not its owner", the drafting agent's model took the approvers and the owner as
sets that differ, and both readers took it as "the owner is never an approver". Alloy found the situation between
them, an owner who is one of three approvers, and that became a question for the person. The same round lets deixon
start from an EGM design doc and write its checked constraints back for EGM's reviewers.

A fresh reader is only fresh if nobody can hand you a reading it didn't write. An audit of deixon's own gates
([EH1]({{ site.baseurl }}{% post_url 2026-11-20-gate-audit %}#auditing-the-gates-instead)) found
exactly that hole: the drafting agent could restate its own model as "a reading", and the gate cleared. The fix
([FR3]({{ site.baseurl }}{% post_url 2026-11-20-gate-audit %}#four-fixes-each-chosen-by-the-owner)) moves the readers
out of the agent's hands. When the person names a reader command, such as `claude -p`, `codex exec` or `gemini -p`,
deixon starts each reader itself in an empty folder with nothing but its instructions, and counts only those
readings. Without one, the readings still count, labelled "recorded, not proven fresh". On the approver example above,
two `claude -p` readers found the same difference in 22 seconds. That is one seeded example: these fresh readers are
still not measured on seeded defects.

We also tried EGM's own review on deixon's agent instructions, where agent trials had already found two defects
([EG2]({{ site.baseurl }}{% post_url 2026-11-20-gate-audit %}#three-cheap-checks-that-would-not-have-warned-us)). It found
real problems of form, such as undefined terms and contradicting limits, but missed both defects. That was expected:
EGM is built to review designs, not to predict what an agent will skip.

## Imandra: the neurosymbolic kin

[Imandra's CodeLogician](https://www.imandra.ai/) shares the neurosymbolic shape: LLMs construct explicit formal models of software, and an automated reasoning engine (ImandraX, deployed in financial markets and safety-critical systems) judges them. Their [paper](https://arxiv.org/abs/2601.11840) reports that formal augmentation closes a 41–47 percentage-point accuracy gap over LLM-only reasoning about program logic, and pointedly frames it as prerequisite, not optimization — the abstract's opening sentence: LLMs "fundamentally lack the ability to perform precise, exhaustive mathematical reasoning about program behavior."

The differences are scope and endpoint. Imandra reasons about program logic broadly — state spaces, control flow, decision boundaries of the code as written — and answers rich semantic questions. Deixon specializes: temporal properties (interleavings) and structural properties (shapes), with the loop terminating not in answers but in *verdicts* — demonstrated bugs, pinned goldens, and reviews that refuse when an approved property newly confirms a defect. If CodeLogician is a logician you consult, deixon is a tripwire you install. The two agree on the deep point: the LLM proposes, the solver judges.

## AI code review: governance for the other 95%

[Qodo](https://www.qodo.ai/) attacks the same bottleneck — review capacity — from the governance side: multi-agent code review on every pull request, organizational standards enforced automatically, codebase knowledge brought into the agentic SDLC. "Code review for agents. Governance for humans."

Two more reviewers fill out that layer.
- **[CodeRabbit](https://www.coderabbit.ai/)** is the broadest. It reviews pull requests on GitHub, GitLab, Azure DevOps and Bitbucket, and also runs in the IDE and from a CLI. Parallel agents explore a sandboxed clone of the repository, with the findings of 50-plus linters and scanners as hints. It posts summaries, inline comments, fixes and generated tests, learns from replies, and can block a merge on natural-language pre-merge checks.
- **[Claude Code Review](https://code.claude.com/docs/en/code-review)** is the narrowest. Several agents read a GitHub pull request and the code around it, a verification pass filters their candidates, and what survives is posted by severity: important, nit, or pre-existing. It targets correctness bugs only, never runs the code, and never approves or blocks. Its review rules are read from the protected base branch, so a pull request cannot rewrite them.

Neither documents model checking or a dedicated concurrency analysis. Both use races as examples of what they flag, and both decide by a model's reading. CodeRabbit publishes customer acceptance rates; Claude Code Review warns that a clean review is no proof of correct code. (Both were compared from their documentation, 2026-11-13, not from runs.)

This is the complementary layer, not a competitor. AI review judges what reviewers judge — standards, coverage, blast radius, suspicious patterns — at machine speed. Exhausting interleavings isn't its job — review judges the change, it doesn't enumerate schedules; no reviewer, human or artificial, can eyeball whether a freed slot reaches the longest waiter under every schedule. The honest stack is both: an AI reviewer on every PR for the things judgment covers, deixon-style exhaustive checking for the properties judgment can't see. Part 9's Log4j story is the boundary case: a review agent might flag the escaping stream, but only the model says which interleavings break.

The two layers also meet in the middle. When a reviewer writes "this races with logout", that sentence is a claim about interleavings. It is exactly what deixon's confirm path settles: model the slice, check it, confirm the trace against the code. And they guard against the same thing: Claude Code Review reads its rules only from the base branch, for the same reason deixon's bot-team mode will not count answers the dev bot could have written. What judges a change must not be editable by the change. Deixon's own change review now holds to that (RV1, borrowed from Claude Code Review's protected-branch rule): it reads the head's code but the base's decisions — answers, policy, screen records, scenarios, questions, deployment answers, driver files — and the head's edits to that state surface as `decision_changes`, each applying only once a person accepts it.

## LLM-as-judge: the model as the referee

[LLM-as-judge](https://arxiv.org/abs/2306.05685) names the practice of asking a strong model to score or compare outputs in place of a person. The paper that named it (Zheng et al., 2023) measured both the promise and the limits: strong judges such as GPT-4 reached over 80% agreement with human preferences — about the agreement humans reach with each other — and the same study lists the biases that come with it: position, verbosity, self-enhancement, and limited reasoning ability. In a code loop the judge is often the only referee: a model reads a diff or compares two candidate patches, and its vote decides. The AI code review section above is the productized version of the same instinct.

Same premise — a machine has to check what a human can't read — with the referee swapped. A judge model is a *reading*: it can point at a suspicious thing, rank candidates, or screen a list, but it has no state space to exhaust, no counterexample trace to return, and no check that the trace fits the code. Deixon's verdict comes from the other side of the split: a model checker that exhausts a named bound and returns a trace, a static confirmation that the trace fits the real source, and gates that refuse a clean nobody demonstrated ([part 16]({{ site.baseurl }}{% post_url 2026-11-30-verification-gates %})). The checker can be wrong about the model — a property that cannot fail proves nothing — which is why the falsification controls exist; a judge model has no equivalent failure signal.

What LLM-as-judge leaves out:

- **Geometry.** A judge has an opinion about a pattern; a model checker enumerates interleavings. The reviewer who writes "this races with logout" is making the claim deixon's confirm path settles against the code ([part 2]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %})) — and a judge can only offer its reading of whether the claim is right.
- **Scope and a bound.** A judge's verdict names no bound and no slice. A deixon verdict says what was modeled, what was confirmed, and what was left out ([part 16]({{ site.baseurl }}{% post_url 2026-11-30-verification-gates %})); a model's vote has no record to quote.
- **The authors' own model in the loop.** Self-enhancement bias — a model rating its own family's outputs higher — is on the paper's list. Deixon's rule is that a model's output can only propose, never decide, and an agent cannot choose the judge: the person is asked once, by elicitation only, and the default is no ([part 19]({{ site.baseurl }}{% post_url 2026-11-30-judge-backends %})).
- **A durable artifact.** A vote produces a score. Deixon's accepted properties become goldens that guard later changes (experimental).

Deixon does use a model judge — [part 19]({{ site.baseurl }}{% post_url 2026-11-30-judge-backends %}) is where it lives — and that is the honest contrast. It is optional and off by default; the person's explicit yes turns on a fixed, versioned prompt with a JSON schema, a calibration table that is mostly refutations, and a recorded response per call. Its governing rule is the difference from the baseline: a judge call can rank, screen, or ask — never confirm, refute, or drop; checkers and the person keep those. So the line is not models versus no models; it is whether a model's output can become a verdict. In the baseline it does. In deixon it cannot, and the verdict still has to come from a checker or a person.

## Intent Lab: fellow TLA+ travelers

[Intent Lab](https://intentlab.ai/) ([Yangqing Jia's](https://intentlab.ai/) team) builds an autonomous "fleet" that turns rough human intent into production systems. Notably, it uses TLA+ to build mission-critical infrastructure like their Agent FS filesystem, checking millions of states and working to ensure the TLA+-to-Rust/C conversion doesn't weaken end-to-end correctness.

This is convergent evolution, and the series takes it as corroboration: a frontier lab, aiming at full autonomy, independently lands on TLA+ as the load-bearing verification for the parts that must not break. The difference is product shape: Intent Lab wields TLA+ inside a system-building fleet; deixon packages the verification half — interview to spec to guardrail — as the tool itself, usable on systems the fleet didn't build. Same checker, different seat at the table.

## &Truth: the moonshot

[&Truth](https://andtruth.com/) states the maximal version of the premise: a "universal verification machine" that reads code in any language and mathematically proves it safe, secure, and correct, with independently checkable proofs. (Pre-release as of this writing; their roundtable includes the inventor of Lean.)

Take the mission statement at face value and deixon is the scoped-down version that works today: not any language (Python, Java, Go and Node), not any property (temporal and structural), not proof (bounded checking), and a human still in the loop. If &Truth is the moonshot, deixon is the base camp that already returns samples — real races demonstrated, real regressions guarded. The moonshot's success would subsume the base camp; until then, scoped and working is what returns samples. The series' wager is that the base camp teaches the moonshot something about which properties matter.

## Axiom Math: proofs at startup scale

[Axiom Math](https://menlovc.com/perspective/ai-will-write-all-the-code-mathematics-will-prove-it-works/) (Palo Alto, founded March 2025) raised a $200M Series A led by Menlo Ventures at a $1.6B valuation to do with Lean what vericoding does in the lab: its AxiomProver system and AXLE API generate machine-checkable proofs that software performs as specified.

In November 2026 it announced the formalization of the 7,654-page Stacks Project — roughly 16 million lines of checked Lean, described as the largest integrated body of formalized mathematics ever built. A metadata analysis by AI Proved What? ([summary](https://www.techtimes.co.uk/axiom-math-stacks-project-lean-library-review-1809778)) counts ~97% of its formalised tags in the AI-written StacksFrontier tier still awaiting human review — tiers [Axiom's own site](https://stacks.axiommath.ai/) labels the same way.

The relation mirrors vericoding's — complementary along the same two axes (functional versus temporal/structural, synthesis versus checking) — now with $200M behind industrializing it. A proof says the sort sorts at any scale; a model check still says no schedule loses the wake-up.

(A note for the careful: axiom.ai, a browser-automation product, is an unrelated company with a similar name. This section is about Axiom Math.)

## Harness²: improve the agent

[Google's Harness²](https://github.com/google-research/harness2) (October 2026, Apache 2.0, [paper](https://arxiv.org/abs/2610.14224)) freezes the model weights and rewrites the harness instead — prompts, guardrails, memory, skills, tools, subagents — per task, in a Propose–Probe–Compose loop that keeps what scores. Gains are large (+11.8pp on the LAB legal benchmark, +11.5 on WorkBuddy-Bench). The loop shape is kin to deixon's propose→confirm→record, and its middleware — a plugin that "enforces a behavior rather than instructs it" ([Appendix D](https://arxiv.org/html/2610.14224v1)) — echoes deixon's mechanism-over-prompting.

The fork: Harness² judges by task performance and rewrites its own guardrails — the right shape for an optimizer; deixon judges by checker verdicts and holds its bar fixed — the requirement for a verifier. The two stack: optimize the agent with Harness², verify the work with deixon.

## Petra: guardrails over MCP

[Petra](https://www.petracode.co.uk/) is worth watching for its delivery bet: verified code generation plus "solver proofs and state-space guardrails" served through an MCP server into Claude, Cursor, Copilot, and autonomous agents — the same shape as deixon's own MCP tools. Petra's emphasis is agent containment and reliability for mission-critical systems (including, per their published work, the first deductive verification of an agentic framework itself, PocketFlow in Dafny). The split: Petra guards the *agents*; deixon guards the *code* — temporal and structural properties of the software being built, whatever built it.

## Bedrock Automated Reasoning: the pattern at hyperscale

Amazon Bedrock's [Automated Reasoning checks](https://aws.amazon.com/about-aws/whats-new/2026/06/amazon-bedrock-guardrails-sydney/) (GA since August 2025, from the AWS Automated Reasoning Group) compile natural-language policies into formal logic and check model outputs against them with [SMT]({{ site.baseurl }}/#glossary) solvers — LLM proposes, solver judges, with AWS quoting up to 99% accuracy on grounded content. The method is the same neurosymbolic pattern this series runs on; the target differs (output/policy compliance rather than code properties). Its existence at hyperscaler scale is corroboration that the pattern, not just the premise, has arrived.

## The map

One picture for the whole landscape. The rows are what each neighbor contributes; the columns are the questions that separate them:

| | proves what? | from what? | ends in what? |
|---|---|---|---|
| Specula (model checking) | concurrency bugs | code → TLA+ | reproduced bugs |
| Harness² (neurosymbolic loop) | agent performance | tasks + scores | better harnesses |
| Vericoding (deductive) | functional correctness | formal specs | proven code |
| Proof generation (CoqPilot, AutoVerus) | functional correctness | proof holes / contracts | proofs a checker accepts |
| LLM-to-spec (nl2spec; LLM4TLA+) | a formal specification; nothing proved | prose requirements | a spec a person edits |
| Axiom Math (deductive) | functional correctness | specs → Lean | checked proofs |
| Lightweight methods (both) | scoped properties | engineer-written models | counterexamples |
| SDD (prompts) | steering, not proving | prose specs | agent-built code |
| EGM (reader review) | a design a stranger can follow | design docs + fresh readers | approved designs |
| Imandra (neurosymbolic) | program-logic questions | code → formal models | answers + proofs |
| Qodo (review) | standards, review coverage | PRs + repo knowledge | governed merges |
| LLM-as-judge (model vote) | a model's judgement | code, diffs, outputs | a score or a vote |
| Intent Lab (model checking) | infra correctness | intent → systems | verified systems |
| &Truth (deductive, pre-release) | everything | any code | checkable proofs |
| Petra (neurosymbolic) | agent + code reliability | agent workflows | guarded agents |
| Bedrock AR (neurosymbolic) | output/policy compliance | NL policies | valid/invalid |
| **deixon (model checking + neurosymbolic loop)** | temporal + structural | prose *or* code | demonstrated bugs + tripwires |

The last row is this series' claim to a seat: a tool that starts from plain prose or from existing code alike, confirms its findings statically against the real code, without running it, and then stands guard over later changes to what it modeled. The neighbors each do something it doesn't; it does something none of them do. By bloodline: the deductive half proves functions; the model-checking half exhausts behaviors; the neurosymbolic entries — Imandra, Petra, Bedrock, Harness², and this tool — all pair a proposer with a judge.

## Where deixon stands

The checker-judged loop is not new. Specula, Imandra, vericoding, Harness², Bedrock's automated reasoning, and the LLM-to-spec neighbors above all put a model on the proposing side and a symbolic system on the judging side; the map's last row is not a claim to have invented that shape, and this series does not claim to be first to pair an LLM with a checker. What deixon adds is what stands around the verdict:

- **Confirmation.** A counterexample is a hypothesis until it is confirmed statically against the real source, step by step, without running the code. A model-level finding is not a bug ([part 2]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %})).
- **Refusal gates.** Falsification controls (a seeded mutant must trip the check, a clean control must pass), an English claim over every property, a reason written beside every opt-out, a revisit gate when the code moves under a model, and a clean refused over writers the model never saw ([part 16]({{ site.baseurl }}{% post_url 2026-11-30-verification-gates %})). They refuse to proceed rather than warn, and each leaves one legal way through. There is no merge gate: the guard hook is advisory, and a review refuses when an approved property newly confirms a defect.
- **Evaluation discipline.** Pre-registered runs, blinded testers, frozen verdicts, and independent adjudication, with the grade stated per claim and the evidence linked beside the example ([part 21]({{ site.baseurl }}{% post_url 2026-11-20-evidence-overview %})). Nothing here is called *proven*: the checkers exhaust a stated bound, and the bound is named.

The map's last row claims a seat, not a first: a checker-judged loop with the confirmation, the refusing gates, and the record attached.

Next: [part 6]({{ site.baseurl }}{% post_url 2026-11-18-specula-deep-dive %}) opens three deep comparisons with the closest neighbors — then worked examples from part 9.

*Series note (2026-12-02): "not any language (Python, Java, Go and Node)" above predates Lean: the engine now reads Lean too (text-weak, graded weak — proposes only, never confirms), so the count is five.*

*Series note (2026-12-15): "blocking gates" above now reads "reviews that refuse when an approved property newly confirms a defect", and "real regressions blocked" now reads "real regressions guarded" — there is no merge gate: the guard hook is advisory, and a review refuses when an approved property newly confirms a defect without blocking a push or a landing.*

{% include series.html %}

*Evidence note (2026-11-23): the run records this post cites are kept privately; ask the author for access.*

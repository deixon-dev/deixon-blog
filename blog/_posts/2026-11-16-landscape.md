---
title: "The landscape: where deixon fits"
description: "Deixon against its neighbors: Specula's bug-hunting agents, vericoding's proven code, Axiom Math's Lean proofs, Imandra's neurosymbolic reasoning, Google's Elephant-Goldfish Model, AI code review (Qodo, CodeRabbit, Claude Code Review), and more."
layout: post
series: deixon
part: 5
date: 2026-11-16
---

*Part 5 of 40 in a series on deixon. The opening posts built the case from the inside: [the gap]({{ site.baseurl }}{% post_url 2026-11-09-what-tests-cannot-see %}), [the machinery]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %}), [a greenfield run]({{ site.baseurl }}{% post_url 2026-11-11-greenfield-pool %}), and [the conversation]({{ site.baseurl }}{% post_url 2026-11-20-how-to-talk %}). This one steps outside and places the tool among its neighbors — characterizations as of November 2026, from the linked sources; see the series notes for later corrections.*

*Needs: [part 1]({{ site.baseurl }}{% post_url 2026-11-09-what-tests-cannot-see %}) and [part 2]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %}) (the idea, the machinery). Sixteen neighboring tools compared on one map.*

Everyone in this post starts from the same premise: AI now writes code faster than people can check it. They differ on what checking means. Here, checking means comparing code against a written statement of what it must do. That statement is a *specification* (spec). For example: "a freed slot goes to the longest waiter." The differences in how each tool checks are the landscape. First, where the landscape came from.

## Origins: two machines, one synthesis

In 1936, two men answered the same question — what is mechanically computable? — and gave opposite answers that turned out equivalent. [Alonzo Church](https://mathshistory.st-andrews.ac.uk/Biographies/Church/)'s [lambda calculus](https://plato.stanford.edu/entries/lambda-calculus/) says computation is functions-as-values: apply, substitute, reduce. [Alan Turing](https://plato.stanford.edu/entries/turing/)'s [machine](https://plato.stanford.edu/entries/turing-machine/) says computation is state-and-transition: read, write, move, repeat. The two models have the same power (the [Church–Turing thesis](https://plato.stanford.edu/entries/church-turing/)), but they suggest opposite engineering styles. Along the way, [Hilbert](https://mathshistory.st-andrews.ac.uk/Biographies/Hilbert/)'s [Entscheidungsproblem](https://plato.stanford.edu/entries/church-turing/#Ents) got a negative answer: no general procedure decides all truths. That limit applies to everything below.

The field inherited both lines. The **Church side** is logic, types and proof. It produced *proof assistants* (programs that check a proof step by step, such as Coq and Lean; Lean is also a programming language) and *contract verifiers* (tools that prove a function meets its stated pre- and postconditions, such as "the output is sorted"; Dafny and Verus). Proving code against a contract this way is *deductive verification*. Vericoding and Axiom Math belong here: they prove functions correct.

The **Turing side** is states, transitions and explicit exploration. It produced *model checking*: a program enumerates every state a finite model can reach, to see whether a property ever fails. For example, it tries every *interleaving* (every order in which two threads' steps can run) of two threads updating a shared counter. When a property fails, the checker returns a *counterexample*: one concrete trace that breaks it (thread A reads, thread B writes, the check fails). [TLA+](https://lamport.azurewebsites.net/tla/tla.html) is a language for describing a system as states and steps, and TLC is its model checker. Model checking is *bounded*: it covers a small, stated size (say, three threads), and the bound is named. Alloy is a language for describing structures as relations. It checks them up to a stated size, with a [SAT]({{ site.baseurl }}/#glossary)-backed search (a solver that looks for an assignment satisfying logical constraints).

The **[neurosymbolic](https://arxiv.org/html/2501.05435v1)** approach is younger. It pairs [neural nets](https://arxiv.org/html/2501.05435v1#S1.SS2), which propose answers (fluent, statistical, can be wrong), with [symbolic systems](https://arxiv.org/html/2501.05435v1#S1.SS1), which check them (exact rules and solvers). It combines two earlier lines: [GOFAI](https://en.wikipedia.org/wiki/GOFAI) (1950s-style AI built from hand-written rules and logic) and [connectionism](https://plato.stanford.edu/entries/connectionism/) (neural nets learned from data, which led to LLMs). It became practical when LLMs learned to write formal artifacts cheaply. One enterprise statement of it comes from an AI strategy researcher, in a [10-80-10 model](https://www.infoworld.com/article/4243405/how-neurosymbolic-ai-can-transform-enterprise-decision-making.html) that reverses the usual agent design. The line quoted is: *"The LLM plays a focused role at the interface, while grounded enterprise reasoning carries the majority of the workload."* The neural parts are the first and last mile. The symbolic part is the middle mile of plans, constraints and decisions. Deixon has the same shape applied to code. The interview and scenarios are the neural miles. The symbolic middle is TLC and [Alloy](https://alloytools.org/), plus [falsification](https://plato.stanford.edu/entries/popper/#ProbDema) gates (checks that try to break a claim before it is accepted). [Imandra](https://www.imandra.ai/), [Bedrock's Automated Reasoning](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-automated-reasoning-checks.html) and [Harness²](https://github.com/google-research/harness2)'s enforce-rather-than-instruct middleware also pair a proposer with a checker, under different rules.

Deixon uses both lines. Like the Turing side, it explores state machines for violations (see [part 10]({{ site.baseurl }}{% post_url 2026-11-13-temporal-stomp %})). Like the Church side, it writes specifications as precise logical terms (see [part 10]({{ site.baseurl }}{% post_url 2026-11-13-temporal-stomp %}) and [part 11]({{ site.baseurl }}{% post_url 2026-11-14-structural-kombu %})). It composes them through published interfaces, the way modules compose through signatures. An agent loop proposes what to check, and the checkers judge. One rule applies throughout: nothing counts until it is verified. Seeded defects must be caught. Clean controls must stay silent. A claim that was never tested for refutation shows nothing.

## Specula: bug-hunting agents on TLA+

[Specula](https://www.aiinsiders.net/article/speculas-bug-hunting-agent-impresses-a-reviewer-but-not) (August 2026) targets the same from-code path as deixon. It is an agentic system that writes TLA+ specifications from code and validates them against observed traces. It then model-checks them for concurrency bugs and reproduces each confirmed bug as a timed integration test. It was applied to slices of forty-eight concurrent and distributed systems, including MongoDB, etcd, SONiC and libgomp. It reports 249 bugs, 207 of them previously unknown, across seven languages; the median was $57 in tokens per system.

Both tools use the same core loop and the same kind of checker. Both require that a counterexample fit the real code. Specula requires a reproducing test. Deixon requires a static confirmation (reading the real source, without running it). Reviewer [Murat Demirbas](https://muratbuffalo.blogspot.com/2026/08/specula-scaling-formal-specifications.html) raised two [objections to Specula](https://muratbuffalo.blogspot.com/2026/08/specula-scaling-formal-specifications.html) on his Metadata blog. Both bear on deixon's design:

- *Circularity.* 87% of Specula's invariants (conditions that must hold in every reachable state, such as "a pool never holds more than its capacity") come from the implementation code and its comments. A bug in the code can then be encoded as intended behavior. Deixon's greenfield door derives specs from prose plus an interview, with no code involved. Its from-code door adds falsification controls: mutants (deliberately broken copies of the model) that must trip the check, and a control run that must pass. These guard against a *vacuous* model, one that passes only because it never allows the bad situation to occur.
- *Composition.* Specula builds one model per module and mocks the interactions between modules. It does not reason about the whole system. Deixon composes module specs through published, version-pinned interfaces. It re-checks clients when an interface changes.

Specula's results come from 48 systems. Deixon adds independent requirements, composition, a second checker (Alloy) and checks that stay in place after the run. Specula's linked sources do not describe those four.

## Vericoding: proven code from specs

[Vericoding](https://blog.icme.io/vericoding-the-end-of-trust-me-bro-the-ai-wrote-it/) changes the usual pipeline. Instead of generating code and then testing it, a model generates code *with a proof* from a formal specification, in Dafny, Verus or Lean. The post reports 82% success in Dafny with off-the-shelf models. The [AlgoVeri benchmark](https://arxiv.org/abs/2602.09464v1) tests 77 classical algorithms under identical contracts in all three languages. The models it tested succeed on 40.3% in Dafny, 24.7% in Verus and 7.8% in Lean. The paper concludes that "critical capability gaps" remain, and that language design affects what models can repair.

Vericoding and deixon differ on two axes. The first is *what* is checked. Vericoding proves functional correctness (this sort sorts, this parser parses), typically for sequential algorithms. Deixon checks two kinds of property. A *temporal property* is about order over time, such as "no interleaving loses the wake-up." A *structural property* is about the shape of the data, such as "no state overfills the pool." Deixon targets concurrent, stateful systems, and the shapes of their data. The second axis is *direction*. Vericoding produces code from specs. Deixon can also extract checkable models from existing code. It then guards the accepted properties against later change. The two cover different properties, so one does not replace the other.

Two members of the family generate the proofs themselves. [CoqPilot](https://arxiv.org/abs/2410.19605) (2024) is a VS Code extension for Coq. It collects the proof holes a file marks with `admit`, gathers candidate proofs from LLMs and non-machine-learning methods, and keeps a candidate only when Coq checks that it solves the subgoal. [AutoVerus](https://arxiv.org/abs/2409.13082) (2024) generates Verus correctness proofs for Rust with a network of LLM agents. The agents follow the steps of a proof writer: a preliminary proof, refinement on generic tips, and debugging against the verifier's errors. It reports correct proofs on more than 90% of its own 150-task benchmark (a self-reported number, not yet independently replicated). Both use the same division of labour as deixon: the model proposes, and the proof checker judges.

The division of labour is the same as deixon's, but the claim differs. CoqPilot and AutoVerus close a proof obligation inside a proof assistant or Verus: this function meets its contract for every input, with no bound. Deixon's checkers are model checkers. Its claim is bounded and names its scope. It does not produce a proof. This is the series' first honesty point ([part 1]({{ site.baseurl }}{% post_url 2026-11-09-what-tests-cannot-see %})): **bounded, not proven**. Deixon also reaches verdicts statically. It confirms a counterexample against the real source without running the code. A proof checker instead runs on a proof and answers yes or no.

What proof generation does not cover:

- **Interleavings.** A proof says a function meets its contract. Contracts usually leave temporal properties unwritten: two threads, a lock released in the wrong window, a wake-up lost between them. Deixon models the state cluster and its writers and exhausts the interleavings at small scope.
- **Properties nobody wrote down.** Proof generation starts from a contract or a proof hole that someone placed. Deixon's greenfield door starts from prose and an interview and asks about gaps and contradictions. Its from-code door proposes candidate slices from the code itself.
- **A falsification check on the contract itself.** A wrong contract is proved just as cleanly as a right one, and a [vacuous]({{ site.baseurl }}/#glossary) model also checks cleanly. Deixon adds falsification controls: a seeded mutant that must trip the check, and a clean control that must pass. In a proof, the contract and the proof checker carry the soundness. The two approaches fail in different ways.

In a combined workflow, a proof holds the function to its contract. Deixon then checks the system around it, with bounded and confirmed results, and guards the accepted properties afterwards.

## LLM4TLA+ and nl2spec: prose into a formal spec

[nl2spec](https://arxiv.org/abs/2303.04864) (2023) is the translation step on its own: an LLM turns unstructured natural-language requirements into temporal-logic formulas, and the framework maps subformulas back to the sentences they came from, so a person edits the sub-translations — add, delete, amend — instead of redrafting the whole formula. Its paper is about that editing loop and the ambiguity it is built around, with a user-study dataset and experiments on translation quality. LLM4TLA+ works the TLA+ side of the same step, from natural-language requirements to TLA+ specifications. Both start where deixon's requirements door starts: the LLM writes the formal artifact. (Temporal logic is a notation for statements about order over time, such as "every request is eventually answered.")

The starting point is the same, but the endpoint differs. In the translation tools the formula is the output. A person reads the sub-translations and accepts the reading. Deixon's requirements door treats the drafted model as a hypothesis from the first line. Prose is numbered into requirements, confirmed in batches, and sliced into features by approval; contradictions, gaps and rules that nothing triggers become questions only a person can answer; a vague requirement gets a question, not a guess presented as fact ([part 2]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %})). Then the models meet the checkers, and the requirements loop does not call a model done until its requirements are falsifiable ([part 13]({{ site.baseurl }}{% post_url 2026-11-17-slices %})). Translation is the first step of the requirements door.

What the translation step does not include:

- **A checker.** A translated formula is a reading of the prose; the translation loop measures or accepts that reading. Nothing in it exhausts the state space or returns a counterexample trace. Deixon refines prose into Alloy and TLA+ models and runs the checkers on them, within stated bounds ([part 2]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %})).
- **Anti-vacuity controls.** Editing sub-translations proves the formula says what the person meant; it does not show the formula can fail. Deixon requires each requirement to be falsifiable, and its from-code door tries every check against a mutant that must trip it and a control run that must pass ([part 11]({{ site.baseurl }}{% post_url 2026-11-14-structural-kombu %})).
- **Confirmation on the record.** Who approved which requirement, in which round, against which text. Deixon records the approval rounds and the answers; a translation tool's output is the formula, and the agreement behind it stays outside the artifact.
- **A guard afterwards.** Nothing pins the translated property to later changes. Deixon's *goldens* (saved, approved results that later runs are compared against) stand over the modeled slice after the run. *Drift* means the code moving away from what was checked; goldens are how deixon notices it ([part 12]({{ site.baseurl }}{% post_url 2026-11-15-drift-kombu-hikari %})).

The translation tools stop at the formula. Deixon continues from the formula to a checker, a person's confirmation, and a gate.

## The lightweight tradition

A [1998 CMU survey](https://users.ece.cmu.edu/~koopman/des_s99/formal_methods/) of formal methods — Larch, SML, HOL, Petri nets (four earlier notations) — ends with this conclusion: heavyweight methods that try to describe *all* of a system have overreached and generally failed, and "the lightweight approach, which provides a compromise between the necessities of engineering and the goals of formal design, provides a good compromise and is the most productive route for future research."

Deixon follows that lightweight approach, 28 years later. One thing changed: agents now write the models, not engineers trained in type theory. Alloy is a lightweight method (small scopes, automatic counterexamples). TLA+ is another (engineers at AWS and elsewhere use it to check real designs). The honesty section in part 1 states four limits, the first two of which — bounded scope and two defect families — match the 1998 conclusion.

## Spec-driven development: specs as prompts

[Spec-driven development](https://www.stride.page/learn/ai-coding-agents/spec-driven-development) (SDD) is a widely used AI-coding approach in 2026. Examples are GitHub's Spec Kit (open source; about 156,000 stars as of 2026-12-16, a figure that moves fast, v1.0 in August 2026), AWS's Kiro IDE (July 2025, now the Q Developer successor), OpenSpec and Tessl. The workflow runs spec → plan → tasks → implement, and the spec is the source of truth. A common shorthand is "the spec is the prompt" ([a saying in the AI coding community](https://www.mbakayoko.com/en/blog/spec-driven-development-in-the-ai-era)).

The two kinds of spec have different readers. SDD specs are prose or structured markdown, written to be *read by an LLM*. They steer generation. A solver does not check them. If a spec is contradictory or incomplete, the agent builds from it as written, and nothing flags the contradiction. Deixon specs are formal models, written to be *read by solvers*. They check behavior. SDD asks "what should the agent build?" Deixon asks "does what was planned or built hold in every interleaving and every state within the stated bound?"

They can be used in sequence: SDD upstream (intent → plan → code), then deixon to check the spec and the code, and to guard afterward. One overlap is inside Kiro. Its workflow includes an [automated-reasoning pass](https://aws.amazon.com/blogs/machine-learning/trust-in-depth-giving-agents-more-autonomy-without-losing-control/) that checks plans for contradictions and gaps, plus generated property-based tests (tests that run a property against many generated inputs). That pass checks a plan for consistency. It does not enumerate every state or reproduce bugs. Both approaches treat specs as artifacts. SDD tools write them in prose, and deixon writes them as formal models.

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
above. Unlike them, it tests the spec with fresh readers before anyone builds from it. The test is a reader's.
Google's launch post says thousands of its engineers use the plugin daily; the repository publishes no measurement of
how many defects its reviews catch, and its test suite checks that the workflow runs on each host. (Compared from its
documentation, 2026-11-14, not from runs.)

Both tools distrust the context that wrote the artifact. They use different referees. A fresh reader removes the
author's bias but keeps a model's. A checker removes both but covers only what can be formalized. EGM asks *can a stranger build from this?*; deixon asks *does what it says hold in every state within the stated bound?*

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
problems of form, such as undefined terms and contradicting limits, but missed both defects. EGM is built to review designs, not to predict what an agent will skip.

## Imandra: the neurosymbolic kin

[Imandra's CodeLogician](https://www.imandra.ai/) shares the neurosymbolic shape: LLMs construct explicit formal models of software, and an automated reasoning engine (ImandraX) judges them. Imandra states that ImandraX is deployed in financial markets and safety-critical systems; that deployment claim is the vendor's, not independently verified here. Their [paper](https://arxiv.org/abs/2601.11840) reports that formal augmentation closes a 41–47 percentage-point accuracy gap over LLM-only reasoning about program logic, and frames it as a prerequisite rather than an optimization. The abstract's opening sentence says: LLMs "fundamentally lack the ability to perform precise, exhaustive mathematical reasoning about program behavior."

The two differ in scope and endpoint, with one caveat. Imandra reasons about program logic in general: state spaces, control flow and decision boundaries of the code as written. CodeLogician's endpoint is a mix: it answers semantic questions, and it also emits verification goals, region-based test cases and a governance framing for keeping checks in place. Deixon covers two property kinds, temporal (interleavings) and structural (shapes). Its loop ends in *gated, recorded verdicts*: demonstrated bugs, pinned goldens, and reviews that refuse when an approved property newly confirms a defect. The distinction is real but narrower than "answers versus verdicts": deixon's verdicts are gated and recorded, and (as far as public sources show) Imandra's outputs are not. Both use the same division: the LLM proposes, and the solver judges.

## AI code review: Qodo, CodeRabbit, Claude Code Review

[Qodo](https://www.qodo.ai/) addresses the same bottleneck, review capacity, through governance. It runs multi-agent code review on every pull request, enforces organizational standards automatically, and brings codebase knowledge into the agentic software development lifecycle. Qodo describes itself as "Code review for agents. Governance for humans."

Two more tools review pull requests.
- **[CodeRabbit](https://www.coderabbit.ai/)** reviews pull requests on GitHub, GitLab, Azure DevOps and Bitbucket, and also runs in the IDE and from a CLI. Parallel agents explore a sandboxed clone of the repository, with the findings of 50-plus linters and scanners as hints (the vendor's count, as stated on its site in November 2026). It posts summaries, inline comments, fixes and generated tests, learns from replies, and can block a merge on natural-language pre-merge checks.
- **[Claude Code Review](https://code.claude.com/docs/en/code-review)**: several agents read a GitHub pull request and the code around it, a verification pass filters their candidates, and what survives is posted by severity: important, nit, or pre-existing. It targets correctness bugs only, never runs the code, and never approves or blocks. Its review rules are read from the protected base branch, so a pull request cannot rewrite them.

Neither documents model checking or a dedicated concurrency analysis. Both use races as examples of what they flag, and both decide by a model's reading. CodeRabbit publishes customer acceptance rates; Claude Code Review warns that a clean review is no proof of correct code. (Both were compared from their documentation, 2026-11-13, not from runs.)

AI review and deixon check different things. AI review judges what human reviewers judge: standards, coverage, blast radius (how much a change can affect) and suspicious patterns. It does this at machine speed. It judges the change and does not enumerate schedules. Reading a diff does not show whether a freed slot reaches the longest waiter under every schedule. Deixon enumerates schedules within a bound. A team can run an AI reviewer on every pull request and deixon-style checking within a stated bound for the properties that reading cannot settle. Part 9's Log4j story is an example. A review agent might flag the escaping stream, and the model shows which interleavings break.

The two layers also meet in the middle. When a reviewer writes "this races with logout", that sentence is a claim about interleavings. It is exactly what deixon's confirm path settles: model the slice, check it, confirm the trace against the code. And they guard against the same thing: Claude Code Review reads its rules only from the base branch, for the same reason deixon's bot-team mode will not count answers the dev bot could have written. What judges a change must not be editable by the change. Deixon's own change review now holds to that (RV1, borrowed from Claude Code Review's protected-branch rule): it reads the head's code but the base's decisions — answers, policy, screen records, scenarios, questions, deployment answers, driver files — and the head's edits to that state surface as `decision_changes`, each applying only once a person accepts it.

## LLM-as-judge: the model as the referee

[LLM-as-judge](https://arxiv.org/abs/2306.05685) names the practice of asking a language model to score or compare outputs in place of a person. For example, a model reads two candidate patches and says which is better. The paper that named it (Zheng et al., 2023) measured both agreement and bias. Judges such as GPT-4 reached over 80% agreement with human preferences — about the agreement humans reach with each other — and the same study lists biases: position, verbosity, self-enhancement, and limited reasoning ability. In a code loop the judge is often the only referee: a model reads a diff or compares two candidate patches, and its vote decides. The AI code review section above covers products that apply the same idea.

The premise is the same: a machine has to check what a person cannot read in time. The referee differs. A judge model gives a *reading*. It can point at a suspicious line, rank candidates, or screen a list. It has no state space to exhaust, returns no counterexample trace, and does not check that a trace fits the code. Deixon's verdict has three parts: a model checker that exhausts a named bound and returns a trace, a static confirmation that the trace fits the real source, and gates that refuse a clean result nobody demonstrated ([part 16]({{ site.baseurl }}{% post_url 2026-11-30-verification-gates %})). The checker can be wrong about the model, because a property that cannot fail proves nothing. The falsification controls exist for that reason. A judge model has no equivalent signal.

What LLM-as-judge does not include:

- **State enumeration.** A judge gives an opinion about a pattern. A model checker enumerates interleavings. A reviewer who writes "this races with logout" makes a claim that deixon's confirm path checks against the code ([part 2]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %})). A judge can only give its reading of whether the claim is right.
- **Scope and a bound.** A judge's verdict names no bound and no slice. A deixon verdict says what was modeled, what was confirmed, and what was left out ([part 16]({{ site.baseurl }}{% post_url 2026-11-30-verification-gates %})). A model's vote carries no such record.
- **The authors' own model in the loop.** Self-enhancement bias — a model rating its own family's outputs higher — is on the paper's list. Deixon's rule is that a model's output can only propose and never decide. An agent cannot choose the judge: the person is asked once, by elicitation only, and the default is no ([part 19]({{ site.baseurl }}{% post_url 2026-11-30-judge-backends %})).
- **A durable artifact.** A vote produces a score. Deixon's accepted properties become goldens — properties that held when checked, saved so later changes can be re-checked against them (tested; no real-world use reported yet).

Deixon does use a model judge — [part 19]({{ site.baseurl }}{% post_url 2026-11-30-judge-backends %}) is where it lives — and the difference lies in how. The judge is optional and off by default. The person's explicit yes turns on a fixed, versioned prompt with a JSON schema, a calibration table that is mostly refutations, and a recorded response per call. A judge call can rank, screen, or ask. It cannot confirm, refute, or drop a finding. Checkers and the person keep those actions. So the difference is not models versus no models. It is whether a model's output can become a verdict. In the plain LLM-as-judge setup it does. In deixon it cannot, and a checker or a person must give the verdict.

## Intent Lab: TLA+ in a system-building fleet

[Intent Lab](https://intentlab.ai/) ([Yangqing Jia's](https://intentlab.ai/) team) describes an autonomous "fleet" that turns rough human intent into production systems. Per its site, it uses TLA+ for infrastructure such as its Agent FS filesystem. It reports checking millions of states, and it works to keep the TLA+-to-Rust/C conversion from weakening end-to-end correctness.

Intent Lab and deixon both use TLA+ as the verification method for parts that must not break. They differ in product shape. Intent Lab uses TLA+ inside a fleet that builds systems. Deixon is the verification half on its own (interview to spec to guard), and it can run on systems that deixon did not build. The checker is the same. The role differs.

## &Truth: universal verification

[&Truth](https://andtruth.com/) describes a "universal verification machine" that reads code in any language and mathematically proves it safe, secure and correct, with independently checkable proofs. (It describes itself as pre-release. Who takes part is stated on its site as of November 2026 — see the link above.)

Compared with that stated goal, deixon has a narrower scope. It does not cover any language (Python, Java, Go and Node). It does not cover any property (temporal and structural only). It does not prove (it checks within a bound). A person stays in the loop. Within that scope it returns results today: real races demonstrated, and the guard mechanism demonstrated on constructed regressions.

## Axiom Math: proofs in Lean

[Axiom Math](https://menlovc.com/perspective/ai-will-write-all-the-code-mathematics-will-prove-it-works/) (Palo Alto; the founding date given by the venture firm that backs it is March 2025) builds AxiomProver and the AXLE API. That date is the investor's, not Axiom's own page. They generate machine-checkable Lean proofs that software performs as specified. This is the vericoding approach applied with Lean.

In November 2026 it announced the formalization of the 7,654-page Stacks Project: roughly 16 million lines of checked Lean. Axiom describes this as the largest integrated body of formalized mathematics. A metadata analysis by AI Proved What? ([summary](https://www.techtimes.co.uk/axiom-math-stacks-project-lean-library-review-1809778)) counts ~97% of its formalised tags in the AI-written StacksFrontier tier as still awaiting human review (that analysis's figure, as summarised in November 2026; tiers [Axiom's own site](https://stacks.axiommath.ai/) labels the same way).

The relation to deixon is the same as with vericoding, on the same two axes: functional versus temporal and structural properties, and synthesis versus checking. A proof says a sort sorts for every input. A model check says whether any schedule within the stated bound loses the wake-up.

(Note: axiom.ai, a browser-automation product, is an unrelated company with a similar name. This section is about Axiom Math.)

## Harness²: improve the agent

[Google's Harness²](https://github.com/google-research/harness2) (October 2026, Apache 2.0, [paper](https://arxiv.org/abs/2610.14224)) freezes the model weights and rewrites the harness instead — prompts, guardrails, memory, skills, tools, subagents — per task, in a Propose–Probe–Compose loop that keeps what scores. The paper reports gains of +11.8 points on the LAB legal benchmark and +11.5 on WorkBuddy-Bench. The loop shape is kin to deixon's propose→confirm→record, and its middleware — a plugin that "enforces a behavior rather than instructs it" ([Appendix D](https://arxiv.org/html/2610.14224v1)) — echoes deixon's mechanism-over-prompting.

The two differ in what they judge by. Harness² judges by task performance and rewrites its own guardrails. Deixon judges by checker verdicts and holds its bar fixed. They can be combined: Harness² optimizes the agent, and deixon verifies the work.

## Petra: guardrails over MCP

[Petra](https://www.petracode.co.uk/) offers verified code generation plus "solver proofs and state-space guardrails". It delivers them through an MCP server (a standard way for AI tools to call external services) into Claude, Cursor, Copilot and autonomous agents. Deixon also ships MCP tools. Petra focuses on agent containment and reliability for mission-critical systems. Its published work includes a deductive verification of an agentic framework, PocketFlow, in Dafny, which Petra describes as the first. Petra guards the *agents*. Deixon checks the *code*: temporal and structural properties of the software being built, whatever built it.

## Amazon Bedrock Automated Reasoning: policy checks

Amazon Bedrock's [Automated Reasoning checks](https://aws.amazon.com/about-aws/whats-new/2026/06/amazon-bedrock-guardrails-sydney/) (GA since August 2025, from the AWS Automated Reasoning Group) compile natural-language policies into formal logic. They check model outputs against that logic with [SMT]({{ site.baseurl }}/#glossary) solvers (programs that decide whether a set of logical constraints can all hold at once; for example, "x > 5 and x < 3" cannot). The LLM proposes and the solver judges. AWS states up to 99% accuracy on grounded content (its own figure). The method is the neurosymbolic pattern this series uses. The target differs: output and policy compliance rather than code properties.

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
| &Truth (deductive, pre-release) | any property (stated goal) | any code | checkable proofs |
| Petra (neurosymbolic) | agent + code reliability | agent workflows | guarded agents |
| Bedrock AR (neurosymbolic) | output/policy compliance | NL policies | valid/invalid |
| **deixon (model checking + neurosymbolic loop)** | bugs about thread order, and about the shape of the data | prose requirements *or* existing code | bugs confirmed against the real code, plus saved checks that fire when a later change breaks them |

The last row describes deixon. It starts from plain prose or from existing code. It confirms findings statically against the real code, without running it. It then guards later changes to what it modeled. The neighbors above do other things that deixon does not, such as proving functions correct or reviewing pull requests. In the sources above, none of them combines these three steps. By line of descent: the deductive entries prove functions, and the model-checking entries exhaust behaviors within stated bounds. The neurosymbolic entries (Imandra, Petra, Bedrock, Harness² and deixon) all pair a proposer with a judge.

## Where deixon stands

The checker-judged loop is not new. Specula, Imandra, vericoding, Harness², Bedrock's automated reasoning, and the LLM-to-spec neighbors above all put a model on the proposing side and a symbolic system on the judging side; the map's last row does not claim to have invented that shape, and this series does not claim to be first to pair an LLM with a checker. Deixon adds three things around the verdict:

- **Confirmation.** A counterexample is a hypothesis until it is confirmed statically against the real source, step by step, without running the code. A model-level finding is not a bug ([part 2]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %})).
- **Refusal gates.** Falsification controls (a seeded mutant must trip the check, a clean control must pass), an English claim over every property, a reason written beside every opt-out, a revisit gate when the code moves under a model, and a clean refused over writers the model never saw ([part 16]({{ site.baseurl }}{% post_url 2026-11-30-verification-gates %})). They refuse to proceed rather than warn, and each leaves one legal way through. There is no merge gate: the guard hook is advisory, and a review refuses when an approved property newly confirms a defect.
- **Evaluation discipline.** Pre-registered runs, blinded testers, frozen verdicts, and independent adjudication, with the grade stated per claim and the evidence linked beside the example ([part 21]({{ site.baseurl }}{% post_url 2026-11-20-evidence-overview %})). Nothing here is called *proven*: the checkers exhaust a stated bound, and the bound is named.

In short, deixon is a checker-judged loop with the confirmation, the refusing gates and the evaluation record attached.

Next: [part 6]({{ site.baseurl }}{% post_url 2026-11-18-specula-deep-dive %}) opens three deep comparisons with three of these neighbors, then worked examples from part 9.

*Series note (2026-12-02): "not any language (Python, Java, Go and Node)" above predates Lean: the engine now reads Lean too (text-weak, graded weak — proposes only, never confirms), so the count is five.*

*Series note (2026-12-15): "blocking gates" above now reads "reviews that refuse when an approved property newly confirms a defect", and "real regressions blocked" now reads "real regressions guarded" — there is no merge gate: the guard hook is advisory, and a review refuses when an approved property newly confirms a defect without blocking a push or a landing.*

{% include series.html %}

*Evidence note (2026-11-23): the run records this post cites are kept privately; ask the author for access.*

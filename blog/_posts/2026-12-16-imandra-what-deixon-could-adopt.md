---
title: "Imandra or deixon: when to ask a semantic question, and when to gate a change"
description: "Where each tool shines: Imandra for open-ended semantic questions over IML models, deixon for falsifiable verdicts on a change — with a capability-by-capability map of which job fits which tool, and a narrow reading of the CodeLogician paper's 41-47 point claim from its own text."
layout: post
series: deixon
part: 38
date: 2026-12-16
---

*Part 38 of 40 in a series on deixon. [Part 5]({{ site.baseurl }}{% post_url 2026-11-16-landscape %}) placed Imandra on the landscape and [part 7]({{ site.baseurl }}{% post_url 2026-11-19-imandra-deep-dive %}) drew the fork. This post makes the fork usable: which questions belong to Imandra, which belong to deixon, and why — drawn capability by capability from a 16 December 2026 research report, including where Imandra's machinery does not map onto a change-decision at all.*

*Needs: [part 5]({{ site.baseurl }}{% post_url 2026-11-16-landscape %}) (the landscape) and [part 7]({{ site.baseurl }}{% post_url 2026-11-19-imandra-deep-dive %}) (the deep comparison).*

## Where each shines

The two tools answer different questions, and both answers are useful:

- **Imandra shines where the question is semantic and open-ended:** how large is this state space, where exactly is the decision boundary, do these two regions overlap, what input reaches this branch? Its models are built to be asked such questions exhaustively, including unbounded proofs where the IML model fits. If you are trying to *understand* logic you did not write, that is the strength to reach for.
- **Deixon shines where the question is a decision about a change:** does this property still hold, did this diff break behaviour someone relies on, and can that verdict be shown to be falsifiable against the real code? Its output is a property verdict with a confirmation, pinned so it keeps holding — not an answer about the code in general.

Neither answer substitutes for the other: understanding first, then a tripwire across the change, is the sequence this series argues for. The rest of this post works through that fork capability by capability — including where Imandra's machinery does not map onto a change-decision at all.

## What Imandra, ImandraX and CodeLogician are

[Imandra](https://www.imandra.ai/) sells automated reasoning for software. Its engine, **ImandraX**, verifies programs written in IML, which the vendor describes as "a pure subset of OCaml". A verification goal is a boolean IML function that is either proved ("true for all possible inputs") or refuted with a concrete counterexample; bounded and unbounded verification are said to be integrated ([ImandraX introduction](https://docs.imandra.ai/universe/code_logician/about-imandrax/), as of 2026-12-16).

**Region decomposition** is the mechanism the paper leans on. The directive `[@@decomp top ()]` partitions a function's input domain into disjoint symbolic regions, each with constraints, an invariant and sample points ([region decomposition docs](https://docs.imandra.ai/imandrax/decomp/)). Regions can be enumerated or merged; options include `~assuming` (a side condition) and `~basis` (do not unfold named functions).

**CodeLogician** is a LangGraph agent that combines LLMs, ImandraX, static analysers and vector databases. Its documented loop: Python source is translated to IML (structure and control flow extracted, refactored to a pure functional style with loops as recursion, assumptions made explicit), refined to an executable model, then analysed. Interfaces are a CLI, an agent mode, a server, MCP, a VS Code extension and LangGraph RemoteGraph ([paper](https://arxiv.org/abs/2601.11840) §2 and §5; [introduction](https://docs.imandra.ai/universe/code_logician/introduction/); [PyPI](https://pypi.org/project/codelogician/)). The worked examples are Python; the docs mention Java only in passing, and the report found no supported-language list (unverified beyond Python).

Imandra also lists adjacent products: SpecLogician (specifications), Imandra Markets and Connectivity (venue and FIX-protocol assurance), Imandra Grounds ("zero-trust AI coding", private preview), SysML v2 verification, and Imandra Autopilot ("coming soon") ([imandra.ai](https://www.imandra.ai/), [financial-services](https://www.imandra.ai/financial-services), [sysml](https://www.imandra.ai/sysml)). Those pages also describe deployment in financial markets and safety-critical systems; like most vendor pages, they do not specify scope or dates, and this post does not rely on them either way.

One further capability to note precisely: Imandra describes its proof evidence as independently checkable. The pages this report read do not describe a separate proof-checker or a proof format outside ImandraX itself, so on the public record that claim rests on Imandra's own tooling.

## The paper's claim, and its caveats

The paper — [Imandra CodeLogician: Neuro-Symbolic Reasoning for Precise Analysis of Software Logic](https://arxiv.org/abs/2601.11840), arXiv:2601.11840 (v1 17 Jan 2026, v2 6 Feb 2026) — is authored entirely at Imandra Inc. Its headline: formal augmentation closes a **41–47 percentage-point gap** in reasoning accuracy between LLM-only reasoning and LLM + CodeLogician.

How to read that number, stated narrowly from the paper itself:

- **What the ground truth is.** §7.2.1 defines the state-space ground truth as "the exact region count produced by CodeLogician's decomposition analysis", and the abstract describes ground truth as "defined via formal modeling and automated decomposition". The augmented arm is that same decomposition, so on this metric it agrees with the ground truth by construction. The 41–47-point gap therefore measures how much better an LLM-plus-ImandraX answers counting-style questions about these models than an LLM guessing alone — a real and expected effect, since exhaustive enumeration is exactly what solvers are for. It does not measure defect-finding on production code, and the paper does not claim it does.
- **Who authored the benchmark.** All listed authors are at Imandra Inc. (abstract page), and the benchmark models are Imandra's own. That is normal for a systems paper; it does mean the headline comparison has had no independent replication yet.
- **Task type.** Fifty state-machine models, each with three questions (state-space estimation, conditional analysis, property verification), across domains including BGP routing, NPC pathfinding, a warehouse controller, an options market maker, a nuclear-reactor safety system and a TLS handshake (§7.1). Counting paths and regions in models of this size is where unaided LLMs are expected to be weak, so the direction of the result is not in doubt; its transfer to defect-finding in large codebases is a separate question the paper does not test.
- **LLM judges.** Seven metrics — state-space estimation accuracy, outcome precision, direction accuracy, coverage completeness, control-flow understanding, edge-case detection and decision-boundary clarity — are scored by LLM judges (§7.2, §7.3.2). The paper says it plans deterministic complements, which would strengthen exactly this part.

The abstract's opening sentence — LLMs "fundamentally lack the ability to perform precise, exhaustive mathematical reasoning about program behavior" — is verbatim in the paper; the word "prerequisite" does not appear in it. The argument the paper actually makes is the narrower one below.

What the paper does support is the neurosymbolic argument: **LLMs are unreliable at exhaustive enumeration, so delegate that enumeration to a solver.** It says nothing about the quality of CodeLogician's code-to-IML translation, which is the hard part for any tool in this family.

## Capability map

Legend for "deixon today": **S** supported (deixon does this today), **P** partial (deixon does part of it), **N** not supported (deixon does not do this). The verdict column says which tool the capability belongs to: **Imandra** (reach for Imandra's semantic machinery), **deixon** (a change-decision deixon can already leave, or could in its own way), or **neither as posed** (the capability as stated is an oracle answer, not a decision — reframed as a property it may belong to deixon). This is a statement about fit to the question, not a ranking of the tools.

| Capability | Imandra mechanism | deixon today | How deixon could do it in its own way | Verdict |
|---|---|---|---|---|
| Decision boundaries / symbolic-execution-like questions ("which inputs reach this branch?") | Region decomposition of an IML function: constraints, invariants, sample points per region | N | Alloy or Apalache over a *branch-condition slice*: enumerate satisfiable branch combinations with `run`/`instance`, report each as an input class; confirmation maps each region to the real condition lines statically. Output ends in a property verdict | Neither as posed — as a property (coverage, overlap, unreachable branch) it belongs to deixon; as an open region report, to Imandra |
| State-space exploration beyond model checking | Unbounded proofs by induction in ImandraX, integrated with bounded checking; also state-space *counting* via regions | P (TLC bounded; Apalache symbolic bounded) | Add an inductive-invariant mode via Apalache `Inv` checking; report "inductive" vs "bounded hold" as separate grades | deixon for the inductive/bounded label; region counting itself belongs to Imandra |
| Contract / pre- and postcondition inference | LLM proposes goals; ImandraX proves or refutes | P (claims are hints to test; no postcondition inference) | Propose contracts from code, check with TLC/Alloy, confirm counterexamples statically, offer survivors to the person for the golden store | deixon (fits the golden-store flow; proof/refutation of a stated goal belongs to ImandraX) |
| Counterexample generation and minimisation | Concrete counterexample from `verify`; `instance` for witnesses; minimisation not documented | S generation; minimisation P | Re-run the checker with tightened bounds until the violation vanishes; report the minimal config | Both — ImandraX counterexamples for a stated goal; deixon's would be confirmed against code and minimised |
| Code-as-written semantic Q&A ("what does this function return when x > 5?") | LLM translates to IML; ImandraX decomposes or evaluates; LLM answers | N | The same branch model could answer, but the answer is an oracle output with no gate, no falsification, no record | Imandra — open-ended Q&A is its home ground; in deixon at most a read-only helper feeding property proposals |
| Regression / tripwire enforcement | Verification goals re-run on change; a "governance" framing; Imandra Grounds (private preview; details unverified) | Supported, tested only (no real-world use reported yet): a golden store of saved properties, an advisory hook that warns, and a review that refuses | Harden: a CI-gated mode (currently advisory), properties proposed from contract inference | Both, differently: Imandra re-runs verification goals; deixon's version refuses a review when a pinned property breaks — deixon's core needs evidence, not features |
| Version-to-version equivalence | Equivalence of two IML functions as a verification goal (company-reported) | P (`review_diff` re-checks both sides, reports restores/breaks; not equivalence) | TLC refinement or Alloy subset check between old and new slice; report "behaviour-preserving within bounds" or the first differing trace | Both — ImandraX equivalence as a goal; deixon's `review_diff` extension reports within-bounds equivalence or the first differing trace |
| Requirements-to-formal-model | SpecLogician and an agentic spec flow (company-reported; not independently confirmed in the pages read) | Supported (prose → Alloy/TLA+ with questions only a person answers; shown on real runs in worked examples) | Keep; the differentiator is gaps and contradictions going to a person, fresh readers refereed by Alloy | Both — SpecLogician on the Imandra side; deixon today, with gaps and contradictions going to a person |
| Interface / assumption checks | Explicit opaque functions, axioms, assumptions, approximation functions; `~assuming` | P (deployment model, interface-stability checks, `@carried-from`, unmodelled-writer refusal) | Make assumptions first-class `@assume` with source anchors, checked against in-tree callees, flagged when a diff touches them | Both — Imandra's explicit assumptions; deixon's `@assume` would flag drift when a diff touches them |
| Large-codebase scale | Server mode with a project metamodel, dependency-ordered formalisation, minimal re-formalisation (paper §6; the paper's scale evidence is not independently confirmed) | P (census, ranking, depth budget of about 3 slices; whole tree screened, little modelled) | Incremental re-checks keyed on slice digests, parallel checker runs; keep slice-first | Imandra for whole-program modelling at scale; deixon incrementally, slice-first, without chasing whole-program modelling |
| Whole-program functional proofs | Theorem proving over IML | N | Out of the TLA+/Alloy envelope; a Lean path exists for packages but only as requirements input and person-exported facts | Imandra |
| Test generation from regions | Region sample points → pytest tests (Python only; docs say TODO) | P (`model_derived_tests` writes outlines marked NOT EXECUTED) | Keep as outlines tied to confirmed findings and goldens | Imandra for region-sample tests; deixon keeps outlines tied to confirmed findings and goldens — neither is a verdict |
| Domain applications (FIX protocols, SysML v2, exchange rules) | Specialised products (company-reported) | N | Not aligned with a general code-guard tool | Imandra (specialised domains are its own products) |

## Where the fork actually bites

Deixon's output is a *decision about a change*: a falsifiable property, a statically confirmed trace, and a person's approval. An oracle — "tell me about this code" — loses all three, which is exactly why Imandra is the right tool for oracle questions and Deixon is not. Six places where choosing wrong costs you:

- **Open-ended Q&A about code belongs to Imandra.** If the answer comes from an LLM-built model, nothing confirms the model matches the code. The report found no equivalent to deixon's confirmation step in the Imandra pages it read (unverified), so borrowing the capability without that step would lose the verdict; asking ImandraX is the honest form of the question.
- **Exhaustiveness claims belong to whichever tool modelled the whole function.** Region counts and "complete coverage" language need a faithful whole-function model. Deixon's rule — a bounded hold is never presented as exhaustive, and a verdict is at most "statically confirmed" — rules out "complete" claims on its side; that is a strength for change-decisions and a limit for semantic questions, and it means Deixon cannot compete on Imandra's benchmark.
- **A count nobody has to act on is an Imandra answer, not a Deixon verdict.** Convert it to a property (coverage, overlap, unreachable branch) or leave it to the tool built for counting.
- **Broad program verification belongs to Imandra's envelope.** Proof-style claims (every input, any size) need a different logic and trust base than TLC/Alloy slices.
- **An unchecked LLM translation must never become a verdict — in either tool.** If a code-to-model step is added anywhere, its facts must be tagged `@code` and confirmed like the existing skeletons. The report notes deixon's ~3% mechanical-extraction rate shows how little can be trusted without that step.
- **No unscoped claims, in either direction.** The claim registry forbids "finds/catches" unless a run on real code has shown it. Unscoped completeness or deployment language would break that — for any vendor including ourselves.

## What deixon could still take from this

The report's recommendations, in its order, each stated as a plan — none is done. Read them as "where a Deixon change-decision could borrow Imandra's machinery," not as a verdict on Imandra:

1. **Equivalence-as-review.** Add a TLC refinement or Alloy subset check between base and head slice models, wired into `review_diff` as an `equivalent / diverges (trace)` line, confirmed statically in both versions. Bounded; report the bound.
2. **Contract inference into the golden store.** Have the agent propose pre/postconditions and guard contracts as properties; the checker falsifies them; survivors go to the person; accepted ones join the golden store.
3. **Inductive vs bounded label.** Label every "the property held" result by how it held: *inductive* (shown to hold for every size, by a proof step that covers all cases) versus *bounded hold* (held only within the small checked range), using Apalache's inductive check where annotations exist.
4. **Counterexample minimisation.** Automatically reduce the bound for each confirmed finding; a shorter trace improves the person's review and the test outlines.
5. **Audited assumptions.** Add `@assume` with source anchors, checked against in-tree callees and flagged when a diff touches them — deixon's analogue of Imandra's opaque functions, with the drift rule on top.
6. **Branch-coverage and overlap properties.** A narrow decision-boundary feature using Alloy `run`/`check`, reported as property verdicts, never as open-ended region reports.
7. **Evidence before features.** The change guard (claim C-CODE-3 in the registry) is tested only (no real-world use reported yet). One run on a real repository someone else wrote — a change that re-breaks a saved property, caught by the refusing review — would be worth more, in the report's assessment, than any item above.

Open questions the report leaves: does CodeLogician check that its IML model matches the source (if it does not, deixon's confirmation step is a differentiator; if it does, the differentiator shrinks)? What is the real Python and Java coverage of the code-to-IML translation? Is the 41–47 point claim backed by an augmented-arm table independent of the ground-truth generator? How does Imandra Grounds work, and does it block merges? Could deixon expose a reasoner-agnostic property interface so ImandraX could act as a second judge beside TLC and Alloy — depending on the unknown licence and key requirements?

*Series note (2026-12-22): this post was revised for tone, precision, and framing after owner review. The "Where each shines" section now opens the post; the paper discussion is restated narrowly from the paper's own text (§7.2.1 ground-truth definition and the abstract, both verified verbatim), and company-reported capabilities are labelled as such without the earlier "vendor claim" framing. The title, description, table verdicts, and closing sections were then reframed from "what Deixon could adopt" to the reader's question — when to use Imandra and when to use Deixon — since educating the reader about tool choice is this post's purpose. The underlying capability facts did not change.*

## Sources

The report this post is built on is a private research note of 2026-12-16; its public sources are these:

- Paper abstract (v2): https://arxiv.org/abs/2601.11840v2
- Paper HTML body: https://arxiv.org/html/2601.11840v2
- Paper PDF: https://arxiv.org/pdf/2601.11840 and https://arxiv.org/pdf/2601.11840v2
- AlphaXiv mirror: https://www.alphaxiv.org/abs/2601.11840
- CodeLogician introduction: https://docs.imandra.ai/universe/code_logician/introduction/
- ImandraX introduction: https://docs.imandra.ai/universe/code_logician/about-imandrax/
- Region decomposition: https://docs.imandra.ai/imandrax/decomp/
- PyPI (codelogician): https://pypi.org/project/codelogician/
- Imandra: https://www.imandra.ai/
- Imandra financial services: https://www.imandra.ai/financial-services
- Imandra SysML v2: https://www.imandra.ai/sysml
- Imandra government: https://www.imandra.ai/government

{% include series.html %}

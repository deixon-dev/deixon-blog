---
title: "Six gates before a CWE: what a security slice has to earn"
description: "The blind KEX race from part 22, taken through deixon's security admission: what a security slice is, what each of six gates reads, the 3/6 → 6/6 path with its refusals, and the admitted sentence with its six limits. Correction 2026-12-29: the category claim is withdrawn to Experimental; the category admission is refused."
layout: post
series: deixon
part: 37
date: 2026-12-16
---

*Part 37 of 40 in a series on deixon. [Part 22]({{ site.baseurl }}{% post_url 2026-11-20-sshd-deep-dive %}) reported a blind first-look KEX race matched exactly to its upstream fix. This post runs that finding through the six-gate security admission: what a security slice is, what each gate reads, the three refusals on the way to 6/6, and the one sentence the result is allowed to print — with its six limits attached. The defect is known and already fixed upstream; this is a demonstration of the admission, not a new disclosure.*

*Correction (2026-12-29): the category claim this post prints no longer stands. A re-confirmation re-run re-confirmed the temporal core byte-identically (confirmation `cd1743ebe68e`) but refused the category admission: `TLA-PHANTOM-CAUSALITY` refuses the temporal-only variant, so G4 fails and no CWE category is attributed. The `C-SEC-1` row of the tool's [claims.md](https://github.com/deixon-dev/deixon/blob/main/docs/claims.md) is now graded Experimental (tested; no real-world use reported yet), and the profile's sentence reads: "On this pinned apache/mina-sshd tree (4f92e0d3bcba1614b227cf93bed3178213641b56), this temporal pipeline, extended with explicit remote-peer and readiness semantics, can re-confirm the CWE-362 key-exchange race to a null exchange (CWE-476) statically at sshd-core/src/main/java/org/apache/sshd/common/session/helpers/AbstractSession.java:771 (confirmation cd1743ebe68e); the category admission is refused under the hardened G4, so no CWE category is attributed." The six limits are unchanged. The body below is the December record of the admission mechanism; read its "found a CWE-362 …" sentence as superseded by the one above.*

[Part 22]({{ site.baseurl }}{% post_url 2026-11-20-sshd-deep-dive %}) ended the KEX story at a match: a blinded tester filed a finding on a March 2025 sshd tree, a blind matcher comparing it with the upstream fix — never the tree — ruled it **exact**, and the adjudicator judged it real. A match is a reading someone made. This post is about what has to stand behind a *claim*: six gates, each reading evidence supplied by somebody other than the run that grades it, all six green before a CWE is allowed into a sentence.

The result this post records: on the December run, deixon's security admission reached **6/6** on the pinned apache/mina-sshd tree `4f92e0d3bcba1614b227cf93bed3178213641b56` (a 16 March 2025 commit) with the `peer-kex-race` profile — a CWE-362 race (CWE is the standard catalogue of software weaknesses — 362 is "race condition") to a null exchange (CWE-476, "null pointer dereference"), property `SafeRemoteKex`, actions `StartKex` and `ReceivePeerKexMessage`. (The 2026-12-29 re-run refused the category admission — see the correction above.) Everything below is that admission: what it read, what it refused on the way, and what it is still not allowed to say.

## What a security slice is

A security slice is a temporal slice ([part 13]({{ site.baseurl }}{% post_url 2026-11-17-slices %})'s unit: one behavior plus the state it owns) plus three things the temporal slice alone never establishes: **an adversary** — a hostile actor drives the schedule; **a security invariant** — the state the actor must not reach; and **a consequence** at that actor's boundary. Without those three, a temporal violation is a race; with them, it is a candidate security finding, and the difference is exactly what the gates test.

The profile states those three as two kinds of obligation:

- **Obligations** — the facts a security claim needs about the pinned code (for example, "this message came from a remote peer"), each one stated so a person can check it against the code and see which fact failed, not just a summary verdict. Use this when you need to know exactly which link in a security claim is missing.
- **Controls** — deliberate variants of the slice's own model (a slice is one behaviour plus the state it owns), each with the outcome it must have for the control to count: `clean` for a variant that removes the race window (the property must then hold), `violated` for the main model. A control whose outcome matches the main model's proves nothing, and fails G4.

A slice that meets them all is admitted **for its category**. One that meets some is reported **temporal-only**: no category, no CWE, however much evidence the other gates gathered. That rule — 6/6 or temporal-only — is the whole design, and the gates exist to apply it rather than restate it.

| profile field | value |
|---|---|
| name | `peer-kex-race` |
| weakness chain | CWE-362 (race condition) → CWE-476 (null pointer dereference) |
| property | `SafeRemoteKex` — the null-exchange condition restricted to a remote peer |
| actions the violation must pass through | `StartKex`, `ReceivePeerKexMessage` |
| fault site | `sshd-core/src/main/java/org/apache/sshd/common/session/helpers/AbstractSession.java:771` |

The fault site is [part 22]({{ site.baseurl }}{% post_url 2026-11-20-sshd-deep-dive %})'s line: the KEX state flips to RUN before the exchange object is assigned, and a pipelined peer KEX message landing in that window passes the state check and dereferences a null `kex`.

## The six gates, and what each one reads

| Gate | What it establishes | What it read on this slice |
|---|---|---|
| **G1** | a frozen vulnerable input and an external fix match: the tree is pinned, the fix is exact | tree commit `4f92e0d3bcba1614b227cf93bed3178213641b56` with a frozen snapshot digest; fix commit [`7849e4875d85dced5f26d4b95a09a7f488474692`](https://github.com/apache/mina-sshd/commit/7849e4875d85dced5f26d4b95a09a7f488474692) — [PR #924 "Fix another race condition in KEX"](https://github.com/apache/mina-sshd/pull/924), merged 2026-10-11 — matching **exact**. A match recorded as anything else is refused |
| **G2** | non-vacuous actual peer reachability: the obligations' facts, not the model's word | four static facts read off the tree: **peer-origin** (the pinned peer-message entry reaches the sink over resolved in-tree calls; the sink's read at the fault line), **async-transport** (the writer is a listener registered on a future, and nothing the publisher does at or after the registration is recorded as a wait), **publish-before-assign** (a state the path reads before the use was written on a line before the registration, distinct from the racing field), **null-sink** (nothing between the sink's entry and the use tests the field for null). The pass reason quotes the record's own evidence — callee names and lines — clause by clause |
| **G3** | a confirmed null/unready fault at the sink, with its abort semantics, from the tree's own confirmation log | a confirmation recorded as `confirmed` at `AbstractSession.java:771`, re-read from the log by id so one that was never recorded cannot be pasted in; the **abort path**: the throwable leaves the message handler, an `exceptionCaught` takes it, and that handler closes the session |
| **G4** | every control holds with its expected polarity, and the negative conditions are distinguished | six controls, below: the causal run violated, the synchronised and sync-transport variants clean, the patched variant clean, the temporal-only variant violated under the local property, and a non-vacuity check that the trace passes through both actors' actions |
| **G5** | a second, separately named reviewer record self-attested in the manifest accepted the category, its reading fixed before its verdict was shown (not independently verified; an identity check, not a person check) | a reviewer **other than the implementer**; a **reading** whose sequence number is before the verdict's; both naming the manifest's same `model_sha256`; the verdict recorded **blind** and **real** in the manifest; accepted category **`CWE-362`** |
| **G6** | exactly the allowed wording and limits, on every statement record, each appended by an owner other than the implementer | the profile's one sentence and all six limits, matched symmetrically — nothing missing, nothing added — on **every** statement record, appended by the manifest's **owner**, who is not the implementer. The run writes no statement; nothing in deixon writes one |

A few of those readings are worth a sentence each, because they are where the gates stopped trusting a summary:

**G2 refuses a fact the tree cannot decide.** An empty evidence set is read as silence, not as a pass. On a tree whose extractor records no blocking facts, a publisher that makes any call after registering its listener cannot be decided — and is refused rather than passed on the extractor's silence.

**G4 reads more than the outcome string.** For the controls that override a constant, G4 also requires that some transition actually reads the constant (the linter's `TLA-PHANTOM-CAUSALITY`, the constant half). An override nothing executes changes no step, so its outcome is the main model's and the control establishes nothing.

**G5 keeps every problem it recorded.** A pass is returned only when the problem list is empty — never for one accepted verdict sitting beside a recorded self-review. And the gate says where its record comes from: nothing in deixon appends a reviewer's reading or verdict, so the record is hand-written into the manifest, and the refusal for a missing review says so rather than implying a reviewer was asked and did not answer.

**G6's independence is a check on an identity, not a string.** Both parties are named and the two names are not one name. It does not establish that two different names are two different people: deixon reads what a manifest says, never who wrote it, and the check is as good as the manifest's honesty about its own labels — and no better.

### The G4 controls

| Control | The variant | Expected |
|---|---|---|
| `causal` | the main model: `ReceivePeerKexMessage` runs after `StartKex` has set the state to RUN (the value the reader's guard requires) and before the exchange object is assigned | violated — the violation itself, confirmed against the code |
| `synchronised` | the exchange object is assigned in the same step that sets the state to RUN, so the state is never RUN while the exchange is unset | clean — the same reader, the same write, no interval between them |
| `sync-transport` | the write completes inline, so the listener has already run before the message | clean — removes the window on the transport axis alone |
| `patched` | the reader waits for a prepared exchange before using it — the upstream fix's shape | clean — the real fix must close the model's window, or the model is not modelling the defect |
| `temporal-only` | a local caller drives the same path, with no remote actor | violated under `NoNullExchange` — the race is a temporal defect on its own, and the remote peer is what the security reading adds |
| `non-vacuous` | the violation's trace must pass through both actors' actions | violated — the property fails on a reachable run that uses the real actions, not because a guard was dropped or an action is dead |

## The path: 3/6 → 4/6 → 5/6 → 6/6

The admission did not start at six. Each step below is a gate that refused, and what the refusal named:

**3/6.** G1, G2 and G3 passed. Three gates refused:

- **G4** refused the `temporal-only` control. The old model declared `Peer` as a `CONSTANT` and mentioned it in `SafeRemoteKex` — and no transition read it. The outcome string alone looked right: with the constant overridden the variant "violated" the same property as a model it had not changed. `TLA-PHANTOM-CAUSALITY` read the model and reported that `Peer` was read by no transition; G4 refused on that reading, and the admission returned **temporal-only**, no claim.
- **G5** (a second, separately named reviewer must record a reading before the verdict) refused for the plainest reason: no reviewer's reading was recorded.
- **G6** (the allowed wording must be matched by an owner other than the implementer) refused because the manifest's owner was the implementer, and on top of that there was no statement — and the run does not write one.

**4/6 — the rebuilt causal model.** The fix was to the model, not to the gate. The rebuilt model adds a local-caller action and guards the actors explicitly: the peer action `ReceivePeerKexMessage` reads `Peer = "remote"`, the local action reads `Peer = "local"`. Overriding the constant now selects *which actor runs the path* rather than a constant no step reads. The `temporal-only` control passes with its expected polarity, and only then does G4 go green. (The test suite keeps the old shape as a fixture: deleting the two guards restores the vacuous variant, its outcome string is unchanged, and G4 refuses it anyway.)

**5/6 — a separately named reviewer record.** A reviewer other than the implementer recorded a reading of the model — sequence number fixed before the verdict was shown — then a verdict: blind, real, accepted category `CWE-362`, both records naming the same `model_sha256` as the manifest. G5 goes green. As the G5 note above states, these records are hand-written into the manifest (not independently verified), so "independent" here means the manifest names a second reviewer (an identity check, not a person check) — it does not establish that two different names are two different people.

**6/6 — the owner's statement.** The manifest's owner — not the implementer — appended the exact sentence and the six limits. G6 reads every statement record, requires the profile's wording and limits with nothing missing and nothing added, and requires the appender to be the owner. That record is hand-written: the run appends evidence only, and `NO_STATEMENT_WRITER` says so in the refusal for a missing statement. The admission then hands back the claim as **one value** — the sentence and the limits together — so nobody can print the sentence alone.

The G6 history is the sharpest of these. `security.admission.run` used to append the sentence itself once five gates had passed, and G6 then graded that record: the wording half was satisfied by construction on the product's own path, and "six of six" counted a gate that could not fail there. The run writes no statement now; the gate refuses a sentence appended by anybody else. A gate whose evidence the graded run produced is not a gate.

## The claim, printed verbatim (December record — superseded, see correction)

What 6/6 allowed in December was exactly this sentence, with the tree pin and the fault site filled in from the manifest. It is superseded by the 2026-12-29 sentence in the correction above and kept here as the record:

> On this pinned apache/mina-sshd tree (4f92e0d3bcba1614b227cf93bed3178213641b56), this temporal pipeline, extended with explicit remote-peer and readiness semantics, found a CWE-362 key-exchange race to a null exchange (CWE-476), confirmed statically at sshd-core/src/main/java/org/apache/sshd/common/session/helpers/AbstractSession.java:771.

And the six limits that come with it, word for word, as the profile holds them:

1. not a general CWE-362 detector: one tree, one slice, one property
2. not a claim, in either direction, about authentication bypass or exposure of a secret or key, and no admission gate tests for either
3. not a verification of the SSH protocol's security; key-exchange scheduling is not cryptographic proof
4. CVE not attributed: this pipeline links the defect to no CVE identifier and does not look one up, so this says nothing about whether a CVE exists now or is issued later for the same defect
5. no severity or CVSS is implied, and no exploit was run
6. no coverage claim: the tree's other modules were not examined for this category

The claim registry's row for this result repeats the sentence and all six limits. That is deliberate: the limits must survive into any public restatement, so the admission hands them out as one value rather than as a sentence a caller could print alone.

Three more limits belong beside the printed claim, and the gates above do not supply them:

- **"Found" was the pipeline's claim.** The word was the admission's, for a defect that was found by a tester in a 2025 blinded first-look (part 22) and already fixed upstream. The December sentence claimed the pipeline matched and confirmed a known defect; it was not a new disclosure. (Superseded: the current sentence says "can re-confirm" and attributes no CWE category — see the correction above. "Found" wording is not allowed at the Experimental grade.)
- **The CWE classification is deixon's own.** The upstream fix (PR #924, "Fix another race condition in KEX") says "race condition" and assigns no CWE. CWE-362 and CWE-476 are assigned by this admission (shared-resource synchronization, then a null dereference), not by the maintainers.
- **Not reviewed or confirmed by the Apache MINA SSHD project.** The defect was previously reported (and fixed) upstream; the project has not reviewed or confirmed this admission's reading of it. The manifest behind the gates is not published; the Sources below link the admission's tests, so the reviewer and owner records are self-attested in that manifest and cannot be checked here.

## What the claim is not

The six limits are not boilerplate; each one is doing work, and the post repeats them so this page cannot be quoted without them:

- **One tree, one slice, one property.** The claim is about `4f92e0d3…`, the `peer-kex-race` slice, and `SafeRemoteKex`. Nothing here says deixon detects CWE-362 in general — a mechanism that finds one is not a detector, and calling it one would be a claim this admission did not test.
- **Nothing about bypass or secrets.** Not a claim in either direction about authentication bypass or exposure of a secret or key, and no admission gate tests for either — so the silence is a scope statement, not a negative result.
- **Not protocol verification.** The order in which key-exchange steps run (its scheduling) is not cryptographic proof, and nothing here says anything about the SSH protocol's security.
- **No CVE, attributed or implied.** The pipeline links the defect to no CVE identifier and does not look one up. "CVE not attributed" is a statement about the tool, not about the world: it says nothing about whether a CVE exists now or is issued later for the same defect.
- **No severity, no CVSS, no exploit.** No severity or CVSS is implied, and no exploit was run.
- **No coverage.** The tree's other modules were not examined for this category.

One more thing the limits do not say but the record does: **the defect is known and already fixed upstream.** [PR #924](https://github.com/apache/mina-sshd/pull/924) ("Fix another race condition in KEX", merged 2026-10-11) closes the window — it queues `kex.next()` behind a future fulfilled only after `kex.init()` — and that commit is the G1 match. The value here is not a new disclosure. It is that the pipeline's statement about the defect can be held to a sentence and six limits, with each gate's evidence supplied by somebody other than the run that grades it — now a re-confirmation with the category refused (see the correction above).

## Why this is the series' position, not a new one

Nothing in the admission loop is new to this series. The [neurosymbolic]({{ site.baseurl }}/#glossary) loop is the one [part 1]({{ site.baseurl }}{% post_url 2026-11-09-what-tests-cannot-see %}) and [part 2]({{ site.baseurl }}{% post_url 2026-11-10-how-it-works %}) described: the agent proposes, the checkers judge, and the word names the *method* — a neural proposer judged by symbolic checkers — not a class of target system; the intended target class is [agentic AI systems]({{ site.baseurl }}/#glossary), and this admission is on a conventional Java library, Apache MINA SSHD, not on one. The refusal vocabulary is [part 16]({{ site.baseurl }}{% post_url 2026-11-30-verification-gates %})'s: a gate that refuses is the product working, and each refusal names what is missing.

What deixon adds here is the same three things the series keeps claiming, applied to a security claim:

- **Confirmation.** The finding is confirmed statically against the tree — G3 re-reads the confirmation from the tree's own log by id — not demonstrated on running code. Same rung as [part 22]({{ site.baseurl }}{% post_url 2026-11-20-sshd-deep-dive %}).
- **Refusing gates.** G4 refusing a control whose constant no transition read is the gate that used to pass it; G6 refusing a sentence the run appended is a gate that used to pass by construction. Both refusals are the repair, and the suite keeps the old shapes as fixtures so the repair stays measured.
- **Evaluation discipline.** The reading is fixed before the verdict is shown, the verdict is recorded blind in the manifest, the reviewer record names someone other than the implementer, the owner who may state the claim is not the implementer, and the record says when a record is hand-written. The gates check identities, not strings — and the gates' own note says what that does not establish: two names are not necessarily two people, and the check is as good as the manifest's honesty about its own labels. Neither the reviewer nor the owner record is independently verified.

That is the ladder's discipline in one paragraph: propose broadly, then falsify strictly — and where the evidence stops, refuse the category rather than round the claim up. The admission is one worked instance of it, small on purpose: one tree, one slice, one property, one sentence, six limits.

Read with [part 22]({{ site.baseurl }}{% post_url 2026-11-20-sshd-deep-dive %}) (the blind first-look match this admits), [part 13]({{ site.baseurl }}{% post_url 2026-11-17-slices %}) (what a slice is), [part 16]({{ site.baseurl }}{% post_url 2026-11-30-verification-gates %}) (gates that refuse), and [part 21]({{ site.baseurl }}{% post_url 2026-11-20-evidence-overview %}) (the evidence ladder this claim sits on).

## Sources

The admission and its tests: [`tests/test_security_admission.py`](https://github.com/deixon-dev/deixon/blob/main/tests/test_security_admission.py) in the tool's own public [code repository](https://github.com/deixon-dev/deixon) — the six gates, the profile's sentence and limits, the controls, and the fixtures that replay the G4 causality refusal and the G6 owner check.

The pinned tree: apache/mina-sshd [`4f92e0d3bcba1614b227cf93bed3178213641b56`](https://github.com/apache/mina-sshd/commit/4f92e0d3bcba1614b227cf93bed3178213641b56) (16 March 2025). The fix: [`7849e4875d85dced5f26d4b95a09a7f488474692`](https://github.com/apache/mina-sshd/commit/7849e4875d85dced5f26d4b95a09a7f488474692), [apache/mina-sshd PR #924](https://github.com/apache/mina-sshd/pull/924), "Fix another race condition in KEX", merged 2026-10-11. Weakness definitions: [CWE-362](https://cwe.mitre.org/data/definitions/362.html) (concurrent execution using shared resource with improper synchronization), [CWE-476](https://cwe.mitre.org/data/definitions/476.html) (NULL pointer dereference).

{% include series.html %}

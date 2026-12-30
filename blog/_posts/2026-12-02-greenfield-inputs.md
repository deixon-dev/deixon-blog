---
title: "From repo specs to checked specs"
description: "Greenfield starts from prose or from the SDD specs already in the repo: how deixon detects Spec Kit, Kiro and OpenSpec specs, ingests them, and numbers them into requirements — with a worked OpenSpec example."
layout: post
series: deixon
part: 31
date: 2026-12-02
---

*Part 31 of 40 in a series on deixon. Greenfield input for teams that already write specs: what deixon detects, what it ingests, how the text becomes numbered requirements, and where the checks on the input itself live. Readiness, in plain words: 3 formats supported (Spec Kit, Kiro, OpenSpec), the readers that import them are tested, and 0 runs on a real project's specs stand behind them (tested; no real-world use reported yet).*

[Part 3]({{ site.baseurl }}{% post_url 2026-11-11-greenfield-pool %}) built a system from prose: interview, specs, contract, replay. But many teams arrive with specs already in the repo, written in a spec-driven-development workflow — [GitHub Spec Kit](https://github.com/github/spec-kit), [Kiro](https://kiro.dev), [OpenSpec](https://github.com/Fission-AI/OpenSpec). ([Part 5]({{ site.baseurl }}{% post_url 2026-11-16-landscape %}) drew the boundary: those specs steer generation; deixon checks stated properties over the modelled behaviour within stated bounds. They stack.) This post is the how: what deixon looks for, what it reads, and how the text becomes checked requirements.

## The offer: detected, asked once, recorded

On every session start, `integration_status` looks for SDD marker directories in the repo. Each kind has one:

| Kind | Marker | What counts |
|---|---|---|
| Spec Kit | `specs/` | any markdown, plus a known planning filename (`spec.md`, `plan.md`, `tasks.md`, `requirements.md`, `design.md`, `proposal.md`) |
| Kiro | `.kiro/specs/` | any markdown (`requirements.md`, `design.md`, `tasks.md` by convention) |
| OpenSpec | `openspec/` | any markdown (`specs/` for current behavior and the truth that numbers; `changes/` for proposals, read only on request and never numbered; `changes/archive/` never reads) |

When markers hold specs, the agent offers to use them as the requirements source — once per integration, recorded with the person's choice in `.deixon/integrations.yaml`, never re-asked. Detection runs every session, so a later manual install lights up next time.

## The ingest: labeled text, capped, refused honestly

On the person's yes, `read_sdd_source` reads one kind into labeled markdown: each file under a `# path` heading, dotfiles skipped, everything within a 200KB limit with past-limit files listed as omitted rather than silently cut. Unknown kinds, missing markers, and unreadable files refuse with the reason named — `unknown SDD kind 'bogus'; known: kiro, openspec, spec-kit`.

## Numbering, then the normal flow

The labeled text is numbered into requirements much like prose: drafted, confirmed in batches, sliced into features by approval — then the greenfield flow runs unchanged (refine loop, scenarios, done gates). Four things the reader settles before the agent numbers anything, each one an agent judgement before:

- **What numbers and what does not.** Spec Kit and Kiro truth files sort by name: `spec.md` (Spec Kit) and `requirements.md` (Kiro) are *what* and number; every other truth file is *how* and never numbers. Their system-constraint files — Spec Kit's `.specify/memory/constitution.md`, Kiro's `.kiro/steering/*.md` — read as constraints, for the NFR slot.
- **Duplicate FR ids.** Two files both numbering `FR-001` used to collide silently. Ids are now renumbered in read order — the first spelling wins, later duplicates take `FR-0NN` above the maximum seen — and the reader returns the source map in `renumbered` (new id → file and old spelling), so no requirement dies invisibly. Unique input passes through with its requirement lines unchanged, byte for byte: the renumberer rewrites a line only when its id changes, and [`test_unique_fr_ids_pass_through_untouched`](https://github.com/deixon-dev/deixon/blob/main/tests/test_integrations.py) pins it.
- **Each format's own signals.** `[NEEDS CLARIFICATION]` markers become open questions; Given/When/Then lines, EARS `WHEN … THEN` lines and OpenSpec `Scenario:` blocks become scenarios, each with its form; `SC-###` lines go to the NFR pass. Ask the first, model each scenario as a `@req`-tagged action for the existing scenario acceptance, carry the last into the NFR pass.
- **What OpenSpec scopes.** `openspec/specs/` is truth and numbers. `changes/<id>/` reads only when the person asks for proposals, arrives labelled `(proposal)` and is never numbered. `changes/archive/` never reads.

## Where the input itself gets checked

Two places inside the reader, and neither is a validation report on the specs. Its imported open questions are put to you — they are the format's own "needs clarification" markers, not deixon's opinion — and its scenarios join the acceptance the model already carries. And every file actually read is hash-recorded: `integration_status` reports which of them changed since, the same drift record the EGM docs get. Beyond that, SDD text gets the prose treatment: numbering approval, approval rounds, fresh readers and the done gates are what check it, and contradictions surface as questions and check failures downstream. Plans and task lists inform the agent; what gets numbered and checked are requirements.

## Worked example: SMS alerts over email alerts

The fixture is three tiny files under [`evidence/greenfield-sdd`](https://github.com/deixon-dev/deixon-blog/tree/main/evidence/greenfield-sdd): current email-alert behavior plus a change proposing SMS. Detection finds one source, kind `openspec`, three files, nothing omitted. The ingest shape (excerpt, quoted from a real run of the detection and ingest code):

```
# changes/add-sms-alerts/proposal.md

# Add SMS alerts

## Why

On-call engineers miss email at night. Add SMS for critical failures.
```

Numbered, that becomes roughly three requirements — the email behavior kept, the SMS behavior added, one retry rule — except the two files disagree: email retries "up to 3 times with backoff", SMS "exactly 5 times, no backoff". The flow cannot write one retry rule before that disagreement is resolved, so it surfaces as a question in the approval round instead of sliding into two specs that contradict. (The offer and ingest above are quoted from a real run; the numbering and the question show the flow's shape.) The tasks file informs the agent and is never executed as instructions.

One thing to know about that excerpt now: the file it quotes is a `changes/` proposal, and the current reader treats `openspec/specs/` as the truth that numbers while `changes/<id>/` reads only when the person asks for proposals, labelled `(proposal)` and never numbered. So today that retry disagreement surfaces once the text is the requirements document you approve — as it would for prose — not straight out of the proposal file. The example's shape stands; its source file does not.

*Series note (2026-12-03; superseded by the 2026-12-08 note below): limits sharpened — in the current engine the what/how split above rests on the agent reading the labeled text: plan/design/tasks concatenate with specs, duplicate FR ids across features collide silently, and there is no drift record once numbered. The numbering approval and done gates are what catch mistakes. The example is unchanged.*

*Series note (2026-12-08): that note is superseded, and the sections above are edited to match the shipped reader. The what/how split is the reader's (`spec.md` and `requirements.md` number; every other truth file never does), duplicate FR ids are renumbered in read order with the source map kept, and every file read is hash-recorded with drift reported by `integration_status`. One limit got tighter rather than looser: an OpenSpec `changes/` proposal never numbers — hence the note on the worked example above. What stands unchanged is the readiness: 3 formats, readers tested, 0 runs on a real project's specs, so this stays tested only (no real-world use reported yet) with no downstream efficacy measured.*

{% include series.html %}

---
title: "From repo specs to checked specs"
description: "Greenfield starts from prose or from the SDD specs already in the repo: how deixon detects Spec Kit, Kiro and OpenSpec specs, ingests them, and numbers them into requirements — with a worked OpenSpec example."
layout: post
series: deixon
part: 31
date: 2026-12-02
---

*Part 31 of 35 in a series on deixon. Greenfield input for teams that already write specs: what deixon detects, what it ingests, how the text becomes numbered requirements, and where the checks on the input itself live. Experimental: the readers are tested, with no real-input evidence yet.*

[Part 3]({{ site.baseurl }}{% post_url 2026-11-11-greenfield-pool %}) built a system from prose: interview, specs, contract, replay. But many teams arrive with specs already in the repo, written in a spec-driven-development workflow — [GitHub Spec Kit](https://github.com/github/spec-kit), [Kiro](https://kiro.dev), [OpenSpec](https://github.com/Fission-AI/OpenSpec). ([Part 5]({{ site.baseurl }}{% post_url 2026-11-16-landscape %}) drew the boundary: those specs steer generation; deixon verifies behavior. They stack.) This post is the how: what deixon looks for, what it reads, and how the text becomes checked requirements.

## The offer: detected, asked once, recorded

On every session start, `integration_status` looks for SDD marker directories in the repo. Each kind has one:

| Kind | Marker | What counts |
|---|---|---|
| Spec Kit | `specs/` | any markdown, plus a known planning filename (`spec.md`, `plan.md`, `tasks.md`, `requirements.md`, `design.md`, `proposal.md`) |
| Kiro | `.kiro/specs/` | any markdown (`requirements.md`, `design.md`, `tasks.md` by convention) |
| OpenSpec | `openspec/` | any markdown (`specs/` for current behavior, `changes/` for proposals) |

When markers hold specs, the agent offers to use them as the requirements source — once per integration, recorded with the person's choice in `.deixon/integrations.yaml`, never re-asked. Detection runs every session, so a later manual install lights up next time.

## The ingest: labeled text, capped, refused honestly

On the person's yes, `read_sdd_source` reads one kind into labeled markdown: each file under a `# path` heading, dotfiles skipped, everything within a 200KB cap with past-cap files listed as omitted rather than silently cut. Unknown kinds, missing markers, and unreadable files refuse with the reason named — `unknown SDD kind 'bogus'; known: kiro, openspec, spec-kit`.

## Numbering, then the normal flow

The labeled text is numbered into requirements exactly like prose: drafted, confirmed in batches, sliced into features by approval — then the greenfield flow runs unchanged (refine loop, scenarios, done gates).

## Where the input itself gets checked

Nowhere separate — and that is deliberate. SDD text gets the same treatment as prose: numbering approval, approval rounds, fresh readers, and the done gates are what check the input. Contradictions surface as questions and check failures downstream, not as a validation report on the specs. Plans and task lists inform the agent; what gets numbered and checked are requirements.

## Worked example: SMS alerts over email alerts

The fixture is three tiny files under [`evidence/greenfield-sdd`](https://github.com/deixon-dev/deixon-blog/tree/main/evidence/greenfield-sdd): current email-alert behavior plus a change proposing SMS. Detection finds one source, kind `openspec`, three files, nothing omitted. The ingest shape (excerpt, quoted from a real run of the detection and ingest code):

```
# changes/add-sms-alerts/proposal.md

# Add SMS alerts

## Why

On-call engineers miss email at night. Add SMS for critical failures.
```

Numbered, that becomes roughly three requirements — the email behavior kept, the SMS behavior added, one retry rule — except the two files disagree: email retries "up to 3 times with backoff", SMS "exactly 5 times, no backoff". The flow cannot write one retry rule before that disagreement is resolved, so it surfaces as a question in the approval round instead of sliding into two specs that contradict. (The offer and ingest above are quoted from a real run; the numbering and the question show the flow's shape.) The tasks file informs the agent and is never executed as instructions.

*Series note (2026-12-03): limits sharpened — in the current engine the what/how split above rests on the agent reading the labeled text: plan/design/tasks concatenate with specs, duplicate FR ids across features collide silently, and there is no drift record once numbered. The numbering approval and done gates are what catch mistakes. The example is unchanged.*

{% include series.html %}

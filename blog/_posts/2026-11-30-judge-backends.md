---
title: "An optional judge: model help that can only propose"
description: "deixon never calls a model itself by default — and now the person can opt narrow model judgements in behind one interface: hand-back to the agent, a command backend, or a calibrated provider API, where a judge output is a proposal, never a verdict, and MCP sampling is deliberately absent."
layout: post
series: deixon
part: 19
date: 2026-11-30
---

*Part 19 of 40 in a series on deixon. [Part 20]({{ site.baseurl }}{% post_url 2026-11-22-second-engine %}) opens a second engine on the temporal side. This one covers the judgements no checker can make — screening, triage, fresh readers — and the interface that keeps a model's output from ever becoming a verdict. Evidence: the engine source, quoted by path below (the [code repository](https://github.com/deixon-dev/deixon) is public).*

## The default that never changes

Today deixon never calls a model itself. Every judgement step runs in the person's agent, guided by the skills. There is exactly one exception, and it is the pattern everything below generalises: `run_fresh_readers` runs the person's reader command itself, one run per reader, in an empty folder with only the brief as the prompt. The engine owns the brief and the isolation; the person owns the credential (their CLI sign-in); the setting lives in the server's environment, where the agent cannot change it. That shape — engine-owned prompt, person-owned credential, agent-proof setting — is the whole design, repeated per backend.

## One interface, three backends

Each judgement the engine needs becomes a judge call (`src/deixon_engine/judge/__init__.py`): a fixed prompt versioned with the code, a JSON output schema, and a small bounded input — one slice, one finding, one question. Whichever backend answers, the engine owns the prompt, the schema, validation, the recorded hash-keyed response, and the provenance label. The backends are `hand-back`, `command`, and `api`:

- `hand-back` returns the brief to the person's agent, as today. Always available, the default, needing no key.
- `command` runs the person's agent CLI (`DEIXON_JUDGE_COMMAND`, else the readers' alias `DEIXON_READER_COMMAND`) in a new empty folder with only the brief. A mistyped command refuses loudly rather than silently disabling itself.
- `api` calls the provider named in the policy through the [LiteLLM]({{ site.baseurl }}/#glossary) judge extra (minimum 1.111) with the person's key. The key itself never sits in config or env: `DEIXON_JUDGE_KEY` names a file holding it, read fresh per call, never logged, recorded, or echoed — and scrubbed out of any provider error before it is reported.

One call, one backend order, tried in turn. Sampling controls (`temperature`, `seed`) ride per call only: the api backend passes set values through and omits unset ones, the command backend cannot honor them (the caller's command owns sampling), and there are deliberately no policy defaults — variance is each caller's tactic, not a project constraint.

## Consent is a recorded answer

The person is asked once, on first run, whether deixon may call a model directly — by `choose_judge`, by elicitation only, so an agent cannot choose. The default is no. A no, decline, or cancellation is recorded too, with its elicitation record, so the question is never asked again (the choice can still be changed later). Until `policy.yaml` records a choice, the effective order is command-then-hand-back — today's reader contract, where a set command runs.

The rule the code enforces at every call (`effective_order`): the api backend never appears without an explicit yes. A key alone is not consent to spend. Setup is guided through `judge_setup`: `status` reports what exists without asking (so it works headless), `enable` verifies the key with one tiny probe call pinned to temperature 0, and `tryout` smoke-tests the recorded model with two trivial schema-bound checks — reply with exactly `{"items": []}`, and which is larger, 7 or 12. A failed tryout advises (wrong model? raise the budget?) and never unconfigures: the choice stands.

Spending has rails throughout: every attempt shares the call's token budget (default 50,000, refused before a call it cannot afford), one api answer may use 8,000 output tokens, inputs over 100,000 source bytes are a caller bug refused rather than truncated, and only parse and schema failures retry (three attempts); transport errors fail fast, unretried. What was spent lands in `judge.jsonl`, readable through `judge_status`.

## The calibration table

The api backend's second lock is a shipped calibration table (`judge/calibrated.json`, version 1, fail-closed: a table the loader cannot read refuses the backend). Per judgement version it lists calibrated models and refuted ones. A tabled version answers only on a calibrated model. A refuted model names its measurement and result — and is never re-enabled, with or without the override. An unlisted model answers only with the person's explicit `allow_uncalibrated` override, flagged `uncalibrated-model` in the record, or under the `verified` tier, where a machine re-judges every output anyway. A judgement version the table never heard of answers but flags, so novelty stays auditable without breaking new callers.

The table as shipped is mostly refutations, which is the shape a gate should have: three small local models refuted on every formalize version and on screening (measured 2026-11-27/28, every output refused at validation or chance-level agreement), and exactly one calibrated row — `readings-restate-v2` on a 70B hosted model, non-empty faithful restatements, 6/6 agree, measured 2026-11-28. Constrained decoding is strict throughout: a provider that cannot enforce the output schema refuses loudly instead of answering unconstrained.

## A proposal, never a verdict

One rule governs every judge output (Rule 5): it can rank, screen, or ask, but never confirm, refute, or drop. Checkers and the person keep those. The judge moves work between queues; it closes nothing.

## The wider practice: LLM-as-judge

The common way to get a judgement without a checker is LLM-as-judge: a strong model scores or compares outputs in place of a person. [Zheng et al.](https://arxiv.org/abs/2306.05685) named the practice and measured it in 2023 — strong judges reached over 80% agreement with human preferences, about the level humans reach with each other — and listed its costs: position bias, verbosity bias, self-enhancement bias, and limited reasoning ability. In a code loop the model's vote is often the verdict itself. The [landscape]({{ site.baseurl }}{% post_url 2026-11-16-landscape %}) sets that baseline against a checker's trace, static confirmation, and the gates of [part 16]({{ site.baseurl }}{% post_url 2026-11-30-verification-gates %}).

Here the same technique is confined to the judgements no checker can make — screening, triage, fresh readers — and every output stays a proposal under Rule 5 above. The difference is what an output may become. A vote is a reading standing in for a check; a judge call in this engine moves work between queues and closes nothing. Checkers and the person keep the verdict, and a person's explicit yes is what lets a model be called at all.

## Why there is no sampling backend

An earlier sketch put MCP sampling first — the server borrowing the client's model, no second key or bill. Research killed it. Sampling is deprecated in the MCP specification's 2026-07-28 release line under [SEP-2577](https://github.com/modelcontextprotocol/modelcontextprotocol), with new servers told to call provider APIs directly. As surveyed in November 2026 (internal survey, [`docs/user-manual/client-support.md`](https://github.com/deixon-dev/deixon/blob/main/docs/user-manual/client-support.md) in the public code repository; re-check each client's current documentation before relying on it), most clients surveyed had not implemented it — Claude Code, Claude Desktop, Cursor, Cline, Windsurf, Zed, ChatGPT and Codex CLI among them; VS Code (labelled deprecated), fast-agent, opencode, Goose and oterm had. Requiring it would lock out the agents most people use. So the backends are the ones that work everywhere: hand back to the agent, a person-configured command, and a direct provider API with the person's own key.

What changes for users: nothing, unless they say yes. Ignore the question and everything works as today — no key needed, no second data destination, the agent doing the judgements through the tools and skills.

{% include series.html %}

---
layout: page
title: About
---

Tests sample runs; this checks stated temporal and structural properties over modelled behaviours, within a stated small bound.

deixon (Ancient Greek **δεῖξον**, *"show!"*, said DAYK-son) is a lightweight neurosymbolic verification and regression-guarding layer for coding agents, over MCP. The agent writes the code and the models; real model checkers — TLC for TLA+ and the Alloy Analyzer for structure — judge them within stated bounds, and every counterexample is confirmed against the real source before it is called a bug. The checker-judged loop is not new: neighbours such as LLM4TLA+/nl2spec, CoqPilot/AutoVerus/vericoding, Specula, Imandra and EGM already pair models or proofs with code; what deixon adds is the discipline around the loop — confirmation against the real source, refusal gates, and a gradeable evaluation method ([where deixon stands](https://deixon-dev.github.io/deixon-blog/landscape/#where-deixon-stands)). It works before code ships (your prose requirements become checked specs, with gaps put to you as questions), as a first pass over existing code (it surveys the whole tree, ranks the riskiest parts, and checks those), and as a guard on later changes (properties that held are saved and re-checked when code changes); it looks for temporal defects (data races, lost updates, deadlocks) and structural defects (missing guards, bad defaults, unchecked cross-component assumptions).

The worked examples' evidence (the pool, kombu and engine-spike files) is in [this blog's repository](https://github.com/deixon-dev/deixon-blog/tree/main/evidence). The benchmark and run records behind the evaluation posts are kept privately; ask the author for access.

Stage: working pre-release, not yet deployed. The tool has not been deployed to any production system — but it behaves as the documentation describes in the runs reported here, at the grades this series states; the evidence in this series comes from internal runs on open-source code, a constructed greenfield run, and the tool guarding its own repository (advisory on every commit, against golden specs stale since 0.2.0 — refresh pending).

This series walks through, in part order (see the [index](https://deixon-dev.github.io/deixon-blog/) for the full 40-part list):

1. Beyond testing: checking code, changes, and specs — the gap the tool fills (tests sample runs; this checks stated temporal and structural properties over modelled behaviours, within a stated small bound).
2. How it works — the two checkers and the loop around them.
3. A pool, specified before it exists — greenfield, from five lines of prose.
4. The commit that Log4j would have flagged — a feature guarded at introduction.
5. The lost wake-up — a latent race in stomp, found blind and demonstrated.
6. The pool that overfilled — the same defect as a structural counterexample in kombu.
7. The guard that fires — catching drift during a change, twice.
8. The landscape — where deixon fits among its neighbors.
9. Slices — what gets checked, what might not, and how to watch the gaps.
10. Specula vs deixon — the same loop, different answers to its critics.
11. Imandra vs deixon — ask the logician, or set the tripwire.
12. Harness² vs deixon — improve the agent, or check the work.
13. How to talk to the tool — the conversation behind the verdicts.
14. The evidence file — every run behind the claims, calibrated.
15. sshd, examined — a KEX race matched, an agent left racy (Java).
16. celery, examined — the flush defect, found unlabelled, then matched (Python).
17. reactor, examined — precision on a family the tool never trained on (reactive Java).
18. caddy, examined — a logger race matched to its fix, and a fatal race upstream fixed later (Go).
19. Gates, not words — what stopped an agent skipping a step.
20. bull, examined — a shared timer name matched to its fix, and the same wait-gap found three times (Node).
21. Seven more gates — what an agent could close alone in the code mode.
22. Services, examined — the database platform, finally instantiated (Saleor, Healthchecks).
23. Structural verdicts — the Alloy track, measured end to end.
24. A second engine — symbolic verdicts where TLC runs out, adopted only as violations.
25. An optional judge — model help that can only propose, never decide.
26. The tripwire under the guard — skeleton drift, judged both sides, queued for graduation.
27. Gating the agent's own words — the check behind every plain-words sentence.
28. Verification gates — four refusals that keep the models honest.
29. How a language gets plumbed through — detection to dispatch, worked in Node.
30. MCP-only — the engines served over MCP behind one protocol (121 tools in 0.7.0; 115 at the 2026-12-15 note), and a hook that only warns.
31. From repo specs to checked specs — greenfield from SDD input (part 31).
32. What a Lean proof covers (and what it trusts) — the trust base (part 32).
33. What your Lean proof doesn't cover — the gap map (part 33).
34. Triage your Lean trust spots (part 34).
35. Where models meet proofs (part 35).
36. What Lean's kernel leaves open — what only execution shows (part 36).
37. Six gates before a CWE — what a security slice has to earn (part 37).
38. Imandra or deixon — when to ask a semantic question, and when to gate a change (part 38).
39. Deeper change review — instruction–code blends, branch conditions, `@assume`, and behaviour within bounds (part 39).
40. Release machinery — a publish decision asset, lockstep trailers, and a guard with a wall-clock budget (part 40).

The evidence beside the worked examples lives in this repository under `evidence/`: specs, checker logs and review verdicts. The benchmark records the evaluation posts are built on are kept privately, and each post says so where it cites them. Where a demonstration is constructed rather than found — a deliberate probe, a hand-authored regression — the post says so.

## The two checkers, briefly

- **TLA+** (Leslie Lamport) is a language for describing systems as states and the actions that move between them; its TLC model checker explores every reachable state at small scope, hunting interleaving bugs. Start at [Lamport's TLA+ page](https://lamport.azurewebsites.net/tla/tla.html) (free book *Specifying Systems* included) or the hands-on [Learn TLA+](https://learntla.com/).
- **Alloy** (Daniel Jackson, MIT) is a language for declaring a system's relations and asserting what must always hold; its analyzer searches for a snapshot that breaks the claim. Start at [alloytools.org](https://alloytools.org/) (free Analyzer, tutorial, and the book *Software Abstractions*).

Why these two as the guardrails: they split the problem along its natural seam — TLA+ sees behavior over time, Alloy sees shapes in a snapshot — both check exhaustively rather than sampling, both answer violations with concrete counterexamples, both are mature open tools, and both are compact enough for agents to author. Together they cover what testing can't: every interleaving and shape of the model, within its stated bound.

The posts here were written by directing an AI agent: I set the direction and made the editorial calls, and the agent drafted them and checked the facts against the evidence. Corrections are welcome as issues.

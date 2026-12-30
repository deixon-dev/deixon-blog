---
title: "What a deixon run will cost you: estimate it before installing"
description: "How to budget a deixon run before installing: estimators for agent context, wall time, memory, and model spend from one scaling campaign, hard bounds from the documented design, and a worked walkthrough of reading a cost block."
layout: post
series: deixon
part: 41
date: 2026-12-30
---

# DRAFT — What a deixon run will cost you: estimate it before installing (do not post)

*Status: draft only. The cost block below is in progress on `work/fm-cost-summary @ 0fd50ad9`, not shipped. No cost-visibility row exists yet in `docs/claims.md`, so nothing here is a registered claim: the formulas are observations from one scaling campaign on one box, and the bounds are the documented in-progress design — not promises.*

You want to run deixon on your project and need the answer before installing: how long, how much agent context, how much memory, any model spend? Plug your file count and history length into the estimators below; details follow.

**[measured]** is one campaign on one machine — an estimator, not a guarantee. **[mechanism]** is the documented in-progress design. **[unknown]** is what no data covers. Once the block ships, your runs carry their own numbers.

## The estimators, first

**Agent context per session: fixed ~55 KB + ~3 KB per file, ±3×. [measured]** Every run served exactly 27,949 bytes of skills payload (instructions + list + two skills) plus ~27.5 KB of skill-result JSON — ~55 KB fixed before your tree matters. The two long-result payloads ran ~3 KB/file at 100+ files (M3 3.2, M4 3.1), but content dominates: hold ±3× (12.7 vs 0.3 KB/file at the extremes). 200 files ≈ 655 KB, budgeted 220 KB–2 MB. Saturation note **[measured]**: propose results saturate with `limit` — the 20-scored cap hit at both large modules, +17/+25 pattern proposals on top — so other limits move this term by an unmeasured amount **[unknown]**. Boundaries **[mechanism]**: bytes served, not what your agent's model consumed; and whether a harness retains full results is harness-dependent.

**Wall time: a floor, then a slope. [measured]** Below ~50 files, files don't predict: expect a 5–12 seconds (s) floor (the 10-file run took 12.3 s, the 54-file run 6.6 s). At 100+ files, budget ~0.5–1.1 s per file — better predicted by history at ~0.02–0.03 s per commit touching the root — with ±2× bounds on a loaded box; a quiet box should beat the low end. 200 files with ~8,000 touching commits: ~100–220 s by files, ~160–240 s by history. Split at scale: propose ≈ 49–76% of the total, first-look ≈ 22–49%, skills + `judge_status` ≈ 1–2 s (history mining was 61 s of one 141 s propose call). Re-runs over unchanged code answer from the cache instead of re-running checkers **[mechanism]**, so iterating is cheaper — by an unmeasured amount **[unknown]**.

**Memory: a floor, then a slope. [measured]** Below ~50 files the engine process peaked at ~105–140 MB (interpreter + server + small index). Above that, roughly +2.2–3.9 MB per file (≈ 220–390 MB per 100 files), ±35% run to run: the 172-file pair peaked at 573 and 770 MB, the 411-file tree at 1,008 MB. 200 files ≈ 545–920 MB ±35%. Honesty notes: files and history commits grow together here, so a per-commit fit (≈ 110 + 0.07 × commits MB) fits equally well — per-file vs per-commit separation is **[unknown]**; and at 411 files the peak sat 4× under the ceiling, with where the ceiling or the file budget binds unmeasured **[unknown]**.

**Model spend: zero by default; tokens counted per call when direct calls are on. [mechanism]** The cost block's `judge` cell reports recorded judge usage for the root (`judge.spend`): `calls` (how many narrow model calls are recorded), `tokens_in` / `tokens_out` (input and output tokens, summed across those records), and `cost_usd` (the recorded per-call costs summed — a number only with a metered backend, otherwise null). A root with no recorded calls reads as zeroes with null cost. The default choice is hand-back, which records no model calls, so a default run spends zero tokens and zero dollars; each direct call runs against a 50,000-token budget (`judge.DEFAULT_BUDGET_TOKENS`), and identical calls replay from the record instead of calling again. The same `spend` reading also appears as `judge_status`'s `spend` field, so `cost.judge` and `spend` always agree. What's unmeasured **[unknown]**: real token totals from a judge-enabled run — no campaign here ran direct calls, so budget the 50,000-token per-call budget as the worst case per call.

**Hard bounds — the lines that hold whatever the estimators say. [mechanism]** Per the documented design: trees over the file budget — 500 indexable files per GB of ceiling, 2,000 at the 4,096 MB default — are refused in under a second; one ceiling guards the host (`DX_MEM_LIMIT_MB`, default 4,096 MB), past which the engine answers a refusal instead of growing; judge spend is zero by default (hand-back records no model calls), each direct call has a 50,000-token budget, and identical repeats replay free from the record; the checking pass has a 600 s / 3-slice worst-case bound, unchanged pairs answering `cached` free. One measured edge **[measured]**: a refused call carries NO cost block — no `cost` on a long tool means refusal, not zero cost.

## The campaign behind the estimators

Five runs, one process each: stateless note, skill list, two skills, `propose_slices` (limit 20), `first_look_report`, `judge_status`. No judge calls anywhere (hand-back default, $0). Totals are client-observed session walls; peaks are engine-process Resident Set Size (RSS) — the physical memory the process actually holds — against the 4,096 MB ceiling.

| run | files | history commits | session total | propose | first-look | peak RSS | results emitted |
|-----|------:|----------------:|--------------:|--------:|-----------:|---------:|----------------:|
| M1 | 10 | 5 | 12.3 s | 4.8 s | 3.7 s | 140 MB | 127 KB |
| M2 | 54 | 140 | 6.6 s | 2.3 s | 1.9 s | 131 MB | 18 KB |
| M3 | 172 | 6,922 | 185.5 s | 141.4 s | 41.5 s | 573 MB | 555 KB |
| M4 | 411 | 12,626 | 224.2 s | 150.7 s | 70.8 s | 1,008 MB | 1.29 MB |
| M3 repeat | 172 | 6,922 | 167.6 s | 82.2 s | 82.5 s | 770 MB | 555 KB |

Machine and contention caveats: MacBook Air M4, 10 cores, 16 GB, shared at load 9–23 across 14 sessions, sibling checker JVMs and pytest suites running, disk 96–97% full, only 2 machine-wide heavy slots — so every wall time above is work + queueing + CPU contention, inseparable post-hoc. One routine probe queued 233.8 s behind other tenants while the campaign call it probed took 2.3 s; the M3 repeat moved propose −42% and first-look +100% with byte-identical output; the 10-file run took longer than the 54-file run; propose went flat (141→151 s) at 2.4× the files from M3 to M4. Session-level rules only: per-tool ±50–100%, totals ±10%, RSS ±35%. Accommodation: `DX_HOST_RESERVE_MB=4096` (default 10,240); all else default.

## Worked anchor: the original 32-file run

An anchor, as used here, is a worked reference run with every number shown, published here so readers can compare their own runs against something concrete. This one predates the campaign: before the five-run series in the table above was measured, the first drafts were built on a single earlier run — one genuine 32-file module (genuine project code, not a constructed fixture) copied to scratch and driven end to end through the skill list plus the `start` and `model-slice-python` skills, then `propose_slices`, `first_look_report`, `judge_status`. It took 91 s end to end (~51 s index + rank, ~39 s check), served 27,949 context bytes, peaked at 774 MB of engine RSS against the 4,096 MB ceiling, and recorded 0 judge calls. It returned 10 scored plus 7 pattern proposals; the checking pass reported the same memory and context peaks (the peak is per process, and no new skills were read between the calls); `judge_status` read null by design. The 27,949-byte figure was verified by independent addition (817 + 6670 + 4988 + 15474) — and matches the campaign's constant exactly.

The anchor disagrees instructively with the campaign's small-scale floors: 91 s and 774 MB on a tree between M2 and M3 in size sit well above them. Below ~50 files, content, history and box conditions dominate file count — the floor is this campaign's observation, the anchor proof it can cost more elsewhere.

## Reading your own cost block: a worked walkthrough

Estimators tell you what to budget; the cost block tells you what you spent. What follows is one genuine run, re-measured 2026-12-30: a scratch clone of the tool repo at `work/fm-cost-summary @ 0fd50ad9` (hash verified unmoved before cloning), a fresh Python 3.12 venv with the package installed editable — the CI's own setup — no keys, everything local, box at load ~3. The engine was driven in-process through `build_server`, the same path `tests/test_cost.py` uses: a stateless note, skill list, two skill reads (`start`, `alloy-authoring`), `propose_slices` with limit 5, `first_look_report`, `judge_status`. The target was the engine's own `mcp` package — and the target comes first, because every cost number is a function of it:

| target characteristic (measured) | this run |
|---|---|
| files / folders | 7 Python files in one folder, no subpackages |
| lines of code | 7,038 (6,434 in `server.py` alone) |
| history | 88 non-merge commits touching the package |
| index | 1 module, 7 files; census top score 7 |
| TLA+ candidates | 3 race candidates → 3 scored proposals (all `lost update`), 0 pattern, 0 sequential |
| Alloy candidates | 1 structural candidate → 1 structural proposal |
| working set under limit 5 | 3 scored + 1 structural (no `choose_slices` choice recorded) |
| state-space exploration | 0.1 s Alloy (data model) + 0.0 s TLC — no specs yet, 1 module owed within the 600 s / 3-slice budget, 0 pairs checked |

| cost dimension (measured) | this run | what it scales with |
|---|---|---|
| added latency | propose 12.2 s; first-look 4.4 s (3.8 s tracked); `judge_status` 0.3 s (wall null, untracked by design) | history and facts dominate propose (separate probes: index 0.35 s, race facts 2.5 s, history over 88 commits 3.3 s); first-look scales with specs to check — here ~0 s of checker time, so the 4.4 s is index plus data model |
| added tokens | 16,574 context bytes; judge 0 calls, 0 tokens, null cost (`spend` matched `cost.judge`; no choice recorded, hand-back) | context bytes are skill payload only (817 + 6,670 + 4,988 + 4,099) — flat with target size, growing only with skills read; judge stays zero until direct calls are enabled |
| local compute / memory | peak RSS 250.9 MB against the 4,096 MB ceiling (6%) | the index plus 88-commit history on one process, with no checker subprocess yet — this is the floor; live specs add TLC/Alloy heaps outside this number |

For reference, the propose call's block:

```json
"cost": {"wall_seconds": 12.22, "judge": {"calls": 0, "tokens_in": 0, "tokens_out": 0, "cost_usd": null}, "peak_rss_mb": 250.9, "peak_rss_limit_mb": 4096, "context_bytes_served": 16574}
```

A 200-file tree with live specs multiplies the history/facts terms into minutes and adds real checker seconds and checker heaps, while the 16.6 KB of skill bytes stays put until you read more skills. The zero-judge row stays put until the judge is switched on: the judge is the engine's interface for narrow model judgments — a fixed prompt with a JSON schema over one slice, finding or question, whose answer is a proposal that can rank, screen or ask, never a verdict (Rule 5) — answered by one of three backends: hand-back, the default, which sends the brief back to the person's own agent session with no key and records no model calls; command, which runs the person's agent CLI in an empty folder with only the brief; or api, which calls the provider named in policy via LiteLLM with the person's key and needs an explicit enable, since a key alone is not consent. The spend to budget appears when requirements work uses engine-run readers — fresh readings deixon runs itself for proven independence — at three to five model runs per round [mechanism]. Each answered call is recorded per root as a call count with input/output tokens and a summed dollar cost, against the zero-cost hand-back default. It is dormant here because no provider key was configured and no direct-call choice was recorded — this run was keys-free and local. To enable it, save a provider key in a file named by `DEIXON_JUDGE_KEY`, then call `judge_setup(root, action="enable")`, which verifies the key with one tiny probe call and records the provider, model and token budget.

## Honest limits

Eight things the numbers don't tell you:

- **Agent-side context is unmeasured.** The block counts bytes served, not what your agent spent receiving them. It answers the engine's contribution, not "will this fit my window."
- **RSS is the engine process peak.** It comes from `ru_maxrss` on the engine process alone. Checker and extractor subprocess JVMs have their own heaps, not in this number.
- **`judge_status` wall time is untracked.** Null by design — no tracked call to time (the calls took 0.5–1.8 s).
- **Money appears only with a metered backend.** The judge cell reports calls and tokens; the cost figure stays null unless the backend meters it.
- **A refused call carries NO cost block.** Observed `VolumeTooFull`: 229-byte body after ~60 s of admission wait — no `cost` means refusal, not zero cost.
- **One campaign, one box, Python-only.** Four contents, full git histories, one loaded MacBook. No-git trees, non-Python languages and judge-enabled dollar spend: all unmeasured.
- **Past 411 files is unknown.** Binding point, result growth and first-look behaviour toward the 2,000 budget; `limit` sensitivity beyond 20; cold/warm and slot-wait splits.
- **Per-file vs per-commit is confounded.** Both grow together in this sample; don't extrapolate one variable alone.

## Before this can be posted

This draft states no capability-style claim about the cost block (what each field guarantees, how the ceiling refuses) — no cost-visibility row exists yet in `docs/claims.md`. The figures are one-campaign observations, the bounds the documented design. Posting needs a new registry row, likely a mechanism row pinned to `tests/test_cost.py`, plus re-certification of engine changes before release.

---
title: "MCP-only: 115 tools (as of 2026-12-15) behind one protocol, and a hook that only warns"
description: "The shell CLIs are deleted: every engine tool is served through the local MCP server, headless callers go through an import-only stdio client, and a CI test keeps it that way — plus where blocking actually lives: gate on request, never in the hook."
layout: post
series: deixon
part: 30
date: 2026-11-30
---

*Part 30 of 40 in a series on deixon. A deployment note: how deixon is served now that the shell is gone, what headless callers do instead, and where blocking actually lives.*

## One server, 115 tools (as of 2026-12-15)

On November 28 the shell CLIs were deleted. Every engine tool — 115 of them as of 2026-12-15 (the count test named in the 2026-12-15 note below), each a `@server.tool()` in `mcp/server.py` — is now invoked through the local MCP server (`python -m deixon_engine.mcp`) and nowhere else. There are no console entry points left; the launcher in the tree is a small shell script that starts the server from a checkout so `.mcp.json` needs no machine-specific path.

The rule is written down in the project's governance file ("Engine tools are served over MCP only"; internal file, [public repository](https://github.com/deixon-dev/deixon)), and it is enforced, not just stated: the tool-count/entry-point test in the public code repository fails CI on any shell entry point outside the allowlist, and on any mention of a removed CLI in the skills or the user manual. Skills never teach a removed CLI again.

Why one surface: every gate in [part 15]({{ site.baseurl }}{% post_url 2026-11-20-code-mode-closes %}) is a conversation between an agent, a checker verdict, and the person's yes — and each of those travels over elicitation, which only the protocol speaks. A second client surface would need its own asking mechanism, its own refusal semantics, its own audit trail. The `/dev/tty` prompts were exactly that second mechanism growing, and deleting the CLIs deleted the question with it.

## Headless means through the protocol

Git hooks and CI still need to call tools with no person attached. They do it through `mcp/headless.py`, an import-only stdio client: it spawns the server, performs one `tools/call`, and ferries the bytes back. It has no command line of its own — you import `call_tool`. Timeouts kill the server; tools that need the person refuse, and the refusal is the result. Answers never come from there.

That last sentence is the whole failsafe direction from part 15, restated for the deployment: when the person cannot be asked, the stricter state holds and the question waits. The headless path doesn't approximate the person's answer — it carries the refusal back and lets the engine hold.

## The carve-outs, each with its reason

Three things stay executable outside the protocol, each for a reason no protocol call can satisfy:

- **Driver key tooling** stays host-side, because the private signing key never enters the workspace.
- **The replay shims** (the Python `dxshim`, the Java replay harness) are imported in-process by harnesses, because replay adopts live threads. Deixon is static-only, so fresh replays are refused: the shims run only when a recorded run is replayed.
- **The hook entry points** stay executable because git invokes them — and each enters the engine only through headless calls.

Everything else goes through the server. If a future caller wants a fourth carve-out, it needs a reason of the same shape: something the protocol cannot do, not something it merely doesn't do yet.

## Warn by default, block by request

This is the part the comparison posts overstated, so let me state it exactly. `gate_hook` prints a pre-push hook script in warn mode: it runs the merge gate and the drift-plus-golden checks, prints what it finds, and ends `exit 0` — findings print, the push proceeds. `block` mode exists in the gate plumbing but is dormant: no caller until a hosted merge point exists.

Blocking lives in exactly one place: `golden_run` with `gate` set, at the requester's explicit asking. A property that held at approval and confirms a defect now blocks — when asked. Nothing in the installed hooks blocks anything. The tripwire warns; the person, or the CI job they configure, decides when a warning becomes a wall.

That ordering is deliberate. A blocking hook I install in your repository takes your push hostage on my tool's verdicts — including its model-level maybe-findings. An advisory hook earns its keep first: it shows you what it would have blocked, every push, until you trust it enough to ask for the gate. Don't trust it. Check it — then ask for `gate`.

*Series note (2026-12-02): the tool count above is refreshed from 112 to 113.*

*Series note (2026-12-15): the tool count above is now 115, not 113 — the count moved on after this post, and the 2026-12-02 note records the earlier 112→113 refresh. 115 is the figure in the engine's own tool-count test (`tests/test_tool_next_count.py`).*

*Series note (2026-12-22): the tool count above is now 121 in 0.7.0, not 115. 115 was the count as of the 2026-12-15 note; the title and text above are kept as published.*

*Series note (2026-12-22): "it runs the merge gate" above names the retired mechanism. There is no merge gate: the hook warns and exits 0, and blocking lives only in `golden_run` with `gate` set, at the requester's explicit asking — the same correction parts 5, 7 and 15 carry in their 2026-12-15 notes.*

{% include series.html %}

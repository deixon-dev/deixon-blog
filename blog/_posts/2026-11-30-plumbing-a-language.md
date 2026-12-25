---
title: "How a language gets plumbed through"
description: "The six stations every language passes — detection, indexing, confirmation, canonicalization, outlines, review dispatch — worked in Node: tree-sitter indexing with no toolchain, the Node memory model, token-level canonicalization, node:test outlines, and lazy_check plus review_diff on Node trees."
layout: post
series: deixon
part: 29
date: 2026-11-30
---

*Part 29 of 40 in a series on deixon. [Part 26]({{ site.baseurl }}{% post_url 2026-11-20-node-deep-dive %}) read the Node evidence drawer file by file — bull, eight blind first-looks, two exact own-fix matches. This post steps back from the drawer to the checklist behind it: what it takes to plumb a language through detection, indexing, confirmation, canonicalization, outlines, and review dispatch — worked in Node, the fourth through, and the template the fifth will follow (see the series note at the end: Lean arrived differently). Evidence: the engine source, quoted by path below (the [code repository](https://github.com/deixon-dev/deixon) is public).*

Every language passes the same six stations in the same order. What follows is Node at each one.

## A tree is Node when

Detection (`src/deixon_engine/index/node.py`) is deliberately hard to hijack: a tree is Node when a root `package.json` exists — provided no program `*.py` sits outside the incidental directories (tests, fixtures, vendored code, examples, docs, benchmarks, and the rest of `PY_INCIDENTAL_DIRS`) — or, without one, when JS/TS sources strictly outnumber Python. A stray file of another language no longer reroutes a whole tree.

No Node toolchain is needed and nothing is installed, built, or run. The engine reads JS/TS with its own in-process parser over tree-sitter grammars pinned in `pyproject.toml` (`docs/user-manual/node-first-slice-run.md` walks one slice end to end, outputs quoted verbatim).

## Indexing: one extractor, then the language-blind layer

`index/node_extract.py` walks the tree into raw facts — functions, classes, starts, and `vars` rows for top-level bindings (`{module}.{name}`, file, line) — and `facts/raw.py`'s `inputs_from_raw` turns them into the output layer (language-neutral facts) through code that knows no language: dispatch, contexts, closures, pairing, candidates, the index. Package-level variables become `global` symbols there (`raw.py`), so `@code pkg.Var` resolves for Node exactly as it now does for Go. The proposer, the skeleton builder, and the checkers downstream never ask which language they are holding.

## Confirmation under the Node memory model

Static confirmation on Node runs the shared query-driven confirmation (`confirm_through_queries`), answered for Node by `queries.NodeQueries` — same checks, Node's tag, the Node memory model (`src/deixon_engine/confirm_node.py`):

> *Node memory model: worker threads preempt freely on separate heaps (only SharedArrayBuffers and workerData cross them); the main thread is one cooperative loop that interleaves only at awaits and deferred callbacks, which the candidate's node-loop windows name; a located step below is the line to read.*

Two details carry the mechanism. `@at` locations resolve fragments everywhere, with `within` scoping through `index/node_ranges` (comment-skipping for JS/TS is not built, so a fragment repeated in a comment still needs `occurrence`). And kind assignment runs the whole-call re-check with Node-built inputs: one loop's tasks that it calls race or undetermined are relabelled `ordering` — tasks of one event loop interleave only at their awaits, and a single thread needs no OS preemption.

## Canonicalization at the token level

The golden guard diffs proposals by canonical body hash, so renames and extract-method refactors do not read as behaviour changes. For JS/TS the canonicalizer (`guard/node_canonical.py`) runs on `tokencanon`'s shared machine over tokens, not trees: keywords in both languages, strings (a template's `${}` spans tokenized as code, the literal parts kept whole), numbers with separators and bigint `n`, `?.`, `??`, `=>`, `...`, `**`. Newlines become `;` by an ASI-like rule with a one-token lookahead that keeps leading-operator continuations joined; regex literals are not lexed (`/` always divides: deterministic, still moves on change). Coarser than an AST — like Java's and Go's, a statement is a token run, not a tree — and `canon_id` dispatches per body type, so mixed-language guards just work.

## Outlines that run under node:test

Every confirmation renders as a test outline in the tree's own language (`outline.py`), and the Node renderer speaks `node:test`: the counterexample order as a `SCHEDULE` of `[thread, step]` pairs with each step's code location, the objects under test as setup, the violated property as asserts — headed NOT EXECUTED, with the spec skipped as `"static outline, not executed"`. Fill the TODOs, drive one thread per id in schedule order (workers via `worker_threads`, loop tasks via timers and promises), and it is written to fail while the bug exists and pass once fixed.

## Review dispatches on Node trees

The change-review path never special-cases languages because dispatch happens once, underneath it: `index/tree.py` resolves java over go over node over Python, and both `lazy_check` and `review_diff` build their indexes through it. `touched_proposals` carries an explicit Node branch (propose from `node_inputs`, as Java and Go do), so the lazy check writes per-slice skeletons for the proposals a change touches on a Node tree exactly as elsewhere — property templates and questions of the proposal's meta-patterns, nothing checked, a flag rather than a finding. The snapshot fingerprint covers the tree's JS/TS sources while skipping `node_modules` and hidden directories, so baselines freeze Node trees too.

## Limits, stated plainly

The Node walkthrough names what is not there yet, and it still binds: pairing needs a deferral edge (an event handler, timer, or I/O callback with an `await` inside the window — methods that only await, with no handler or timer in the tree, propose nothing); confirmation checks branch conditions only in part, so read the guards yourself; and neither the pattern nor the structural track fires on the walked tree — the Alloy skeleton refuses the class because its fields are untyped, neither containers nor integers, leaving structural depth to own reading.

Four languages through one pipeline, each judged under its own memory model, each reviewable the same way. The drawer in part 26 is what comes out the other end. Read the six sections above as the onboarding list: detect the tree, index it without a toolchain, answer confirmation queries under its memory model, canonicalize its bodies, render its outlines, dispatch review on it. The fifth language fills in the same six blanks.

*Series note (2026-12-02): "the fifth language fills in the same six blanks" above predates how Lean actually arrived: as a text-weak reader (proposes only, never confirms) rather than through the full six-station pipeline.*

{% include series.html %}

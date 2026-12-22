# <img src="blog/assets/favicon.svg" alt="deixon logo" width="28" height="28"> deixon-blog

A 40-part blog series on deixon: what it is, why exhaustive checking might earn its keep next to testing, five worked examples, the landscape and trust point, three deep comparisons, the conversation, an evaluation arc, six 0.5.0 follow-ups (an optional judge, drift detection, the report gate, verification gates, plumbing a language, MCP-only deployment), a greenfield-from-SDD guide, the Lean arc (the trust base, two gap guides, models-meet-proofs, and what only execution shows), the six-gate security admission, an Imandra adoption map (what deixon could take from CodeLogician's paper, and where it should not go), deeper change review (instruction–code blends, branch conditions, `@assume`, and behaviour within bounds), and release machinery (a publish decision asset, lockstep trailers, and a guard with a wall-clock budget). Written in the style of the author's [ai4sgfinder](https://ashitpatel.github.io/ai4sgfinder/) and [lesson-scaffold-builder](https://ashitpatel.github.io/lesson-scaffold-builder/) series.

## Layout

- `blog/` — the Jekyll site (minima theme, `series` navigation). Posts in `_posts/`, in series order.
- `evidence/` — the primary sources for the worked examples, vendored so they stand alone:
  - `pool/` — the greenfield worked example: settled requirements, `Pool.tla`/`Pool.cfg`, `pool.als`, acceptance scenarios, answers file, `replay.py`.
  - `kombu/` — the structural story, regenerated for this series: the full Alloy model + run log, and the base/head trees with the golden model (the saved, approved properties later changes are checked against) and the review verdict (`review.json`) behind the structural drift demo — drift meaning the code moving away from what was checked.
  - `engines/` — the second-engine spike reports.
  - `manual/` — the bot-teams guide.

  The benchmark and run records behind the evaluation posts are kept privately; ask the author for access.

## Preview

```bash
cd blog
bundle exec jekyll serve   # or: jekyll serve
```

## Publish

Push this directory as a GitHub repository with Pages enabled (Jekyll, `blog/` as the source or the repo root — adjust accordingly). If the repository is not named `deixon-blog`, update `baseurl` in `blog/_config.yml` (one line) to match.

## License

Apache 2.0 (`LICENSE`). Vendored evidence keeps its sources' provenance: code trees from the named upstream projects (kombu: BSD-3-Clause — see `evidence/kombu/LICENSE-ATTRIBUTION.md`, which carries the upstream licence and copyright and notes that the head tree carries a constructed demo regression).

# Writing rules for posts in this series

These rules are enforced in part by `python3 scripts/check.py` (the banned-phrase
list) and in part by reading. When in doubt, state the fact and stop.

## Facts

- Give facts with a URL and a date. A claim without a source is a draft.
- Keep vendor claims separate from verified results. Say who claims what,
  and what was actually checked, by whom, and when.
- Keep the series notes and their dates. Keep the evidence notes; links to
  runs, packets and scores stay as written.
- No private paths, no personal data, no absolute paths from a local machine.

## Measured figures (owner direction, 2026-12-23)

- A post states a measured efficacy figure (recall, precision, a pass
  rate, an agreement score, any rate with a numerator) only when the tool
  registry (`docs/claims.md` in deixon-dev/deixon) carries the matching row
  at Measured grade or better. Demonstrated-grade claims name the worked
  example; Experimental-grade claims keep "can" /
  "tested; no real-world use reported yet" wording.
- Figures already published stay as written with their dates; new figures
  wait for the grade, and results held for the paper (the comparison
  figures, frozen-set detection rates with uncertainty bands) wait
  for the paper.
- When unsure whether a number is a measured figure, cut it and ask.

## Product names

- A third-party product name appears nominatively: to identify the product.
  Naming a product does not imply endorsement, and implies no ranking.
- Say what the product does and how it relates to deixon. Do not say what
  it is worth.

## Comparing with another product (owner ruling, 2026-12-22)

This rule binds writers and reviewers alike. A post that compares deixon
with a specific named product — a deep dive, an adoption map, or a landscape
entry — must keep this directionality:

- **Open with where each tool shines.** The first section of the post
  (immediately after the italic series header) is "Where each shines": one
  scenario or purpose where the other product is strongest — or describes
  itself as strongest — and one where deixon is strongest, stated as plainly
  for the other product as for deixon. The critique, if any, comes after
  that section, never before it.
- **State their strength in their own best terms first.** Distinct scenarios
  and purposes, not a ranking: the reader should finish the opening able to
  say which tool fits which job, even in closely adjacent areas.
- **Criticise mechanisms and evidence, never motives.** A caveat about a
  paper or a benchmark is stated narrowly from the source's own text (quote
  it, cite the section), and ends where the source ends. No logo or
  deployment scepticism, no "circular"/"by construction" scoring language
  unless the source's own definition is quoted beside it.
- **Never imply borrowed lineage.** Do not write that Deixon borrowed,
  adopted, or took machinery, code, or algorithms from another product —
  it has not, and the comparison suggests questions, never implementations.
  If a Deixon mechanism answers the same question as a competitor's, say
  so ("answers the same question… with its own checker"), and where the
  distinction matters, state it once, plainly: no competitor code,
  algorithm, or model is used. "Analogue" and "borrow" are banned in this
  sense.
- **No scare labels.** "Vendor claim" is banned (enforced by check.py); say
  "company-reported" or name who claims what. The same restraint applies to
  our own claims: unscoped completeness or deployment language is out for
  every vendor, including deixon.
- **Why:** a competitor has a commercial interest and a reputation; a post
  that reads as promoting deixon by criticising a named rival carries libel
  and reputation risk even when its facts are right. Truth is the defence
  only when every load-bearing claim is precisely sourced — so source it,
  or cut it.

Reviewers: a comparison post without the opening shines section, or with
critique preceding it, goes back before any prose polish. `scripts/check.py`
enforces the section's presence for the comparison posts it knows; new
comparison posts must be added to that list in the same commit.

## Funding and valuation

- No funding or valuation amounts. No round names tied to money, no dollar
  figures tied to a raise, a valuation, or financing.
- Such figures date quickly, cannot be sourced well, and add nothing to
  whether a tool works. Leave them out entirely.

## Framing

- No hype or judgemental framing. Removed examples that must not return:
  moonshot, worth watching, worth noting, revolutionary, game-changer,
  best-in-class, world-class, 10x faster.
- The same applies to softer forms: maximal, best, closest, and similar
  words that rank or praise instead of describing. Describe the behaviour;
  let the evidence carry any conclusion.

## Sentences and jargon

- Plain, short sentences. One claim per sentence where possible.
- Gloss jargon on first use, with a small example. A reader should not need
  another document open to follow the post.

## Before committing

- Run `python3 scripts/check.py`. It must end with
  `40 posts checked, 0 failure(s)` (the count grows as posts are added).
- A banned-phrase failure means the wording goes back to a fact, not that
  the phrase belongs on an exception list.

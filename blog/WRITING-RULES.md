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

## Product names

- A third-party product name appears nominatively: to identify the product.
  Naming a product does not imply endorsement, and implies no ranking.
- Say what the product does and how it relates to deixon. Do not say what
  it is worth.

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
  `37 posts checked, 0 failure(s)` (the count grows as posts are added).
- A banned-phrase failure means the wording goes back to a fact, not that
  the phrase belongs on an exception list.

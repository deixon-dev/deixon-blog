#!/usr/bin/env python3
"""Structural checks for the blog: front matter, series nav, cross-refs, evidence links, content rules.

Usage: python3 scripts/check.py   (exit 0 = all green)
"""
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS = sorted((ROOT / "blog" / "_posts").glob("*.md"))
failures = []

# Frozen evidence is byte-pinned, not allowlisted: run43-SCORES.json leaks
# absolute paths from the run that produced it, but its sha256 is published
# in part 22, so the file itself is untouchable. The exemption below holds
# only for these exact bytes; any edit re-arms the leak check AND fails for
# breaking the published hash.
FROZEN_LEAK_EXEMPT: dict[str, str] = {}   # run43's records moved to the private evidence store (2026-11-23)


def fail(msg):
    failures.append(msg)
    print(f"FAIL: {msg}")


parts = {}
for p in POSTS:
    t = p.read_text()
    if not t.startswith("---"):
        fail(f"{p.name}: missing front matter")
        continue
    fm = t.split("---")[1]
    for k in ("title:", "description:", "layout: post", "series: deixon", "date:", "part:"):
        if k not in fm:
            fail(f"{p.name}: front matter lacks {k}")
    m = re.search(r"^part:\s*(\d+)\s*$", fm, re.M)
    if m:
        parts[int(m.group(1))] = p
    _fm_date = re.search(r"^date:\s*(\S+)", t, re.M)
    if _fm_date and _fm_date.group(1) != p.name[:10]:
        fail(f"{p.name}: front-matter date {_fm_date.group(1)} != filename date {p.name[:10]} (Jekyll uses the front-matter date)")
    if "{% include series.html %}" not in t:
        fail(f"{p.name}: missing series nav include")

names = {p.stem for p in POSTS}
LINKED = POSTS + [ROOT / "blog" / "index.md", ROOT / "blog" / "about.md"]
for p in LINKED:
    text = p.read_text()
    for m in re.finditer(r"(?<!\{\{ site\.baseurl \}\})\{% post_url ([\d\-a-z]+) %\}", text):
        fail(f"{p.name}: bare post_url {m.group(1)} (missing {{{{ site.baseurl }}}} prefix)")
    for ref in re.findall(r"post_url ([\d\-a-z]+)", text):
        if ref not in names:
            fail(f"{p.name}: post_url {ref} resolves to nothing")

if sorted(parts) != list(range(1, len(POSTS) + 1)):
    fail(f"part numbers are not 1..{len(POSTS)}: {sorted(parts)}")
for n, p in parts.items():
    if f"Part {n} of {len(POSTS)}" not in p.read_text():
        fail(f"{p.name}: header is not 'Part {n} of {len(POSTS)}' for part {n}")

nav = (ROOT / "blog" / "_includes" / "series.html").read_text()
if 'sort: "part"' not in nav:
    fail('series.html: nav must sort by "part" (filenames share dates, so path order is not series order)')

for p in POSTS:
    for m in re.findall(r"deixon-blog/(?:tree|blob)/main/([^)]*)", p.read_text()):
        if not (ROOT / m).exists():
            fail(f"{p.name}: evidence link {m} missing")

# Content guardrail (see blog/WRITING-RULES.md): no hype/judgemental framing and
# no funding/valuation figures in posts. Patterns are case-insensitive and
# conservative: "valuations?" uses word boundaries so "evaluations" never hits,
# Series [A-D] must sit near a funding word, and dollar+million/billion/M/B
# amounts must be tied to raised/funding/valuation/financing.
BANNED_PATTERNS = [re.compile(pat, re.I) for pat in (
    r"\bmoonshots?\b",
    r"\bworth\s+watching\b",
    r"\bworth\s+noting\b",
    r"\brevolutionary\b",
    r"\bgame[-\s]changers?\b",
    r"\bbest[-\s]in[-\s]class\b",
    r"\bworld[-\s]class\b",
    r"\bclosest\b",
    r"\bclosest[-\s]neighbou?rs?\b",
    r"\bnearest\b",
    r"\bearns?\s+that\s+claim\b",
    r"\bbest\s+for\b",
    r"\bbest\s+in\s+a\s+pilot\b",
    r"\b10x\s+faster\b",
    r"\bvaluations?\b",
    r"\bSeries\s+[A-D]\b[^.\n]{0,60}?\b(?:funding|financing|round|raised|valuation)\b",
    r"\b(?:funding|financing|round|raised|valuation)\b[^.\n]{0,60}?\bSeries\s+[A-D]\b",
    r"\braised\b(?:\s+[\w'’\-]+){0,2}\s+\$\s*[\d][\d,]*\.?\d*\s*(?:million|billion|M|B)?\b",
    r"\$\s*[\d][\d,]*\.?\d*\s*(?:million|billion|M|B)\b[^.\n]{0,60}?\b(?:raised|funding|valuation|financing)\b",
    r"\b(?:raised|funding|valuation|financing)\b[^.\n]{0,60}?\$\s*[\d][\d,]*\.?\d*\s*(?:million|billion|M|B)\b",
)]

# Self-test: a banned sample must hit, an "evaluations" sample must not.
for _sample, _want_hit in (
    ("A moonshot worth watching", True),
    ("It raised $10 million in a Series A funding round.", True),
    ("Setup only: a closeStatements call helps here.", False),
    ("evaluations were blinded and frozen", False),
    ("the closest neighbor earns that claim; best for pilots", True),
):
    _hit = any(pat.search(_sample) for pat in BANNED_PATTERNS)
    if _hit != _want_hit:
        fail(f"check.py: banned-phrase self-test failed for {_sample!r}")

for p in POSTS:
    _hits = []
    for pat in BANNED_PATTERNS:
        for m in pat.finditer(p.read_text()):
            _hits.append((m.start(), m.end(), re.sub(r"\s+", " ", m.group(0)).strip()))
    # Overlapping patterns (e.g. "raised $10 million" inside a funding sentence)
    # report once, at the longest match; remaining hits print in document order.
    _kept = []
    for h in sorted(_hits, key=lambda h: h[1] - h[0], reverse=True):
        if not any(h[0] < k[1] and k[0] < h[1] for k in _kept):
            _kept.append(h)
    for _, _, phrase in sorted(_kept):
        fail(f"{p.name}: banned phrase '{phrase}'")

# Comparison directionality (blog/WRITING-RULES.md, owner ruling 2026-12-22):
# every post that compares deixon with a named product opens, as its first
# "##" section (immediately after the italic series header), with
# "## Where each shines" — before any critique. The post that carries the
# series note explaining the removed scare-label is exempt from the label ban
# only inside that note's own sentence.
COMPARISON_POSTS = {
    "2026-11-18-specula-deep-dive.md",
    "2026-11-19-imandra-deep-dive.md",
    "2026-11-20-harness-deep-dive.md",
    "2026-12-16-imandra-what-deixon-could-adopt.md",
}
for _name in COMPARISON_POSTS:
    _p = ROOT / "blog" / "_posts" / _name
    if not _p.exists():
        fail(f"comparison post {_name} is missing (update COMPARISON_POSTS)")
        continue
    _heads = [ln.rstrip() for ln in _p.read_text().splitlines() if ln.startswith("## ")]
    if not _heads or _heads[0] != "## Where each shines":
        fail(f"{_name}: first section must be '## Where each shines' "
             f"(blog/WRITING-RULES.md, comparison directionality); found "
             f"{_heads[0] if _heads else 'no section'!r}")

for p in POSTS:
    _t = p.read_text()
    for m in re.finditer(r"vendor claim", _t, re.I):
        _line = _t[max(0, _t.rfind("\n", 0, m.start()) + 1):_t.find("\n", m.end())]
        if "Series note" in _line or "without the earlier" in _line:
            continue
        fail(f"{p.name}: scare label 'vendor claim' (say 'company-reported'; "
             f"blog/WRITING-RULES.md)")

for f in list((ROOT / "blog").rglob("*.md")) + list((ROOT / "evidence").rglob("*.md")) \
        + list((ROOT / "evidence").rglob("*.json")) + list((ROOT / "evidence").rglob("*.log")):
    if "/Users/" in f.read_text():
        rel = str(f.relative_to(ROOT))
        pinned = FROZEN_LEAK_EXEMPT.get(rel)
        if pinned is not None and hashlib.sha256(f.read_bytes()).hexdigest() == pinned:
            print(f"INFO: {rel}: absolute path leak exempt (frozen bytes, sha256 {pinned[:12]}...)")
        else:
            fail(f"{rel}: absolute path leak")

for rel, pinned in FROZEN_LEAK_EXEMPT.items():
    f = ROOT / rel
    if f.exists() and hashlib.sha256(f.read_bytes()).hexdigest() != pinned:
        fail(f"{rel}: frozen evidence changed; published sha256 {pinned[:12]}... no longer matches")

print(f"{len(POSTS)} posts checked, {len(failures)} failure(s)")
sys.exit(1 if failures else 0)

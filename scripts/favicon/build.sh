#!/bin/sh
# Rebuild the delta-x favicon asset set from the SVG sources in this directory.
# Requires macOS: qlmanage renders the SVGs with local fonts, so the PNGs are
# checked in rather than regenerated in CI. Run from this directory:
#   ./build.sh ../../blog/assets
set -e
OUT="$1"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/16" "$tmp/32" "$tmp/180"
qlmanage -t -s 16 -o "$tmp/16" deltax.svg >/dev/null 2>&1
qlmanage -t -s 32 -o "$tmp/32" deltax.svg >/dev/null 2>&1
qlmanage -t -s 180 -o "$tmp/180" deltax-square.svg >/dev/null 2>&1
cp "$tmp/16/deltax.svg.png" "$OUT/favicon-16.png"
cp "$tmp/32/deltax.svg.png" "$OUT/favicon-32.png"
cp "$tmp/180/deltax-square.svg.png" "$OUT/apple-touch-icon.png"
cp deltax.svg "$OUT/favicon.svg"
python3 make_ico.py "$OUT/favicon.ico" "$OUT/favicon-16.png" "$OUT/favicon-32.png"

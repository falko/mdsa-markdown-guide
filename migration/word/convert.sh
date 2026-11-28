#!/usr/bin/env bash
# Converts the Word source of an OMG specification into Markdown clause files
# and SVG images, following the guide (written for DMN 1.7; see README.md in
# this folder for what it does, its DMN-specific parts and its known gaps):
#
#   migration/word/convert.sh SOURCE.docx SOURCE.pdf OUTDIR
#
# The PDF made from the Word document is used to cut out the figures that
# Word draws as tables or text boxes. Needs pandoc 3, python3 and poppler
# (pdftotext, pdftoppm, pdftocairo). Writes the clause files and Images/ into
# OUTDIR, which must be a new, empty directory: the conversion overwrites
# clause files and removes images, so never point it at an edited
# specification. The notes of the conversion go to OUTDIR/convert.log.
set -euo pipefail

docx=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
pdf=$(cd "$(dirname "$2")" && pwd)/$(basename "$2")
here=$(cd "$(dirname "$0")" && pwd)
out=${3:?OUTDIR (a new, empty directory) is required}
if [ -e "$out" ] && [ -n "$(ls -A "$out" 2>/dev/null)" ]; then
  echo "OUTDIR $out is not empty" >&2; exit 1
fi
mkdir -p "$out/Images"
out=$(cd "$out" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

echo "--- Markdown"
python3 "$here/unnumbered.py" "$docx" > "$work/unnumbered.tsv"
python3 "$here/subscripts.py" "$docx" "$work/source.docx"
(cd "$work" && OUT="$out" MANIFEST="$work/images.tsv" LOG="$out/convert.log" UNNUMBERED="$work/unnumbered.tsv" \
  pandoc -f docx+styles source.docx --extract-media=. -L "$here/docx2md.lua" -t plain -o /dev/null)

echo "--- Images"
python3 "$here/images.py" "$work/images.tsv" "$work" "$pdf" "$out" "$docx"
echo "--- Done: $(ls "$out"/Images/*.svg | wc -l | tr -d ' ') images, notes in $out/convert.log"

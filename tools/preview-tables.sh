#!/usr/bin/env bash
# Renders the decision tables and boxed expressions of one Markdown file, one
# per page, with the filters of the build, to check them against their figures
# quickly (a full build takes several minutes):
#
#   tools/preview-tables.sh 08_Decision_Table.md [OUTDIR]
#
# Writes OUTDIR/<file>-NN.png (default OUTDIR: build/preview) and prints LaTeX
# errors, if any. Needs Docker, the image built by `make` (omg/mdsa.pandoc),
# the core checkout in .ci/mdsa-omg-core (also made by `make`, or set CORE),
# and pdftoppm (poppler).
set -euo pipefail

repo=$(cd "$(dirname "$0")/.." && pwd)
file=$1
out=$(mkdir -p "${2:-$repo/build/preview}" && cd "${2:-$repo/build/preview}" && pwd)
core=$(cd "${CORE:-$repo/.ci/mdsa-omg-core}" && pwd)
image=${IMAGE:-omg/mdsa.pandoc:latest}
name=$(basename "$file" .md)

# The notation tables (HTML tables of class dmn-...), each with its caption,
# outside code blocks
python3 - "$repo/$file" "$out/$name.md" <<'PY'
import re, sys
src = open(sys.argv[1]).read().split('\n')
out, i, fence = [], 0, False
while i < len(src):
    line = src[i]
    if line.startswith('```'):
        fence = not fence
    elif not fence and re.match(r'\s*<table class="dmn-', line):
        caption = ''
        for k in range(i - 1, max(i - 4, -1), -1):
            if src[k].startswith('###### Table:'):
                caption = src[k][len('###### Table:'):].strip()
                break
        depth, block = 0, []
        while i < len(src):
            block.append(src[i])
            depth += len(re.findall(r'<table[\s>]', src[i])) - src[i].count('</table>')
            i += 1
            if depth <= 0:
                break
        out += ['**' + (caption or '(no caption)') + '**', ''] + block + ['', '\\clearpage', '']
        continue
    i += 1
open(sys.argv[2], 'w').write('\n'.join(out))
PY

# A small document with the definitions the tables need
{
  echo '\documentclass{article}'
  echo '\usepackage[letterpaper,margin=1in]{geometry}\usepackage[T1]{fontenc}'
  echo '\usepackage{xcolor,graphicx,listings,newunicodechar,twemojis,helvet,soul,hyperref}'
  grep -v '^\$' "$core/pandoc-preamble.latex" | grep -v 'common.latex'
  echo '\providecommand{\passthrough}[1]{#1}'
  sed -n '/lstdefinelanguage{FEEL}/,/sensitive=true}/p' "$repo/_Specification_AuthorSettings.tex"
  grep -E '^\\(definecolor|newunicodechar)' "$repo/_Specification_AuthorSettings.tex"
  echo '\pagestyle{empty}\begin{document}'
  echo "\\input{$name.tex}"
  echo '\end{document}'
} > "$out/$name-wrap.tex"

from=$(grep '^from:' "$core/omgLaTeX.yaml" | cut -d' ' -f2)
docker run --rm -v "$repo:/s:ro" -v "$core:/core:ro" -v "$out:/o" -w /o --entrypoint bash "$image" -c "
  pandoc $name.md -f '$from' --syntax-highlighting=idiomatic -L /core/html-tables.lua -L /s/specification.lua -L /core/tables.lua -t latex -o $name.tex &&
  pdflatex -interaction=nonstopmode $name-wrap.tex > /dev/null; grep -A4 '^!' $name-wrap.log | head -20; true"
rm -f "$out/$name"-[0-9]*.png
pdftoppm -r 90 -png "$out/$name-wrap.pdf" "$out/$name"
echo "$(ls "$out" | grep -c "^$name-[0-9]*\.png") tables in $out"

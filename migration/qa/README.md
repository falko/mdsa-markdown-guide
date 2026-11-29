# Checking a migrated specification

`pdf-text-diff.py` compares the text of the original PDF with the PDF built
from the Markdown, word by word, without the layout:

```bash
migration/qa/pdf-text-diff.py ORIGINAL.pdf 0,770 build/NEW.pdf 60,740 report.md
```

The two numbers per PDF are the top and bottom of the page body in points
(text above and below is running headers and footers); find them with
`pdftotext -f 40 -l 40 -bbox-layout FILE.pdf -`. It needs Python 3,
`pdftotext` (poppler) and GNU `diff`, and takes seconds.

The report (Markdown) groups the differences: changed words to review, text
that occurs elsewhere (reordered table cells), generated numbers, punctuation
only, moved text; and conversion artifacts in the new PDF. How to use it in a
migration is described in the skill
[`omg-spec-migration`](../../skills/omg-spec-migration/SKILL.md), section
"Verification".

For DMN 1.7 Beta 1 (270 pages from Word, 257 from Markdown) it found, among
about 1,700 differences, references printed as "clauses Clause 6" and "rule
38, rule 39" (fixed in `mdsa-omg-core`), grammar rules with doubled quotes
from the converter, character literals with quotes curled the wrong way, and
apostrophes in code printed curly (`upquote=true` for `listings`).

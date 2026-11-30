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

Two more checks use the same page settings:

```bash
migration/qa/grammar-compare.py ORIGINAL.pdf 0,770 build/NEW.pdf 60,740
migration/qa/code-compare.py ORIGINAL.pdf 0,770 *.md
```

`grammar-compare.py` finds the grammars (rules numbered from 1, "1. expression
= ...") in both PDFs and compares them rule by rule: number of rules, names and
right-hand sides. `code-compare.py` looks up every code block and inline code
span of the Markdown in the text of the original and lists those that do not
occur there.

The report (Markdown) groups the differences: changed words to review, text
that occurs elsewhere (reordered table cells), generated numbers, punctuation
only, moved text; and conversion artifacts in the new PDF. How to use it in a
migration is described in the skill
[`omg-spec-migration`](../../skills/omg-spec-migration/SKILL.md), section
"Verification".

For DMN 1.7 Beta 1 (270 pages from Word, 257 from Markdown), all 105 grammar
rules matched, 1,156 of 1,165 code spans occurred in the original PDF (the
other 9 explained; against the Word source, `code-compare.py SOURCE.docx -
*.md`, all but 2 of 1,167, both explained), and the text comparison found, among
about 1,700 differences, references printed as "clauses Clause 6" and "rule
38, rule 39" (fixed in `mdsa-omg-core`), grammar rules with doubled quotes
from the converter, character literals with quotes curled the wrong way, and
apostrophes in code printed curly (`upquote=true` for `listings`).

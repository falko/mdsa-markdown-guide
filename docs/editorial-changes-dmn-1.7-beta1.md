# DMN 1.7 Beta 1 in Markdown: editorial changes

**Draft.** For the task force to confirm that the Markdown source carries the
content of DMN 1.7 Beta 1 (dtc/2026-06-01) as adopted, with the editorial
changes listed here, as the base for DMN 1.8.

The PDF built from the Markdown differs from the one made from the Word
document in layout: fonts, page size and breaks, table and figure style,
running headers, the order of caption and table. Layout is not listed here.
What is listed are the changes to the text that the migration makes on
purpose. Errors of 1.7 Beta 1 that were found during the migration are listed
separately in [errata-dmn-1.7-beta1.md](errata-dmn-1.7-beta1.md).

## Changes made on purpose

| Change | Example (1.7 Beta 1 → Markdown) | Why |
|---|---|---|
| Numbers of figures and tables are generated per clause | "Figure 8-6", "Table 58" → "Figure 8.2", "Table 10.45" | The OMG template numbers them; references are links and cannot go stale |
| Figures that show decision tables or boxed expressions are tables in the DMN notation | "Figure 8-6: Rules as rows - example" → "Table 8.2: Rules as rows - example"; references "Figure" → "Table" | The content of the figure can be read, searched, diffed and reviewed |
| Captions below tables | | OMG style |
| Section references are generated | "clause 6", "section 13.3" → "Clause 6", "13.3" | References are links; the PDF prints the number |
| Grammar rules and their alternatives are numbered automatically | alternatives "2.a", "2.b" → "2.i", "2.ii"; "rule 49c" → "rule 49.iii" | Rules are referenced by links and renumber themselves |
| Expressions, names and XML in the text are code | `date and time("2012-12-24T23:59:00")` in a code font | FEEL and XML in the text are distinguishable from prose |
| Code uses straight quotes | `“HIGH”` → `"HIGH"` | Code must be valid FEEL or XML |
| References (Clause 3) in the bibliography style of the template | "Business Motivation Model (BMM), Version 1.2, ..." → "[BMM] Business Motivation Model (BMM). Version 1.2. ..." | Citations are generated from `specification.bib` |
| Layout notes removed | "This page intentionally left blank." | Layout |
| Title page and copyright pages from the OMG template | | Template |

## How this was checked

1. **Build**: `make check` passes: no undefined references, citations or
   labels, and every link text matches the title or caption of its target.
2. **Text**: a word-by-word comparison of the text of both PDFs, without
   layout (`migration/qa/pdf-text-diff.py` in
   https://github.com/falko/mdsa-markdown-guide). Of about 1,680 differences,
   about 1,300 are sorted automatically: moved text (captions below tables),
   table cells read in another order, generated numbers, punctuation and
   spacing, and the changes listed above. The remaining rows ("lost" and
   "changed", about 270) were classified one by one by agents against both
   PDFs and the Markdown: every one is present in the new PDF, one of the
   changes above, or an erratum; the faults they found are fixed.
3. **Normative keywords**: SHALL (159), SHALL NOT (14), MUST (36), MUST NOT
   (1), SHOULD (21), MAY (28), REQUIRED (2): the same counts in both PDFs.
4. **Grammars**: all 37 S-FEEL and 68 FEEL rules are identical, rule by rule
   (`grammar-compare.py`).
5. **Code**: 1,156 of the 1,165 code spans of the Markdown occur verbatim in
   the 1.7 Beta 1 text (`code-compare.py`); the other 9 are table cells that
   the PDF text reads in another order, the XML of Figure 12-36 (an image in
   1.7, now a listing), and two notational changes (the commas in 7.2.2.1 are
   outside the quotes of `"HIGH"`, `"DECLINE"`; `<DMN:Definitions>` in 13.1,
   printed "<DMN Definitions>" in 1.7). Compared with the Word source of 1.7 Beta 1
   instead of its PDF (`code-compare.py SOURCE.docx - *.md`), 1,165 of 1,167
   code spans occur verbatim: what the PDF text had lost (subscripts,
   underlined code, `<DMN:Definitions>`) is there. The two others are the
   commas of 7.2.2.1 and the XML of Figure 12-36, whose listing was checked
   against the image line by line (all ids, names and the nesting agree).
6. **References**: each figure and table number of 1.7 maps to one number in
   the Markdown, except where 1.7 itself refers to the wrong table (listed in
   the errata).
7. **Notation tables**: the 93 decision tables and boxed expressions that were
   figures were compared with the figures as images, table by table.
8. **To do**: the editors review the new PDF against the old one.

Faults found by these checks and fixed: references printed as "clauses Clause
6" and "grammar rule 38, rule 39"; quotes doubled by the conversion in four
grammar rules; the alternatives of rule 66 typed as text; character literals
with quotes curled the wrong way; apostrophes in code printed curly; table
cells starting with "(a)" printed as lists; a table split in two; the caption
of Figure 12-36 missing; two paragraphs split in two; a stray block quote;
stray underscores and spaces; three references with http instead of https.

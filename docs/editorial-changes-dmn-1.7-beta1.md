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

1. The build (`make check`) has no undefined references, citations or labels,
   and every link text matches the title or caption of its target.
2. A word-by-word comparison of the text of both PDFs, without layout
   (`migration/qa/pdf-text-diff.py` in
   https://github.com/falko/mdsa-markdown-guide), lists every difference. Of
   about 1,660 differences, about 1,130 are moved text (captions below
   tables), table cells read in another order, generated numbers, or only
   punctuation and spacing. About 530 are changed words: most are the changes
   above, or text of notation figures that is now table text. **To do:** each
   remaining row is reviewed and either assigned to a change above, listed as
   an erratum, or fixed in the Markdown.
3. **To do:** an agent compares each page pair as images (figures, notation
   tables), then the editors review the new PDF against the old one.

Problems the comparison found and that were fixed: references printed as
"clauses Clause 6" and "grammar rule 38, rule 39"; grammar rules with quotes
doubled by the conversion; character literals whose quotes were curled the
wrong way; apostrophes in code printed curly.

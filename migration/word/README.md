# Word to Markdown converter

Converts the Word source (`.docx`) of an OMG specification into Markdown clause
files and SVG images for the containerized MDSA pipeline. It was written for DMN
1.7 Beta 1 and used once: DMN's Markdown was then edited by hand and by agents
to follow conventions decided later (see the guide, and
[`skills/omg-spec-migration`](../../skills/omg-spec-migration/SKILL.md) for the
whole migration). It is kept here to be updated and reused for other
specifications (SDMN, SCE). Its output is a starting point, never the result.

```bash
migration/word/convert.sh SOURCE.docx SOURCE.pdf OUTDIR
```

OUTDIR must be a new, empty directory. Never run the converter over an edited
specification: it overwrites clause files and removes images.

Needs pandoc 3, python3 and poppler (`pdftotext`, `pdftoppm`, `pdftocairo`).
The PDF made from the Word document is used to cut out figures that Word draws
as tables or text boxes.

## Files

| File | Does |
|---|---|
| `convert.sh` | Runs the steps below in order |
| `unnumbered.py` | Lists headings whose numbering Word switched off |
| `subscripts.py` | Marks runs that Word shows as subscripts only by a smaller font (e₁) |
| `docx2md.lua` | Pandoc filter that writes the clause files: captions, figures, tables, references as links, grammars, code, file splitting |
| `restore-code.py` | After the conversion: names that Word sets in Courier in running text (metamodel classes and attributes) as inline code |
| `images.py` | Writes the images: SVGs, PNG/JPEG wrapped in SVG, Word groups combined, figures cut from the PDF |

## DMN-specific parts

Generic for any OMG specification in Word: the front end (Word styles, VML
groups, subscripts), captions and their pairing with figures and tables,
references as links, GitHub anchors, the table writer, file splitting.

Tuned for DMN, to move into a profile per specification:

- clause files and front matter: `clause_file` (Clause 3 skipped), front-matter
  style names, `07+_Technical_Content.tex` from Clause 5 on, annex letters A–B,
  annex footnotes, the ANNEXES heading
- caption numbering patterns (`Figure 8-6`, tables numbered through the
  document)
- FEEL: `grammar_part` (`09_` is S-FEEL), the `feel` class for code in `10_`
  and `11_`, the word list in `script_filter`
- the glossary (Annex B) as a definition list
- the crop margins of the PDF in `images.py` (`write_crop`), and the caption
  pattern in `find_caption`

## Regression test

Run on the Word source of DMN 1.7 Beta 1 (`DMN_1.7_Beta_1_v2_clean_for_markdown.docx`,
not in any repository; ask the DMN task force) and the published PDF, the
converter reproduces the Markdown of the `dmn-1.7` commit `9337cd2` (the last
one before the edits by hand), checked in November 2026 with the pandoc of the
pipeline image:

- the clause files except one paragraph in Clause 10 ("from decimal to
  integer"): now a continuation of its list item, as in Word, then a block
  quote;
- 189 of 201 images byte for byte; the 12 cut from the PDF differ only in
  the rounding of glyph outlines (another poppler version).

After a change to the converter, run it again on the same files and compare
with that commit; every difference should be one the change intended.

## Known gaps

What the converter does not yet do as the guide asks today; each was fixed by
hand or by agents in DMN. Effort estimates are for an agent.

| Convention | Today | Change | Effort |
|---|---|---|---|
| Layout from the OMG templates | Word column widths kept in `convert_table`; image sizes from Word | Drop column widths; images at natural size; crop margins from configuration | small |
| Generated numbers | Template headings get typed numbers (`fixed`); "Figure" before a link to a figure that became a table stays | Link to files without typed numbers; drop the word for tables | small |
| Unnumbered headings | Writes `{-}` for the preface, ANNEXES and Word-unnumbered headings | No marker in `00_*` files; number the others by default and list them for review (numbered heading, bold paragraph or note) | small |
| HTML tables | Cells written as blank-line Markdown blocks | Simple cells inline, with `<em>`, `<strong>`, `<code>`, `<br>` (text between tags is literal) | small |
| Notation tables | Word tables captioned as figures are cut from the PDF as images | A profile hook that writes them as notation tables (needs cell shading and borders from the docx XML) | medium–large |
| Code | Language only by file (`feel`); XML in prose stays escaped text | ```` ```xml ```` for XML (also runs of quoted XML lines), `<elem>` in prose as inline code, ASCII in all code, a profile hook for FEEL | medium |
| Grammars | Alternatives `-a`, `-b`; unreferenced anchors removed; typed start numbers ("45."); Grammar Rule columns not linked | Anchors on every rule, `-i`, `-ii`; always `1.`; Grammar Rule cells as number links; accept "49c" | small–medium |
| Code in running text | Courier runs (metamodel names) become plain text | `restore-code.py` restores them afterwards; part of the converter instead | small |
| Characters | No list of characters without a glyph | Report them per text and code; draft `\newunicodechar` lines and one `literate` list | small |
| Word line breaks | Two trailing spaces; split paragraphs and list items stay split | Join and log | medium |
| Links glued to the next word | Not handled | Insert a space and log | small |
| Figures under the wrong caption | A heuristic exists but missed four in DMN | A contact sheet (caption, image, PDF page) for review | small–medium |
| Errata | No list | `errata-candidates.md`: suspicious characters, hyphen-space patterns, duplicate numbers, unresolved references | small |
| Citations | Clause 3 skipped, no `.bib`, `[XSD]` stays text | Draft `.bib` from Clause 3; `[LABEL]` to `[@key]` via a mapping | medium |

Bugs: `convert_table` uses `current.heading` before `current` is declared (a
table row with an image and no text crashes the conversion); `grid` is never
called.

## Plan

Update the converter at the start of the next migration, with that
specification's `.docx` as the test case (none of the changes can be tested
without a source): fix the gaps above, split it into a generic part and a
profile per specification (hooks for clause files, caption patterns, code
languages, grammars, notation tables; DMN's profile pairs with its
`specification.lua`), and add the review reports. About 15–20 hours of agent
work; notation tables from Word tables and citations about 10 more.

What stays manual: transcribing notation that is only a picture (78 of 90 in
DMN), deciding which text is code, figure or table, the headings Word left
unnumbered, errata, and checking the content against the source PDF.

BPMN (from PDF) would need a PDF front end that produces the same pandoc AST
(headings by numbering and font, no running headers, joined hyphenation, lists,
tables across pages); the middle, the writer, the reports and the PDF figure
cutting of `images.py` carry over. Ask OMG for the original source first.

---
name: omg-spec-migration
description: Migrate an existing OMG specification (from Word .docx, or from PDF) to Markdown for the MDSA pipeline. Use when setting up a specification repository from an existing document, running or updating the Word converter, converting figures of notation into tables, cleaning up converted Markdown, or checking a migrated specification against its source.
---

# Migrating an OMG specification to Markdown

The goal is the same specification, content for content, written the way the
guide (https://github.com/falko/mdsa-markdown-guide) writes Markdown, so that
reviewers can work on GitHub and the PDF comes from the OMG LaTeX templates.
Read the skill `omg-markdown-authoring` first: everything there applies to the
result. DMN 1.7 Beta 1 was migrated this way; its repository is the worked
example.

## What a migration keeps and what it drops

- **Keep the content exactly**: text, rules, examples, figures, tables,
  references. Do not improve wording, fix the specification's errors silently,
  or reorder. A migration is reviewed by diffing meaning against the source.
- **Drop the formatting**: Word styles, fonts, colors, spacing, column widths,
  image sizes, page breaks, manual numbering, "keep with next", section breaks,
  landscape pages. The OMG LaTeX templates decide layout; the PDF will look
  different from the old one, and that is intended. Never add LaTeX or HTML to
  imitate the old look.
- **Fix conversion artifacts**: split paragraphs, line breaks inside sentences,
  links glued to words, curly quotes in code, wrong characters from fonts
  (Symbol, Wingdings), numbers typed into headings or captions.
- **Errors in the specification itself** (a wrong reference, a typo in a
  rule, a figure that contradicts the text): keep them, unless they are
  obviously conversion-like (a wrong character), and list every one in
  `docs/errata-<spec>-<version>.md` with clause, quote, problem and proposed
  fix, marked "fixed in the Markdown" where it was fixed. These become issues
  for the next revision.

## Phases

### 1. Sources and repository

- Get the editable source (`.docx`) and the PDF made from it. For a
  specification only available as PDF, ask OMG for the source first; a PDF
  front end is a much larger job (see `migration/word/README.md`, BPMN).
- Create the repository as the guide's README describes under "Starting a
  specification": the containerized template, metadata in
  `_Specification_Setup.tex`, a `Specification_Template.tex` only if the
  structure differs from the template's (e.g. no Terms clause), settings in
  `_Specification_AuthorSettings.tex`. Keep the specification's own copyright
  holders and years.

### 2. Conversion

- Run the converter (`migration/word/convert.sh SOURCE.docx SOURCE.pdf OUTDIR`)
  into a new, empty directory, then copy the clause files and images into the
  repository. Never run it over edited Markdown. Read its README first: it lists
  what it does not yet do as the guide asks; update it before a migration if
  the gaps cost more by hand than to fix (it has a plan and estimates).
- Build at once (`make check`) and fix what stops the build before anything
  else: undefined references, characters without a glyph, LaTeX errors.

### 3. Inventory

Before editing, list per clause (a table in a scratch file, not in the
repository):

- figures that are pictures of notation which the specification defines as
  tables (DMN: decision tables, boxed expressions), to become notation tables;
- figures that are diagrams (stay images, SVG);
- code: which text is code, in which language (XML, a grammar, an expression
  language), in prose and in tables;
- grammars and their references;
- headings the source does not number, captions without a number, tables
  without captions;
- characters outside ASCII in code, characters without a glyph in text.

Count figures, tables, captions, headings and references in the source PDF
and the converted Markdown; the counts must match at the end.

### 4. Conventions, clause by clause

The work splits naturally by clause file. With several agents, give each one
clause file (large clauses: one range of sections), the same written
instructions, and the inventory rows for its clause; never two agents on one
file. Each agent:

1. converts notation figures into notation tables, comparing each with its
   page in the source PDF;
2. applies the conventions: code blocks and inline code, grammar anchors and
   links, links for references, captions as `###### Table:` headings, HTML
   tables where a table needs merged cells or rich cells;
3. renders what it changed (a quick preview for notation tables, such as
   DMN's `tools/preview-tables.sh`, or the pages of a full build) and looks at
   every table and code block;
4. reports what it could not decide and the errata candidates it found,
   instead of guessing.

Review every agent's diff against the source before merging it; a second
agent comparing PDF pages of old and new works well as a check.

### 5. Verification

The question is whether any specified content was lost or changed, not
whether the PDF looks the same: layout, fonts, page breaks and what is on
which page will differ, and that is intended. Run the deterministic checks
first, so that people only confirm what the tools could not decide.

**Deterministic checks** (repeat after every round of fixes):

1. **Build check**: `make check` ends with `[check] OK: ...` and exit status
   0: no undefined references, citations or labels, no unprocessed Markdown.
   The build's warnings (link text that is not the target's title or caption,
   missing targets) must be zero or explained.
2. **Text comparison**: `migration/qa/pdf-text-diff.py` compares the text of
   the original PDF and the new one word by word, without layout. Work
   through its report:
   - *Artifacts*: fix every one in the Markdown (or the core, if it is
     generic), or explain it.
   - *Changed words*: each row is a conversion convention (Figure became
     Table, grammar alternatives a/b/c became i/ii/iii, typed rule numbers),
     an erratum, or a real loss or addition. Fix losses; list conventions and
     errata (below).
   - *Lost words*: the report counts the words of the original that occur
     nowhere in the new PDF; get this as close to zero as possible and explain
     the rest (text that was in images and is now in tables counts as added).
   - *Reordered, renumbered, format, moved*: skim; these are expected.
3. **Grammars and code**: `migration/qa/grammar-compare.py` compares the
   grammars rule by rule (every rule must match, except documented errata);
   `migration/qa/code-compare.py` checks that every code span of the Markdown
   occurs in the original (the rest: table cells read in another order,
   listings that were images, errata). Give it the Word source where there is
   one (`code-compare.py SOURCE.docx - *.md`): a PDF's text loses subscripts,
   symbols and underlined code (DMN: 2 spans left against Word, 9 against the
   PDF). Check listings that were images against the image, line by line.
4. **References**: the text comparison lists inconsistent references (an old
   figure or table number printed as two new ones, or two old ones as one).
   Each is a wrong reference, in the original or in the conversion.
5. **Counts**: headings, figures, tables, grammar rules, code examples, in the
   source and the result (e.g. `grep -c` on the Markdown against the original's
   list of figures and tables). Every caption and heading of the original
   exists.
6. **Text of code**: code is compared like text by the comparison; also check
   that all code is ASCII where the original's code was (the build reports
   typographic characters in code).

**Agent triage** of the comparison report: split the rows of the "lost" and
"changed" groups by page range among agents. Each classifies every row as
present (extracted differently), a convention, an erratum or a problem (with
file, line and fix), checking both PDFs and the Markdown, without editing.
In DMN, this found faults no check had shown (table cells starting with
"(a)", a table split in two, a missing caption, a paragraph split in two).

**Agent review**, after the checks: per clause, an agent compares the pages
of both PDFs as images (figures, notation tables, equations, anything the text
comparison cannot see) and reports differences, without fixing them.

**Human review**, last: the editors page through the new PDF next to the old
one, looking at what no tool checks: figures (right image under the right
caption, complete), notation tables against the original figures, tables that
were images, and the rows the tools left unexplained. With the checks done,
this is a final confirmation and should find little.

**Editorial changes for the record.** OMG treats an adopted specification like
source code: changes need a vote. Keep two lists for the task force:
- the conventions of the migration that change the text without changing its
  meaning (generated numbers, "Figure" to "Table" for figures that became
  tables, grammar alternative numbering, straight quotes in code, references
  printed as "Clause 6" or "6.2", bibliography style), described once each,
  with the comparison report as evidence that nothing else changed;
- the errata (`docs/errata-...md`): errors of the original found during the
  migration, each kept as it was or fixed with the editors' agreement.
The task force can then vote that the Markdown carries the adopted content,
with the editorial changes listed, as the base for the next revision.

**Baseline tag.** Tag the commit the task force adopted with the release it
carries (`dmn-1.7-beta1`). Change bar versions start there: the convenience
document of the next report is the change bar version from this tag, and the
first ballot's is the one since this tag. From then on, every commit that
changes the specification starts with its Jira key; migration commits before
the tag need none.

## Lessons from DMN

- Agents follow formatting cues of the source unless told not to: state in
  every instruction that layout comes from the template.
- Notation tables were the largest part (93 figures in DMN). Define the
  table markup and the filter first, test them on a few figures of each kind,
  then convert the rest; changing the markup afterwards means touching every
  table again.
- Convert expressions in prose to inline code in one pass with a list of
  patterns, then review the result per clause; about 1,200 expressions in DMN.
- A character mapping must produce the character's meaning (🐎 printed as a
  horse), never nothing, and code needs the mapping separately.
- Decide unnumbered headings with the specification's editors: most headings
  that Word leaves unnumbered are front matter (unnumbered automatically) or
  should be numbered; the rest become bold paragraphs.
- Run the text comparison as soon as the first build works, not at the end.
  In DMN it found what page-by-page reviews had missed: "clauses Clause 6"
  and "rule 38, rule 39" (references after "clauses" and "rules"), grammar
  rules with doubled quotes from the converter, character literals such as
  `(' ')` whose quotes were curled the wrong way (write them as inline code),
  and apostrophes in all code printed curly (set `upquote=true` for
  `listings`).
- Keep the converter output (OUTDIR) until the migration is reviewed; it is
  the reference for what the converter did and what people changed.

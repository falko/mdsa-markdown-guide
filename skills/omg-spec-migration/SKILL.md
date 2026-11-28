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

- `make check` ends with `[check] OK: ...` and exit status 0.
- The counts of phase 3 match; every caption and heading of the source exists.
- References print numbers ("Table 8.3", "Clause 9", "rule 2.i"), never "??".
- Every page of the new PDF has been looked at, at least as thumbnails:
  overflowing tables and code, empty or doubled figures, wrong captions
  (figures under the wrong caption are a common converter error).
- Text searches for leftovers: curly quotes and `…` in code, `\` escapes,
  `{-}` outside the cases that need it, typed numbers in headings or links,
  two trailing spaces (Word line breaks).
- GitHub view of a few files of each kind: tables, links, anchors.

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
- Keep the converter output (OUTDIR) until the migration is reviewed; it is
  the reference for what the converter did and what people changed.

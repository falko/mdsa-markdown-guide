# Writing OMG Specifications in Markdown: Guide and Test Suite

[![Build specification](https://github.com/falko/mdsa-markdown-guide/actions/workflows/build.yml/badge.svg)](https://github.com/falko/mdsa-markdown-guide/actions/workflows/build.yml?query=branch%3Amain)

**Latest PDF: [MDTEST_1.0.pdf](https://github.com/falko/mdsa-markdown-guide/releases/latest/download/MDTEST_1.0.pdf)**
(built from `main` by the [workflow](https://github.com/falko/mdsa-markdown-guide/actions/workflows/build.yml?query=branch%3Amain), see the [release](https://github.com/falko/mdsa-markdown-guide/releases/tag/latest))

This repository is a small but complete OMG specification, written mostly in
Markdown and built with the containerized
[MDSA](https://github.com/ObjectManagementGroup/mdsa-omg-spec) (Model Driven
Specification Authoring) pipeline. It serves two purposes:

- **An example for authors.** The PDF explains how to write OMG specifications in
  Markdown, and the Markdown files are the examples: every feature the document
  describes is also used in it.
- **A test suite for the pipeline.** Building it exercises every Markdown feature OMG
  specifications need. If a change to the pipeline breaks one, `make check` or the
  checklist in Annex A shows it.

> **This is not a template.** Do not fork it or use it as the starting point for a new
> specification; it contains test content and changes that are still under review.
> Start from the official template
> [ObjectManagementGroup/mdsa-omg-spec](https://github.com/ObjectManagementGroup/mdsa-omg-spec)
> or the containerized
> [jasonmccsmith/containerized-spec](https://github.com/jasonmccsmith/containerized-spec),
> and use this repository to look up how things are done.

## What it shows

| Feature | Markdown syntax | Example in |
|---|---|---|
| One file per clause from Clause 7 on, included automatically | `07_Title.md`, `08_Title.md`, … | [`07_Markdown_in_the_MDSA_Pipeline.md`](07_Markdown_in_the_MDSA_Pipeline.md) to [`16_Known_Limitations.md`](16_Known_Limitations.md) |
| Numbered clauses and subclauses | `# Title` (never type numbers) | [`08_Sections.md`](08_Sections.md) |
| Unnumbered headings | `## Title {-}` | [`08_Sections.md`](08_Sections.md) |
| SVG figures with captions | `![Caption](Images/file.svg)` | [`07_Markdown_in_the_MDSA_Pipeline.md`](07_Markdown_in_the_MDSA_Pipeline.md), [`09_Figures.md`](09_Figures.md), [`Images/`](Images/) |
| Captioned tables, long tables | `###### Table: Caption` before the table | [`05_Symbols.md`](05_Symbols.md), [`10_Tables.md`](10_Tables.md) |
| Links to sections, also between files: links on GitHub, section numbers in the PDF | `[Title](08_Sections.md#anchor)`, `[Title](#anchor)` | [`11_Cross-references.md`](11_Cross-references.md), all Markdown files |
| Links to figures and tables: links on GitHub, numbers in the PDF | `[Caption](Images/file.svg)`, `[Caption](10_Tables.md#table-caption)` | [`11_Cross-references.md`](11_Cross-references.md) |
| Citations, normative and non-normative | `[@DMN16]` | [`12_Citations.md`](12_Citations.md), [`01_Scope.md`](01_Scope.md), [`specification.bib`](specification.bib) |
| Terms and definitions | definition lists | [`04_Terms.md`](04_Terms.md) |
| Lists, footnotes, code | standard Markdown | [`13_Other_Elements.md`](13_Other_Elements.md) |
| Tables with merged cells, paragraphs, lists or code in cells | HTML table structure, Markdown in the cells | [`10_Tables.md`](10_Tables.md) |
| DMN decision tables (rules as rows, as columns, crosstab) and boxed expressions in the official notation | HTML table with `class` attributes, styled by [`specification.lua`](specification.lua) and [`dmn-notation.css`](dmn-notation.css) | [`10_Tables.md`](10_Tables.md) |
| Tables in table cells | HTML table in a cell of an HTML table | [`10_Tables.md`](10_Tables.md) |
| Math | `$e_1 + e_2$` | [`10_Tables.md`](10_Tables.md) |
| Grammar rules, numbered automatically, with references | numbered list, `<a id="rule-...">` anchors | [`13_Other_Elements.md`](13_Other_Elements.md) |
| FEEL code | ```` ```feel ```` | [`13_Other_Elements.md`](13_Other_Elements.md) |
| Notes | `> [!NOTE]` | [`15_Reviewing_on_GitHub.md`](15_Reviewing_on_GitHub.md) |
| Annexes | `# Title` in `A_Annexes.md` | [`A_Annexes.md`](A_Annexes.md) |
| Table of contents, lists of figures and tables | generated | — |

## Starting a specification

There is no command that sets up a Markdown specification or converts an
existing one; the setup is a copy of the template plus a few edits:

1. Copy the containerized template
   ([jasonmccsmith/containerized-spec](https://github.com/jasonmccsmith/containerized-spec))
   into a new repository. Until the changes listed under
   [Status of the pipeline changes](#status-of-the-pipeline-changes) are merged,
   take `Dockerfile`, `Makefile` and the CI workflow from this repository.
2. Set the metadata in `_Specification_Setup.tex`: name, acronym, version,
   document number, date, submitters, IRIs.
3. For each clause written in Markdown, add a `.md` file with the name of the
   template's `.tex` file (`01_Scope.md` for `01_Scope.tex`) and delete the
   `.tex` file; a `.md` file takes precedence, but two files for one clause
   confuse reviewers. Front matter files (`00_*.md`, e.g. a preface) have
   unnumbered headings.
4. Write the technical clauses as `07_Title.md`, `08_Title.md`, ... (see below).
5. Put specification-specific settings into `_Specification_AuthorSettings.tex`
   (packages, colors, character mappings; no layout, which comes from the OMG
   templates), extra LaTeX packages into
   `user-pkgs.txt`, a filter for the specification's own notation into
   `specification.lua`, and a structure that differs from the template's into a
   local `Specification_Template.tex`, which replaces the core's.
6. Build with `make pandoc check` and in CI.

Converting an existing specification is a separate step: DMN 1.7 was converted
from its Word source with the converter in [`migration/word/`](migration/word/README.md),
then cleaned up following this guide (decision tables and boxed expressions as
notation tables, FEEL as inline code, grammar anchors, XML as code blocks). The
skill [`omg-spec-migration`](skills/omg-spec-migration/SKILL.md) describes the
whole migration.

## How it works

Each clause of an MDSA specification is a file named with a two-digit clause number,
such as `01_Scope.tex`. A Markdown file with the same name (`01_Scope.md`) replaces
it. The build converts each Markdown
file to LaTeX with [Pandoc](https://pandoc.org/) and the Lua filters of
`mdsa-omg-core`, which resolve cross-references, and builds the PDF
with the OMG LaTeX templates from
[mdsa-omg-core](https://github.com/ObjectManagementGroup/mdsa-omg-core). Everything
runs in a Docker container, so no local LaTeX or Pandoc installation is needed.

The technical content starts at Clause 7, with one file per clause, named after its
two-digit number and title (`07_Markdown_in_the_MDSA_Pipeline.md`, `08_Sections.md`,
…). The build includes all files from `07_` to `99_` in name order, so adding a
clause means adding its file; the two-digit numbers keep them in clause order, also
with ten or more clauses. A specification that needs a different order can list its
clause files in `07+_Technical_Content.tex` instead.

In every Markdown file, `#` is a clause and `##` a subclause. A clause file from
Clause 7 on starts with one `#` heading, its title. Files whose clause heading comes
from the template, such as `01_Scope.md`, start with `##` or with text.

## Made for GitHub's preview

Changes are mostly reviewed in GitHub's preview of the Markdown files, and with
a public source, anyone who knows Markdown should be able to fix a typo or
propose a change with a pull request. So the pipeline reads standard Markdown
the way GitHub does:

- Nothing carries an identifier. Sections, figures and tables are referenced with
  ordinary links, with the title or caption as link text:
  - a section: a link to its heading, `[Figures](09_Figures.md#figures)`
  - a figure: a link to its image, `[Build pipeline](Images/build-pipeline.svg)`
  - a table: a link to its caption, which is a heading `###### Table: Caption`
    directly above the table, `[Abbreviations](05_Symbols.md#table-abbreviations)`

  GitHub shows and follows the links; the PDF shows the number instead ("Clause 9",
  "10.1", "Annex A", "Figure 7.1", "Table 5.1"), generated by the filter
  `crossref-links.lua` of `mdsa-omg-core`. The build warns if a link text is not
  the title or caption of its target.
- Lists and headings directly after a line of text, without a blank line, are
  lists and headings in the PDF too, as on GitHub. Before, they became plain text.
- Bare web addresses become links, and GitHub's `> [!NOTE]` blocks are supported.

[Clause 15](15_Reviewing_on_GitHub.md#reviewing-on-github) lists what GitHub shows
as typed (citations) and what to avoid because GitHub and the PDF show it
differently, such as HTML or `H~2~O`.

## Building locally

Requirements: Docker, make and git.

```bash
make pandoc check
```

This builds the Docker image (the first time takes several minutes), builds the PDF
(`MDTEST_1.0.pdf`), and checks it for undefined references and citations and for
Markdown references that Pandoc did not process. It fails if it finds any. It
also warns about layout problems: lines or tables wider than the page (with the
PDF page), text in the margin, images that no file uses, and raster images of
low resolution.
`make pandoc build run` builds the PDF without the check.

Until the Markdown pipeline fixes are merged into `mdsa-omg-core`, build with a
checkout of the branch that contains them:

```bash
git clone -b changebar-latexdiff https://github.com/falko/mdsa-omg-core ../mdsa-omg-core
make core=../mdsa-omg-core pandoc check
```


## Continuous build

The workflow [`.github/workflows/build.yml`](.github/workflows/build.yml) runs the
same `make pandoc check` on every push and pull request, using this repository's own
`Dockerfile` and `Makefile` (no separate CI image). A pull request that breaks a
feature fails the check.

- **Docker layer cache:** the image layers are kept in the GitHub Actions cache. The
  Makefile passes the latest `mdsa-omg-core` and `mdsa-tools` commits as build
  arguments, so cached layers are reused until one of them, or the `Dockerfile`,
  changes. The cache options are handed to `docker build` with the Makefile option
  `docker_build_opts`.
- **PDF:** every run keeps the PDF as the artifact `specification-pdf`. Builds of
  `main` also replace the release [`latest`](https://github.com/falko/mdsa-markdown-guide/releases/tag/latest),
  so the PDF has the stable download link at the top of this page.
- **Change bar PDF:** pull requests also get the change bar version from where
  they branched off (the artifact `changebar-pdf`), a pushed tag `ballot-*` a
  release with the clean and the change bar PDF since the previous tag, and a
  manual run with `from` and `to` any other change bar version; see
  [Change bar versions](15_Reviewing_on_GitHub.md#change-bar-versions).
- **Annotations:** in GitHub Actions, the build reports its warnings (e.g. a link
  text that is not the heading title) and `make check` errors as annotations,
  which a pull request shows on the changed lines. The Makefile passes
  `GITHUB_ACTIONS` into the container for this.

## Status of the pipeline changes

This repository needs changes to the MDSA pipeline that are proposed upstream:

- [Pull requests to mdsa-omg-core](https://github.com/ObjectManagementGroup/mdsa-omg-core/pulls?q=is%3Apr+author%3Afalko):
  fixes for SVG images, tables, annexes and local overrides, cross-references and
  citations, a preamble generated from Pandoc's own template, lists of figures and
  tables, `make check`, and reading Markdown the way GitHub does (heading anchors,
  links to headings, lists and headings without blank lines); in a second step, zero-padded clause file names and the
  automatic inclusion of the clause files from Clause 7 on (older specifications with
  unpadded names keep working). Also: typographic characters in code (curly quotes,
  dashes, copied from Word or PDF) reported with file and line, annotations in
  GitHub Actions, all tables as tabularray tables in the OMG style (full grid),
  HTML tables with Markdown in the cells, automatically numbered grammar rules
  with references, and a hook for a specification's own filter
  (`specification.lua`); in a third step (#5), the change bar version
  (`make changebar`).
- [Pull requests to mdsa-omg-spec](https://github.com/ObjectManagementGroup/mdsa-omg-spec/pulls?q=is%3Apr+author%3Afalko):
  `mdsa-omg-core` submodule from the OMG repository; zero-padded clause file names.
- [Pull request to containerized-spec](https://github.com/jasonmccsmith/containerized-spec/pull/1)
  (`Dockerfile` and `Makefile` as here): Inkscape and the `catchfile` LaTeX
  package for SVG images, `tlmgr update --self`, picking up new core versions without
  `make forcebuild`, the LaTeX packages `tabularray`, `ninecolors` and `varwidth` for
  tables, `latexdiff` and `ulem` for the change bar version, the `check`,
  `changebar`, `core=`, `pandoc_tag=`, `texlive_repository=` and
  `docker_build_opts=` options, and passing `GITHUB_ACTIONS` into the container
  for annotations. Still to follow there: zero-padded clause file names.

## Design decisions

The Markdown carries the content, and the build adds the formal parts: numbering,
captions, references, layout. Alternatives that were tried and dropped:

- **pandoc-crossref for numbering.** It needs its own syntax (`{#sec:id}`,
  `@sec:id`), which GitHub shows as typed text. The links are resolved to their
  targets anyway (to check link texts and to find targets in other files), so
  `crossref-links.lua` writes the LaTeX labels and `\ref`s itself, and LaTeX
  numbers them. That syntax still works, translated by the same filter.
- **Pandoc attributes** (`{#id}`, `{.class}`, fenced divs), **Pandoc's
  `Table: caption`** and **grid tables**: GitHub shows them as text. Captions
  are `###### Table:` headings, and complex tables are HTML tables.
- **Captions above tables in the PDF**: the Markdown has the caption heading
  above the table, for GitHub and for links; the PDF follows the OMG style.
- **Pandoc's code highlighting**: the OMG templates use `listings`, so the
  Markdown does too.
- **`longtable`**: no full grid with merged cells; `tabularray` has both.
- **Word's layout for converted specifications** (page breaks matching Word's
  pages, column widths, image sizes, fonts): layout comes from the OMG
  templates. An earlier DMN version matched Word's page breaks; it was dropped.
- **Hand-written LaTeX for inline FEEL** in DMN's filter: it broke on `%` and
  unbalanced braces; Pandoc writes the code, and the filter only names the
  language.

## Known limitations

- Terms in Clause 4 put the definition on the same line as the term.
- Characters without a glyph in pdfLaTeX's fonts, such as the emoji 🐎 that DMN uses
  in FEEL string examples, need a mapping in `_Specification_AuthorSettings.tex`, one
  line for text and one for code (see Clause 13).
- Visual aspects (layout, figure rendering, page breaks in tables) are not checked
  automatically; use the checklist in Annex A.

## Files

| File | Content |
|---|---|
| `01_Scope.md`, `04_Terms.md`, `05_Symbols.md` | Markdown content of Clauses 1, 4 and 5 |
| `07_Markdown_in_the_MDSA_Pipeline.md` … `16_Known_Limitations.md` | Clauses 7 to 16, one Markdown file each |
| `A_Annexes.md` | Annex A |
| `00_*.tex`, `02_*.tex`, `06_Additional.tex` | Clauses kept from the template (LaTeX) |
| `_Specification_Setup.tex`, `_Specification_AuthorSettings.tex` | Specification metadata and author settings |
| `specification.bib` | Bibliography entries of this specification |
| `specification.lua` | This specification's own Pandoc filter: DMN decision tables and boxed expressions, FEEL code |
| `dmn-notation.css` | DMN decision table and boxed expression notation for web browsers |
| `Images/` | SVG figures |
| `Dockerfile`, `Makefile`, `Makefile.mdsa`, `user-pkgs.txt` | Containerized build, from `containerized-spec` with the changes listed above |
| `AGENTS.md` (`CLAUDE.md`, `GEMINI.md` point to it) | Instructions for coding agents |
| `skills/` | Agent skills: authoring Markdown specifications, migrating specifications from Word or PDF |
| `migration/word/` | Converter from Word to Markdown, kept for the next migration |
| `migration/qa/` | Text comparison of an original PDF and the PDF built from the Markdown |

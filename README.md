# Decision Model and Notation (DMN) 1.7 in Markdown

**Latest PDF: [DMN_1.7.pdf](https://github.com/falko/mdsa-markdown-guide/releases/download/dmn-1.7-latest/DMN_1.7.pdf)**
(built from the `dmn-1.7` branch by the CI workflow; after the move to its own
repository, builds of `main` publish the release `latest`)

The Decision Model and Notation (DMN) 1.7 Beta 1 specification, written in
Markdown and built into an OMG specification PDF with the containerized
[MDSA](https://github.com/ObjectManagementGroup/mdsa-omg-spec) (Model Driven
Specification Authoring) pipeline. Reviewers read and change it in GitHub's
preview; the PDF gets its layout, numbering and cross-references from the OMG
LaTeX templates. The CI workflow builds the PDF for every push and pull request.

How to write OMG specifications in Markdown is described in the guide
[falko/mdsa-markdown-guide](https://github.com/falko/mdsa-markdown-guide), which
is also the test suite of the pipeline. Agents start at [`AGENTS.md`](AGENTS.md).

## Building

Requirements: Docker, make and git.

```bash
make check
```

This builds the Docker image (the first time takes several minutes) and the PDF,
`DMN_1.7.pdf`, and checks it for undefined references and citations and for
Markdown references that were not processed.

Until the Markdown pipeline changes are merged into `mdsa-omg-core`, the build
uses the branch of `mdsa-omg-core` that contains them: it is cloned into
`.ci/mdsa-omg-core` and updated on each build. Use another checkout with
`make core=../mdsa-omg-core check`.

To check the decision tables and boxed expressions of one file against their
figures without a full build:

```bash
tools/preview-tables.sh 08_Decision_Table.md
```

## Changes and change bar versions

Every commit that changes the specification starts its message with the Jira
key of the issue it resolves, e.g. `DMN18-23: Fix the result type of floor`
(several issues: `DMN18-23, DMN18-24: ...`). The change bar version shows
every change from one revision to another, attributed to its issue:

```bash
make changebar from=dmn-1.7-beta1
make changebar from=ballot-05 to=ballot-06
```

This builds `DMN_1.7-changebar.pdf` in the change markup of earlier OMG
specifications (MEF, PSUM): added text blue, deleted text red and struck
through, a change bar and, in the margin, the resolution id of each change
(`DMN18-23.1`, `DMN18-23.2`, ...). At the front, "Locations of Applied Issue
Resolutions" has a row per issue, linked to Jira, with its commit subjects,
and a row per resolution, linked to the change; "(with change markup)" in
the footer links back to it. Without `to`, it runs to
the working tree, uncommitted changes included ("uncommitted"). Commits
without a key are reported and listed under their short hash. The LaTeX of
every commit is built with the same core and compared with latexdiff, so
changes of the pipeline do not show as changes of the specification.

How the task force works with it (the guide, Clause 15 "Change bar
versions", describes it in full):

1. **Pull requests**: one per issue, its commits starting with the issue
   key, squashed to one commit when merged. CI builds the change bar PDF of
   the pull request (artifact `changebar-pdf`) for the reviewers, and fails
   if a commit has no key or does not build (`make changebar strict=1`).
2. **Ballots**: a branch with the resolutions of a ballot, tagged
   `ballot-NN` when it is ready. CI then publishes the release `ballot-NN`
   with `DMN_1.7.pdf` and the change bar PDF since the previous tag. After
   the vote, `main` is fast-forwarded to the ballot.
3. **Releases**: tagged `dmn-1.7-beta1`, `dmn-1.8-beta1`, ... The convenience
   document of the RTF report is the change bar version from the previous
   release to the final one: run the workflow "Build specification" by hand
   with `from` (and `to`), or `make changebar`.

The first tag, `dmn-1.7-beta1`, marks the Markdown the task force adopts as
the base of DMN 1.8; commits before it (the migration) have no keys.

## How DMN is written

Everything the guide describes, and in addition:

- **Decision tables and boxed expressions** are HTML tables in the notation of
  DMN 8.2 and 10.2.1 (class `dmn-decision-table` or `dmn-boxed-expression`),
  drawn by [`specification.lua`](specification.lua); the markup is described
  in the guide (Clause 10, "Specification-specific table styles"). DMN also
  uses cells of class `optional` (inverse, in the schematic layouts),
  `highlight` and `invalid` (in illustrations), and rows of class `double-line`
  (between list items). They have ordinary table captions and are numbered as
  tables.
- **FEEL** in the text is inline code: `specification.lua` highlights all inline
  code as FEEL, unless it starts with `<` (XML). In HTML table cells, write
  `<code>...</code>`. FEEL in decision tables and boxed expressions is plain
  text. Code blocks are ```` ```feel ```` or ```` ```xml ````.
- **Grammars**: every rule and alternative has an anchor, `rule-<name>` and
  `rule-<name>-i`, `-ii`, ... (S-FEEL: `rule-s-feel-<name>`); references are
  links to them; the "Grammar Rule" columns are links whose text is the rule
  number, so the PDF prints the generated numbers.
- **Characters** without a glyph in pdfLaTeX's fonts (the subscripts and symbols
  of DMN, the horse emoji) are mapped in `_Specification_AuthorSettings.tex`,
  for text and, in one `literate` list, for code.
- **Structure**: [`Specification_Template.tex`](Specification_Template.tex)
  keeps DMN's structure (Clauses 1 to 4 without Terms and Symbols clauses, the
  notices and preface as Markdown, the page "ANNEXES");
  `_Specification_AuthorSettings.tex` has the copyright holders with their
  years and six numbered heading levels. All layout comes from the OMG
  templates.

## History and errata

This specification was converted from the Word source of DMN 1.7 Beta 1 with
the converter that is kept in the guide repository (`migration/word`), then
edited: 93 figures of decision tables and boxed expressions became notation
tables, FEEL became inline code, XML examples became code blocks, the grammars
got anchors for every rule. Errors found in DMN 1.7 Beta 1 along the way are
listed in [`docs/errata-dmn-1.7-beta1.md`](docs/errata-dmn-1.7-beta1.md); the
Markdown keeps the content as it was, except where that file says otherwise.

## Known limitations

- Figures that are diagrams (DRDs, class diagrams, the decision table examples
  with callouts) are images.
- A table nested in a cell keeps its natural width; where that is too wide, the
  boxed expression uses merged cells instead.
- The top line of a boxed expression is not drawn over a gap column
  ("Horizontal context"), a quirk of tabularray.

## Files

| File | Content |
|---|---|
| `00_Notices.md`, `00_Preface.md` | Notices and preface |
| `01_Scope.md`, `02_Conformance.md`, `04_Additional_information.md` | Clauses 1, 2 and 4 |
| `05_Introduction_to_DMN.md` … `14_DMN_Diagram_Interchange_DMN_DI.md` | Clauses 5 to 14, listed in `07+_Technical_Content.tex` |
| `A_Annexes.md` | Annexes A and B |
| `specification.bib` | References (Clause 3) |
| `Images/` | Figures (SVG) |
| `specification.lua` | DMN's Pandoc filter: the notation of decision tables and boxed expressions, FEEL code |
| `Specification_Template.tex` | DMN's structure, replacing the template of `mdsa-omg-core` |
| `_Specification_Setup.tex`, `_Specification_AuthorSettings.tex` | Metadata and settings |
| `Dockerfile`, `Makefile`, `Makefile.mdsa`, `user-pkgs.txt` | Containerized build |
| `.github/workflows/build.yml` | CI build |
| `tools/preview-tables.sh` | Preview of the notation tables of one file |
| `docs/` | Errata of DMN 1.7 Beta 1 and the editorial changes of the migration |
| `AGENTS.md` (`CLAUDE.md`, `GEMINI.md` point to it) | Instructions for coding agents |

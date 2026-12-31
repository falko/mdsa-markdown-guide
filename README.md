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

The task force works with Git as the ABPSC's GitHub process proposes (Pete
Rivett, "GitHub Process proposals", and the ABPSC's change control
requirements): an issue in Jira, a branch and pull request per issue, merged
into `develop` as one squashed commit when its ballot passed; `main` has only
approved versions, tagged. Until DMN moves to its own repository, the branch
`dmn-1.7` plays the role of `develop`.

What the change bar version relies on:

- **Commit messages**: a commit that changes the specification's content
  starts with the Jira key of its issue: `DMN18-23: Fix the result type of
  floor` (several: `DMN18-23, DMN18-24: ...`). A commit that changes only
  other files (CI, tools, `docs/`, README) has no key, and no commit does both.
  What is content is listed in the `Makefile` (`CHANGEBAR_CONTENT`: the
  Markdown, images, bibliography, `specification.lua`, the LaTeX settings,
  generated and machine-readable files). The title of a pull request is the
  message of its squash commit, so it starts with the key too.
- **Tags**: releases (`dmn-1.7-beta1`) and ballots (`ballot-01`, with the
  version of the ballot in `_Specification_Setup.tex`). A change bar version
  runs from one tag to another.

```bash
make changebar from=dmn-1.7-beta1
make changebar from=ballot-01 to=ballot-02
```

This builds `DMN_1.7-changebar.pdf`: added text blue, deleted text red and
struck through, a change bar with the issue of each change next to it, and at
the front a table of the issues, linked to Jira and to their changes. Without
`to`, it runs to the working tree. CI builds it for every pull request (and
fails it if the commits break the rules above) and publishes it with every
`ballot-*` tag; see the guide, Clause 15, for the details.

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
- **Names of the metamodel** (`ItemDefinition`, `typeRef`) are inline code in
  running text. `make check` warns where they are not, and about names that are
  nearly one of the metamodel, with the list `metamodel-names.txt`. After a
  change of the XMI or XSD files, regenerate it with `check-names.py --extract
  FILES` of mdsa-omg-core; `check-names.py --fix` adds missing backticks.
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
| `metamodel-names.txt` | Class and attribute names of the metamodel, for `make check` |
| `docs/` | Errata of DMN 1.7 Beta 1 and the editorial changes of the migration |
| `AGENTS.md` (`CLAUDE.md`, `GEMINI.md` point to it) | Instructions for coding agents |

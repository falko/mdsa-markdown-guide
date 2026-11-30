# Reviewing on GitHub

Changes to a specification are mostly reviewed in GitHub's rendered preview of
the Markdown files, not in the PDF. And when the source of a specification is
public, anyone who knows Markdown should be able to fix a typo or propose a
change with a pull request, without learning the build pipeline first. The
pipeline therefore reads Markdown the way GitHub does, and specifications
should use standard Markdown wherever possible:

- Pandoc reads lists, headings and block quotes that follow a line of text
  without a blank line in between, as GitHub does. Without this, such a list
  or heading would look right on GitHub but be plain text in the PDF.
- Links to sections, figures and tables are ordinary Markdown links, which
  work on GitHub and become numbers in the PDF (see
  [Links to sections](11_Cross-references.md#links-to-sections)).
- Web addresses such as https://www.omg.org become links in both.

[Markdown elements in GitHub's preview](#table-markdown-elements-in-githubs-preview) lists how GitHub shows the Markdown elements of a specification.

###### Table: Markdown elements in GitHub's preview
| Element                          | Markdown                         | GitHub preview               |
|----------------------------------|----------------------------------|------------------------------|
| Headings                         | `# Title`                        | as in the PDF, unnumbered    |
| Figures                          | `![Caption](file.svg)`           | image, without caption       |
| Tables                           | pipe tables                      | as in the PDF                |
| Tables with merged cells         | HTML table, Markdown in cells    | as in the PDF                |
| Table captions                   | `###### Table: Caption`          | small heading above table    |
| Links to sections, tables        | `[Title](File.md#anchor)`        | link (PDF: number)           |
| Links to figures                 | `[Caption](Images/file.svg)`     | link (PDF: number)           |
| Citations                        | `[@DMN16]`                       | text                         |
| Footnotes                        | `[^note]`                        | as in the PDF                |
| Notes                            | `> [!NOTE]`                      | note box                     |
| Definition lists (Clause 4)      | `Term` and `: Definition`        | one paragraph                |
| Code                             | fenced code blocks               | as in the PDF                |
| Math                             | `$e_1 + e_2$`                    | as in the PDF                |
| Grammar rules                    | numbered list with anchors       | alternatives i, ii, iii      |
| DMN decision tables, boxed expressions | HTML table, `class` attributes | grid, merged cells, no double lines or colors |

> [!NOTE]
> This is a note written with GitHub's syntax for notes. The PDF shows it as a
> paragraph headed "Note".

Avoid the following, because GitHub and the PDF show them differently:

- HTML, such as `<img>`, `<br>` or `<sub>`: GitHub shows it, but the PDF
  leaves it out. HTML comments (`<!-- ... -->`) are fine for remarks to
  reviewers; neither shows them.
- `H~2~O` and `x^2^` for subscript and superscript: GitHub shows the first as
  struck through and the second as typed.
- Inline footnotes (`^[text]`), fenced divs (`:::`), bracketed spans
  (`[text]{.class}`) and lettered lists (`a.`): GitHub shows them as typed.
- Grid tables and multiline tables: GitHub shows them as typed. Use pipe
  tables.
- A vertical bar inside inline code in a table cell: GitHub ends the cell
  there, and the escaped form shows the backslash in the PDF. Describe such
  code in the text instead.
- LaTeX commands in the text, such as `\newpage`: GitHub shows them as typed.

## Change bar versions

A task force votes on changes in the PDF: the ballot shows each change of a
ballot marked, and the report of a revision task force comes with a
convenience document that shows all changes since the last release. Both are
change bar versions of the specification, built from its Git history:

```bash
make pandoc changebar from=ballot-05 to=ballot-06
```

This builds the PDF with the suffix `-changebar` (here `MDTEST_1.0-changebar.pdf`):

- added text in blue, deleted text in red and struck through, and a change
  bar in the margin; deleted tables and images are shown again, in red;
- in the margin next to the bar, the resolution id of each change: the issue
  key of the commit that made it, numbered per issue (`DMN18-23.1`,
  `DMN18-23.2`, ...);
- at the front, "Locations of Applied Issue Resolutions": a row per issue
  (its key, linked to the OMG Jira, and the subjects of its commits) and a
  row per resolution, linked to the change, with its page; "(with change
  markup)" in the footer of every page links back to it.

This is the change markup of earlier OMG specifications written in LaTeX
(MEF, PSUM). Without `to`, the version runs to the working tree, and changes
not yet committed are marked "uncommitted".

The issue of a commit is the Jira key at the start of its message:

```text
DMN18-23: Fix the result type of floor
DMN18-23, DMN18-24: Rename the built-in function
```

A key elsewhere in the message ("see also DMN18-13") does not count. Which
files are the specification's content is listed in the Makefile
(`CHANGEBAR_CONTENT`, patterns such as `*.md !README.md Images/*`): a commit
that changes content has the key of its issue, a commit that changes only
other files (CI, tools, documentation) has none, and no commit does both.
`CHANGEBAR_PROJECT` limits the keys to the Jira project (`DMN18`). A commit
without a key appears in the table of changes, under its short hash, only if
it changed the document. `strict=1` makes every break of these rules an
error, and also a commit that does not build.

The changes are found in the LaTeX: the LaTeX of the first and the last
revision is compared with latexdiff, so the version shows what changed in
the document, whatever the Markdown looked like. To attribute each change to
its issue, the LaTeX of every commit in between is built with the same
pipeline and compared with that of the commit before. Changes of the pipeline
itself therefore never show as changes of the specification. The same works
for specifications written in LaTeX.

The Git process around it is the one proposed in the ABPSC (Pete Rivett's
"GitHub Process proposals"): a branch and pull request per issue, merged into
`develop` as one squashed commit when its ballot passed, and `main` for the
approved versions only. The pipeline's CI workflow supports it:

- for a pull request, it builds the change bar version from where the pull
  request branched off, for the reviewers, and checks the rules above
  (`CHANGEBAR_STRICT`; this guide's own commits have no keys, so here it only
  reports), including the pull request's title, which becomes the message of
  the squashed commit;
- for a tag `ballot-NN`, it publishes the release `ballot-NN` with the
  specification and its change bar version since the previous tag (ballot or
  release); the version of the ballot is set in `_Specification_Setup.tex`;
- run by hand with `from` and `to`, it builds any other change bar version,
  such as the convenience document of a report (from the previous release
  tag, e.g. `dmn-1.7-beta1`, to the final one).

## Further documentation

- GitHub's Markdown:
  [basic writing and formatting syntax](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax),
  [tables](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/organizing-information-with-tables),
  [code blocks](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-and-highlighting-code-blocks),
  [mathematical expressions](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/writing-mathematical-expressions),
  and the [GitHub Flavored Markdown specification](https://github.github.com/gfm/).
- Pandoc's Markdown, which the build reads:
  [Pandoc User's Guide](https://pandoc.org/MANUAL.html#pandocs-markdown).
- Math notation between `$` signs is LaTeX math:
  [LaTeX/Mathematics](https://en.wikibooks.org/wiki/LaTeX/Mathematics).
- For specification-specific LaTeX settings: the
  [listings](https://ctan.org/pkg/listings) package (code) and the
  [tabularray](https://ctan.org/pkg/tabularray) package (tables).

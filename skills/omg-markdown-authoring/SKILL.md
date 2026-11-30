---
name: omg-markdown-authoring
description: Write or change the Markdown of an OMG specification that is built with the MDSA pipeline (mdsa-omg-core, pandoc, OMG LaTeX templates). Use for new clauses, sections, figures, tables, cross-references, citations, code, grammars, notation tables (such as DMN decision tables and boxed expressions), for fixing a build of such a specification, and for its commits and change bar versions (Jira keys in commit messages, make changebar, ballots).
---

# Authoring OMG specifications in Markdown

An OMG specification in this pipeline is a repository of Markdown files, one per
clause, built into a PDF by the containerized MDSA build: pandoc with the Lua
filters of `mdsa-omg-core`, then the OMG LaTeX templates. The reference is the
guide, https://github.com/falko/mdsa-markdown-guide: its Markdown files are the
examples, its PDF the explanation. Look up how a feature is written there
before inventing a way.

## Principles

1. **GitHub's preview comes first.** Reviewers read and change the Markdown on
   GitHub. Write standard Markdown that GitHub shows correctly; never write
   LaTeX, pandoc-only syntax (`{#id}`, `@ref`, `H~2~O`, fenced divs), or
   anything that looks different on GitHub and in the PDF. The pipeline maps
   GitHub's way of writing things to the PDF, not the other way round.
2. **Content, not layout.** Write what a thing is (a heading, a figure, a table
   with a caption, a note, code), never how it should look. Layout, fonts,
   numbering, captions, page breaks and spacing come from the OMG LaTeX
   templates. No manual page breaks, no spacing, no font or color choices, no
   column widths, no image sizes, no typed numbers. When something is converted
   from Word or a PDF, its formatting is not a requirement.
3. **Nothing has an identifier; links carry the references.** A reference is a
   link whose text is the title or caption of its target. GitHub follows it,
   the PDF prints the generated number.
4. **Minimal custom code.** Use what the core provides. A specification's own
   filter (`specification.lua`) is only for its own notation; its LaTeX
   settings (`_Specification_AuthorSettings.tex`) only for packages, colors and
   character mappings.

## Conventions (details in the guide clause named)

| What | How | Guide |
|---|---|---|
| Clause files | `NN_Title.md`, two digits; Clause 7 on included in name order; annexes in `A_Annexes.md` (`# Title` per annex); front matter `00_*.md` | 7, README |
| Other Markdown files | README, AGENTS, CLAUDE, GEMINI, CONTRIBUTING, CHANGELOG, CODE_OF_CONDUCT, SECURITY, LICENSE and files in subdirectories (`docs/`, `skills/`) are never built; any other top-level `.md` file is converted | 7 |
| Headings | `#` clause, `##` subclause, ...; never type numbers. In `00_*` files headings are unnumbered automatically; elsewhere `{-}` only where the source really has an unnumbered heading, otherwise a numbered heading or a bold paragraph | 8 |
| Figures | `![Caption](Images/name.svg)` as its own paragraph; SVG; no size | 9 |
| Tables | A heading `###### Table: Caption` directly above the table; the PDF puts the caption below. Pipe tables for simple tables; HTML tables for merged cells, lists, code or paragraphs in cells | 10 |
| HTML table cells | Text typed directly between tags is literal, as on GitHub (`<em>`, `<strong>`, `<code>`, `<br>` work). Markdown only in a cell whose content is separated by blank lines | 10 |
| References | `[Title](08_Sections.md#anchor)`, `[Caption](Images/x.svg)`, `[Caption](10_Tables.md#table-caption)`; the text must match the title or caption (the build warns) | 11 |
| Citations | `[@KEY]` with an entry in `specification.bib` | 12 |
| Notes | `> [!NOTE]` | 13, 15 |
| Code | Fenced code with a language (```` ```xml ````, ```` ```feel ````); inline code for expressions and element names in prose. ASCII only in code (straight quotes, no ellipsis or dashes) | 13 |
| Grammars | A numbered list where every item is `1.`; an anchor `<a id="rule-name"></a>` (never self-closing) on every rule and `rule-name-i`, `-ii`, ... on alternatives; references are links; a link whose text is a rule number prints the generated number | 13 |
| Characters without a glyph in pdfLaTeX's fonts | A `\newunicodechar` mapping for text and an entry in the one `literate` list for code, in `_Specification_AuthorSettings.tex`. Never map a character to nothing | 13 |
| Notation tables | HTML tables with the classes of the specification's filter (e.g. `dmn-decision-table`, `dmn-boxed-expression`); ordinary captions, numbered as tables | 10 |

## Workflow

1. Read the files around the change and follow their style; check the guide
   for the feature.
2. Make the change in Markdown. Keep lines as the file has them; do not
   reformat text you do not change.
3. Check the GitHub view where it matters: links resolve to existing anchors
   (GitHub's anchors: lower case, spaces to `-`, punctuation dropped), tables
   render, HTML is balanced.
4. Build: `make check` (or `make pandoc check`) in the repository. The build
   succeeded only if the log ends with
   `[check] OK: no undefined references or citations, no unprocessed Markdown references`
   and the exit status is 0. Do not infer success from a `grep` that finds
   `exit=` or from the PDF existing; never push or report success on a failed
   build. Treat its layout warnings (overfull lines or tables, text in the
   margin, unused images, low-resolution raster images) as findings to fix or
   explain; each names the PDF page. A full build takes minutes; for notation tables a specification may
   have a quicker preview (DMN: `tools/preview-tables.sh FILE.md`).
5. Look at the pages you changed in the PDF (render them to PNG with
   `pdftoppm -f N -l N -r 90 -png`): numbering, references ("Table 8.3",
   "Clause 9", "rule 2.i"), tables within the page width, code not overflowing.
6. In CI, the same build runs for every push and pull request.
7. Commit: once a specification is under revision, every commit that changes
   its content (`CHANGEBAR_CONTENT` in its Makefile) starts its message with
   the Jira key of the issue it resolves, and a commit that changes only other
   files (CI, tools, documentation) has none
   (`DMN18-23: Fix the result type of floor`; several: `DMN18-23, DMN18-24: ...`),
   one issue per commit or pull request; only a key at the very start counts.
   The change bar version attributes each change to the issue of its commit:
   `make pandoc changebar from=REVISION [to=REVISION]` (without `to`: the
   working tree, uncommitted changes included) builds the PDF with the suffix
   `-changebar`; `strict=1` fails on a commit without key or one that does not
   build. CI builds it for each pull request (artifact `changebar-pdf`) and
   for each `ballot-*` tag (a release). Look at it before asking for review:
   every change of yours marked, nothing else, each with its issue in the
   margin. See the guide, Clause 15 "Change bar versions".

## Pitfalls

- A link text that is not the target's title or caption makes the build warn
  and the reader wonder; copy the heading or caption exactly.
- Shortcut reference links (`[Term]` alone, with a definition elsewhere) are
  turned off, because brackets in text, also across table cells, would become
  links; write full links.
- In HTML tables, a cell with Markdown needs blank lines around its content;
  without them, `*`, `_` and backticks are literal characters, as on GitHub.
- Lists and headings directly after a line of text are lists and headings, as
  on GitHub.
- A character literal in text, such as a space written `(' ')`, gets curly
  quotes, curled the wrong way; write it as inline code. Set `upquote=true`
  in the specification's `\lstset`, or `listings` prints `'` in code curly.
- A Word or PDF source often shows a curly quote, an en dash or a ligature in
  code: write ASCII.
- `listings` highlights code word by word: in a language whose names contain
  spaces or keywords (FEEL's `date and time`), the keyword is highlighted
  inside the name. Enclose such names in invisible delimiters
  (`moredelim=[is][style]{@[}{]@}` in the language) from the specification's
  filter; no keywords are highlighted inside them (DMN's `specification.lua`).
- Do not add a feature to the core for one specification; ask whether
  standard Markdown can express it first.

## When the core needs a change

The core (`mdsa-omg-core`) is shared by all specifications. A change there
needs a test in the guide (a use of the feature in its Markdown and, if it can
fail, an item in its Annex A checklist), a build of the guide and of the
specifications that use the core, and a pull request to the core. Keep core
changes generic; notation belongs into the specification's `specification.lua`.

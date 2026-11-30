# Instructions for agents

This repository is the Decision Model and Notation (DMN) 1.7 specification in
Markdown, built into the OMG specification PDF with the containerized MDSA
pipeline (pandoc, the filters of `mdsa-omg-core`, the OMG LaTeX templates).
The README describes the build and how DMN is written.

## Before changing anything

Read the authoring skill of the guide repository,
https://github.com/falko/mdsa-markdown-guide/blob/main/skills/omg-markdown-authoring/SKILL.md
(the guide, https://github.com/falko/mdsa-markdown-guide, shows every feature).
In short: standard Markdown that GitHub shows correctly; content, never layout
(no page breaks, sizes, widths, fonts, typed numbers; the OMG templates decide);
references are links whose text is the target's title or caption.

## DMN specifics

- Decision tables and boxed expressions are HTML tables of class
  `dmn-decision-table` or `dmn-boxed-expression`, drawn by
  `specification.lua`. Copy the markup of a similar table in the same clause;
  the guide's Clause 10 describes it. Check new or changed ones with
  `tools/preview-tables.sh FILE.md` (PNG per table in `build/preview`).
- FEEL in prose is inline code (highlighted as FEEL); XML in prose is inline
  code starting with `<`; examples are ```` ```feel ```` or ```` ```xml ````
  code blocks. Code is ASCII: straight quotes, no ellipsis or dashes.
  Inside decision tables and boxed expressions, FEEL is plain text.
- Grammar rules: every item is `1.` (numbers are generated); every rule has
  `<a id="rule-name"></a>`, every alternative `rule-name-i`, `-ii`, ...;
  S-FEEL rules are `rule-s-feel-name`. Refer to rules with links.
- Characters without a glyph in pdfLaTeX's fonts are mapped in
  `_Specification_AuthorSettings.tex`, for text and in the one `literate`
  list for code. Add a mapping when you add such a character.
- The content is DMN 1.7 Beta 1 as published. An error in the specification
  is not fixed silently: add it to `docs/errata-dmn-1.7-beta1.md` (clause,
  quote, problem, fix), and fix it in the Markdown only if the editors agree,
  marking it "fixed in the Markdown".

## Commits

Start every commit message that changes the specification with the Jira key
of its issue, e.g. `DMN18-23: Fix the result type of floor`; the change bar
version (`make changebar from=REVISION [to=REVISION]`) attributes each change
to the issue of its commit. Keep commits to one issue each, and a pull request
to one issue; CI fails a pull request with a commit without key or one that
does not build. Before asking for review, look at the change bar PDF of the
pull request (artifact `changebar-pdf`): every change of yours marked,
nothing else. Until the baseline tag `dmn-1.7-beta1` exists, migration fixes
need no key.

## Building

`make check`. It has passed only if the log ends with
`[check] OK: no undefined references or citations, no unprocessed Markdown references`
and the exit status is 0; then look at the changed pages of `DMN_1.7.pdf`.
The build uses the `mdsa-omg-core` branch named in the `Makefile` and the
workflow until the pipeline changes are merged upstream. A problem in the
pipeline itself belongs to `mdsa-omg-core`, tested with the guide, not to a
workaround here.

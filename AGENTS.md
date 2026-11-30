# Instructions for agents

This repository is the guide to writing OMG specifications in Markdown with the
containerized MDSA pipeline, and at the same time the test suite of that
pipeline: every feature the guide describes is used in its own Markdown. It is
not a template for new specifications. The README explains the setup and the
status of the pipeline changes.

## Skills

Task-specific instructions, in plain Markdown, usable by any agent. Read the
one that fits the task before starting:

- [`skills/omg-markdown-authoring/SKILL.md`](skills/omg-markdown-authoring/SKILL.md):
  writing or changing the Markdown of any OMG specification in this pipeline
  (also this guide).
- [`skills/omg-spec-migration/SKILL.md`](skills/omg-spec-migration/SKILL.md):
  migrating a specification from Word or PDF to Markdown, with the converter in
  [`migration/word/`](migration/word/README.md).

Claude Code finds them through `.claude/skills`; other agents read them from
`skills/` when this file points them there.

## Working on this repository

- The guide documents a feature by using it. A new or changed feature of the
  pipeline needs: its description in the clause that covers it, a use of it in
  the Markdown, and, if it can break unnoticed, an item in the checklist of
  Annex A (`A_Annexes.md`).
- README, this file, `CLAUDE.md`, `GEMINI.md` and the subdirectories
  `skills/` and `migration/` are not built; every other top-level `.md` file
  is converted.
- Build: `make pandoc check`. Until the pipeline changes are merged, CI builds
  with the `changebar-latexdiff` branch of https://github.com/falko/mdsa-omg-core;
  locally use a checkout of it with `make core=../mdsa-omg-core pandoc check`.
  The build has passed only if it ends with `[check] OK: ...` and exit status 0.
- Characters without a glyph in pdfLaTeX's fonts (subscripts, emoji) break the
  build unless `_Specification_AuthorSettings.tex` maps them; avoid them in
  text that does not need them.
- Changes to the pipeline itself go to `mdsa-omg-core` (pull requests to
  ObjectManagementGroup/mdsa-omg-core), with this guide as the test; build the
  specifications that use the core as well before proposing a change.
- `specification.lua` and `dmn-notation.css` here are the example of a
  specification's own notation (DMN decision tables and boxed expressions); the
  DMN specification has its own copy and evolves it separately.

#!/usr/bin/env python3
"""Word-level comparison of the text of two PDFs of a specification.

    pdf-text-diff.py OLD.pdf TOP,BOTTOM NEW.pdf TOP,BOTTOM REPORT.md

TOP,BOTTOM: the body of a page in points from its top; text above or below
it (running headers and footers, page numbers) is ignored.

Compares what the reader of each PDF reads, not how it looks. Layout is
removed on both sides: running headers and footers, page numbers, the table of
contents and the lists of figures and tables, line breaks and hyphenation.
Typographic quotes and dashes, hyphens within words and "Figure 8-6" vs
"Figure 8.6" are normalized. Each remaining difference is one row of the
report, with its pages in both PDFs, in one of these groups:

  changed      words that differ: to review; the report counts the words of
               each PDF that occur nowhere in the other (lost or added text)
  reordered    the text occurs elsewhere in the other PDF (table cells read in
               another order, subscripts split into words differently)
  renumbered   only generated numbers differ (Figure 8.5 -> Figure 8.1, or
               Figure -> Table for a figure that became a table)
  format       only punctuation, case or spacing differs
  moved        the same text elsewhere (e.g. a caption now below its table)

It also lists conversion artifacts in the new PDF that a word comparison does
not show: quotes curled the wrong way, doubled quotes, Markdown syntax in the
text, "??", a word doubled before a generated number ("Clause Clause 6").

Needs pdftotext (poppler) and GNU diff.
"""
import collections, html, re, subprocess, sys, tempfile, unicodedata, os

TRANSLATE = str.maketrans({
    '‘': "'", '’': "'", '‚': "'", '‛': "'", '′': "'",
    '“': '"', '”': '"', '„': '"', '‟': '"', '″': '"',
    '–': '-', '—': '-', '‑': '-', '−': '-', '­': '',
    ' ': ' ', ' ': ' ', ' ': ' ', '…': '...',
    '•': ' ', '▪': ' ', '●': ' ', '': ' ', '': ' ',
})


def pages(pdf, top, bottom):
    """Lines per page, without what lies above `top` or below `bottom` (in
    points from the top of the page): running headers, footers, page numbers."""
    out = subprocess.run(['pdftotext', '-enc', 'UTF-8', '-bbox-layout', pdf, '-'],
                         capture_output=True, text=True, check=True).stdout
    result = []
    for n, page in enumerate(re.findall(r'<page .*?</page>', out, re.S), 1):
        lines = []
        for y0, y1, body in re.findall(
                r'<line xMin="[^"]*" yMin="([^"]*)" xMax="[^"]*" yMax="([^"]*)">(.*?)</line>',
                page, re.S):
            if float(y1) < top or float(y0) > bottom:
                continue
            words = re.findall(r'<word [^>]*>(.*?)</word>', body)
            lines.append(html.unescape(' '.join(words)))
        result.append((n, lines))
    return result


def strip_toc(pgs):
    """Without the table of contents and the lists of figures and tables."""
    return [(n, lines) for n, lines in pgs
            if sum(1 for l in lines if re.search(r'(\.\s?){6,}', l)) < 3]


def tokens(pgs):
    """(normalized token, original token, page) for the text of the pages."""
    out = []
    for n, lines in pgs:
        text = '\n'.join(lines)
        text = unicodedata.normalize('NFKC', text).translate(TRANSLATE)
        text = re.sub(r'(\w)-\n(\w)', r'\1-\2', text)      # hyphenated line ends
        text = re.sub(r'(?<=\d)-(?=\d)', '.', text)         # Figure 8-6 -> 8.6
        for m in re.finditer(r"[\w'-]+|[^\w\s]", text):
            tok = m.group()
            norm = tok.replace('-', '').replace("'", '') or tok
            out.append((norm, tok, n))
    return out


def diff(a, b):
    """Hunks (a_start, a_len, b_start, b_len) from GNU diff on token lines."""
    with tempfile.TemporaryDirectory() as d:
        fa, fb = os.path.join(d, 'a'), os.path.join(d, 'b')
        open(fa, 'w').write('\n'.join(t[0] for t in a) + '\n')
        open(fb, 'w').write('\n'.join(t[0] for t in b) + '\n')
        out = subprocess.run(['diff', '-U0', '--minimal', fa, fb],
                             capture_output=True, text=True).stdout
    hunks = []
    for m in re.finditer(r'^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', out, re.M):
        a0, al, b0, bl = (int(m.group(1)), int(m.group(2) or 1),
                          int(m.group(3)), int(m.group(4) or 1))
        # diff counts from 1; a length of 0 means "after line a0"
        hunks.append((a0 - 1 if al else a0, al, b0 - 1 if bl else b0, bl))
    return hunks


# Conversion artifacts that the comparison normalizes away or that are new
ARTIFACTS = [
    (r'[(\[]\s*[\u2019\u201d]|[\u2018\u201c]\s*[)\]]|[\u2019\u201d]\s?[\u2018\u201c]\s?[)\],]|\w[\u2018\u201c]\w|\(\s?\u2019',
     'quote curled the wrong way (a character literal in text: write it as inline code)'),
    (r'"""|\u201c\s*\u201c|\u201d\s*\u201d', 'doubled quotes'),
    (r'\?\?|\u00bf', 'undefined reference'),
    (r'\]\(|\{-\}|\{#|(?<!\w)\\[\[\]*_<>#|]|(?<![\w*\s])\*\*[A-Za-z]', 'Markdown syntax in the text'),
    (r'(?<![\w-])(Clause|Annex|rule|Figure|Table)\s+\1\s', 'word doubled before a generated number'),
]


def artifacts(pgs):
    found = []
    for n, lines in pgs:
        t = ' '.join(lines)
        for rx, what in ARTIFACTS:
            for m in re.finditer(rx, t, re.I if 'doubled before' in what else 0):
                found.append((n, what, t[max(0, m.start() - 50):m.end() + 30]))
    return found


# Editorial changes that a migration makes on purpose: (old, new, name), each
# a regular expression for the whole old and new text of a difference
CONVENTIONS = [
    (r'Fig-?ures?', r'Ta-?bles?', 'figure of notation became a table'),
    (r'(\d+\.?\s?)?[a-h]', r'(\d+\.\s?)?(i|ii|iii|iv|v|vi|vii|viii)', 'grammar alternatives a, b, c -> i, ii, iii'),
    (r'(This|The) page (is )?intentionally left blank\.?', r'', 'layout note removed'),
    (r'[Ss]ections?', r'Clauses?|', 'section reference generated'),
    (r'(\d+\.\s?)+', r'', 'typed number removed (generated)'),
]


def convention(old, new):
    for o, n, name in CONVENTIONS:
        if re.fullmatch(o, old.strip()) and re.fullmatch(n, new.strip()):
            return name
    return None


def text(toks):
    return re.sub(r' ([^\w\s"\'(\[])', r'\1', ' '.join(t[1] for t in toks))


def main(old_pdf, old_margins, new_pdf, new_margins, report):
    a = tokens(strip_toc(pages(old_pdf, *map(float, old_margins.split(',')))))
    new_pages = strip_toc(pages(new_pdf, *map(float, new_margins.split(','))))
    b = tokens(new_pages)
    arts = artifacts(new_pages)
    hunks = diff(a, b)
    # runs of deleted and inserted words, to find moved text
    deleted = collections.Counter()
    inserted = collections.Counter()
    REF = r'\b(figures?|tables?|clauses?|chapters?|sections?)\s*[\d.]*\d'
    refs = lambda s: re.sub(REF, 'REF', re.sub(r'(\d)\s*\.\s*(?=\d)', r'\1.', s), flags=re.I)
    mkey = lambda toks: re.sub(r'[\W_]+', '', refs(text(toks))).lower()
    for a0, al, b0, bl in hunks:
        if al: deleted[mkey(a[a0:a0 + al])] += 1
        if bl: inserted[mkey(b[b0:b0 + bl])] += 1
    squash = lambda s: re.sub(r'[\W_]+', '', s).lower()
    N = 12
    words = lambda toks: [t[0].lower() for t in toks if re.match(r'\w', t[0])]
    chars_a, chars_b = squash(refs(text(a))), squash(refs(text(b)))
    grams = lambda c: {c[i:i + N] for i in range(len(c) - N + 1)}
    grams_a, grams_b = grams(chars_a), grams(chars_b)

    def present(toks, other_grams, other_text=None):
        """The text occurs elsewhere in the other PDF (reordered, or split into
        words differently, e.g. subscripts): 90% of its 12-letter sequences."""
        c = squash(refs(text(toks)))
        if len(c) < N:
            return not c
        g = grams(c)
        return len(g & other_grams) >= 0.9 * len(g)

    cats = collections.OrderedDict((k, []) for k in (
        'lost', 'changed', 'added', 'convention', 'reordered', 'renumbered',
        'format', 'moved'))
    lost, added = 0, 0
    for a0, al, b0, bl in hunks:
        old = a[a0:a0 + al]
        new = b[b0:b0 + bl]
        ko, kn = mkey(old), mkey(new)
        ctx = a[max(0, a0 - 6):a0]
        pa = old[0][2] if old else (a[a0][2] if a0 < len(a) else a[-1][2])
        pb = new[0][2] if new else (b[b0][2] if b0 < len(b) else b[-1][2])
        row = (pa, pb, text(ctx), text(old), text(new))
        if (al and not bl and inserted[ko]) or (bl and not al and deleted[kn]):
            cat = 'moved'
        elif squash(text(old)) == squash(text(new)):
            cat = 'format'
        elif squash(refs(text(ctx + old))) == squash(refs(text(ctx + new))):
            cat = 'renumbered'
        elif present(old, grams_b) and present(new, grams_a):
            cat = 'reordered'
        elif convention(text(old), text(new)):
            cat = 'convention'
            row = row + (convention(text(old), text(new)),)
        else:
            old_here, new_here = present(old, grams_b), present(new, grams_a)
            cat = 'lost' if not old_here and new_here else 'added' if old_here and not new_here else 'changed'
            lost += len(words(old)) if not old_here else 0
            added += len(words(new)) if not new_here else 0
        cats[cat].append(row)
    # Consistency of references: each old number of a figure, table or clause
    # maps to one new number, and no two old numbers map to the same new one
    pairs = collections.defaultdict(set)
    for a0, al, b0, bl in hunks:
        m = re.search(r'\b(Figure|Table|[Cc]lause|[Ss]ection)\s*$', text(a[max(0, a0 - 1):a0]))
        o, n = text(a[a0:a0 + al]).replace(' ', ''), text(b[b0:b0 + bl]).replace(' ', '')
        caption = a0 + al < len(a) and a[a0 + al][0] == ':'   # "Table 54: Caption"
        if m and not caption and re.fullmatch(r'[\d.]+\d', o) and re.fullmatch(r'[\d.]+\d', n):
            kind = m.group(1).capitalize()
            kind = 'Figure/Table' if kind in ('Figure', 'Table') else 'Clause'
            pairs[(kind, 'old', o)].add(n)
            pairs[(kind, 'new', n)].add(o)
    conflicts = sorted((k, v) for k, v in pairs.items() if len(v) > 1)
    titles = {
        'lost': 'Lost: text of the old PDF that occurs nowhere in the new one (to review first)',
        'changed': 'Changed words (to review)',
        'added': 'Added: text of the new PDF that occurs nowhere in the old one (e.g. notation tables that were images)',
        'convention': 'Conventions of the migration (listed once in the editorial changes)',
        'reordered': 'Reordered (the words occur elsewhere in the other PDF, e.g. table cells read in another order)',
        'renumbered': 'Renumbered references (generated numbers; Figure/Table for figures that became tables)',
        'format': 'Punctuation, case or spacing only',
        'moved': 'Moved unchanged (e.g. captions below tables)',
    }
    cell = lambda s: s.replace('|', '\\|')[:400]
    table = lambda rs: '| Old p. | New p. | After | Old | New |\n|---|---|---|---|---|\n' + ''.join(
        f'| {r[0]} | {r[1]} | …{cell(r[2][-60:])} | {cell(r[3])} | {cell(r[4])}'
        + (f' ({r[5]})' if len(r) > 5 else '') + ' |\n' for r in rs)
    summary = ', '.join(f'{len(v)} {k}' for k, v in cats.items())
    with open(report, 'w') as f:
        f.write(f'# Text comparison\n\nOld: `{old_pdf}` ({len(a)} tokens)  \n'
                f'New: `{new_pdf}` ({len(b)} tokens)\n\n'
                f'{len(hunks)} differences: {summary}. In the changed ones, '
                f'{lost} words of the old PDF occur nowhere in the new one, and '
                f'{added} words of the new PDF nowhere in the old one.\n')
        f.write(f'\n## Inconsistent references\n\n{len(conflicts)} found: an old number '
                'printed as several new ones, or several old numbers as one new one (a wrong '
                'reference in the original or in the Markdown).\n\n' + ''.join(
                    f'- {k[0]} {k[2]} ({k[1]}) -> {", ".join(sorted(v))}\n' for k, v in conflicts))
        f.write(f'\n## Artifacts in the new PDF\n\n{len(arts)} found.\n\n'
                '| New p. | What | Text |\n|---|---|---|\n' + ''.join(
                    f'| {n} | {w} | …{cell(t)}… |\n' for n, w, t in arts))
        for k, rs in cats.items():
            f.write(f'\n## {titles[k]}\n\n{len(rs)} differences.\n\n' + table(rs))
    print(f'{len(hunks)} differences: {summary}; changed: {lost} words lost, {added} added; '
          f'{len(arts)} artifacts, {len(conflicts)} inconsistent references -> {report}')


if __name__ == '__main__':
    main(*sys.argv[1:6])

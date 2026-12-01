#!/usr/bin/env python3
"""Restores inline code for names that the Word source sets in Courier in
running text (metamodel classes and attributes: ItemDefinition, typeRef),
which the converter loses.

    restore-code.py SOURCE.docx MDDIR [--write]

Each Markdown paragraph is matched to its Word paragraph; every occurrence
of a Courier segment there becomes inline code where the occurrences of
Word and Markdown match one to one (others are logged). Code is ASCII: a
segment ends at a typographic character (DecisionTable's). Not in tables,
code, links or HTML. Without --write, only counts. Used for DMN 1.7: 1,173
names in 337 paragraphs.
"""
import zipfile, re, sys, html, glob, difflib, collections
docx, mddir = sys.argv[1], sys.argv[2]
write = '--write' in sys.argv
ID = re.compile(r'[A-Za-z_][A-Za-z0-9_]*(?:::[A-Za-z_][A-Za-z0-9_]*)?')
def norm(s):
    return re.sub(r'[^a-z0-9]+', '', s.lower())
d = zipfile.ZipFile(docx).read('word/document.xml').decode()
wparas = []
for p in re.findall(r'<w:p[ >].*?</w:p>', d, re.S):
    seq, text = [], ''
    for r in re.findall(r'<w:r[ >].*?</w:r>', p, re.S):
        t = html.unescape(''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>', r)))
        rpr = re.search(r'<w:rPr>(.*?)</w:rPr>', r, re.S)
        mono = bool(rpr and 'Courier' in rpr.group(1))
        seq.append((t, mono)); text += t
    if not any(m for _, m in seq): continue
    monomask = []
    for t, m in seq: monomask += [m] * len(t)
    # maximal Courier segments (trimmed), then every occurrence of each in the
    # paragraph's text, in order, with whether it is Courier there
    segs = set()
    for mm in re.finditer(r'(?:x)', ''): pass
    i = 0
    while i < len(text):
        if monomask[i]:
            j = i
            while j < len(text) and monomask[j]: j += 1
            # code is ASCII: a curly apostrophe (DecisionTable’s) ends the code
            for part in re.split(r'[^\x20-\x7e]+', text[i:j]):
                seg = part.strip().strip('.,;:')
                if ID.search(seg) and not seg.startswith('<') and seg not in ('s',): segs.add(seg)
            i = j
        else: i += 1
    occ = []
    for seg in segs:
        for mm in re.finditer(r'(?<![\w:])' + re.escape(seg) + r'(?![\w:])', text):
            occ.append((mm.start(), seg, all(monomask[mm.start():mm.end()])))
    occ = [(seg, fl) for _, seg, fl in sorted(occ)]
    wparas.append((norm(text), text, occ))
index = {}
for k, (n, t, occ) in enumerate(wparas):
    index.setdefault(n[:60], []).append(k)
stats = collections.Counter(); log = []
PROTECT = re.compile(r'`[^`\n]*`|\]\([^)]*\)|<[^>\n]+>|https?://\S+|\$[^$\n]+\$')
for f in sorted(glob.glob(mddir + '/[0-9A]*.md')):
    lines = open(f, encoding='utf-8').read().split('\n')
    changed = False; incode = False; intable = False
    for li, line in enumerate(lines):
        if '<table' in line: intable = True
        if '</table>' in line: intable = False; continue
        if intable and '<' in line: continue
        if line.startswith('```'): incode = not incode; continue
        if incode or line.startswith(('#', '|', '<a id')) or len(line) < 20: continue
        plain = PROTECT.sub(' ', line)
        n = norm(re.sub(r'\]\([^)]*\)', '', line))
        cands = index.get(n[:60], [])
        if not cands:
            best = difflib.get_close_matches(n[:80], [w[0][:80] for w in wparas], n=1, cutoff=0.85)
            cands = [k for k, w in enumerate(wparas) if best and w[0][:80] == best[0]][:1]
        if not cands: continue
        occ = wparas[cands[0]][2]
        monowords = {w for w, m in occ if m}
        if not monowords: continue
        prot = [m.span() for m in PROTECT.finditer(line)]
        def protected(a, b): return any(x < b and a < y for x, y in prot)
        by_w = collections.defaultdict(list)
        for w, m in occ: by_w[w].append(m)
        spans = []
        for w in sorted(monowords, key=len, reverse=True):
            ms = [m for m in re.finditer(r'(?<![\w:`])' + re.escape(w) + r'(?![\w:`])', line)
                  if not protected(*m.span()) and not any(a < m.end() and m.start() < b for a, b in spans)]
            flags = by_w[w]
            if len(flags) == len(ms):
                spans += [m.span() for m, fl in zip(ms, flags) if fl]
            elif all(flags):
                spans += [m.span() for m in ms]
            else:
                stats['skipped'] += 1; log.append(f'{f}:{li+1}: {w} word {len(flags)} md {len(ms)}')
        if not spans: continue
        for a, b in sorted(spans, reverse=True):
            line = line[:a] + '`' + line[a:b] + '`' + line[b:]
            stats['wrapped'] += 1
        lines[li] = line; changed = True; stats['lines'] += 1
    if changed and write:
        open(f, 'w', encoding='utf-8').write('\n'.join(lines))
print(dict(stats)); print('\n'.join(log[:15]))

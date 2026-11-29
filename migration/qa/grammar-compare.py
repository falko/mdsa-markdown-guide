#!/usr/bin/env python3
"""Rule-by-rule comparison of the grammars (numbered EBNF rules) in two PDFs.

    grammar-compare.py OLD.pdf TOP,BOTTOM NEW.pdf TOP,BOTTOM

Finds every grammar, a list of rules numbered from 1 ("1. expression = ..."),
in each PDF and compares the grammars in order: the number of rules, their
names, and their right-hand sides. Alternatives labelled a, b, c or i, ii,
iii, quotes, dashes and spacing are normalized. TOP,BOTTOM as for
pdf-text-diff.py (running headers and footers are ignored).
"""
import importlib.util, os, re, sys, unicodedata

spec = importlib.util.spec_from_file_location(
    'ptd', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pdf-text-diff.py'))
ptd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ptd)

RULE = re.compile(r'(?m)^\s*(\d+)\.?\s+([a-z][a-z \-]{0,50}?)\s*=(?!=)')


def grammars(pdf, margins):
    lines = []
    for n, page in ptd.strip_toc(ptd.pages(pdf, *map(float, margins.split(',')))):
        lines += page
    text = unicodedata.normalize('NFKC', '\n'.join(lines)).translate(ptd.TRANSLATE)
    # alternative labels on their own: "a.", "2.a", "i.", "iv."
    text = re.sub(r'(?m)^\s*(\d+\.)?([a-h]|[ivx]{1,4})\.?\s+(?=\S)', ' ', text)
    text = re.sub(r'(?m)^\s*(\d+\.)?([a-h]|[ivx]{1,4})\.\s*$', ' ', text)
    found, current = [], None
    matches = list(RULE.finditer(text))
    for k, m in enumerate(matches):
        num, name = int(m.group(1)), m.group(2).strip()
        end = matches[k + 1].start() if k + 1 < len(matches) else len(text)
        rhs = text[m.end():end]
        cut = rhs.find(';')
        rhs = rhs[:cut + 1] if cut >= 0 else rhs[:200]
        if num == 1:
            current = []
            found.append(current)
        if current is not None and num == len(current) + 1:
            current.append((name, norm(rhs)))
    return [g for g in found if len(g) >= 5]


def norm(s):
    s = re.sub(r'\s+', '', s)
    return s.replace('–', '-')


def main(old_pdf, old_m, new_pdf, new_m):
    old, new = grammars(old_pdf, old_m), grammars(new_pdf, new_m)
    print(f'grammars: old {[len(g) for g in old]}, new {[len(g) for g in new]}')
    problems = 0
    # pair the grammars by their number of rules, else in order
    pairs = []
    for gn in new:
        same = [go for go in old if len(go) == len(gn)]
        pairs.append((same[0] if same else (old[len(pairs)] if len(pairs) < len(old) else []), gn))
    for gi, (go, gn) in enumerate(pairs, 1):
        for i in range(max(len(go), len(gn))):
            o = go[i] if i < len(go) else ('-', '')
            n = gn[i] if i < len(gn) else ('-', '')
            if o != n:
                problems += 1
                print(f'grammar {gi}, rule {i + 1}:\n  old: {o[0]} = {o[1]}\n  new: {n[0]} = {n[1]}')
    print(f'{problems} rules differ')


if __name__ == '__main__':
    main(*sys.argv[1:5])

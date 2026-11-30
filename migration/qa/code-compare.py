#!/usr/bin/env python3
"""Checks that the code of the Markdown occurs in the original PDF.

    code-compare.py ORIGINAL.pdf TOP,BOTTOM FILE.md...
    code-compare.py ORIGINAL.docx - FILE.md...

Every code block and inline code span of the Markdown files (also <code> in
HTML tables) is looked up in the text of the original PDF, ignoring spacing,
line breaks and the kind of quotes and dashes. Code that does not occur was
changed by the conversion or by an edit: each is listed with file and line,
to be confirmed as intended (an erratum, a convention) or fixed.
TOP,BOTTOM as for pdf-text-diff.py. The Word source is the better original
where it exists: the text layer of a PDF loses some characters (subscripts,
symbols, underlined code), so code can look changed that is not. Markup in
the code (<ins> for underlining, <b>, <i>) is ignored.
"""
import html, importlib.util, os, re, sys, unicodedata, zipfile

spec = importlib.util.spec_from_file_location(
    'ptd', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pdf-text-diff.py'))
ptd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ptd)


def squash(s):
    s = unicodedata.normalize('NFKC', s).translate(ptd.TRANSLATE)
    s = s.replace('→', '->')
    return re.sub(r'\s+', '', s).replace('"', "'")


def docx_text(path):
    """The text of a Word document, a paragraph per line."""
    xml = zipfile.ZipFile(path).read('word/document.xml').decode('utf-8')
    paras = []
    for p in re.findall(r'<w:p[ >].*?</w:p>', xml, re.S):
        p = re.sub(r'<w:tab/>', '\t', p)
        p = re.sub(r'<w:br[^>]*/>', '\n', p)
        paras.append(html.unescape(''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>', p))))
    return '\n'.join(paras)


def code_spans(path):
    """(line, code) for the code blocks and inline code of a Markdown file."""
    src = open(path, encoding='utf-8').read()
    out = []
    for m in re.finditer(r'(?ms)^(```|~~~)[^\n]*\n(.*?)^\1\s*$', src):
        out.append((src.count('\n', 0, m.start()) + 2, m.group(2)))
    stripped = re.sub(r'(?ms)^(```|~~~)[^\n]*\n.*?^\1\s*$', lambda m: '\n' * m.group().count('\n'), src)
    for m in re.finditer(r'(`+)(.+?)\1', stripped):
        out.append((stripped.count('\n', 0, m.start()) + 1, m.group(2).strip()))
    for m in re.finditer(r'(?s)<code>(.*?)</code>', stripped):
        out.append((stripped.count('\n', 0, m.start()) + 1, html.unescape(m.group(1))))
    return out


def main(source, margins, *files):
    if source.endswith('.docx'):
        original = squash(docx_text(source))
    else:
        pages = ptd.strip_toc(ptd.pages(source, *map(float, margins.split(','))))
        original = squash('\n'.join(l for _, lines in pages for l in lines))
    total, missing = 0, []
    for path in files:
        for line, code in code_spans(path):
            c = squash(re.sub(r'</?(ins|b|i|em|strong|u)>', '', code))
            if len(c) < 3:
                continue
            total += 1
            if c not in original:
                missing.append((path, line, code))
    for path, line, code in missing:
        print(f'{os.path.basename(path)}:{line}: {code[:150]!r}')
    print(f'{len(missing)} of {total} code spans not in the original')


if __name__ == '__main__':
    main(*sys.argv[1:])

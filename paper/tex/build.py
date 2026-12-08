#!/usr/bin/env python3
"""Assemble the markdown sections into body.tex and compile main.tex.

Run from paper/tex/:   python3 -I build.py
Requires pandoc and pdflatex.
"""
import re, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..')
ORDER = ['section-1-introduction.md', 'section-2-background.md',
         'section-3-methodology.md', 'section-4-results.md',
         'section-5-discussion.md']

# bracketed markers in the markdown -> \citep keys in main.tex's bibliography
CITE = [
    (r'\[NISTIR\s+7275r4\]',            r'\\citep{nistir7275r4}'),
    (r'\[ISSTA\s+2026\]',               r'\\citep{eom2026}'),
    (r'\[arXiv\s+2026\]',               r'\\citep{krieger2026}'),
    (r'\[arXiv\s+2603\.01520[^\]]*\]',  r'\\citep{ruohonen2026}'),
    (r'\[ASE\s+2020\]',                 r'\\citep{stockle2020}'),
    (r'\[arXiv\s+2209\.08824\]',        r'\\citep{stockle2022}'),
    (r'\[AST\s+2023\]',                 r'\\citep{stockle2023}'),
    (r'\[CUG\s+2025\]',                 r'\\citep{holandarusu2025}'),
    (r'\[ICSE\s+2019\]',                r'\\citep{rahman2019}'),
    (r'\[Rahman et al\.;\s*GLITCH\]',   r'\\citep{rahman2019,rahman2020,saavedra2022}'),
    (r'\[NIST SP 800-126r2\]',          r'\\citep{nistsp800126r3}'),
]

def main():
    # the abstract: generated from the markdown, not hand-held in main.tex
    abs_md = open(os.path.join(SRC, 'section-0-abstract.md')).read()
    abs_md = re.sub(r'^# Abstract\s*', '', abs_md).strip()
    kw = ''
    m = re.search(r'\*\*Keywords\.\*\*(.*)$', abs_md, flags=re.S)
    if m:
        kw = m.group(1).strip()
        abs_md = abs_md[:m.start()].strip()
    for pat, rep in CITE:
        abs_md = re.sub(pat, rep, abs_md, flags=re.S)
    open(os.path.join(HERE, 'abstract.md'), 'w').write(abs_md + '\n')
    subprocess.run(['pandoc', '-f', 'markdown', '-t', 'latex', '--wrap=preserve',
                    '--no-highlight', 'abstract.md', '-o', 'abstract.tex'],
                   cwd=HERE, check=True)
    if kw:
        open(os.path.join(HERE, 'keywords.tex'), 'w').write(
            '\\noindent\\textbf{Keywords:} ' + kw.replace('·', '\\textperiodcentered{}') + '\n')

    parts = []
    for fn in ORDER:
        t = open(os.path.join(SRC, fn)).read()
        # the .tex numbers sections itself: strip "I. " and "A. " prefixes
        t = re.sub(r'^# [IVX]+\.\s+', '# ', t, flags=re.M)
        t = re.sub(r'^## [A-K]\.\s+', '## ', t, flags=re.M)
        for pat, rep in CITE:
            t = re.sub(pat, rep, t, flags=re.S)
        parts.append(t)
    body = '\n\n'.join(parts)
    open(os.path.join(HERE, 'body.md'), 'w').write(body)

    left = re.findall(r'\[(?!\\|none)[A-Za-z][^\]]{0,40}\]', body)
    if left:
        print('WARNING unresolved citation markers:', sorted(set(left)), file=sys.stderr)

    subprocess.run(['pandoc', '-f', 'markdown', '-t', 'latex',
                    '--wrap=preserve', '--no-highlight',
                    'body.md', '-o', 'body.tex'], cwd=HERE, check=True)
    for _ in range(2):   # twice, so \citep resolves
        subprocess.run(['pdflatex', '-interaction=nonstopmode', 'main.tex'],
                       cwd=HERE, check=False, stdout=subprocess.DEVNULL)
    log = open(os.path.join(HERE, 'main.log')).read()
    errs = log.count('\n!')
    und = log.count('undefined')
    print(f'errors: {errs}  undefined: {und}')
    print('wrote', os.path.join(HERE, 'main.pdf'))

if __name__ == '__main__':
    main()

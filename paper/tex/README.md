# LaTeX build

`main.tex` carries the preamble, title, structured abstract and bibliography.
The body is generated from the markdown sections one directory up — the
markdown is the source of truth, `body.tex` is derived and should not be
edited.

```
cd paper/tex
python3 -I build.py
```

Produces `main.pdf`. Needs `pandoc` and `pdflatex` with `booktabs`, `calc`,
`longtable`, `natbib`, `geometry`, `hyperref`, `listings` and `microtype`.

## On the document class

Built on `article`, styled to approximate a journal submission. EMSE wants
Springer's `svjour3` class, which was not available on the machine this was
first built on. Switching is small: replace the `\documentclass` line and the
title block with `svjour3`'s `\journalname`, `\title`, `\author`,
`\institute` and `\abstract` macros. The body needs no changes.

Before submitting, take the template from the EMSE submission instructions on
Springer's site rather than the Overleaf copy — the journal's own FAQ notes the
Overleaf one may lag.

## Generated files

`body.md`, `body.tex`, `main.pdf` and the LaTeX auxiliaries are build output.

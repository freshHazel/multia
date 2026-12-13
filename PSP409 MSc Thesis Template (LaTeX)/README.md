> **This folder now holds the thesis** *A Multi-Agent Simulation of University Students' Course Selection Decision-Making Processes* (English v3, condensed), typeset with this template. `thesis.pdf` is a compiled copy (pdfLaTeX + BibTeX, 59 pages). Text in orange square brackets marks details the author still has to fill in. Build with `make` or `latexmk -pdf thesis`.

# PSP409 MSc Dissertation Project --- Thesis template (LaTeX)

Xi'an Jiaotong-Liverpool University | Academy of Artificial Intelligence and
Advanced Technology (AIAT) | Department of Professional Skills and Practice

Version 1.0 | Academic year 2026-27

This template produces a Thesis that complies with the format required by the
PSP409 module guide. A Word template with the same layout is also provided;
use whichever you prefer, but do not mix them.

--------------------------------------------------------------------------
## 1. Files

| File | Purpose |
|---|---|
| `thesis` | The main file. Contains the preamble (all formatting) and the document structure. |
| `title.tex` | The title page. |
| `frontmatter.tex` | Abstract, declaration (including the generative AI statement) and acknowledgements. |
| `content.tex` | Chapters 1 to 7. This is where you write your thesis. |
| `appendices.tex` | Appendices. |
| `references.bib` | Your bibliography, in BibTeX format. |
| `XJTLU_Logo.png` | The University logo used on the title page. Do not move or rename it. |
| `figures/` | Put your figures in this folder. |
| `Makefile` | Convenience build commands. |

## 2. Building the document

You need a LaTeX distribution (TeX Live, MiKTeX or MacTeX).

```
make            # build the PDF
make clean      # remove the auxiliary files
```

Or directly:

```
latexmk -pdf thesis
```

The document is set up for **pdfLaTeX**. If you prefer XeLaTeX or LuaLaTeX,
delete the `fontenc` / `inputenc` / `helvet` block in the preamble and add

```latex
\usepackage{fontspec}
\setsansfont{Arial}
\renewcommand{\familydefault}{\sfdefault}
```

## 3. What to change

1. Set your title, name, student ID, supervisor and submission date in the
   metadata block near the end of the preamble of `thesis`. The title page
   and the PDF metadata read from these values.
2. Complete `frontmatter.tex`. Delete the generative AI section if you did not
   use generative AI, and delete the acknowledgements if you do not need them.
3. Write your chapters in `content.tex`. Replace every placeholder sentence.
4. Add your sources to `references.bib` and cite them with `\citep{key}` or
   `\citet{key}`.
5. Add your figures to `figures/` and include them with
   `\includegraphics[width=0.8\textwidth]{your-figure}`.

## 4. Format rules applied by this template

| Item | Requirement |
|---|---|
| Paper | A4, single-sided |
| Margins | Left and right 3.05 cm; top and bottom 2.54 cm |
| Body text | Sans serif (Helvetica, the Arial metric equivalent), 12 pt, 1.5 line spacing |
| Chapter heading | 14 pt bold, centred, numbered "Chapter N." |
| Section heading | 12 pt bold, numbered N.1, N.2, ... |
| Subsection heading | 12 pt bold italic, numbered N.1.1, ... |
| Captions | Small size, bold label; tables captioned above, figures below |
| Code | `lstlisting` environment, monospaced, single spacing |
| Page numbers | Lower-case roman in the front matter, Arabic from Chapter 1 (automatic) |
| Referencing | IEEE numeric by default; Harvard available by changing two lines |
| Length | Main body not exceeding 60 pages, normally at least 40 pages, excluding front matter, references and appendices |

## 5. Notes

* Build **twice** (or use `latexmk`) so that the contents list, the lists of
  tables and figures, and the cross-references resolve correctly.
* Never edit the auxiliary files (`.aux`, `.toc`, `.lof`, `.lot`, `.bbl`).
  They are regenerated on every build.
* Do not change the page geometry, the font size or the line spacing. The page
  limit in the module guide assumes the format set by this template.
* The bibliography is currently set to IEEE numeric. To use Harvard, follow the
  instructions in the preamble of `thesis` and rebuild twice.

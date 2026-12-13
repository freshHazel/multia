MAIN = thesis

all: $(MAIN).pdf

$(MAIN).pdf: $(MAIN).tex title.tex frontmatter.tex content.tex abbreviations.tex appendices.tex references.bib
	latexmk -pdf -interaction=nonstopmode $(MAIN).tex

clean:
	latexmk -C $(MAIN).tex
	rm -f *.aux *.log *.out *.toc *.lof *.lot *.bbl *.blg *.synctex.gz

.PHONY: all clean

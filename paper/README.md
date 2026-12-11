# Manuscript — My Name Is

Target journal: [Digital Scholarship in the Humanities](https://academic.oup.com/dsh/pages/General_Instructions).

## Build

Use the official [OUP LaTeX template](https://ctan.org/pkg/oup-authoring-template) (class `oup-authoring-template`; modern, medium, numbered sections, two columns), a complete TeX Live installation including BibTeX, and `abbrvnat.bst`. From this directory:

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Alternatively import the [official Overleaf template](https://www.overleaf.com/latex/templates/oup-general-template/ybpypwncdxyb) and replace its main TeX file and bibliography with these files. Keep the official class and style dependencies supplied by the template. The class is intentionally not vendored here.

## Editorial status

- Introduction and integrated literature review drafted; 23 cited bibliography entries.
- Core proposition: nominal/visual, narrative, and textual stylistic resources are distinct, potentially overlapping dimensions of persona creation, not mutually exclusive types or a hierarchy of artistic value.
- Structured abstract is provisional; findings explicitly pending. Corpus, analysis, results, discussion and conclusion are placeholders.
- No claims of completed empirical analysis or comprehensive historical coverage.
- Draft author and affiliations must be confirmed; no prospective collaborator is listed as a coauthor.
- DSH currently requests a structured abstract of no more than 250 words, up to 12 keywords, author-year references and an AI disclosure statement. Review current guidelines again before submission. The AI disclosure in the draft does not claim that author verification has already occurred.
- All citation keys checked against the bibliography. Local smoke test exercised the official class and front matter; a complete build of the actual manuscript was not performed because BibTeX was unavailable in the test environment.
- Bibliographic metadata and interpretation should be checked against the complete articles before submission, particularly recent and conference publications.
- Keep copyrighted lyrics and private working files out of the public repository.

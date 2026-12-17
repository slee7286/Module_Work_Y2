# Week 1: native Mentimeter poll pages

`body.tex` is a document-body fragment containing all 43 physical source pages in order. It has no document wrapper. Include it from the run root with:

```tex
\input{native-polls/body.tex}
```

The only graphics included by the body are the original paired scatterplots on source pp.31–32. Questions, options, all code panels, and the full embedded diagnostic-testing problem on pp.34–43 are native editable/selectable TeX. No original TeX was supplied or recovered.

## Parent build integration

The existing article packages `amsmath`, `amssymb`, `mathtools`, `graphicx`, `enumitem`, `booktabs`, `longtable`, and `hyperref`, plus the existing two-argument `\sourcecite`, suffice for layout. **Also load `\usepackage{upquote}` in the shared preamble** when using traditional TeX fonts, so the apostrophes in native `verbatim` code copy as straight ASCII quotes rather than typographic quotes. The standalone verification wrapper does so. The body itself never calls `\usepackage` or defines a document wrapper.

Figure references are relative to the run root. Standalone compilation from `native-polls/` without the run root in the TeX search path will not resolve them. The verifier compiles via stdin from the correct run root.

## Reproduce and verify

```bash
cd '/home/siheon/projects/OneDrive/Machine Learning/generated/runs/week-1-20261106-native-latex'
/home/siheon/projects/module-knowledge/.venv/bin/python native-polls/author.py
/home/siheon/projects/module-knowledge/.venv/bin/python native-polls/verify.py
```

Dependencies: Python environment above with PyMuPDF and Pillow; cached Tectonic at `/home/siheon/.local/share/module-knowledge/tools/tectonic-0.17.0/tectonic`. Override the latter using `TECTONIC` if needed.

- `coverage.json`: exhaustive page-by-page prompt/options/code/figure ledger, literal text, source image/render hashes and coordinates.
- `review-gaps.json`: exact source faults/ambiguities and locators, reproduction limits. Faulty options and truncated strings are preserved, not corrected.
- `verification-results.json`: actual build and source/native-selectability checks, by page.
- `verification.pdf`: real 43-page standalone native proof; source citations use a physical-page-only stub. Parent owns the final full/clean editions and masters.
- `code-transcriptions.json`: visually transcribed unique code panels; never executed.
- `medical-context.tex`: standalone copy of the fully native repeated diagnostic-testing context.
- `renders/page-01.png` through `page-43.png`: all original page renders inspected, not included as full-page assets.
- `renders/contact-*.png`: original-page visual inspection contact sheets.
- `renders/pNN-imageN.png`, `image-inventory.json`: original embedded context/branding images retained as audit evidence, never used to rasterise code in the body.
- `assets/scatter-pair.png`: sole included plot-only artwork, crop coordinates and hashes in coverage ledger.

Source editor line-number gutters and syntax colouring are not teaching code and are not reproduced as code characters; their line ranges remain in the ledger. Original paragraph/option/code line breaks are retained. The tiny duplicate Results-table wording is represented once as native numbered options, with each displayed zero score retained and explicitly not interpreted as an answer key. Original blank response fields on pp.18 and 20 and the no-options discussion page 26 remain blank, not invented options.

All 43 original rendered pages and all unique enlarged raster context panels were visually inspected. The verifier compares actual source PDF text against the native ledger and checks that questions/options/code occur as selectable text in the actual compiled PDF; raster source code was manually compared visually, not OCRed. No source teaching code or other untrusted code was executed.

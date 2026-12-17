# Week 5 lecture handoff

## Finished component

- `body.tex`: comprehensive native LaTeX fragment, with no preamble/document environment. All lecture topics and useful appendix content are retained; the appendix is separately marked non-examinable. British-English study prose, explicit assumptions/normalisations, derivations and recaps are used.
- Both complete 90-page lecture PDFs and both complete transcript streams were read. `coverage.json` separately dispositions every one of the 180 physical source pages and all 3,670 transcript lines using 53 non-overlapping inclusive ranges. Blank Notes pages, empty answer placeholders, repeated navigation and incidental conversation have explicit dispositions.
- Five main questions are reproduced natively with their complete original subparts, immediately followed by distinct supplied-written, spoken and independent answers. Three appendix question pages are represented as two labelled prompt groups, with independent answers, never invented official solutions.
- `figures/` contains 16 original-artwork assets: 15 embedded artwork images recovered with their PDF soft masks composited over white, plus one vector-only crop (Bayesian updating). No full-slide screenshots or text/equation screenshots are used. `figure-ledger.json` records page/bounds/acquisition; executable verification records asset hashes and target labels.

## Verification and review

- `verify-lecture.py` executes independent exact-arithmetic/numerical checks using the project's Python environment and the standard library (plus PyMuPDF for PDF inspection). No numpy/scipy/sympy are required. No supplied/downloaded teaching code is executed; no model endpoint is called.
- `verification-results.json`: 75 checks passed in the final execution. Checks include source/page/range accounting and hashes; supplied SGD, norm and inverse calculations; non-unit-scale soft-threshold KKT cases; non-orthogonal coordinate-descent descent, residual invariants and KKT; original-unit/intercept reconstruction; LASSO coefficient non-uniqueness; ridge/early-stopping spectral counterexample; Gaussian/Laplace penalty normalisations; cardinality non-convexity; and log-spaced penalty paths.
- The two PDF editions differ in text and raster content **only** on supplied answer pages 10, 24, 34, 43 and 63; this is checked independently in the verifier.
- `lecture-preview.pdf` is a **private full-provenance preview**, not a parent-owned final delivery. Final preview: 27 physical pages, selectable native text, zero overfull-box warnings, zero missing-glyph warnings. One harmless underfull-box warning remains. Absolute asset-path warnings concern only the assembled preview; `body.tex` keeps the required run-relative paths.
- All 27 final preview pages were inspected in three contact sheets for layout. Final physical pages 8, 18 and 21 were additionally inspected at individual-page resolution for norm artwork/soft masks, all seven LASSO plots, and spectral equations/corrections. Original source artwork was visually checked via source contact sheets and selected individual source renders (including pp.65 and 73). This is **not** a claim of high-resolution visual inspection of every source or every final integrated page.
- Short main question/answer groups are kept together in standard LaTeX minipages. Figure artwork/caption/full citation are similarly bound, avoiding orphaned captions. The source figure on p.40 can precede its dependent paragraph over a page transition; it still comes before, not after, the explanation.
- `preview-page-map.json` maps all 27 authored labels to current physical preview pages. `review-gaps.json` records exact source locators and current preview positions; final integrated physical-page mappings deliberately remain unset for the parent.

## Important corrections preserved separately

The notes retain the original expression/wording in full-only provenance or review ledgers and make the necessary correction/qualification visible in study prose:

- Ridge and early stopping use different spectral filters; `lambda ≈ 1/(k alpha)` is a small-eigenvalue scale heuristic, not universal exact equivalence.
- Norms require p >= 1; f_0 and 0 < p < 1 are not norms.
- Unit empirical feature scaling and the RSS versus half-RSS convention are explicit for univariate LASSO, coordinate descent and lambda_max.
- Positive lambda makes ridge positive definite. LASSO coefficients may be non-unique under collinearity, even though fitted values are unique.
- Actual p.73 render omits the transpose in the quadratic OLS expansion; corrected transpose and half-average objective are shown separately.
- P.72 needs a unit-vector/Rayleigh restriction in the positive-minimum statement, and its augmented-data cross-product needs `/n`.
- P.65's compressed rescaling line is replaced by an explicit original-unit transformation, with the original line separately retained; intercept reconstruction is stated correctly.
- Bayes' denominator must condition on X; Gaussian-prior ridge lambda needs conversion between RSS and average RSS.
- Backward selection causes the smallest **increase**, not reduction, in optimally refitted RSS.
- The displayed Mallows' Cp coefficient double-counts model size if used as the per-variable lambda; corrected criterion and noise-variance qualification are explicit.
- Machine epsilon is not the smallest positive representable floating-point number.
- The exact quasi-norm expression is correct, but squaring the prematurely rounded 7.47 does not give 55.86; sufficient intermediate precision is retained.

## Parent integration contract

- All authored files are under `lecture/`; snapshots, repository, tutorials, other runs and root-level parent artefacts were not modified.
- Body graphics use `lecture/figures/...` relative to the run root.
- Required mathematical/graphics packages: `amsmath`, `amssymb`, `graphicx`. No extra custom maths macros, TikZ, algorithm or listing package is needed. `minipage`/`tabular` are standard LaTeX. The preview uses the existing Unicode/fontspec, British babel, enumitem, xcolor/hyperref/xurl style for layout and breakable provenance.
- Parent macros: `\sourcecite{path}{locator}` and `\sourceinfo{commentary}`, shown in full and explicitly omitted in clean. Citations already use `\detokenize{...}`.
- The date 2 November 2026 is explicitly provisional: transcript Halloween/Friday references do not corroborate the event-folder delivery date.
- The parent owns the six final PDFs, clean/full integration, final page mappings and final all-edition visual/content checks. Do not mistake this preview for completion of those parent-owned acceptance criteria.

## Re-run

Use `/home/siheon/projects/module-knowledge/.venv/bin/python` for the Python scripts.

1. `prepare-assets.py` recovers original artwork (including PDF soft masks).
2. `build-evidence.py` refreshes coverage/question/review/authoring ledgers and assembles `lecture-preview.tex`.
3. Build the preview with the read-only project `scripts/build-pdf.sh` and its pinned Tectonic engine.
4. Run `verify-lecture.py` and `review-preview.py`. The latter adds the preview physical-page mappings to `review-gaps.json` and refreshes page renders/contact sheets.

A body change requires refreshing evidence, rebuilding and rerunning verification. The verifier writes an explicit failure JSON on exceptions rather than leaving a stale success result.

# Mock Midterm 1 authoring hand-off

All writes for this task are confined to this run's `authoring/`. Frozen source PDFs, extracted text/JSON and ten source renders were read; all ten individual source renders were inspected. No original teaching Python was executed and no external model endpoint was called.

## Deliverable

- `body.tex`: native selectable LaTeX fragment; no document class, preamble or top-level section. Three complete problem statements, each immediately followed by its complete supplied official solution, followed by clearly independent supplementary explanations. All mathematical subparts, marks, data, supplied code and correction excerpt retained. Source errors/ambiguities are preserved and qualified visibly in both editions.
- `coverage.json`: 10 physical source pages, 3 problems, 27 subpart obligations, 100 points; table/figure accounting.
- `practice-pairing.json`: complete question/answer LaTeX, hashes, authority, source locators, subpart ledger and sequence.
- `source-code.json`: two ordered PDF-transcribed canonical code blocks. No `.py` was supplied: no original-byte fidelity claim. Four-space indentation reconstructs visible nesting; Unicode minus is intentionally retained.
- `review-gaps.json`: source qualifications, code typography/excerpt limitations, unspecified simulation order, missing teaching-date metadata and final-integration scope.
- `verify-mock.py`, `verification-results.json`: executed structural, independent maths, simulation, PDF code/content and dependency checks. Results include source/body/dependency hashes, full numerical precision, standard errors and actual local PDF hashes.

## Rebuild and verify

Use `/home/siheon/projects/module-knowledge/.venv/bin/python` for each script, in this order:

1. `build-ledgers.py` regenerates ledgers from the body.
2. `build-local.py` compiles local clean/full wrappers using the pinned `/home/siheon/projects/module-knowledge/scripts/build-pdf.sh`.
3. `verify-mock.py` independently recalculates results and verifies both local PDFs.

The final local builds each contain 11 pages. These are authoring checks, **not** the parent-owned final deliverables/page mappings. The local wrapper creates a title/contents page and its own parent section solely for testing. The body needs no figures or TeX transclusions.

## Dependencies

- Pinned Tectonic 0.17.0 and its TeX bundle.
- LaTeX: `fontspec`, `amsmath`, `amssymb`, `mathtools`, `booktabs`, `enumitem`, `hyperref`, `fvextra`, `xurl`, `needspace`, `upquote`; `geometry` for wrappers.
- Fonts: FreeSerif, DejaVu Sans, DejaVu Sans Mono. Use zero paragraph indent, 24 mm margins for the local contract.
- Python verification: standard library plus installed PyMuPDF (`pymupdf`). Pillow was used only to produce inspection contact sheets; it is not required to build or verify notes.

## Verified results and source qualifications

- Bayes risk 1/4; fixed six-point 1-NN risk 0.295699750625; leave-one-out error 2/6; Cover–Hart bound 3/8, with independently derived limiting expected risk 1/3 for this distribution.
- Unique KKT tuple `(x,y,lambda,mu)=(0,3,4,0)`, value 8; both line/disk intersections give negative disk multipliers; local value derivative is -4.
- Separate stdlib sufficient-statistic simulation, 200,000 replications at each mean: OLS/positive-part JS estimates 0.500804/0.483155 at the all-ones mean and 0.499919/0.139994 at zero. Zero-mean independent chi-square quadrature gives 0.1399971671757263. These are not supplied NumPy-program outputs.
- Source answers 4–5 of Problem 3 describe intended/corrected Monte Carlo, not actual buggy fresh draws; the correction is an ellipsis excerpt. The supplied `0.49 vs. 0.51` has no explicit variable order. Native source Unicode minus is not a runnable Python operator. All are qualified in both editions.
- Source mathematical statements about pointwise conditioning, dimension reduction and active/positive multipliers have visible qualifications, without rewriting the supplied answer.

## PDF/code verification and layout

The exact canonical code (including reconstructed indentation, internal spaces, blank lines and Unicode minus) is checked against both local PDFs using the monospaced glyph coordinate grid. Plain PDF extraction omits spaces following the minus glyph; **do not remove all whitespace and call that a whitespace check**. Geometry reconstruction recovers those spaces and compares the full block. No code quote characters occur in the supplied listings; exact block matching covers all printable characters present.

Both PDFs pass no-overfull-box, no-missing-glyph, no-U+FFFD, no-images, selectable native text and source-visibility checks. Source text is not embedded as screenshots. Tectonic still warns about an invalid UTF-8 comment in dependency `lineno.sty:296` and absolute font paths; neither produces missing/replacement glyphs in compiled content.

`local-visual-review.json` records sampled local visual review. Parent must compile both final editions, check final code/table/maths content, generate final physical-page mappings and perform the final all-page visual review. Do not treat the local 11-page counts or sample review as final integration evidence.

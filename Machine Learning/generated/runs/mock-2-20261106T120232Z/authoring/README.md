# Mock 2 authoring hand-off

All deliverables are confined to this run's `authoring/` directory. No Week 5, course source, repository or other-run files were modified.

## Integration

- `body.tex` is the finished native fragment: instructions; complete Problem 1 and all subparts → supplied official solution → independent supplementary explanation; then the corresponding complete pairs for Problems 2 and 3.
- The wrapper must load `fontspec`, `amsmath`, `amssymb`, `booktabs`, `enumitem`, `fvextra`, `upquote`, `needspace` (local wrapper additionally uses `mathtools`, `hyperref` and `xurl`). Use Unicode fonts; tested with FreeSerif, DejaVu Sans and DejaVu Sans Mono. Do not replace verbatim straight quotes with typographic quotes.
- Wrapper macros: `\sourcecite{path}{physical-page locator}` and `\sourceinfo{optional commentary}`. Suppress both in clean editions; retain in full. Required mathematical/model qualifications and official-versus-independent answer labels remain visible either way.
- No artwork assets are needed. No teaching plots/diagrams appear in the supplied 11 physical pages; all equations, tables, code and options are native. Inspection PNGs are not publication figures and must never be embedded as source-page reproductions.
- Each pair uses an entire original problem as the question unit, retaining all subquestions before any answer. Long questions/solutions deliberately remain breakable rather than being forced into oversized minipages.

## Verification

Run using `/home/siheon/projects/module-knowledge/.venv/bin/python`:

1. `authoring/build-ledgers.py` refreshes metadata from the current fragment and frozen extracted files.
2. `authoring/build-local.py` compiles clean/full local PDFs with pinned `/home/siheon/.local/share/module-knowledge/tools/tectonic-0.17.0/tectonic`.
3. `authoring/verify-mock.py` runs independently authored checks and writes `verification-results.json` with body, source and dependency hashes.

The verifier uses Python's standard library for exact fractions, independent Monte Carlo and analytic checks; PyMuPDF checks local PDFs. Pillow and PyMuPDF are present. NumPy and SymPy are absent, but are not needed and were not installed. Supplied teaching code was never executed. Its 11 original lines plus the supplied one-line correction are data-only `.txt` transcriptions and appear as native verbatim in both editions. Every extracted PDF code line, including spaces, punctuation and straight quotes, is checked against those transcriptions. As PDF-only sources provide no original `.py`, no claim is made about original programming-source byte identity or line endings.

`local-full.pdf` and `local-clean.pdf` are validation artefacts, not parent final outputs. Six local full pages were visually sampled (recorded in `local-visual-review.json`); clean/full compiled without overfull or missing-glyph warnings. Parent owns final physical-page mappings and all-page integrated clean/full visual review.

## Mathematical caveats retained visibly

- Bakery response units are hundreds of loaves: actual dollar loss is 100 times the supplied expression, with the same minimiser.
- A realised CV mean below the irreducible expected-risk floor is possible and does not contradict the data-generating model. Fixed-design and random-design averaging must not be conflated.
- The Gaussian/unrestricted prediction model does not enforce non-negative/integer production.
- The supplied `49/900 ≈ 0.054` is coarse rounding; exact k=3 risk is `1249/900` and the optimum remains k=3.
- Zero multiplier does not imply inactive constraint in general; the KKT case argument is valid for this problem.
- The corrected conditional empirical ratio requires a non-empty masked subset.
- Seed/output and shadow-price statements have their necessary environment/local-first-order qualifications.

`review-gaps.json` separates these points from missing-source issues: no official answers or physical pages are missing. Source remarks are not silently recast as corrected official answers.

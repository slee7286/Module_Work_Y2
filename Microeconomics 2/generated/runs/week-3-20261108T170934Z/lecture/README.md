# Week 3 lecture component

Canonical editable source: `lecture/body.tex`. It is a body fragment: no preamble or top-level section. Parent supplies the dated heading/TOC and compiles the six final PDFs. Date 19 October 2026 is provisional, derived from the source folder. All writes by this author were confined to `lecture/`.

## Coverage and assembly

- `coverage-ledger.json`: one primary non-overlapping disposition for each of 118 physical PDF pages and all 4,108 physical transcript lines. Citations can legitimately overlap; source accounting does not.
- `assembly-ledger.json`: 21 stable `micro2-w03-*` blocks, crossweek deduplication actions, supplementary-versus-recorded status.
- `figure-ledger.json`: 12 original artwork assets. PDF soft masks are composited on white before embedding; ignoring them made the transparent price-correlation schematic black in the first audit and was repaired. Original source screenshots/contact sheets live only in `audit/`, never in the compiled body.
- `source-errors.json`: original errors/disagreements retained, with substantive corrections also visible in clean prose. Especially: inconsistent spoken tariff surplus; OLS/IV population identification versus finite-sample unbiasedness; sigma comparative statics and limit; split/pooled coefficient restrictions; finite/log elasticities; and the non-PSD printed A-C-H correlation submatrix.
- `review-gaps.json`: provisional date, bounded external-reading gaps, underspecified case details, final parent review obligations.

`body.tex` uses `\sourcecite{\nolinkurl{exact source/path with spaces}}{physical p./pp. or lines}` and `\sourceinfo{optional audit narration}`. Clean rendering should remove only those typed metadata macros, not mathematical qualifications. Both figure captions and citations are inside the same minipage; the native correlation table has its caption/citation protected likewise. Figure paths are relative to the run root (`lecture/figures/...`). The standalone audit wrapper adds `\graphicspath{{../}}` because Tectonic resolves from the wrapper's directory.

Week 2 already includes the tariff proof and bundle example. For a mega-document, shorten the Week 3 refresher by linking to the Week 2 IDs recorded in the assembly ledger, but retain the newly spoken metering numbers and explicit inconsistency correction. The entire market-definition deck is covered: pages 17–37 are labelled supplementary, not silently omitted because both recordings stop after the cellophane discussion. Note 2's film IV example is likewise supplementary; the footnote undermining the simplified exclusion restriction is preserved.

## Reproduce local verification

From the run root:

```sh
/home/siheon/projects/module-knowledge/.venv/bin/python lecture/prepare-figures.py
/home/siheon/projects/module-knowledge/.venv/bin/python lecture/author-audit.py
sh /home/siheon/projects/module-knowledge/scripts/build-pdf.sh lecture/audit-wrapper.tex
/home/siheon/projects/module-knowledge/.venv/bin/python lecture/verify-lecture.py
```

`audit-wrapper.pdf` is an audit-only full-provenance build, not one of the six final deliveries. Pinned Tectonic 0.17.0, DejaVu Serif, Unicode fontspec/upquote, URL obeyspaces before hyperref, 24 mm margins, zero paragraph indent, and 10/9 pt math-size declarations are in its editable wrapper. Body-local emergency stretch permits line breaking without shrinking text. A few underfull-box warnings remain; no overfull boxes or missing glyphs in the passing audit build.

`verify-lecture.py` is independently written from the authoring/ledger scripts and actually executed. It uses exact rational finite-support distributions and independent linear algebra/profit comparisons, not supplied teaching code. It verifies 65 simultaneous-equilibrium/covariance cases, IV/Wald identities, fully interacted versus split regressions, derivative and critical-loss calculations, numerals, frozen-source hashes/counts, disjoint coverage, source locators, dependency hashes and native selectable PDF content. Every decoded embedded PDF image must match an allowlisted original-artwork asset. `verification-results.json` records actual checks, counts and hashes; it does not claim that numerical tests prove identifying assumptions or pedagogical completeness.

After parent assembly, independently check both clean/full components and combined outputs for font glyphs, overflows, citations, exact final physical-page locations, and figure/table grouping. Local audit pagination is not final pagination.

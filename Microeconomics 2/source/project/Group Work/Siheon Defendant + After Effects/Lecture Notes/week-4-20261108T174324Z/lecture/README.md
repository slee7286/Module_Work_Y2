# Week 4 lecture component handoff

## Ready for parent integration

- `body.tex`: self-contained native LaTeX synthesis, with stable `micro2-w04-*` labels. Parent supplies dated lecture section/title and contents. No input fragments, raster assets or full-page screenshots are embedded.
- `audit-clean.pdf`: 16 pages; `audit-full.pdf`: 18 pages. These are local audit copies, **not** the parent's final six PDFs.
- Both entire transcripts read separately; new market-definition continuation retained before the oligopoly material. Sequential games and reputation retained from the written sources even though neither recording reaches them. Note 4/reputation explicitly labelled **non-assessed**.
- Complete BP/Shell question (all four subparts), IKEA scenario and chain-store scenario precede their authority-labelled worked answers. Classroom questions are also immediately answered. Independent explanatory additions are distinguished from supplied lecturer reasoning.

## Required preamble

Use `fontspec`, `upquote`, `amsmath`, `amssymb`, `graphicx`, `enumitem`, `xurl`, `xcolor`, `tikz`, `needspace`, `hyperref`; no TikZ libraries beyond core are required. Body needs a one-argument `\sourceinfo` macro: print it in full, gobble it in clean. No `\sourcecite` calls occur in this body.

Audit wrappers use DejaVu Serif, 24 mm margins, no paragraph indent, `\DeclareMathSizes{10}{10}{8}{6}` and `{9}{9}{8}{6}`, and pass `obeyspaces` to `url` before hyperref. `AutoFakeSlant=.2` was added to the main font because the available font lookup lacked an italic shape; final logs have no font warnings. Preserve equivalent typography or inspect any substitution. Keep the `Needspace` protections and final recap minipage when integrating.

## Reproduce inside lecture/

```sh
/home/siheon/projects/module-knowledge/.venv/bin/python prepare-audit.py
/home/siheon/projects/module-knowledge/.venv/bin/python verify-lecture.py
sh /home/siheon/projects/module-knowledge/scripts/build-pdf.sh audit-clean.tex
sh /home/siheon/projects/module-knowledge/scripts/build-pdf.sh audit-full.tex
/home/siheon/projects/module-knowledge/.venv/bin/python finish-audit.py
```

`prepare-audit.py` regenerates audit wrappers/ledgers; it never rewrites body.tex. `verify-lecture.py` is executable and authored independently of teaching code. SymPy 1.14.0 and mpmath 1.3.0 are staged in this component's `dependencies/`, loaded explicitly by the verifier; neither source directories nor repository environment were modified. The project venv lacked SymPy and pip, so the system pip installed only into that local target. PyMuPDF/Pillow already work in the project venv for the final checks.

## Executed results

- **192 passing checks**: symbolic Cournot FOC, concavity, response slope, symmetric equilibria/deviations, profit monotonicity, cartel incentives; exact oil arithmetic; asymmetric shares/FOCs/corners; Bertrand profit derivative and candidate deviation checks; entry normal-form Nash enumeration/backward induction; twenty-stage chain-store recursion; reputation Bayes/indifference/entry constraints; survey elasticity; plot values; coverage integrity.
- Source accounting: **88/88 PDF pages** (81 lecture, 3 Note 3, 4 Note 4); **4,156/4,156 transcript lines**, partitioned into **42 nonoverlapping ranges** with stable IDs. Repetition and incidental speech are explicitly classified, not counted as newly authored content.
- All **five frozen lecture-source hashes** match the manifest.
- Both PDFs: **zero overfull boxes, zero missing glyphs, zero font warnings, zero raster images**; selectable text and clean/full provenance behaviour checked.
- Source diagrams were visually inspected; initial all-page audit contact sheets and final changed/key layouts reviewed. Contact-sheet checks establish gross layout, not every glyph's visual correctness. Final component/master integration still needs parent layout and pairing checks.

## Important visible corrections

1. Exact isoelastic Cournot reaction curves are not globally decreasing; native curves and local slope condition replace the schematic generalisation.
2. BP/Shell exact merger gain is **28%**; the slides' about 29% comes from early rounding. Numerical substitution `3/(3-2)=1.50` is erroneous; correct denominator is `3-1`.
3. Continuous-price Bertrand has no attained best reply for `c < rival price <= monopoly price`; 'just undercut' is a limit, not a fixed epsilon rule. At rival price c the best-response set contains all own prices at least c.
4. Asymmetric Cournot shares require the stated active-set restrictions; corner equilibria are supplied.
5. Note 4's cafe action is Enter/Out, not Enter/Accommodate. Beliefs require a Bayesian assessment; the always-enter-first-cafe construction requires **0 < theta <= 1/4**, not merely the probability-feasibility bound theta <= 1/2. The zero-prior endpoint is separately qualified.

## Ledgers / remaining review items

`coverage-ledger.json`, `figure-ledger.json`, `review-gaps.json`, `source-errors.json`, `review-locations.json`, `assembly-ledger.json`, `dependency-ledger.json`, `cross-week-ledger.json`, `verification-results.json`, `pdf-checks.json`.

- Teaching day remains provisional: folder says 26 October 2026; supplementary notes are dated November. Parent must not silently mark it verified.
- Textbook references 12.2, 12.3, 13.5, 13.6 are unavailable and not inspected.
- Spoken historical/legal case details are teaching illustrations, not independently verified current legal advice. Unstable deadline/magnitude descriptions are confined to full-only commentary; economic mechanisms retained.
- Note 4 does not solve all prior regions. No unsupported equilibrium extension is presented.
- `review-locations.json` gives current **physical audit-PDF pages**, not final integrated pages. Parent must regenerate locations after integration.

All writes are inside this authorised run's `lecture/`. Week 5 and other-run/source modifications were not undertaken.

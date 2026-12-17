# Week 3 tutorial handoff

- Main fragment: `tutorial/body.tex`; resolve all `tutorial/...` inputs from the run root. No preamble or top-level section.
- **53 current source pages**, plus **2 separate prior original PS1 dependency pages**; **11 complete question/answer pairs** and **40 stable subpart/unsplit IDs**.
- Four original PS1 questions are each immediately followed by the actual standalone official answer. PS1 original dependency: `week-1-20261108T160556Z/snapshot/source/tutorials/2026-10-08_01/PS 1.pdf`; exact source citation remains `source/tutorials/2026-10-08_01/PS 1.pdf`. Import this dependency into the parent manifest.
- Cross-week mega rules: `assembly-ledger.json`. Deduplicate original PS1 questions only, retaining separately labelled Week 1 independent/tutorial, Week 2 tutorial, Week 3 official and Week 3 tutorial authorities. Earlier runs were not edited.
- `native-source-pages.tex` is an **audit-only** 53-page source record. Do not append it to the main paired notes, which would duplicate questions. Its 54-page validation PDF includes one cover.
- PS2 DE Q1 has supplied tutorial-written answers. The other six PS2 questions have independently checked **nonofficial** practice answers. No standalone PS2 solution sheet is available; the authority gap remains.
- Preserve visible corrections: official Q4(c) prints cautious bundle £160 rather than £180; Q1(d) changes the cost model and uses a local DWL approximation; PS2 regression-direction defects and finite-change elasticity conventions are explicit.
- Local full/clean validation PDFs each have 22 pages; zero overfull boxes or missing glyphs. Native audit validation: 54 pages. `verify-tutorial.py` passed 118 checks, including complete source-to-native questions, complete selectable questions on single physical pages, official red-span English prose, 357 long source narrative lines, quadrature and exhaustive games/location checks.
- Required wrapper: 24mm margins, parindent 0; fontspec Unicode, upquote; URL obeyspaces **before** hyperref, xurl, needspace, amsmath/amssymb, graphicx, array/booktabs. Native figure labels use installed Nimbus Sans; local body uses DejaVu Serif.
- Main figures: two genuine cropped original vector artworks with all labels native, plus two explicitly independent native practice schematics. Captions/citations/images are protected together.
- The provisional date is 22 October 2026. Assignment weekdays independently match 2026; no calendar conflict.
- Nonfatal underfull-box and PDF version warnings remain. Tectonic automatically fetched missing build fonts (`line10.pfb`, `lcircle1.pfb`) on initial compile; later builds used cache. No course material was submitted to an external model/research endpoint.
- Parent owns the final six PDFs, final master integration and final physical-page review mapping. Local validation is not final six-edition verification.

Reproduce locally with the pinned interpreter: `prepare-sources.py`, `author-ledgers.py`, `build-validation.py`, `final-review.py`, then `verify-tutorial.py`. The preparer regenerates question/figure assets but does not overwrite `body.tex` or the manually transcribed `official-PS1-Q*.tex` files. Earlier runs are read-only dependencies.

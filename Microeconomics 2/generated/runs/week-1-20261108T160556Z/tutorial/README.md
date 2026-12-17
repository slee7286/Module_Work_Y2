# Week 1 tutorial component — parent hand-off

## Integration

- Main study fragment: `tutorial/body.tex`. From the run root use `\input{tutorial/body.tex}` beneath the parent's top-level tutorial section. It has no preamble, document environment or top-level `\section`.
- `question-PS1-Q1.tex` … `question-PS1-Q4.tex` contain complete source questions, including every subpart and the page-spanning Q2 context. `question-T1-EX1.tex` is the genuinely separate tutorial extra question. Every question is immediately followed by its own answer in `body.tex`.
- `native-source-pages.tex` is the 40-page ordered native **audit supplement**, including administrative content and duplicate slide builds. Do not append it as a second study-question appendix: that would duplicate the question/answer sequence. It is supplied for exact source-block auditing; the main notes consolidate duplicates.
- Seven original graph crops are `figures/*-art.pdf`, with their surrounding labels native in matching `figures/*.tex`. Only these genuine diagram assets may be embedded. Source-review PNGs are review artefacts, not note figures. Figure, caption and citation are protected in a minipage in the main fragment, and each diagram precedes its dependent explanation.
- Required packages: `amsmath`, `amssymb`, `graphicx`, `array`, `booktabs`, `needspace`, `xurl`; use a Unicode `fontspec` setup (for £ and source curly quotes). The parent's normal `upquote`, `fvextra`, 24 mm margin and zero paragraph indentation remain appropriate. No teaching code exists in these two sources.
- Parent provides `\sourcecite{exact/source/path}{physical locator}` (full-only) and `\sourceinfo{optional provenance}` (full-only), dated top-level section, contents/navigation and all six final clean/full lecture/tutorial/combined PDFs. Answer authority, approximation warnings and consequential mathematical qualifications must remain in both editions.

## Provenance and future pairing

- `coverage.json`: every physical page, including final slide physical 38 / printed 39.
- `practice-pairing.json`, `question-ledger.json`: 5 complete practice pairs and 13 stable question/subpart entries. Subparts have their complete local wording, full question context, exact physical source locators, answer authority and future cross-week links.
- Q1 tutorial answers are **tutorial-written**. Q2–Q4 and the extra question have **independent worked answers — nonofficial**. Independent explanations/corrections are distinguished from the supplied Q1 passages.
- `source/tutorials/2026-10-22_03/PS1 solutions.pdf` is deliberately **not read**. It remains a deferred Week 3 permission-gated source gap. After permission, attach the actual official answers by stable PS1 IDs; do not replace or silently merge the earlier authorities. Week 2–5 authoring is not started here.
- 8 October 2026 is the provisional event-folder date, not a verified day on the source title pages (which say October 2026).

## Mathematics and source flaws

- Tutorial uses approximate elasticities δ=3, σ=0.5 from percentage responses. Exact isoelastic finite-change ratios imply δ≈3.7423, σ≈0.5119. A finite percentage ratio is not a derivative identity.
- Preserve the supplied Q1(d) DWL approximation £8 (unrounded £8.035714). Constant MC=£5 in the stem conflicts with upward isoelastic supply in (d). Independent consistent calibrations give £19.444444 with constant MC, versus £4.299497 with the upward-cost model (whose monopoly price is £5.298170, not £7.50). The body shows both derivations and labels their authority/assumptions.
- Source p.27 calls the negative signed term y P_D′(y) the gap; the positive gap is its negative. Original annotation is retained in the native source audit, correction kept separate.
- Other restrictions (interior/global optimum, fixed costs/entry, average-cost minima, welfare assumptions, perfect-discrimination exception, fee indifference and unspecified customer count) are explicit. `review-gaps.json` records the exact locators.

## Executed checks

Run with `/home/siheon/projects/module-knowledge/.venv/bin/python`:

1. `tutorial/prepare-tutorial.py` — authorised source extraction, exact question fragments, stable pairings, genuine vector artwork.
2. `tutorial/build-native-record.py` — native labels, ordered native source-page record, coverage.
3. `tutorial/verify-tutorial.py` — **independently authored** source/PDF reader and numerical checks; does not import or execute the authoring builders or teaching examples.

Latest execution: **128/128 checks passed**. Checks include actual source hashes; all complete PS question strings and subparts; question-before-answer ordering; 40-page coverage and ordered native blocks; every source-page numerical token and English word type (with the documented derivative-token normalisation); native formula/table structure; all resolved TeX input dependencies; balanced braces/environments; seven text-free vector assets and image whitelist; restaurant optimum and DWL by independent bisection/Simpson integration; two-part tariff surplus by independent variable-transform integration; insurance prices by exhaustive reservation-threshold search. `dependency-hashes.json` hashes all resolved fragments, not only `body.tex`.

These checks are not a substitute for final PDF verification. No local TeX engine was found; no compiler was installed and no external endpoint called. Parent must compile final editions, inspect actual rendered notes and boundaries, check warnings/selectable questions/native labels, and assign current physical PDF-page review locators. `verification-results.json` records this limitation explicitly.

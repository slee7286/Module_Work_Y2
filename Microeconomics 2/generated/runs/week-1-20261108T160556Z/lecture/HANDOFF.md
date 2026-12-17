# Lecture component hand-off

All authored files are inside this run's `lecture/` directory. No source, repository, tutorial, other run or later-week material was modified.

## Deliverable and evidence

- `body.tex`: native body fragment; parent supplies event heading/date and preamble. 18 stable `micro2-w01-*` section IDs, 43 exact module-relative source citations, four genuine original artwork crops. Nested bullet topic structure, rigorous CS/PS derivations and plain-language recaps.
- `coverage.json`: every one of 38 Lecture 1 and eight Note 1 physical pages classified; all 4,400 transcript lines classified exactly once in 52 inclusive nonoverlapping intervals. Source SHA-256 identities included. This proves accounting, not semantic completeness by itself.
- `figures.json` and `figures/`: original chart and three rental-market diagrams, with PDF-point crop boxes and source/asset SHA-256 identities. Images precede dependent explanations; minipages keep each image, caption and citation together.
- `assembly-ledger.json`: stable section/deferred-topic/problem IDs, package contract and reserved week ordering.
- `review-gaps.json`: source conflicts, visible mathematical corrections and explicit later-week deferrals.
- `verify-lecture.py` / `verification-results.json`: executable standard-library checks. Final run: **151 passed, zero failed**. Independent inverse-curve quadrature, finite differences, rational arithmetic and grid checks supplement author-reviewed derivations; this is not a formal proof assistant.

## Integration

Compile from a **run-root wrapper** so `lecture/figures/...` resolves. A wrapper inside `lecture/` needs its own asset-root adjustment; the optional local validator does this only in its generated wrappers, not in the deliverable body.

Use shared Unicode `fontspec`/`upquote`, British babel, `amsmath`, `amssymb`, `graphicx`, `enumitem`, and `hyperref`. **Load `\usepackage[obeyspaces]{url}` before `hyperref`**, or pass that option to url before it loads. Otherwise `\nolinkurl` silently removes filename spaces: `Lecture 1.pdf` becomes `Lecture1.pdf` in selectable citations. Local full-PDF checks explicitly verify the filename spaces survive. Use margin 24 mm and `\parindent=0pt`.

Parent retains ownership of the six final PDFs. Optional validation products are under `lecture/validation/`, not final user-facing component names:

- `validation-clean.pdf`: 14 pages.
- `validation-full.pdf`: 15 pages.
- No overfull boxes, missing glyphs or off-page text in either. Three underfull-box warnings per edition remain (cosmetic spacing).
- All four embedded images in each PDF match the original cropped assets pixel-for-pixel; body text/maths are selectable. Clean edition contains no `source/` paths or typed source commentary.
- Actual PDFs inspected through contact sheets and detailed formula/figure samples; not full-resolution every-page visual review. Parent must repeat checks in final component/combined editions.

Reproduce with the provided interpreter, running `make-assets.py`, `make-ledgers.py`, `validate-render.py`, `inspect-pdfs.py`, then `verify-lecture.py`. Asset/PDF helpers use installed PyMuPDF and Pillow; the verifier itself uses only Python's standard library. Tectonic is the installed pinned binary at `/home/siheon/.local/share/module-knowledge/tools/tectonic-0.17.0/tectonic`.

## Scope and consequential findings

- Date 5 October 2026 is folder-derived and provisional; do not label it schedule-verified.
- Both full streams were read (2,179 + 2,221 lines), including actual monopoly material taught at the end. Monopoly/monopsony, patents/secrecy, natural monopoly, data learning, direct network effects, lock-in/defaults, uniform-price MR/MC and first-stream profit-area reasoning are included.
- Note 1 expressly supplements **Lecture 2**. Its section 2 (physical pp. 1–3, ending before section 3) proves Lecture 1's surplus formulas and is included. Sections 3–5 are explicitly deferred: mark-ups (pp. 3–4), DWL (pp. 4–5), two-part tariffs and the three-part numerical example (pp. 6–8). Later weeks remain awaiting permission.
- **Deferred source error**: Note 1 p. 8 prints `168.75`, but `(1/2)*10*(135/8) = 84.375`. The verifier independently confirms this; correct and label it when Week 2 is authorised. Stable example ID: `micro2-note1-two-part-example`, subparts 1–3. Do not silently propagate the supplied arithmetic error or teach the later pricing scheme in Week 1.
- Visible Week 1 corrections/qualifications include FOC/SOC scope, finite versus infinitesimal elasticity, fixed/sunk costs and producer surplus versus profit, product-rule terminology, opportunity-cost unit/conflict normalisation, unsupported universal patent duration, and ceteris-paribus/status/warranty caveats. Original source errors/conflicts remain independently identifiable in the audit.
- Future assembly should deduplicate this meeting's taught monopoly introduction against Week 2, retaining new applications and cross-references rather than deleting unique explanations. Retain tutorial owner's PS stable IDs and question-immediately-followed-by-answer blocks; do not create remote answer appendices.

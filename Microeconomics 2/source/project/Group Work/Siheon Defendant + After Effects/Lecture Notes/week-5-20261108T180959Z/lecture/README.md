# Week 5 lecture component — parent handoff

Authorised root: `/home/siheon/projects/OneDrive/Microeconomics 2/generated/runs/week-5-20261108T180959Z/lecture/`.
All writes were confined to this directory. Frozen sources, repository, other runs and tutorial scope were untouched.

## Deliverables

- `body.tex`: native editable lecture synthesis, 40 stable labels (`me2-w05-l-*`, `me2-w05-q-*`), 14 immediately paired question/answer blocks. This is authored reconstruction/synthesis, not recovered original TeX and not a verbatim slide facsimile. Repeated overlays and repeated oral passages are consolidated; useful concepts, derivations, examples and caveats retained.
- `lecture-audit.pdf`: **22 pages**, local clean audit build.
- `lecture-audit_FULL.pdf`: **23 pages**, local provenance/full audit build.
- Three native payoff tables, two native diagrams, six original explanatory plots. Thirteen original embedded image assets retained for audit; only six plots appear in study PDFs. No full-slide text screenshots.
- `verification.json`: independently executed verifier, **374/374 checks passed**. Exact rational calculations test geometric/Bellman identities, PD and Bertrand boundaries, stationary/growth incentive constraints, Bayesian directions, and a best-deviation counterexample. Also checks source hashes, coverage partitions, label integrity, native matrix orientation, clean/full separation, selectable text, warnings, media-box bounds and final decoded plot pixels.

## Exact source accounting

- Lecture 5.pdf: 34/34 physical pages.
- Algorithmic Pricing.pdf: 32/32 physical pages.
- Transcript 1: 2,099/2,099 lines.
- Transcript 2: 1,939/1,939 lines.
- Total: **66 pages, 4,038 lines**, partitioned into **51 nonoverlapping inclusive transcript ranges**. Background/break/closing chatter and unrecoverable fragments are explicitly classified, not counted as teaching prose.
- Algorithmic pricing is **supplied supplementary material, not orally taught in either supplied recording**. Both recordings defer it to the following lecture. Retain that distinction in final integration; do not silently relabel it as orally delivered Week 5 content.

## Integration contract

The parent owns final component/combined/semantic-master PDFs. These audit filenames are not the parent's final deliverables.

Required packages/settings:

- `geometry` with **24mm margins**, `fontspec` with **Liberation Serif**; paragraph indentation **0pt**.
- `amsmath`, `amssymb`, `booktabs`, `multirow`, `graphicx`, `tikz`, `enumitem`, `needspace`.
- `\usepackage[obeyspaces]{url}` **before** `hyperref`.
- Full wrapper also uses `xcolor` for provenance.
- Define `\lectureassetroot` to this exact lecture directory (or a relocated equivalent). Images use `\lectureassetroot/assets/...`, so they do not depend on the eventual master's working directory.
- Define `\sourceinfo{...}`: gobble its argument in clean; render it in full. Do not strip ordinary teaching prose or mathematical qualifications.
- Import `body.tex` without renumbering its stable IDs. There are no external cross-reference label requirements and no transcluded computed-results fragments.
- Keep all seven diagram/plot explanation units' minipages, question `\Needspace` guards, and zero-indent assumption. Recheck in the final parent layouts; standalone passing does not establish master-layout health.

## Rebuild and verify

From `/home/siheon/projects/module-knowledge`:

```sh
sh scripts/build-pdf.sh '/home/siheon/projects/OneDrive/Microeconomics 2/generated/runs/week-5-20261108T180959Z/lecture/lecture-audit.tex'
sh scripts/build-pdf.sh '/home/siheon/projects/OneDrive/Microeconomics 2/generated/runs/week-5-20261108T180959Z/lecture/lecture-audit_FULL.tex'
.venv/bin/python '/home/siheon/projects/OneDrive/Microeconomics 2/generated/runs/week-5-20261108T180959Z/lecture/verify-lecture.py'
.venv/bin/python '/home/siheon/projects/OneDrive/Microeconomics 2/generated/runs/week-5-20261108T180959Z/lecture/finalize-handoff.py'
```

Builder pins Tectonic **0.17.0**. `body.tex` is the canonical reviewed content. `prepare-audit.py` can recreate wrappers/base ledgers but will reset enriched metadata; run verifier/finalizer afterwards if used. **Do not rerun `repair-layout.py`** on the already repaired body: it records a one-off authoring transformation, not an idempotent generator. No external model endpoints used; no supplied teaching code executed. SymPy was unavailable in the project environment, so verification uses standard-library exact `Fraction` calculations, not an unverified symbolic-output substitute.

## Provenance and review files

- `page-coverage.json`, `transcript-coverage.json`: complete page/range accounting.
- `question-ledger.json`: prompt scope, precise source locators, answer authority and actual physical PDF pages for every question.
- `native-fidelity-ledger.json`: 66 source-page-to-native-section mappings; distinguishes synthesis from facsimile.
- `artwork-ledger.json`, `figure-provenance.json`: original asset hashes, image/soft-mask xrefs, retained versus omitted/decorative/reconstructed figures.
- `source-errors.json`: 13 source-error/scope/conflict records. Original material errors retained separately; consequential corrections remain visible in clean study prose.
- `assembly-ledger.json`, `dependency-ledger.json`, `cross-week-ledger.json`: packages, asset-root/macro contract, hashes and semantic-master guidance.
- `review-queue.json`, `review-notes.md`: exact review issues/current page mappings and honest visual-review scope.
- `review/`: source/final contact sheets and enlarged final-page samples. `build-clean.txt`, `build-full.txt`, `.log` files retain real compiler output.

## Findings and remaining gaps

Corrected/qualified: PD equality boundary (beta >= 1/4), transcript 0.35 slip, overly broad folk theorem and finite-horizon claims, asymmetric-Bertrand tie/grid assumptions, capacity/rationing generality, best deviation for above-monopoly target prices, legal shorthand, and a reversed competition/collusion transcript phrase. The two streams name the water merger differently (Perrier/Evian versus Nestlé/Perrier); preserve the conflict, not a fabricated resolution.

Open:
1. The folder range **2–5 November 2026** is not an independently verified teaching date. Confirm against the authoritative schedule before final sign-off.
2. Optional technical reputation lecture note mentioned on Canvas is not supplied; no complete Bayesian equilibrium is inferred from it.
3. **No Tutorial 5 or official Tutorial 5 answers exist in the supplied scope. None created, copied or inferred.**
4. External papers, linked articles/filings and litigation updates are not supplied separately and were not fetched. Empirical percentages are retained as supplied, not re-estimated; no present-day legal status is certified.
5. Final parent component/master/mega-document builds and their layout checks remain parent-owned.

Visual review found and repaired: a question/heading orphan, split hub caption, and black strips caused by ignoring PDF soft masks. Final source image extraction combines the original image and original SMask on white, and all six final plots match those allowed decoded pixels. No overfull, missing-character, multiply-defined-label or undefined-reference warning remains. All-page contact-sheet review plus four enlarged final-page samples is **not** an all-pages full-resolution inspection.

Future feedback: **File, Page, Suggested change**, in ordinary sentences; physical PDF pages by default.

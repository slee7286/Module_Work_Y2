# Week 4 tutorial handoff

## Ready component

`body.tex` is the editable native component. It inputs seven `question-*.tex` and seven `answer-*.tex` fragments plus native figure-label wrappers. Use it directly; there is no question-only appendix to append to the notes.

- **44/44 current source pages read and accounted for:** PS3 2 pages; Tutorial 4 slides 42 pages. No Week 5 source opened.
- **7 complete question–answer groups, 23 stable units:** PS2-DE-Q2; PS2-DE-Q3; PS2-DE-Q4a–f; PS2-GT-Q1a–d; PS3-Q1a–d; PS3-Q2a–c; PS3-Q3a–d.
- Four PS2 groups have supplied tutorial-written content plus separately labelled independent checks. PS2-GT-Q1b's explanatory best-response reasoning is independently expanded from the supplied matrix; explicit supplied c/d answers are not confused with that expansion.
- All three PS3 groups / eleven subparts have independent nonofficial practice answers. **No supplied PS3 answer exists in this authorised corpus; that authority gap remains open.**
- Five original source vector figures, with all text replaced by selectable native labels. One separately labelled native mathematical answer graph addresses the explicit PS3 Q3a graph request; it is not represented as source artwork. No source/text screenshots or raster images are embedded in either local edition.

## Executed verification

`verify-tutorial.py` reports **112 passed, 0 failed** in `verification-results.json`. It imports no teaching code or preceding verifier. Checks include:

- Exact normalised selectable question text against both current PS3 source pages and the current tutorial's four PS2 questions; prior PS2 question files remain byte-identical to the Week 3 reference.
- Demand/supply covariance slopes from independently enumerated equilibrium observations; markup and finite-change calculations; all restaurant outcome probabilities/payoffs; both doping-game equilibria.
- Cournot exact rational arithmetic and a 20,001-point global deviation grid; continuous Bertrand undercut behaviour; convex-cost bounds and 10,000-price deviation grids at five points in each two-/four-firm equilibrium interval.
- Recursive input/graphic resolution and hashes; five text-free vector source-art assets; zero embedded rasters; all complete question blocks selectable in both actual local PDFs; edition-specific metadata switching.

Pinned `build-pdf.sh` / **Tectonic 0.17.0** built:

- `audit-clean.pdf`: **15 pages**.
- `audit-full.pdf`: **17 pages**.
- `audit-questions.pdf`: **7 pages**, a transcription-verification helper only, not another user edition.

Final clean/full logs contain **zero overfull, underfull, missing-character or font-fallback warnings**. All local clean/full pages were visually reviewed via contact sheets; source diagrams, dense equations, payoff tables, questions, answer transitions and final pages were checked. `visual-review.json` records the actual reviewed scope and final PDF hashes. The local wrapper deliberately has no parent section, so it numbers the component 0.1; final assembly must supply its own top-level section. Several local continuation pages have generous whitespace because each complete question group starts afresh; the parent must recheck final master pagination.

## Important mathematical findings

- Tutorial p7's displayed `c(y)=C y^theta` implies marginal-cost elasticity `theta-1`, not its prose label `theta`. The correct distinction is visible clean; the original erroneous label is retained full-only.
- Literal price-on-quantity regression is not the quantity-on-price elasticity equation. The original question wording is preserved. Bias signs and the pricing advice are explicitly conditional on regression direction and uncorrelated-shock assumptions.
- Supply elasticity: supplied percentage convention **2.5** is retained; independent exact-log value **2.3412352361** is separate.
- Cournot price **4/7**, per-firm profit **343/512**, and one-period exclusion gain **521/512 = 1.017578125**.
- Testing only the opponent changes the doping equilibrium to `(you dope, opponent clean)`; it does not make your equilibrium action clean.
- With convex cost `c(q)=q^2`, equal splitting and compulsory service of allocated demand, pure price equilibria are the interval `n^(-1/3) <= p <= ((n+1)/n)^(1/3)`. Entry-deterrence value is **not unique without selection**. The approximately **0.1850197375** joint payment is only the explicit marginal-cost-pricing selection benchmark, never an unconditional answer.

## Assembly / reproducibility

Requirements: `fontspec`, `upquote`, `amsmath`, `amssymb`, `graphicx`, `array`, `booktabs`, `needspace`, `tikz`, `url` with `obeyspaces`, `xurl`, `hyperref`. Load `url` before `hyperref`. Set `parindent=0`, 24mm margins and an 11pt body. Local audits use **Liberation Serif** (all four faces available) and **Nimbus Sans**; using the installed incomplete DejaVu Serif family caused italic fallback and was rejected. Recheck the parent's final font choice for glyph loss/fallback.

Resolve `tutorial/...` inputs and graphics from this run root:

`/home/siheon/projects/OneDrive/Microeconomics 2/generated/runs/week-4-20261108T174324Z/`

Define `\sourcecite` with two arguments and `\sourceinfo` with one argument, both no-ops for clean. Preserve visible answer authority and mathematical restrictions in both editions. `build-audit.py` supplies a working wrapper and pinned build invocation; it changes no repository files.

Reproduce within this directory with:

```sh
/home/siheon/projects/module-knowledge/.venv/bin/python build-audit.py
/home/siheon/projects/module-knowledge/.venv/bin/python verify-tutorial.py
/home/siheon/projects/module-knowledge/.venv/bin/python render-review.py
/home/siheon/projects/module-knowledge/.venv/bin/python finalize-ledgers.py
```

`author-assets.py` and `author-ledgers.py` are initial-authoring utilities; do not rerun them casually after editorial revisions. They reconstruct/copied fragments from frozen/read-only sources and would overwrite their own generated bodies/ledgers. Patch shared fragments and any relevant authoring utility when revising.

## Ledgers

- `coverage.json`, `source-page-ledger.json`: every current source page and its consolidation target; latter includes page-text hashes.
- `question-ledger.json`, `practice-pairing.json`, `answer-authority.json`: stable IDs, all subparts, explicit authority and pairing.
- `figure-provenance.json`, `figure-ledger.json`: original art crops/hashes/native labels; separate analytical-answer graph and repeated-figure omissions.
- `assembly-ledger.json`: required packages, roots and cross-week semantic assembly instructions.
- `dependencies.json`: recursively resolved native inputs/art and exact read-only source/reference hashes.
- `manifest.json`: counts, preferences-contract hashes and output hashes.
- `review-queue.json`, `review-gaps.json`, `page-map-clean.json`, `page-map-full.json`, `visual-review.json`: exact local review locations, remaining source gaps and layout scope.

**Mega-document rule:** PS2-DE-Q2/Q3/Q4 and PS2-GT-Q1 already appear in Week 3. Keep each original question once; retain Week 3 independent authority and Week 4 supplied tutorial-written authority as separately labelled adjacent answer blocks, including their nonidentical qualifications. Prefix occurrence TeX labels by week, not stable question IDs. Future authorised PS3 answers must be matched by the stable PS3 IDs and added as a new authority, not substituted for these independent answers. No future source has been accessed.

The date **29 October 2026 is provisional** (event folder); the tutorial cover states October 2026, while PS3 states November 2026. Full-only administrative material includes the source's next-tutorial agenda. Parent owns the final six-PDF build and integrated layout/source review. No repository, preference-register, prior-run or source files were modified; writes were confined to `tutorial/`.

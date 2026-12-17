# Microeconomics 2 Weeks 1–5 integrated editions

## Final artifacts

- `Microeconomics_2_Weeks_1-5.pdf` — clean study edition, 135 physical pages.
- `Microeconomics_2_Weeks_1-5_FULL.pdf` — full edition, 144 physical pages.
- Both editable wrappers input `body.tex`. Native mathematics, question wording, tables, answer labels and figure labels remain editable. Original artwork dependencies resolve to the five immutable weekly runs; see `dependency-hashes.json`.

## Rebuild

Run from this directory using the existing project environment, never the teaching-code environment:

```sh
/home/siheon/projects/module-knowledge/.venv/bin/python integrate.py
sh /home/siheon/projects/module-knowledge/scripts/build-pdf.sh Microeconomics_2_Weeks_1-5.tex
sh /home/siheon/projects/module-knowledge/scripts/build-pdf.sh Microeconomics_2_Weeks_1-5_FULL.tex
/home/siheon/projects/module-knowledge/.venv/bin/python verify.py
/home/siheon/projects/module-knowledge/.venv/bin/python finalise.py
```

The builder requires pinned Tectonic 0.17.0. Fonts and binary hashes are in `toolchain-hashes.json`. `verify.py` also builds an **audit-only** `independent-fragment-reference.pdf`, not a third study edition. It independently renders the original native question and answer fragments to compare selectable content against each final edition. It does not execute any teaching code, call a model endpoint or regenerate numerical solutions.

Any changed final PDF requires a new visual review and refreshed review hashes. `finalise.py` records this run's already performed visual inspection; running it alone is not a substitute for inspecting new renders.

## Integration and preservation evidence

- `semantic-merge-ledger.json`: exact source line ranges, canonical questions, original pairing records, source-week answer hashes and cross-week semantic dispositions.
- `question-occurrence-dispositions.json`: all 25 original tutorial-body question-input occurrences (24 practice occurrences plus the distinct tutorial extra), all source-ledger question occurrences, 43 lecture prompt/working-heading markers, stable targets and all 51 subpart/unsplit-unit checks.
- `native-preservation-checks.json`: 38/38 original native fragment checks — 14 complete questions each exactly once and 24 complete source-week answer blocks each once. A source-week answer block can itself contain multiple distinctly labelled authorities (official, tutorial-written, independent); those internal labels and content are retained, not flattened into one authority.
- `pdf-fragment-fidelity.json`: 76/76 independent rendered-fragment selectable-token coverage checks, covering the 38 fragments in both editions. This is a token-coverage test, not a claim that PDF extraction preserves every mathematical glyph in reading order. Exact native-fragment checks and visual review supply the complementary structure/order evidence.
- `source-agreement.json`: all 30 weekly source-manifest entries agree with their frozen snapshots and live read-only sources.
- `dependency-agreement.json`: all 196 recorded immutable input hashes still agree after compilation.
- `embedded-artwork-pixel-checks.json`: all 30 reused PNG assets match the actual embedded decoded pixels in both final PDFs. Vector artwork dependencies remain hashed and retain native editable surrounding labels.
- `physical-page-map.json`: exact final physical question/answer starts and topic navigation, separately for each edition.
- `verification-report.json`: final paths, PDF hashes, pages, zero-overflow/missing-glyph/reference-warning results and counts.
- `pdf-review/visual-review.json`: final-artifact visual-review record; every page was reviewed in contact sheets, with enlarged checks of PS1 Q4, PS2 DE Q2, PS3 Q3 and reputation scope.

## Semantic ordering and consolidation

Foundations → monopoly/welfare → pricing instruments → PS1 with all authorities → causal demand/supply estimation → PS2 demand estimation → market definition/evidence → simultaneous oligopoly → PS2 game theory → PS3 → sequential games/reputation → repeated competition/collusion → supplementary algorithmic pricing → assignment instructions. The full edition adds a source-gap appendix.

PS1 original questions occur once, with Week 3 official answers and distinct Week 1–3 answers adjacent. Repeated PS2 questions from Weeks 3–4 occur once with the independent and supplied tutorial-written answers adjacent. Note 1 §§3–5 are integrated once; §2 continuity is not reprinted as a second proof. Week 5's repeated static-model definitions, entry/chain-store scenarios and Bayesian identity are consolidated with earlier material while retaining new cases, qualifications and oral-question continuations. Formal Note 4 is explicitly non-assessed, and the algorithmic deck is explicitly supplementary/not orally taught.

## Outstanding source limitations

No Tutorial 5 or its answer set; no official PS3 solutions; no standalone PS2 official sheet (GT Q2–Q3 remain independent-only). Folder-derived teaching dates remain provisional. Referenced external textbook sections/full readings and exact historical legal/case facts are not independently supplied/verified. These are explicit gaps, not fabricated content. Source errors remain separately qualified in clean study prose.

Sparse continuation pages remain where complete questions, figure units or topic starts are protected; no source content was deleted merely to reduce page count. This integration verification reuses reviewed weekly mathematical work with unchanged dependency hashes; it does not claim a fresh independent re-solution of every derivation.

Writes for this task are confined to this fresh mega run. The campaign, earlier runs, source materials, preferences and project repository remain read-only.

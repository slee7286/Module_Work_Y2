# Tutorial 9 — PS8 coverage and checks

Snapshot/tutorials/2026-12-03_09/ (three local inputs). The sheet says EFDS 2025, discussed in Week 9; 3 December 2026 is a provisional folder date. Cross-week dependencies for the parent’s source list: tutorials/2026-11-26_08/PS7.pdf p. 3; tutorials/2026-11-26_08/weights.zip all five CSVs; tutorials/2026-11-26_08/ps7_sol_2.py lines 71–136, 151–197 for conventions. See review/audit.json for pinned hashes. No project or lecture material used. No PS8 answer key or official poll key present.

## Questions, answers, transcript (body.tex lines, not PDF folios)

- PS8.pdf physical p. 1, Problem 1 all five parts (3–15), independent answer and comparison (17–148); PS7 (c)–(e) mapped by content to parts 3–5, with the exact x, y, activations, biases and half-squared loss. Using the supplied weights archive is explicit; no separate Canvas copy available. Problem 2 bonus reading task and both original URLs (151–153), independent reading guide (154–160); external tutorials not imported or treated as frozen evidence.
- tutorial_9_-_ml.pdf pp. 1–8: all eight questions with ordered options and independent worked answers (162–282). The pins are zero, not a key. P. 9 is only an app-linked placeholder, with no embedded question or PDF link target. No content inferred. These nine pages and the PS8 sheet were visually inspected.
- Machine Learning Tutorial (12-1)_Captions_English (United Kingdom).txt, all 1,017 lines read. Content refers to Problem Set 4, OLS and the midterm, not a spoken PS8 walkthrough. Kept distinct as separate revision, not evidence for the poll answers or a reassignment of the recording to a known teaching week. Lines 1–56 introductory chatter; lines 58–186 least squares and transposes, 188–324 shapes, gradient, scaling, 326–478 solving, Hessian and convexity (body 284–318); 480–598 GD vs Newton (321–337); 600–608 incidental comments; 610–768 random draws, arange vs linspace, matrix vs elementwise products; 770–908 initialisation, norm, updates, iteration cap and objective history (340–391); 910–990 fragmentary examination/constraint discussion, only recoverable convexity point retained with a labelled independent example (393–395); 992–1017 roll call and chatter excluded. No unsupported board text, exam forecasts or names imported. Scaling by number of columns distinguished from observation MSE; an L2 stopping criterion is not regularisation.

| Physical poll page | Body question locator | Body answer | Independent choice |
|---:|---:|---:|---:|
| 1 | 167 | 175 | (3) |
| 2 | 179 | 189 | (1) |
| 3 | 197 | 205 | (4) |
| 4 | 213 | 221 | (2) |
| 5 | 225 | 233 | (3) |
| 6 | 241 | 249 | (1) |
| 7 | 260 | 268 | (4) |
| 8 | 272 | 282 | (2) |

## Verification and handoff

Independently authored code in review/independent_check.py and review/independent_ols.py ran on CPU using NumPy 2.5.2 / PyTorch 2.13.0+cpu. No supplied Python, notebook or archive program was executed. Body Verbatim listings matched the corresponding parts of the exercised code. Five CSVs read directly as numeric data. review/calculations.json contains forward trace, deltas and three first-layer matrices. Prediction 0.3006975638458089; loss 6.842419257068167; maximum absolute autograd–manual difference 6.776263578034403e-21 and autograd–central difference 7.702507543187655e-12 across 25 entries, h=1e-4. Independent OLS reconstruction: 73 updates, loss 31.89089568517702 to 1.1318060283629499, OLS distance 0.009830135583556639, Newton distance 4.930190325141863e-15.

review/audit.json records SHA-256 inputs and assets, four Verbatim blocks, question → answer line ledger, and four options per poll. figures/ps8-layers.pdf and figures/ps8-saturation.pdf are original vector diagrams of the specified architecture and the poll 6 functions, made by ../t8/review/graphics.py and visually inspected. No whole-slide screenshots used. Parent handles sourcecite, manifests, compilation, ordered anchors and physical-page checks. Review the layer diagram, gradient comparison, bonus URLs, saturation plot, revision boundary and concluding page in both editions.

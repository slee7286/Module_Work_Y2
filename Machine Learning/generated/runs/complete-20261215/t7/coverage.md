# Tutorial 7 — coverage and checks

Scope: frozen `tutorials/2026-11-19_07/`. Folder date 19 November 2026 provisional; slides week commencing 16 November. Unassessed PS6 says Week 7, EFDS 2025. No Tutorial 7 captions in this snapshot. Physical pages below, not internal poll labels. Native reconstruction, not original TeX.

## Questions → worked answers (body.tex lines)

- PS6 p. 1 Q1(a,b): 9–26 → 27–45, supplied `ps6_sol_Q1_Q3.ipynb` cell 1. Its scaled test statistic and quoted unscaled thresholds are not identical; the independent clarification retains both conventions. Cell 2 is an extra precision comparison, 46–70, not the printed coding problem. Missing factors 1/n corrected explicitly.
- PS6 pp. 2–3 Q2, full 23-line listing and all 16 prompts: 71–120 → 121–152, supplied `ps6_sol_Q2.pdf` p. 1 items 1–12, 13→14, 14→15, 15→16. Independent answer to prompt 13. Item 9 needs the square root. Items 11 and 12 refer to the estimate rather than the true coefficient; the actual code tests the latter. Both calls ignore alpha and estimate about 95% marginal coverage. Listing matched visually to slides p. 12, preserving underscores in np.c_ and loop variable.
- PS6 p. 4 Q3 parts 1(a–c), 1(b)(i–v), 2(a–c), 3(a–b), 4(a–c), (5): 153–191 → 192–569. Notebook cells 3–7 including complete code, joined numerical summaries and original grid plot. Cell 8 empty. Notebook only supplies the zero-nonlinearity generator; full DGP at 195ff and tabular/grid interpretations are explicitly independent. Grid variable is beta2; pretest uses Student critical value whereas interval reporting uses 1.96. Independent generator checked for dimensions and nonlinear perturbations with common seeds. No notebook execution.
- PS6 p. 5 Q4 reading: 570–577. Exact instruction and URL, not an extra exercise. A short independent reading check only; no external document used.
- Tutorial 7 PDF pp. 1–11 and 13–17: complete 16 code polls with explanations. p. 12 duplicates the entire listing reproduced in Q2. Preserve the conflicting heading on p. 7 and square-root qualification for p. 9. pp. 18–36: hospital setup (18), nine polls and corresponding explanations, confounder (20), model table (21), OVB (24), unrestricted severity estimate (26), scale/selection rule (27–28), model consistency (30), two checks (32), Double LASSO steps (35). The edge of the p. 23 raster clips parts of a few terminal letters; words recoverable from visible text, no option dropped. Both Question 2 labels and the printed order 9 then 8 retained. The partialling-out derivation after p. 36 is independent. Zero pins are not a key.

## Independent checks, not notebook execution

- Recomputed all 4,000 linear simulations using independently written centred residual regressions (Frisch–Waugh–Lovell), drawing standardised innovations with the notebook's stated seed scheme. Student critical values calculated by integrating the t-density using composite Simpson quadrature and bisection, not the notebook functions. All 12 estimator rows (means, sample variances, coverage, mean length) and all four selection rates matched the saved results at displayed precision. Critical values: 10: 2.36462425, 100: 1.98472319, 1000: 1.96234624, 10000: 1.96020131.
- Limiting pretest selection probability 0.147694 and restricted coverage 0.183956 under the local alternatives. Separate fixed-design QR probe used a different seed, not the original listing. No claims of having regenerated the plotted grid.

independent shape/coverage check [0.9514 0.9494 0.9504]

## Poll ledger — 25 question/answer pairs

Physical slide page: question line → answer line (body.tex).

- p. 1: 583 → 595
- p. 2: 598 → 610
- p. 3: 613 → 625
- p. 4: 628 → 640
- p. 5: 643 → 655
- p. 6: 658 → 670
- p. 7: 673 → 688
- p. 8: 691 → 706
- p. 9: 709 → 724
- p. 10: 727 → 740
- p. 11: 743 → 755
- p. 13: 762 → 780
- p. 14: 783 → 797
- p. 15: 800 → 812
- p. 16: 815 → 830
- p. 17: 833 → 845
- p. 19: 860 → 870
- p. 22: 886 → 896
- p. 23: 899 → 909
- p. 25: 927 → 936
- p. 29: 962 → 972
- p. 31: 983 → 993
- p. 33: 1008 → 1018
- p. 34: 1021 → 1031
- p. 36: 1044 → 1054

## Native code and figure ledger

Notebook cells are one-based including markdown. Each nonempty input is one Verbatim block; only terminal newline differences ignored for matching. Input SHA-256 refers to the complete original cell text.

- Cell 3: body lines 211–214, `c649b5fc15fcc8bb8bade26a6b55d50b6e50980600651e27814a52b4d8684925`.
- Cell 4: body lines 218–234, `4d20a124c821f50a955920ee0277a420368a4a03271639591af04541657d7148`.
- Cell 5: body lines 242–348, `b1b064d2eb6486153f3c9aa45d53e90cb73ba522cb82f8bb8112627d636bc0dd`.
- Cell 6: body lines 355–465, `6aa545268ea7fc94460f87b4bbaa540b8d66d51dcda45be0da7838e716c40d19`.
- Cell 7: body lines 515–559, `310e47b53eb0088aba36a9bb75daf0fce6da4d98742d686cf41ac58a103515ee`.

All figure assets are original raster content in single-page PDF containers: notebook images checked by rendered-pixel equality against the saved PNG on white; PDF crops checked against the original embedded RGB image and viewed. No slide screenshots used as figures. Crop boxes in PDF points from top left.

- `figures/cell-7.pdf` ← ps6_sol_Q1_Q3.ipynb cell 7; `7554300a32ea10d5ca8f352146be46a93049cba6771da8a572357008d03ab8c8`.

## Authored-fragment checks

All 4 source hashes match the frozen inventory. Checked matched environments/braces, question and answer order, option counts, literal relative graphics, breaklines on all 27 Verbatim blocks, and native code equality before and after the repository's clean-body filter. No supplied code executed. Body SHA-256 before assembly: `eec98aac9ef18630de30841b39c09d81cff0c35e29644e2f1ecf204d80648e1e`.

Parent handles compilation, final physical page mapping and visual review in both editions. Review long code wraps, first and last question subparts, numerical corrections, plots and the final poll; the Week 6 code blocks with Greek glyphs or curly quotes locally select DejaVu Sans Mono.

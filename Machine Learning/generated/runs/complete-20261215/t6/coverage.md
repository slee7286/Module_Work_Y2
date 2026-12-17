# Tutorial 6 — coverage and checks

Scope: frozen `tutorials/2026-11-12_06/`. Folder and caption filename point to 12 November 2026; the slides name the week commencing 9 November. PS5 says Week 6 and EFDS 2025. The key calls itself Solution to Problem Set 6, Thursday November 20, but matches PS5 Q1 and Q2 by exact constraints and dataset. No other teaching weeks used for facts. Physical pages below, not internal poll labels. This is a native reconstruction, not original TeX.

## Questions → worked answers (body.tex lines)

- PS5 p. 1 Q1, all 8 parts: 21–38 → 39–99, supplied PS5_sol_Q1_Q2 pp. 1–5, including the geometry and eight active sets. Separate numerical checks: intersection multipliers (0, 0.6933863, 0.1522212); minimum 3.8448814. Last intersection has positive lambda3 despite the negative printed value. Only-circle test uses x²+y=8.29737 >7; only-parabola candidate lambda2=0.89655 and x²+y²=10.95958. Root subscript repeated in key.
- PS5 p. 2 Q2, all inputs, outputs, settings and bonus: 100–132 → 133–305, supplied pp. 6–8, including printed numbers. Text layer read beyond page edge for the split, solve and title. Indentation follows visual listing, typographic quotes retained. No CSV `ps6p2.csv`, separate imported module, initial beta0 or early-stopping curve supplied. No invented rerun or plot. Independent implementation lines 185ff tested with zero and one skipped updates, mutable iterates, early stopping, ties and unequal loss histories. Ridge equivalence is approximate, not exact across eigenvalues.
- PS5 p. 3 Q3 parts 1–7, incl. 3(a–d): 306–339 → 340–716. `ps5_sol_Q3.ipynb` cells 1–16: labels 2.x correspond to Q3; extra optimism calculation separate from 3-fold CV. Cell 17 (SGD) retained separately, 795–875, not an answer to the bonus. Saved outputs retained, no notebook execution. The first and small samples use SD 0.2, later simulations variance 0.2. The displayed decomposition omits the outer conditioning; clarification retained in both editions. Degree 29 can interpolate in exact arithmetic, not necessarily under numerical truncation. Supplementary SVD, QR and constant-polynomial qualifications identified.
- PS5 p. 4 Q4 parts 1(a–e), 2(a–d), 3–4: 717–753 → 754–794. No supplied answer. Independent weighted dual, safe screening and gap-bound proof.
- Tutorial 6 PDF pp. 1–17: every question immediately followed by independent practice reasoning. Screenshots of words and code transcribed as selectable text; only the plot on p. 10 is an asset. Zero pins do not establish a key. pp. 6–9 require particular review: SD vs variance; shape attribute vs method; duplicate (3) and raw-X/design mismatch, no generally stable equivalent as written; p much smaller than n does not identify bias. p. 14 says Problem 4, meaning PS5 Q3 part 4 here.
- Entire caption file lines 1–975 read. 12–32, 48–270, 282–310, 324–430, 440–684 and 696–714 folded into the introductory OLS/algorithm section, early stopping, polynomial code and SGD. Much is a PS4 recap, not verbal solutions to the new polls. Lines 718–758, 884–890 linked to Q1; revision advice at 760–840 and 962–964 consolidated with the code-reading advice. Off-topic conversation, attendance, unverified exam speculation and repetitions omitted. No invented reconstruction of unseen board work.

## Independent checks, not supplied results

- Centred rank-truncated SVD on the initial seed-42 sample: seven retained nonconstant directions at relative threshold 30 times machine epsilon; max absolute projection residual 0.57852. Separate seed-606 QR experiment for the cubic on 1,000 independent size-30 datasets (noise variance 0.2): signed bias −0.0353251, variance 0.0228759, prediction risk 0.2241238. Verified the shape failure (`shape()`), reshape semantics and the full-rank normal-equation comparison on independent arrays. KKT stationarity checked numerically at all intersections. Additional QR check is deliberately restricted to low degrees, not a reproduction of the notebook's unstable fits.

Legendre QR d in 0..9: min CV 3 0.1617712702691399 min optimism adjusted 3 0.16870187702638692
weighted example 1.55 1.5499999999999996 [1. 0.]

## Poll ledger — 17 question/answer pairs

Physical slide page: question line → answer line (body.tex).

- p. 1: 881 → 890
- p. 2: 893 → 904
- p. 3: 907 → 916
- p. 4: 919 → 928
- p. 5: 931 → 940
- p. 6: 946 → 960
- p. 7: 963 → 983
- p. 8: 986 → 1001
- p. 9: 1004 → 1013
- p. 10: 1016 → 1025
- p. 11: 1031 → 1040
- p. 12: 1043 → 1052
- p. 13: 1055 → 1064
- p. 14: 1067 → 1076
- p. 15: 1080 → 1089
- p. 16: 1092 → 1101
- p. 17: 1104 → 1113

## Native code and figure ledger

Notebook cells are one-based including markdown. Each nonempty input is one Verbatim block; only terminal newline differences ignored for matching. Input SHA-256 refers to the complete original cell text.

- Cell 2: body lines 346–360, `97d406323d4fe9103c974065837d1ec870fef54b29caa8a017df8a630c6e6b0a`.
- Cell 4: body lines 365–384, `206a85b8fec1dff07b4a0763e2081b89fa9b8fbaf44d5f6b6fb327fb385b9654`.
- Cell 6: body lines 398–425, `6f4c23304d609900ede7cd4f85f0d1e2c55ec0937b9a8554f7d8bbc22644712d`.
- Cell 10: body lines 444–468, `427643cc094535edbc90029ee5d24e1689da26632b62715fe7bc359a62bfc07a`.
- Cell 12: body lines 492–560, `e5fdf2a0fea863e5f01d25afd330abadf427ca67a487aa8b4077fcd97ca3b110`.
- Cell 13: body lines 580–633, `fc4b682bc6d265e69f2a7d09534267bfbd6321e679050f4048da3e56c7e8bf77`.
- Cell 15: body lines 652–695, `dd757ecf3e52ec587527d8a083362ef873f9c5eb1d36e0b3707c8941120794e6`.
- Cell 17: body lines 800–862, `41c40e1306c957e705d3bf14f50faaf6552dca852360f1097e3178e0461d1377`.

All figure assets are original raster content in single-page PDF containers: notebook images checked by rendered-pixel equality against the saved PNG on white; PDF crops checked against the original embedded RGB image and viewed. No slide screenshots used as figures. Crop boxes in PDF points from top left.

- `figures/cell-10.pdf` ← ps5_sol_Q3.ipynb cell 10; `fd55d38fc17d365bfe822749f5dfee99621940c006b183b55eb7b4d060ca84e8`.
- `figures/cell-12.pdf` ← ps5_sol_Q3.ipynb cell 12; `cc91dd19d8bc464f02e8b23a3bbdc356d5f80ac87e3e0d2f09de90646a888813`.
- `figures/cell-13.pdf` ← ps5_sol_Q3.ipynb cell 13; `1e0c338e46af848684bdae491b7a897b42a3de9dd39a15edd189e8ca691b2b83`.
- `figures/cell-15.pdf` ← ps5_sol_Q3.ipynb cell 15; `5f7947d1d144fd3be74e6c95b246fd8d7a110ba1586d0f91b8214fd8acb69639`.
- `figures/cell-17.pdf` ← ps5_sol_Q3.ipynb cell 17; `d906f10480411707766ce118b19f5cbcc8983841c0561f7c9ea13068ef99f5e3`.
- `figures/cell-4.pdf` ← ps5_sol_Q3.ipynb cell 4; `0c22e8cb16c4a34840edf82f8102f6a686811e3436a9025d38768d47cb61a9d5`.
- `figures/cell-6.pdf` ← ps5_sol_Q3.ipynb cell 6; `0d6a3897c6a760b62d734c77a5e159e5b536647f1af8a24d124eb6f3e9fb262d`.
- `figures/kkt.pdf` ← PS5_sol_Q1_Q2.pdf p. 1 xref 44; crop 151.438, 351.985, 460.561, 553.327; `3c7e8dbeed4ac53af4a9545f11010e54f53171b24f4172c01a929a0bd5ebb476`.
- `figures/tradeoff.pdf` ← tutorial_6_-_ml_w_c_09_11_2026.pdf p. 10 xref 58; crop 276.069, 216.000, 1164.423, 726.000; `61e2ac250c0fe337a3b00392626f8d7d4705d30f576b643b91d570416f3b35db`.

## Authored-fragment checks

All 5 source hashes match the frozen inventory. Checked matched environments/braces, question and answer order, option counts, literal relative graphics, breaklines on all 17 Verbatim blocks, and native code equality before and after the repository's clean-body filter. No supplied code executed. Body SHA-256 before assembly: `e7cec2fd80e8e5206275e76deb6277fd7032bd1acbc7cdcfaae7bc10d0595a1a`.

Parent handles compilation, final physical page mapping and visual review in both editions. Review long code wraps, first and last question subparts, numerical corrections, plots and the final poll; the Week 6 code blocks with Greek glyphs or curly quotes locally select DejaVu Sans Mono.

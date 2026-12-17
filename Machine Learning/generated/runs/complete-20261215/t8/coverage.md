# Tutorial 8 — PS7 coverage and checks

Only snapshot/tutorials/2026-11-26_08/ (six inputs). The PS7 heading says EFDS 2025, discussed in Week 8; folder date 26 November 2026 provisional, deck filename week commencing 23 November 2026. There is no Week 8 tutorial transcript in this snapshot. No lecture or project content used. Neither supplied Python script nor any archive code was run. No installation, dataset download or model file involved.

## Problem sets and programs (line numbers in body.tex, not compiled folios)

- PS7.pdf physical pp. 1–2: Problem 1, parts 1–6, both pseudocode blocks (body 3–47), followed by supplied code, independent measured plots, supplied explanation and independent count proof (49–149). Printed n2, i1 and i2 are preserved, with corrections explained. ps7_sol_1.py lines 1–57 are the supplied executable listing; lines 60–124 are the prose answer string, integrated by subject as parts 3–6 despite labels 4–7 there. The independent check implements the table rather than the two-slot optimisation. review/fibonacci.py and review/timings.csv cover 1–40; zero tested separately. All values agree. At n=40: 102334155, 165580140 vs 39 additions; machine-specific measured per-call 12.030257058 s vs 1.6192118e-6 s.
- PS7.pdf physical p. 3: Problem 2, all five subparts and seven function arguments (152–188), then supplied code and independent answers: 190–225 vectorisation and independent activation chart; 227–298 feedforward plus random example; 301–405 CSV loader, exact parameters and forward trace; 407–467 central differences; 469–563 manual reverse-mode gradients. ps7_sol_2.py lines 1–197 transcribed including its docstring. The comment in line 195 uses equivalent TeX maths in Verbatim to avoid missing Unicode glyphs. Input-size docstring generalisation, scalar array assignment, fixed-depth globals, half-squared loss and variable overwrite are qualified separately. NumPy 2.5.2 independently raised ValueError on assigning a one-element vector to a scalar slot.
- weights.zip: layer1.csv through layer5.csv, all headers and data preserved; 95 coefficients including biases. The five unrounded tables were used by an independent NumPy and PyTorch check in ../t9/review/independent_check.py. Its report is ../t9/review/calculations.json. Prediction 0.3006975638458089, half-squared loss 6.842419257068167, largest manual vs central difference 7.70251e-12. No official printed output supplied.
- tutorial_8_w_c_23_11_2026.pdf: visually read all 19 pages. Pp. 1–2 small-network problem and notation (565–590); p. 4 stored forward values (611–622); pp. 6–7 permutation symmetry, backward algorithm and independent exact derivatives (631–653); p. 8 GD vs mini-batches (655–665). Remaining question pages below. Zero responses are not a key. Page 9's negative gradients are stipulated, not the gradients implied by p. 5 combined with the p. 1 target. Page 19 choice D needs the stated l > 0 guard.
- cheatsheet.zip: body 837–1075. requirements.txt 1–11 and cheatsheet.py 1–146 reproduced as separate supplied reference material, not answers to PS7. Includes setup, tensors, autograd, both datasets, model/loss, training, testing, epochs, persistence, predictions and extensions. Distinguishes claimed illustrative performance from measured runs and explains incomplete accumulation groups. Independent parameter-count and batch-size arithmetic checked.

| Physical poll page | Body question locator | Body answer | Independent choice |
|---:|---:|---:|---:|
| 3 | 593 | 608 | A |
| 5 | 625 | 628 | A |
| 9 | 668 | 671 | A |
| 10 | 678 | 690 | A |
| 11 | 694 | 705 | B |
| 12 | 709 | 720 | A |
| 13 | 724 | 735 | C |
| 14 | 739 | 750 | A |
| 15 | 754 | 766 | B |
| 16 | 770 | 781 | A |
| 17 | 785 | 796 | C |
| 18 | 800 | 812 | A |
| 19 | 816 | 835 | D |

## Review handoff

review/audit.json compares snapshot hashes to inventory.json, records ZIP member hashes, source-to-body nonblank code/CSV line ledger (including indentation), all four options per poll, all 36 Verbatim blocks and three asset hashes. The PS7 questions and all 19 deck pages were inspected as rendered pages. No source diagrams were available apart from text/formula imagery. Independent vector plots/diagram in figures/ps7-timings.pdf, ps7-activations.pdf and ps7-forward.pdf were generated from the measured series or specified mathematics by review/graphics.py and visually inspected. The latter depicts the small network, not the CSV model.

Parent handles manifests, sourcecite, both editions and physical-page checks. Check CSV wrapping, backpropagation comment maths, plots, poll 19, FashionMNIST long lines, and last page in each build. No official classroom answer key or separate Week 8 captions supplied.

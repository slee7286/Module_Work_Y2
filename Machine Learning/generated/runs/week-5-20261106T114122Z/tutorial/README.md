# Tutorial component hand-off

- `body.tex` is a native LaTeX fragment, not a document. Include it from the **run root**. No `\input` dependencies inside the body; all three graphics are in `tutorial/figures/`.
- Parent preamble must supply `\sourcecite{exact-path}{physical locator}` (**two arguments**) and `\sourceinfo{optional commentary}`. Use empty definitions for clean provenance. Essential mathematical caveats, independent-answer authority and corrections are outside optional macros.
- Required packages: `fontspec`, `upquote`, `amsmath`, `amssymb`, `graphicx`, `booktabs`, `enumitem`, `fvextra`, `xurl`, `needspace`; `hyperref` for contents navigation. Match margin 24 mm and `\parindent=0pt`. The validation wrapper additionally sets 3 em `\emergencystretch` to avoid occasional justified-prose overflows with DejaVu Serif.
- Figures have one minipage protecting title + full citation + graphic. Each classroom question's code, full options, answer and citation form one minipage. Each PS complete statement/title is protected; long supplied solutions remain breakable. Recheck integration because larger fonts/margins change capacity.
- Monospace used locally: DejaVu Sans Mono, scale .83, with `\small` fvextra text. Fontspec/upquote preserves the original curly quotation defects and genuine straight quotes. The fragment does not impose a font family.
- Counts: **24 source physical pages** (4 PS4 + 10 supplied solution + 10 classroom), **13 question–answer pairs** (4 complete PS problems + 9 classroom questions). Classroom p1 is code-only, not a tenth question. PS obligations: 30 numbered leaf subparts plus 2 explicit result/convergence bullets within 1(h). Five classroom MCQs contain 20 options. There are **19 supplied-code blocks / 222 nonblank code lines**, including repeated classroom context intentionally preserved.

## Regenerate / validate

From the run root:

```sh
/home/siheon/projects/module-knowledge/.venv/bin/python tutorial/independent-checks.py
/home/siheon/projects/module-knowledge/.venv/bin/python tutorial/author.py
/home/siheon/projects/module-knowledge/.venv/bin/python tutorial/compile-validation.py
/home/siheon/projects/module-knowledge/.venv/bin/python tutorial/verify-tutorial.py
```

Do not rerun the first command merely to render: its independently generated results/timings are frozen in `independent-checks.json`; the author reads that file. Original teaching code is **never executed**. Independent dataset uses Python `Random(0)`, not the supplied NumPy RNG, and is explicitly supplementary.

Tectonic changes its effective root for a named input path, so the local compiler feeds the wrapper through stdin from the run root and writes/renames `texput` outputs entirely within `tutorial/`. Local validation PDFs are not the six final deliverables owned by the parent. The verifier covers these local copies; optional PDF arguments are intended for tutorial-component editions with compatible code-font metrics, not lecture+combined documents containing unrelated code.

## Executed results and remaining review

- `verification.json`: 106/106 checks passed; full code printable sequence (including internal spaces and Unicode quotes) and geometric indentation checked in both compiled editions.
- `independent-checks.json`: 226/226 independent checks passed: scalar updates, Jensen identity/counterexample, norm ordering samples, full-rank OLS normal equations, finite-difference gradients, monotone GD, one-solve Newton, four dimension settings.
- Local PDFs: full 24 pages, clean 23 pages; no overfull h/v boxes, missing PDF glyphs or replacement characters. The cached lineno package warns about an invalid UTF-8 comment, not a document glyph.
- `review-gaps.json`: preserved original mathematical/code defects, separate corrections, provisional event date, missing official classroom key and original-source-byte limitations. No original `.tex`/`.py` files are available, so this is native PDF reconstruction, not recovered source.
- Visual review: all 47 local pages reviewed at contact-sheet overview after PS statement keep-together adjustment, then affected pages rechecked close-up after two small heading/context repairs. See `visual-review.json` for exact scope; parent must still inspect final integrated page boundaries, titles/citations/images, options and code fidelity.

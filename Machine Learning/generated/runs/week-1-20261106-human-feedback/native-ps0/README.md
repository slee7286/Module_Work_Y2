# Native Problem Set 0 reconstruction

`body.tex` is the parent input fragment: all 22 original physical PDF pages, 22 marked source-page blocks, original headings/questions/subparts/bonuses/code/equations/table, per-page labels and two-argument `sourcecite` calls, with 21 `clearpage` separators. It has no document wrapper or page-image inclusion. No worked answers were added.

This is a faithful reconstruction from the supplied PDF, **not recovered original TeX**. Shared article typography reflows original line breaks. All actual source-page renders and final validation-page renders were inspected. Render PNGs are review evidence, not dependencies of `body.tex`.

## Verification

From this directory:

```sh
/home/siheon/projects/module-knowledge/.venv/bin/python check.py --build
```

The build uses `/home/siheon/projects/module-knowledge/scripts/build-pdf.sh` and pinned Tectonic 0.17.0. PyMuPDF and `pdftotext` are required for verification. No supplied teaching code is executed.

- `validation.tex` / `validation.pdf`: standalone article validation, 162 mm content width, exactly 22 pages.
- `coverage.json`: all 22 page labels, 248 source-text obligations, word/numeric discrepancies, exact-order comparison and source-page mappings.
- `verification-results.json`: executed source/page/word/numeric/code/math checks and artifact hashes.
- `review-gaps.json`: preserved source issues and parent-integration notes.
- `source-layout.txt`: original PDF layout extraction used for exact literal/code checks.
- `source-NN.png` / `validation-NN.png` and contact sheets: actual source and native renders.

The completed checks include 111 inline literal checks, 15 exact verbatim-block spelling/indentation/blank-line checks and 19 mathematical/table structural checks. Word and numeric multiplicities match on every page. Ordered words match exactly after ligature/hyphenation normalization on 21 pages; page 15 has only a documented spatial extraction-order difference around the fraction, not a content discrepancy. Final compiler log contains zero overfull/underfull boxes and zero missing-character warnings.

Original typographic quotes in Python-like examples on pages 13/15 remain unchanged, even though they are not valid ASCII Python quote characters. The wording about X being a normal distribution on page 19 remains unchanged. No genuine source plot or diagram was found; page 22's joint-distribution table is native LaTeX.

Parent must provide `sourcecite` with two arguments, load the shared packages listed in `review-gaps.json`, and validate the final component/master editions after embedding. Only files under `native-ps0/` were created or modified.

# Week 3 tutorial handoff

All authoring and validation files are confined to this directory. No source, lecture file, repository code or project dependency was changed.

## Integrate

- `body.tex` is the deliverable fragment. It begins with `\subsection`, with no document or section wrapper. Input it from the run root so `tutorial/figures/...` resolves, or add the run root to `\graphicspath`.
- Required packages: `fontspec`, `amsmath`, `amssymb`, `graphicx`, `enumitem`, **`fvextra`**, `upquote`, `hyperref`, **`xurl`**, **`needspace`**. Provide `\sourcecite{path}{locator}` and `\sourceinfo{commentary}`. Clean edition suppresses those two macros; mathematical assumptions, answer-authority labels and consequential limitations remain outside them.
- `Verbatim` uses `breaklines=true,breakanywhere=true`. Its visual wrapping does not alter any of the 44 source lines. Do not replace it with nonwrapping `verbatim`, shrink the whole document, or execute the source file.
- `body.tex` contains the provided `.py` **byte-for-byte**, including all 44 CRLF line separators. A text-mode formatter or patch tool can normalise these separators. After any parent edit run `preserve-code-bytes.py`, then `verify-tutorial.py` to restore and verify the exact embedded byte string. This helper only copies bytes; it never evaluates Python source.
- Local wrappers use installed DejaVu Serif / DejaVu Sans Mono; Latin Modern system font names were unavailable. `\emergencystretch=3em` and breakable inline code avoid overfull boxes without shrinking text. Use equivalent parent-template handling.

## Content and evidence

- Four full PS2 questions immediately precede their supplied official answers. Twenty explicit problem obligations include every numbered part, interpretation request and Extra Bonus.
- All 26 PDF source pages are accounted for: PS2 4, PS2 solutions 7, poll slides 15. The poll file has **14 question-bearing pages**, not 15: physical page 12 contains plotting-code lines 34–42 only. No question or answer was invented for it.
- There are 18 ordered question–answer pairs, including 14 visibly non-official practice answers. Poll options are native text/formulae: 52 supplied text/formula options plus three blank slots on page 14. Repeated poll code is transcribed once in context, with original poll line numbers; it differs from the 44-line file.
- Both the complete `.py` and the visibly clipped PDF rendering of Problem 4 code are preserved nearby. The clipped PDF transcription is not a runnable replacement implementation. Typographic quotes, mathematical minus signs and the supplied `Comamand` spelling are retained in PDF-code transcriptions.
- `coverage.json`: all source pages, source-render evidence, native targets, twenty PS2 obligations, and all 44 code-line hashes.
- `practice-pairing.json`: ordered question/answer IDs, exact source paths/pages and answer authority.
- `poll-evidence.json`: extracted question/option strings supplemented by visually inspected raster formula options, blank options and code-only classification.
- `review-gaps.json`: exact source discrepancies and remaining source limitations.
- `figures/provenance.json`: original cropped plot locators/crop rectangles and separately labelled independent-plot provenance. Pages 14/15 have pixel-identical plot crops; page 13 keeps its own crop. No question/code/options are left as raster screenshots.

## Verification and local validation

Use the existing interpreter; no additional numerical packages are needed:

```sh
/home/siheon/projects/module-knowledge/.venv/bin/python tutorial/preserve-code-bytes.py
/home/siheon/projects/module-knowledge/.venv/bin/python tutorial/verify-tutorial.py
sh /home/siheon/projects/module-knowledge/scripts/build-pdf.sh tutorial/validation-full.tex
sh /home/siheon/projects/module-knowledge/scripts/build-pdf.sh tutorial/validation-clean.tex
/home/siheon/projects/module-knowledge/.venv/bin/python tutorial/verify-rendering.py
```

Run those commands from the run root. Absolute wrapper inputs are already set for this run.

- `verify-tutorial.py` checks source/citation/asset targets, complete native poll text/options, ordered immediate pairing, code bytes/lines, exact-rational decisions and conditional expectations, a finite-difference derivative check, normal inverse-cdf round trips, array-shape/axis/slicing/broadcast calculations and the literal-versus-intended page-10 expression.
- Its independent standard-library simulation has seed 20261106, 10,000 replications at each of 51 settings: 25 common means for each of dimensions 2 and 5, plus one fixed unequal vector. It draws sample means directly from their known Gaussian law. It **never executes or imports the supplied code**. Correct Monte Carlo intervals use the SD of trial squared losses, not SD of estimator-array entries.
- Numerical evidence: `independent-numerics.json`, `independent-risk.csv`, and two independently drawn vector risk plots. This finite experiment illustrates but does not prove James–Stein dominance.
- Local validation outputs: `validation-full.pdf` and `validation-clean.pdf`; these are **not** the parent's final component/master PDFs. Both compile with pinned Tectonic 0.17.0, have no overfull hboxes or missing-glyph warnings, retain all 14 practice-authority labels, preserve all printable supplied-code characters after visual wrapping, and contain no U+FFFD.
- `verification-results.json` records numerical/native checks; `render-verification.json` records local PDF checks and current physical-page label mappings. Local pages were inspected at contact-sheet scale, with final affected plot pages rechecked after repair. This is not a claim of full-size line-by-line visual review or review of the parent's final six PDFs.
- Upstream warnings remain: `lineno.sty` contains a non-UTF8 byte in the cached TeX package (no replacement glyph reaches the PDFs); included independent vector artwork uses PDF 1.7 while Tectonic writes PDF 1.5. Both inclusions succeed.

## Necessary limitations retained

The supplied MSE-band calculation is not justified: `np.std` pools estimator entries rather than trial squared losses. Poll 1's variance/SD alternatives both numerically equal one; poll 10 has missing error parentheses and a truncated option; poll 14 has blank option text. Zero scores are not answer keys. No official poll answers or separate official unequal-mean experiment are present. The academic-year header conflicts with the dated folder, and 22 October remains provisional. The parent still owns final clean/full tutorial, lecture and combined PDFs and final integration review.

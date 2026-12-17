# Week 1 tutorial authored fragment

Scope: Tutorial 1, 8 October 2026; PS0 (18 exercises including optional/bonus obligations), all 43 poll pages, and the supplied NumPy cheatsheet. All derived answers are generated practice, never official solutions. Exact source questions/options/figures are delegated to the parent's 65-page original appendix in both editions.

## Artifacts
- `body.tex`: fragment only; no wrapper or top-level section. Uses the existing two-argument `sourcecite` macro (with `detokenize` around paths), standard verbatim, and booktabs.
- `coverage.json`: explicit 18-exercise/43-poll ledger, pages, bonuses, cheatsheet lines.
- `review-gaps.json`: unavailable official key and precise ambiguous/incorrect source items.
- `verify_practice.py`: own implementations and numerical checks. Never imports/executes raw supplied code.
- `verification-results.json`: actual executed values, 36 named checks, 364 small-list cases, million-element merge result, benchmarks.
- `author_body.py`: deterministic authoring source; incorporates the current executed benchmark JSON.
- `verify_artifacts.py` / `artifact-check-results.json`: actual heading, provenance, LaTeX balance and rendered-code-block execution checks.
- `inspect_pages.py`, `code-panels-*.png`, `poll-*.png`: read-only PDF inspection derivatives; not replacements for original appendices.

## Reproduce
Run from this directory. The delivered isolated venv is `verification-env/` (system Python had no NumPy). No packages were installed into the repository environment.

```sh
python3 -m venv verification-env
verification-env/bin/python -m pip install -r requirements-verification.txt
verification-env/bin/python -I verify_practice.py
verification-env/bin/python -I author_body.py
verification-env/bin/python -I verify_artifacts.py
```

Python 3.14.7 / NumPy 2.5.4 were used. Random seed 42 is local to the own generator. Simulation values are tied to the script's RNG call order; wall-clock timings are host-dependent. The practice code's bubble trace is disabled during benchmarks so trace storage does not invalidate the O(1) auxiliary-space explanation.

## Explicit limitations
- No official PS0 answer file or official poll key was supplied. All displayed poll scores are zero.
- Poll 9 has two true assertions; 13 has no valid offered expression; 16 conflates one comparison and a full pass; 21 has several length-dependent error behaviors. Also retain the qualifications for polls 12, 25, 27 and 30 in the review queue.
- Plot instructions are explained and numerical outcomes executed, but no new Matplotlib plots were generated. The source's scatter plots remain in its original pages.
- Million-element merge sort was actually executed; million-element bubble sort was deliberately omitted (499,999,500,000 worst-case comparisons). Smaller bubble/merge/built-in comparisons were executed.
- There is no TeX compiler on PATH in this subtask. Structural checks are not a claim of PDF compilation. Parent must compile this fragment with the shared renderer, inspect the real PDF, and verify original-page inclusion in both editions.

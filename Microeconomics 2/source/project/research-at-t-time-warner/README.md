# AT&T / Time Warner economics research dossier

## Open this first

[Combined reading copy](AT-T-TIME-WARNER-RESEARCH-DOSSIER.md) — about 25,000 words of developed economics research, module explanations, primary-report checks, critical evaluation and future-agent guidance. The detailed evidence excerpts and legal source notes are separate so the main argument remains readable.

Status: complete within the documented research limits. Both scoped independent reviews passed; two printed-page references were corrected and independently rechecked. This is a research dossier, not slides or a timed script. Lecture 6 & 7 is excluded. No course/research content has been published.

## Reading files

1. [Guide and synthesis](01-research-guide.md)
2. [Defendants’ economic case](02-defendants-economic-case.md)
3. [What the judgments tell us about the economics](03-court-outcome.md)
4. [Retrospective evidence](04-retrospective-evidence.md)
5. [Critical evaluation and course connections](05-critical-evaluation.md)
6. [Evidence register and research limits](06-evidence-register.md)
7. [Future presentation-agent handoff and questions](07-presentation-agent-handoff.md)
8. [Targeted original public-report checks](08-primary-report-checks.md)

## Supporting material

- [Developed module-concept appendix](APPENDIX-MODULE-CONCEPTS.md), with 30 course anchors and exact native/PDF locators.
- [All 70 chapter-claim review dispositions](chapter-claim-review.md).
- [Exact evidence excerpts](APPENDIX-EVIDENCE-EXCERPTS.md), preserving OCR/extraction artefacts; `combined-evidence.json` supplies structured claim-to-passage links.
- `economics/calculation-results.json`: 28 passing original illustrative checks; not a replication of confidential case models or empirical studies. The first independent review records 47 separately executed numerical assertions.
- `research-coverage.json`: 20 distinct queries, 96 result-URL entries with dispositions, and full/partial/blocked source distinctions.
- `final-verification.json`: actual integrity/citation/link/arithmetic results and their limits.
- [Independent economics review](review/independent-economics-review.md), [synthesis and correction review](review/parent-synthesis-review.md), and `review/final-review-disposition.json`: scoped verdicts, correction and reviewed snapshot identities.
- `legal/appendix-court-source-notes.md`: detailed source notes, appendix-only, not a coequal legal chapter.
- `module/`, `economics/`, `legal/`: preserved scoped author evidence, coverage and verification.
- `assets/`: original chapter figure crops and selected original expert-report page images.

## Rebuild and verify

Use Python 3; the main assembly/verifier uses the standard library and the installed grounded-citations helper. Run from this folder:

    python3 integrate_sources.py
    python3 economics/verify_calculations.py
    python3 build_dossier.py
    python3 legal/verify_legal.py
    python3 verify_dossier.py

Do not rerun `economics/audit_economics.py` from a different session as if it refreshed the worker’s usage: that script would measure the caller rather than the original child. Preserve its original usage snapshot. Building does not fetch new evidence or update historical observations to the present.

Independent verdicts cover their recorded snapshots. Source integration refreshes a dated provenance receipt; regenerating it or changing evidence may therefore require a new review/disposition rather than reusing an old exact-hash verdict. To check this delivered snapshot without refreshing its sources, run `python3 verify_dossier.py`.

The source ledger is unpruned and retains discovery leads as well as cited sources. Per-document warnings about unused registrations are expected; unknown source IDs, unsupported citations or changed evidence are not. Verbatim source brackets inside the excerpt appendix are not authored citation IDs, so its citation index is checked on a saved excerpt-free projection while the exact quotations are verified separately.

The complete arbitration agreement, proprietary data/later expert specifications and independently reproducible AT&T causal outcomes remain gaps. Read the bounded conclusions and keep numerical versions distinct.

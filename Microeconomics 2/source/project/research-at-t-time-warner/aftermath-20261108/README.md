# Later economic aftermath — research extension

Start with [LATER-ECONOMIC-AFTERMATH.md](LATER-ECONOMIC-AFTERMATH.md). It supplements, rather than overwrites, the reviewed [original dossier](../AT-T-TIME-WARNER-RESEARCH-DOSSIER.md).

This is developed research for the subgroup’s outcome, implications, later economic impact and conclusion, not a slide deck. The economic mechanisms and Weeks 1–5 connections organise the analysis. Lecture 6 & 7 remains excluded.

Evidence and checks:
- [Exact supporting passages](EVIDENCE-EXCERPTS.md)
- [Developed later-study and policy note](later-studies/NOTE.md), its [32 exact excerpts](later-studies/EXCERPTS.md), and [remaining evidence gaps](later-studies/GAPS.md)
- [Structured evidence with LF-line/physical-PDF-page locators](evidence.json)
- [Source ledger](sources-ledger.json) — new local numbering, not the original dossier’s numbering
- [Capture/read scope](read-status.json)
- [Nominal menu-price calculations](calculation-results.json)
- [Plan](RESEARCH-PLAN.md) and [current status](STATUS.md)

Reproduction:

    python3 build_evidence.py
    python3 verify_extension.py --draft

Independent review has passed for all 14 frozen inputs. The parent-rerun final gate passed 326 checks:

    python3 verify_extension.py

The draft gate verifies evidence integrity, links, source presence, numbers and preservation of the original dossier. Final verification additionally requires integrated later-study research and a hash-bound independent review. Source presence is not causal identification.

Final records: [independent review](review/independent-review.md), [verification](verification-report.json), [completion](completion.json), and [measured usage/cost](usage-and-cost.json). No reviewed research file was changed after the review pass.

Observation dates differ by topic: the inspected detailed financial release is Q2 2026; the current US price page was captured on 8 November 2026; the issuer’s ownership-closing announcement is dated 6 October 2026. Do not describe them as one balanced dataset.

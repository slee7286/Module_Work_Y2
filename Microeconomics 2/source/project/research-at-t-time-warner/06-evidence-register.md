# 06. Evidence register, bibliography and research limits

## How to audit a claim

Numeric citations throughout the root-level dossier use one stable URL-to-ID ledger, `sources-ledger.json`. `combined-evidence.json` normalises the legal and economics passage registers into that namespace. It preserves a claim description, evidence classification, qualification, capture, exact quotation, line range, physical page and printed locator. The readable exact excerpts are in [APPENDIX-EVIDENCE-EXCERPTS.md](APPENDIX-EVIDENCE-EXCERPTS.md). An exact substring check proves faithful copying from a retained capture, not that OCR is perfect or an economic inference is causally identified.

The original worker files are preserved under `module/`, `economics/` and `legal/`. The economics worker used local E1–E6 identities; their global mapping is recorded in `integration-receipt.json` and `dossier-manifest.json`. Do not interpret E1 as global source1. The original registers are archival evidence; the root reading chapters use the normalised IDs.

The chapter inventory has 70 attributed assertions, 97 source-passage blocks and all51restored endnotes. [chapter-claim-review.md](chapter-claim-review.md) gives every assertion a final bounded disposition. Some are corroborated at a specific source/version, others are theoretical claims, sensitivities or unresolved empirical assertions. None receives a blanket “independently verified” flag merely because a court or an author said it. The mapping-stage register’s “awaiting testing” warnings remain intact as historical provenance; the final review table records the later work.

## Source identities and actual reading status

The following are source roles, not a hierarchy that automatically decides truth. An advocate may identify a decisive omission; independent scholarship may still concern a different market.

| Global source | Identity and role | Actual body reading and evidential use |
|---|---|---|
| [49] | Assigned Chapter5, Carlton, Giozov, Israel and Shampine; all four disclose work for AT&T. | Complete10-page transcription including appendix and restored notes. Principal defence account; claims attributed, not presumed neutral. |
| [56] | Integrated Weeks1–5 Microeconomics2 notes. | Complete4,788-line native body read by module worker.30 analytical anchors with section/native/PDF locators. No routine reread of original lecture corpus. |
| [41] | Carl Shapiro, 2021, *Vertical Mergers and Input Foreclosure: Lessons from the AT&T/Time Warner Case*. Government’s expert and opposing advocate. | Complete39-page paper. Bargaining mechanism, recursive response, EDM, model limitations and explicit commitment omission. Not a neutral AT&T causal retrospective. |
| [55] | Publicly released redacted original Shapiro expert report, DOJ-hosted. | Targeted passages only from192physical pages. Printed52,55,59–60,68,128 checked for base numbers, timing and departure objects; not a full-report read. |
| [7] | D.C. Circuit appellate opinion,26February2019. | Complete34pages. Outcome, qualifications, commitment description, firm/consumer-savings correction. Not an economic causal estimate. |
| [46] | Trial memorandum,12June2018, complete public mirror. | Complete172pages read from page-labelled local OCR; selected numerical pages visually checked. Judicial assessments and quoted testimony distinguished. Original court URL failed; mirror recovered. |
| [47] | Amicus brief of27antitrust scholars, formally supporting neither party. | Complete51physical pages including signatory materials. Critical of bargaining/internalisation reasoning; no ultimate appeal-outcome position. Not neutral corroboration for every factual claim. |
| [48] | AAI/Consumers Union/Public Knowledge amicus supporting appellant. | Complete20physical pages. Remedy/comparator objections; explicitly advocacy, not a court finding. |
| [40] | Margaret E. Slade alone, *Vertical Mergers: A Survey of Ex Post Evidence and Ex Ante Evaluation Methods*. | Complete27-page retained survey. General empirical/methodological context. Works it summarises are not automatically additional primary sources read here. |
| [50] | George S. Ford,2017, Phoenix Center Policy Bulletin43, DOJ-hosted submission. | Complete24physical pages: submission letter plus23-page study. Comcast wholesale-fee comparisons under conditions; not DOJ-authored or an AT&T study. |
| [51] | Crawford, Lee, Whinston and Yurukoglu,2018, *Econometrica*, regional-sports/cable structural study. | Targeted partial reading of introduction, estimated parameters, results/tables, robustness and limits.65physical pages retained; do not claim complete65-page reading. |
| [52] | United States posttrial brief,8May2018. | Selected arbitration/benchmark arguments from28physical pages. Primary plaintiff advocacy, not accepted findings or complete contract. |
| [53] | Erik Hovenkamp and Neel U. Sukhatme,2018, *Vertical Mergers and the MFN Thicket in Television*. | Complete8-page article. Contract/merger-specificity mechanism; express limits from confidential agreements. |
| [54] | Defendants’2017 answer. | Targeted pleading passages describing arbitration. Not the executed full offer and not independent validation of defendants’ assertions. |

The exact web/file URLs are rendered from the ledger in the Sources block rather than typed into this table. For the public report’s printed/physical offsets, use `integration-receipt.json`; for other sources use the individual exact-passage records. For course references, FULL and clean editions have different pagination, and all locators distinguish printed from physical PDF pages.

## What the missing sources mean

The team’s2022 *A Retrospective Analysis of the AT&T/Time Warner Merger* was discovered through publication metadata, but the attempted full-text routes were blocked. The same four authors also wrote the assigned chapter. Neither metadata nor that author overlap supplies an independently read or independent replication. No regression result from the inaccessible body is invented; no draft marked not for quotation is used as a substitute.

The report, judgments and pleadings discuss documents whose underlying data or full contracts were not audited here. The complete Turner arbitration offer, survey microdata/instruments/revisions, proprietary affiliate fees, contribution inputs, renewal schedules and complete later expert specifications remain missing. Downloading a redacted expert report does not close those gaps. Publicly downloadable material that was only inventoried remains “captured, not fully read,” not substantive evidence just because it is local.

Rogerson’s equilibrium-feedback caution is inspected as quoted/discussed by Shapiro, not claimed as a separate complete read of Rogerson’s article.[41] The chapter’s ambiguous year/“Id.” references remain a source-locator gap rather than being repaired from memory. Similarly, the historical DIRECTV/Fox validation dispute remains attributed; no independent replication was performed. The chapter’s assertion that no government econometric contradiction appeared is not a claim that this bounded search exhausted all subsequent research.[49]

## Numerical reconciliation rules

- Chapter −48cents and trial −52cents: separate scenarios/sources, not assumed rounding.[49][46]
- Chapter Turner9.4%, original report adjusted Turner9%, original report Suddenlink/Viacom9.4%: retain source/version labels pending complete later specifications.[49][55]
- Original report wholesale76cents/16.2% and later Shapiro account$1.00/18.4%: distinguish original from rebuttal-report specification.[55][41]
- Trial$1,324/$821: lifetime values, not monthly contribution margins.[46]
- Appeal$352million: firm savings, not savings passed entirely to consumers.[7]
- Observed Turner fee decline: descriptive chapter series, no invented graph observations or identified causal estimate.[49]
- Ford insignificant estimates: retain point estimates, design and uncertainty; not a zero-effect proof.[50]
- Crawford with/without access rules: keep each comparison baseline explicit and do not relabel it an AT&T retrospective.[51]

## Query and access accounting

The retained parent query register contains14queries; the economics worker contains6additional distinct queries. Programmatic deduplication gives20distinct targeted queries, within the saved plan’s initial30-query bound. These produced63parent result-URL entries and33worker entries; entries include repeated URLs and uninspected leads, not96independent sources read. The raw query results and the consolidated per-URL dispositions are retained in `query-register-parent.json`, `economics/query-log.json` and `research-coverage.json`.

The stopping rule is coverage of each central economic issue by inspected supporting/challenging evidence or an explicit named gap—not a claim that the internet or literature is exhausted. Access receipts distinguish successful PDF bodies, metadata, empty responses and blocked pages. A403HTML capture is not a PDF full text. A source body can be downloaded without being read fully. The24parent capture-attempt records are historical retrieval attempts, not a count of successful sources.

## Calculations, verification and scope of confidence

`economics/verify_calculations.py` contains independently authored explanatory work using the Python standard library. Its28checks cover payoff allocations, coefficient convention, subscriber/unit accounting, sensitivity, the EDM and two-part-contract toy model, renewal delay, counterfactual identities and an explicitly approximate uncertainty demonstration. They do not execute supplied teaching code, reproduce confidential estimates or causally replicate Ford/Crawford.

The Ford normal-approximation interval is a teaching demonstration from rounded printed numbers, not the paper’s reported interval or an appropriate few-cluster confidence bound. It cannot be used as a precise policy harmlessness test or compared directly with a different merger’s predicted percentage effect.[50] The dossier labels all invented inputs and keeps them separate from case measurements.

Final mechanical checks cover exact quote slices, citation identity/evidence, local links, numerical-label consistency, scoped original preservation and combined-copy completeness. An independent economics review is recorded separately in `review/`; its coverage is the files/hashes it inspected, not a claim to have replicated the empirical studies. Read `final-verification.json` for the actual result and remaining limitations rather than inferring semantic truth from an exit code.

## Usage and privacy

`economics/usage-snapshot.json` preserves real cumulative native counters at that child’s cutoff, not an additive batch delta. The mixed-purpose parent session has no clean research-start usage baseline; no whole-session total is retrospectively assigned to this dossier. Other worker measurements and later work are not fully covered by that snapshot. Exact-model published API-equivalent rates were not verified, so inference cost is explicitly unpriced; search/extraction invoices are separate and unavailable. Missing billing is not zero cost.

All course inputs, generated module notes, research captures and dossier files remain private/local. Nothing in this research implies a public commit, push, deployment, or permission to publish course content. The reusable note-system repository is not the publication destination for this dossier.

## Sources

[7] https://media.cadc.uscourts.gov/opinions/docs/2019/02/18-5214.pdf — United States Court of Appeals FOR THE DISTRICT OF COLUMBIA CIRCUIT
[40] https://economics.ubc.ca/wp-content/uploads/sites/38/2020/09/VerticalMergers_2020.pdf — Running head: Vertical Mergers: Evidence and Evaluation Vertical Mergers:
[41] https://faculty.haas.berkeley.edu/shapiro/verticalmergers.pdf — Shapiro (2021) Vertical Mergers and Input Foreclosure
[46] https://www.uschamber.com/assets/documents/Memorandum20Opinion20-20United20States20v.20AT26T20Inc.2028USDC20-20District20of20Columbia29.pdf — district-opinion
[47] https://www.uschamber.com/assets/documents/Antitrust20Scholars20Amicus20Brief20-20United20States20v.20AT26T20Inc.2028D.C.20Circuit29.pdf — scholars-amicus
[48] https://www.uschamber.com/assets/documents/American20Antitrust20Institute2C20et20al.20-20United20States20v.20AT26T20Inc.2028D.C.20Circuit29.pdf — aai-amicus
[49] file:///home/siheon/projects/OneDrive/Microeconomics%202/source/project/Micro%202%20Group%20Project%20-%20Chapter%205.md — Assigned Chapter 5, Carlton, Giozov, Israel and Shampine
[50] https://www.justice.gov/atr/page/file/1046221/dl?inline= — Ford (2017), Phoenix Center Policy Bulletin 43; DOJ-hosted submission with cover letter
[51] https://web.stanford.edu/~ayurukog/ECTA14031.pdf — Crawford, Lee, Whinston and Yurukoglu (2018), Econometrica 86:891-954
[52] https://www.justice.gov/atr/case-document/file/1061076/dl — United States post-trial brief, May 8 2018, Document 126
[53] https://www.competitionpolicyinternational.com/wp-content/uploads/2018/08/CPI-Hovenkamp-Sukhatme.pdf — Erik Hovenkamp and Neel U. Sukhatme (2018), Vertical Mergers and the MFN Thicket in Television
[54] https://business.cch.com/ald/ATTanswer11292017.pdf — Defendants Answer, November 28 2017
[55] https://www.justice.gov/atr/case-document/file/1081336/dl — Carl Shapiro, public redacted expert report, 192 physical PDF pages
[56] file:///home/siheon/projects/OneDrive/Microeconomics%202/generated/runs/mega-weeks-1-5-20261108T183353Z/body.tex — Integrated Microeconomics 2 Weeks 1–5 module notes, native body

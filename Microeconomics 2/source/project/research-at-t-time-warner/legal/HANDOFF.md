# Court-evidence worker handoff — economics first

## Use in the main dossier

**Use `03-court-outcome.md`, not the detailed appendix, as the outcome component.** Following the user's priority correction, the main note is now 1,495 words, organised around six economic questions: mechanism versus prediction; threats without blackouts; input sensitivity; arbitration's effect on disagreement options; comparator identification; consumer welfare. It contains no standalone legal-doctrine survey. Add module connections through the parent's separate concept map rather than expanding law here.

The previous developed draft is preserved as `appendix-court-source-notes.md` (5,217 words including its new appendix notice). Its legal detail is reference material only, to be used where it changes an economic inference. Do not concatenate it into a coequal legal chapter. No further peripheral legal research was undertaken after the correction.

## Artifact handles

All files are under `/home/siheon/projects/OneDrive/Microeconomics 2/source/project/research-at-t-time-warner/legal/`:

- `03-court-outcome.md`: economics-supporting main note with sentence citations [46], [7], [48], page locators and register handles.
- `appendix-court-source-notes.md`: preserved detailed reasoning and source notes; explicitly marked appendix-only.
- `evidence.json`: 104 claims, 148 claim–quote attachments, 135 unique `(source ID, exact quote)` pairs. Every attachment has exact retained-source text, capture path, line interval, physical PDF page, printed page and a qualified interpretation. Judicial findings, credited testimony, model sensitivities, advocate arguments and our evaluations remain distinct.
- `claim-index.md`: browsable claim/locator index; exact quotations stay in JSON.
- `read-status.json`: authorship, source hashes, complete read ranges, visual checks, updated presentation priority and unresolved gaps.
- `verification.json`: actual passing verification output.
- `build_register.py`, `verify_legal.py`: worker-authored stdlib-only generation and independent literal/locator verification. Both write only within `legal/`; neither executes supplied project code.

The parent-owned `sources-ledger.json` was read only, never changed. The parent should render and verify the source block using the existing IDs; no source block was hand-authored here.

## Reading coverage

- [46] Trial memorandum: all 172 physical pages, retained capture lines 1–5943, six sequential batches.
- [7] Official appellate opinion: all 34 pages, lines 1–1371, two sequential batches.
- [48] AAI/Consumers Union/Public Knowledge supporting-appellant brief: all 20 pages, lines 1–725, including preliminaries and certificates. Labelled advocacy throughout.
- Assigned Chapter 5, its appendix/endnotes and subgroup handoff read as context, not independent court evidence. Updated parent plan reread after the priority correction.
- Original trial scans pp.67, 120, 129 and 142 visually checked for vulnerable numbers and units; p.172 checked for the judge's printed name obscured in OCR and the final disposition. OCR artefacts remain unchanged in exact quotation fields.

## Economic findings to preserve

1. **Accepted mechanism, failed prediction.** Appeal p.19 accepts Nash bargaining generally; the loss concerned this empirical application. Clear-error review at p.7 and reliance on omitted institutions/timing at pp.32–33 mean the appeal did not independently validate every replacement input. No actual blackout is not by itself proof of no bargaining-price effect.
2. **Firm savings are not consumer savings.** Appeal p.33 corrects $352 million as savings to AT&T, only partly passed through. Trial p.67's $1.20 formulation must not become a verified retail benefit. The error was harmless to the judgment because no balancing of proved harms against benefits had been reached—not because the distinction lacks economic importance.
3. **Arbitration changes the relevant counterfactual.** Offers were irrevocable and represented as enforceable, but protection depended on invocation and the seven-year period. Continued carriage at existing terms was subject to a payment true-up. This was an offered binding contract, not a court-imposed AT&T consent decree. The appeal's “at least during the seven-year period” qualification at p.23 is essential.
4. **Sensitivity is not replacement-parameter identification.** Trial's own outside-option caveat (p.141 n.47), its statement that newer margin data alone did not remove all harm, and timing of existing contracts should qualify defence-friendly simulations.
5. **Protected comparators do not identify unrestricted effects.** Court credit for prior-transaction evidence is not causal proof of zero harm. The remediated-comparator objection and the courts' institutional-comparability response are both retained. AAI's argument is not presented as a finding.
6. **No universal quantified-price requirement.** Appeal pp.31–32 rejects such a requirement and recognises quality and innovation harms. The main note uses this only to limit the welfare inference from failure of the particular price forecast. Other trial theories, including HBO promotion, are documented in the appendix but not expanded in the main economics narrative.

## Unreconciled numerical/source differences

- Trial p.120 n.38 reports a combined **52-cent** benefit from four changes in trial testimony; assigned Chapter 5 p.4 reports **48 cents** citing a rebuttal-report paragraph. Preserve separate scenarios until original specifications are reconciled.
- Trial pp.119/121 describe the low-end Turner loss input as **9%**; p.129 explicitly labels **9.4%** a Suddenlink/Viacom estimate. Assigned chapter uses **9.4%** for Turner. Do not silently harmonise or assume one source is wrong without the original expert specification.
- Trial p.129's original-survey sensitivity is “largely eliminate[] the net MVPD cost increase,” not an independently reproduced complete retail-price sign reversal.
- Trial p.142's **$1,324/$821** amounts are introduced via customer **lifetime values**, not monthly per-subscriber dollar margins.

## Limits

Full original PX490/PX491 contract, transcripts, confidential inputs, survey microdata and underlying investor statements were not independently audited. Judgments support the principal commitment terms but not an exhaustive analysis of eligibility, notice, exceptions, procedure, fees or expiry rights. No retrospective causal merger or remedy effect was estimated by this worker.

Native worker token/billing telemetry was unavailable in supplied tool output. The receipt records null measurements and the gap; no character-based allocation or invented cost was substituted. Parent may attribute actual native telemetry separately.

## Verified execution

From `/home/siheon/projects`:

```sh
python 'OneDrive/Microeconomics 2/source/project/research-at-t-time-warner/legal/build_register.py'
python 'OneDrive/Microeconomics 2/source/project/research-at-t-time-warner/legal/verify_legal.py'
```

Last execution returned **passed**: main 1,495 words; appendix 5,217 words; 104 claims; 148 attachments; 135 unique quotes; complete 172/34/20-page coverage; 41 main-note and 147 appendix citation occurrences. Checks independently reread retained captures, recomputed locators, validated hashes, citation IDs, claim handles, local links, no-gap reading ranges and the economics-led six-question structure. Literal verification does not independently establish an interpretation or reproduce the economics.

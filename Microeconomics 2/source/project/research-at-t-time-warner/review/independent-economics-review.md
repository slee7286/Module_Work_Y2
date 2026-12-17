# Independent scoped economics review

**Verdict: PASS — no blocking factual, mathematical or attribution error found in the four frozen chapters.** One nonblocking evidence-locator correction is listed below. This verdict does not cover parent synthesis copies or later changes.

## Reproducible correction

**ECON-REVIEW-N01 — printed-page metadata, nonblocking.** `economics/evidence.json:1126–1127` (ECON-C056) records printed page 23; it should be **22**. Lines `1147–1148` (ECON-C057) record printed page 26; it should be **25**. Keep their physical PDF pages 23 and 26 unchanged.

Reproduce from `captures/government-posttrial.txt:643–644` (physical 23, printed 22) and `743–744` (physical 26, printed 25). The respective quoted passages are at lines 648–674 and 763–773. Chapter 02 line 126 and Chapter 05 line 65 already use the correct page distinctions. This correction does not alter either economic argument or attribution.

## Verified scope and results

### Nash convention and units

With alpha assigned to upstream gains, upstream payoff is t_u + alpha(T-t_u-t_i); a fallback improvement h changes it by (1-alpha)h. The coefficient, examples, equivalent departure/diversion definitions and $/rival-subscriber/month interpretation agree with the assigned appendix.

Chapter locations: `economics/02-defendants-economic-case.md:29-60`; `economics/05-critical-evaluation.md:37-43`.

Supporting retained evidence: `Assigned Chapter 5 transcription:303-359`.

### Original illustrative arithmetic

All 47 independent assertions passed: bargaining allocations, five wholesale/retail sensitivity rows with subscriber accounting, break-even departure, monopoly/EDM optima and surplus, two-part-tariff allocation, counterfactual-price examples, renewal delay, scenario gap, proportional bill change and Ford uncertainty transformation.

### EDM and contracting counterfactual

The restrictive toy yields separate p=80/Q=20/TS=1400 and integrated p=60/Q=40/TS=2400. A variable fee 20 plus fixed fee 1000 duplicates output and consumer surplus without ownership integration and leaves both parties above their separate-contract profits. The chapters do not claim a universal or automatically merger-specific consumer benefit.

Chapter locations: `economics/02-defendants-economic-case.md:106-116`; `economics/05-critical-evaluation.md:73-81`.

Supporting retained evidence: `captures/shapiro.txt:942-977`; `economics/captures/mfn-thicket.txt:89-117,324-355`.

### Ford estimates, provenance and uncertainty

Tables 2–8 support the stated estimate signs and numerical entries; weak news comparisons, few clusters, wholesale/retail distinction and combined merger-plus-conditions estimand are retained. Own calculation reproduces SE=0.1114285714, log interval [-0.1794,0.2574], percentage interval [-16.4228476,29.3562448]. The text does not mislabel this as Ford’s reported interval or an AT&T causal estimate.

Chapter locations: `economics/04-retrospective-evidence.md:25-61`.

Supporting retained evidence: `economics/captures/ford-doj.txt:730-751,833-857,893-915,998-1022,1055-1253`.

### Crawford comparison baselines and welfare

Table V’s 17.1% rivals’ fee increase is VI without PARs versus no VI; 18.0% is without PARs versus VI with PARs, conditional on supply. Consumer welfare rises 1.5% with PARs and point-estimated 1.3% without PARs versus no VI, with the latter interval spanning zero. Removing PARs lowers consumer welfare 0.2% versus VI with PARs. Heterogeneity, incomplete internalisation and foreclosure-parameter sensitivity are accurately qualified.

Chapter locations: `economics/04-retrospective-evidence.md:105-117`.

Supporting retained evidence: `economics/captures/crawford-et-al.txt:2063-2076,2283-2301,2422-2484,2513-2532,2573-2661,2675-2689`.

### Arbitration, no-blackout, duration and irrevocability

The seven-year offer, final-offer rule, no-blackout condition once invoked, continued carriage/true-up, appellate treatment of irrevocability, and omission from the original quantified model are supported. The chapters distinguish pleading/proposal, judicial account and absent full agreement, and do not claim perpetual frozen prices or elimination of every harm.

Chapter locations: `economics/02-defendants-economic-case.md:118-130`; `economics/05-critical-evaluation.md:61-71`; `legal/03-court-outcome.md:49-63`.

Supporting retained evidence: `economics/captures/defendants-answer.txt:228-242`; `captures/appeal.txt:430-444,919-939,1305-1355`; `captures/district-ocr.txt:1381-1396`; `captures/shapiro.txt:1525-1538,1591-1619`.

### Retrospective identification and source independence

Package, unremedied integration and remedy effects are algebraically distinguished. The chapters do not infer causal zero from non-significance, isolate remedy success from package evidence, treat the Turner plot as a controlled estimate, or count same-team work as independent confirmation. No-blackout observations are time-bounded and not used to validate departure inputs.

Chapter locations: `economics/04-retrospective-evidence.md:3-23,63-103,119-135`; `economics/05-critical-evaluation.md:89-95`.

### Courts subordinate to economics and attribution

Judgments are used to assess the prediction and institutional counterfactual, not as welfare estimators. The $352 million savings correction is accurate. Shapiro’s role, Slade’s sole authorship, the 27 scholars’ neither-party/ultimate-outcome qualifications and the defence authors’ involvement are correctly distinguished.

Chapter locations: `legal/03-court-outcome.md:1-89`; `economics/05-critical-evaluation.md:83-87`.

Supporting retained evidence: `captures/appeal.txt:1337-1364`; `captures/scholars-amicus.txt:253-273,341-359`; `captures/vertical-review.txt:675-696`.

## Mechanical checks and independent execution

- 47 independent numerical assertions passed; detailed inputs, outputs and expected values are saved in the companion JSON. The author’s calculation and economics audit scripts were not run.
- All 103 economics evidence quotes occur in their retained captures and stated line ranges. All 148 legal quote attachments across 104 registered claims occur in their retained captures. These are quotation-integrity tests, not automatic substantive endorsement of the source.
- No unknown inline citation IDs were found against the existing parent/worker ledgers. E1–E6 remapping was explicitly outside this gate.
- The four frozen chapter hashes and economics evidence hash were checked again before writing the review and were unchanged.
- Probe limitation: the first reviewer grid discretised the follower decision and therefore changed the game. Using the exact follower response resolved that reviewer artefact; the corrected independent checks passed.

## SHA-256 receipts

| Reviewed chapter / supporting evidence | SHA-256 |
|---|---|
| `economics/02-defendants-economic-case.md` | `5f2aee58a222a709774a0a6f02133476549aad164caa2d695e0cec2883cf8157` |
| `economics/04-retrospective-evidence.md` | `0cdddd6f56e9f5379b9cff543b0ebdc43d37b7c5e493f0dc8f3db5713b4c40db` |
| `economics/05-critical-evaluation.md` | `2df8f230d623cc29bb3530f5f099a3862fac20c54109be8e8c3628fb6dbf3cca` |
| `legal/03-court-outcome.md` | `71d42ce722af5a6a940861c3c1113947c3faf978810a7d6a2af321fc1c0db7dc` |
| `economics/evidence.json` | `f32f7f7170132dafec5132285d412f41b6b61ad3127a5a66882221606aa1ef86` |
| `legal/evidence.json` | `ed8b1470b485ed9482c04fd707211c245120bfce09104443f3505b5a657d086a` |
| `/home/siheon/projects/OneDrive/Microeconomics 2/source/project/Micro 2 Group Project - Chapter 5.md` | `a960037e6b9b985ad1b34d74c5236246cd10d7e786758048c96afdd670f873f3` |
| `captures/appeal.txt` | `36be62b2444f234e7ab0a40699e5e5de885f0e28fc94ec44c329742a2341e075` |
| `captures/district-ocr.txt` | `f36a8751f65dc418a6ecdbd3539dfcf5a98cf9610bd7918cdea417db0c0709ff` |
| `captures/government-posttrial.txt` | `3e065dbe895cdd7f1ad1073335b577f5ed944bf98b0796b70fc4d48d5ca573f4` |
| `captures/scholars-amicus.txt` | `5a94b4a42888f2ce3123f74c7e017198a7b5fb1cfc8330b2fba32ed63bff00b4` |
| `captures/shapiro.txt` | `e13b35bfd2f3e31f73cc0bf7a34f96523ae9f5f84f81d78c2b52d9cc3b6c8a0f` |
| `captures/vertical-review.txt` | `1b22928129b0904755a71044cdbf5bf33f148992a889deafd4d7ca2d09192f8a` |
| `economics/captures/crawford-et-al.txt` | `f584fcc908201856e401c0e15ac4010e3d41a18e03da07f4de2085efa1f53d04` |
| `economics/captures/defendants-answer.txt` | `f02b1fd4408c147e60b2011b118d9eeb516e307eedd7d81a85f0da3bb6f8e8aa` |
| `economics/captures/ford-doj.txt` | `a396159e819743c385b751034fc2b83f2d4ea0f29cbd984eba98ec4af7c73c38` |
| `economics/captures/mfn-thicket.txt` | `9d2020fe5290b677b65d6b436d0c502a7f5b370597da2af4bdc495e89c2a3a3c` |

## Limits

- Verdict covers only the four frozen worker chapters and the hashes recorded here. Parent synthesis/root copies and later edits require separate review; planned E1–E6 remapping and removal of worker-ledger instructions were not treated as defects.
- No new web research, git operations, author audit script, or author calculation script was run. Source checks used retained text/transcription/OCR captures, not a new visual audit of every original PDF page or chart.
- The four chapters were read in full. Manual source-to-claim checking was targeted to load-bearing mechanisms, numerical results, units, attribution, institutional protections and identification; mechanical quote checks do not independently validate every source statement.
- The original expert reports, confidential carriage contracts/data, complete executed arbitration offer and independent full text of the same-team 2022 retrospective were not available for independent replication in this scope.
- The chapter’s 48-cent versus trial’s 52-cent alternative and chapter’s Turner 9.4% versus trial’s Turner 9%/Suddenlink–Viacom 9.4% remain explicitly unresolved, not reconciled by assumed rounding.
- Ford estimates and Crawford counterfactual simulations were checked against reported tables, not re-estimated from underlying data. The Ford normal interval remains an illustrative approximation from rounded coefficient/t-statistic, not a published or few-cluster confidence interval.
- Course labels were checked against the parent module map only; original lecture materials were not reread. Lecture 6 & 7 was not opened or used. This is an economics-first scoped audit, not a new legal opinion or a present-day outcome update.

## Files written

- `review/independent-economics-review.json` — machine-readable verdict, correction, hashes and independent check results.
- `review/independent-economics-review.md` — this scoped review.

No research chapter, evidence ledger, source capture, author usage record or other project file was edited.

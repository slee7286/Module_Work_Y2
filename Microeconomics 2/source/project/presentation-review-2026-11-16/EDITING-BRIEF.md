# AT&T / Time Warner — presentation review and editing brief

Prepared for Siheon, Ethan and Matteo. Review baseline: `Group Work/A6-talk-v3-2026-11-16.pptx`.

**Status: recommendations only. No presentation, research source or reference-repository file has been edited.** This is an implementation handoff, not an agreed team outline. Read this file first; use [MODEL-AND-VISUAL-SPEC.md](MODEL-AND-VISUAL-SPEC.md) when constructing the diagrams.

**Updated complete pack:** use [complete-pack/MASTER-HANDOFF.md](complete-pack/MASTER-HANDOFF.md) for the combined editing brief, expanded outcome/conclusions, exact slide reconstruction, model/visual specifications, theory and lecture connections. Its ending and 14:25 planning budget supersede the earlier proposal below. The original PPTX remains unchanged.

## 1. Recommendation in one page

Keep the existing story: establish the pre-merger game, change the fallback after integration, then show two different challenges to the forecast—smaller recapture gains and an enforceable arbitration option. Finish with a conditional view about allowing the protected transaction, not a claim that vertical mergers are harmless.

The substantive improvement is to distinguish five things that the current compression sometimes runs together:

1. **Mechanism:** a better disagreement option can increase the agreed wholesale fee without an actual blackout.
2. **Calibration:** departures, diversion, marginal contribution and bargaining weights determine the predicted size.
3. **Institution:** continued-carriage arbitration changes the disagreement process, rather than simply replacing one estimated parameter.
4. **Retail outcome:** wholesale fees, double mark-ups and downstream competition jointly determine consumer prices.
5. **Evidence:** an observed fee decline under protection does not identify what an unrestricted merger would have done.

### Changes to make first

| Priority | Change | Why it matters |
|---|---|---|
| Essential | Correct the four-input slide and its spoken explanation | It currently treats lifetime values as monthly margins and outside-option inputs as established shares of blackout leavers. |
| Essential | Retain an explicit baseball-arbitration explanation before the arbitration tree | The audience must understand the right being exercised, who chooses the award, and why carriage continues. |
| Essential | Say that the equal split is **our example**, not an arbitration theorem | The assumed award and restricted offer menu generate the result. |
| Essential | Restore a visible retail-price payoff matrix and a readable double-mark-up diagram | The current bargaining matrix does not explain retail price setting; the mark-up mechanism is compressed into a paragraph. |
| Essential | Show the original Turner comparison chart, with its measurement and causal caveats | The current deck asserts the evidence but does not let the audience see it. |
| Essential | Replace “why the forecast failed” with “why the forecast was disputed” | The judgment and descriptive record do not causally validate the defence’s alternative forecast. |
| Important | Remove the planning/model-count slides and lecturer-question slide from the assessed slideshow | These are working material, not audience-facing argument. None is currently marked hidden in the PPTX. |
| Important | Reduce text, not economics | Preserve definitions, four input mechanisms and meaningful limitations; move derivations, internal comments and secondary figures to backup. |

The proposed running order below has **14 content slides**, plus a brief title slide. It reallocates material rather than adding a theory lecture. It is a proposal for the group, not permission to overwrite Joel’s or Jack’s sections.

## 2. What was reviewed, and what is genuinely new here

### Baseline and reference repository

The requested repository was cloned to `/home/siheon/projects/a6-autumn-projects`. Its deck with the same filename is byte-identical to the supplied Group Work deck. The clone remains clean and is reference-only; no hooks were installed, repo scripts executed, team decisions recorded, commits made or pushes attempted.

The current deck contains **17 physical slides**: title; two planning slides; 13 numbered talk slides; and questions for Prof Valletti. All 17 are visible according to the OOXML slide flags. Throughout this brief, “physical slide” means the actual PowerPoint position; “talk slide” means its printed 1–13 number. The [input inventory](support/input-inventory.json) and [baseline extraction](support/input-01.md) preserve both content and speaker notes.

### Subgroup review

| Work | What is worth keeping | What needs changing or qualifying |
|---|---|---|
| **Ethan — logic-flow document and Defendant Slides Draft 2** | Strong separation of smaller recapture, potential efficiencies and changed fallback; individual explanations of all four factors; explicit assumptions and two-part-tariff qualification. | Too much for one speaker if restored wholesale. Earlier versions use a different offer-maker and payoff scale from the latest combined deck. The logic-flow document also presents 9.4% versus 4.8% too simply as distinct evidence sources; the original-report check gives the more precise distinction. |
| **Ethan — revised v2 in the reference repo** | Clearer arbitration procedure, complete strategies, revised fallback and matrix callback; correctly distinguishes lifetime values from monthly margins in the notes. | It uses 10/90, 30/70 and a tie-dependent arbitration payoff of 10/90. The combined deck instead uses 50/50, 60/40 and 45/45. Do not mix the two games. Its outside-option wording also needs the denominator correction below. |
| **Siheon — research dossier and later-aftermath extension** | Best foundation for separating theoretical coherence, disputed calibration, actual contracting and causal inference. Original-report checks resolve important source/units issues; the topic guide gives precise course connections. | The repository’s Siheon section is still marked empty, and the current deck identifies its script as Matteo’s draft. Do not attribute that script to Siheon as approved work. The later corporate/streaming material should inform caveats and backup, not crowd out the assigned chapter. |
| **Matteo — combined v3 deck and Our View section** | Cohesive five-speaker structure; a recognisable game across sections; chapter-attributed figures; firm-versus-consumer savings distinction; conditional conclusion and repeated-game discussion. | Several spoken claims are stronger than the research. The equal-split example risks circularity; the closing assumptions mix real conditions with modelling disclosures; repeated-game interpretation overreads the HBO episode. |
| **Joel and Jack — supporting interface review** | Pre/post ownership setup; Jack’s actual retail-price matrix; the revised rival-proposes game; distinction between Nash equilibrium and Nash bargaining. | Coordinate any changes. Do not silently import an older proposer, incompatible payoff numbers, a different EDM example, or digitised chart values. |

Reviewed office inputs are extracted in `support/input-01` through `input-13`; the inventory identifies each original. This is a content/structure review, not a judgment of any member’s effort or an inference about who authored every shape.

### Research coverage and limits

This brief uses the assigned chapter; the dossier’s economic defence, court analysis, retrospective evidence, critical evaluation, original expert-report checks and course-topic guide; and the later-aftermath and later-study supplements. It also checks selected underlying court passages. It is not a claim to have reread every raw capture or lecture-build artifact.

An important update: the original dossier’s statement that the published 2022 retrospective was inaccessible is superseded by the later-studies supplement, which recovered it in full. That resolves access, not independent replication: the authors are the same defence participants, its regression tables concern Comcast/NBCU, and its Turner evidence remains mainly descriptive.[57] See [later-studies/NOTE.md](../research-at-t-time-warner/aftermath-20261108/later-studies/NOTE.md), §§1–4.

No new web-research campaign or proprietary-model replication was undertaken. Existing observation windows are not extended to November 2026 by this review. Usage/cost accounting for this mixed-purpose review is not available as an isolated measured receipt; no invented token or billing estimate is supplied.

## 3. Factual and analytical corrections before editing

### A. Do not turn “around 70/30” into an empirical finding

**Current risk:** the feedback can be read as “50/50 was wrong; the actual split was 70/30.”

**Use instead:** “The model assumes equal bargaining weights. The defence questioned the evidence for that assumption; the chapter reports a net-benefit result if Turner’s weight is at least 71%, holding other assumptions fixed.” The chapter explicitly says Carlton did **not** put forward a specific alternative weight.[49] IV.C and note 19.

If the team wants a 70/30 numerical illustration, label it “sensitivity illustration—not an estimated split.” Do not say that 70% crosses the chapter’s stated 71% threshold. A share of gains above disagreement also differs from a share of total profit.

Keep the chapter’s convention: alpha is Turner’s bargaining weight and the incremental fee expression contains **1 − alpha**. A higher alpha reduces this particular merger-induced increment, other terms fixed, even though it can increase Turner’s baseline negotiated payoff.[49] Appendix.

### B. The departure comparison is not simply “9% versus 4.8% from the same experiment”

The original Shapiro report describes an adjusted **9% Turner loss rate** on printed p.52, note 202. Its **9.4%** calculation on printed p.128 concerns **Suddenlink/Viacom**. The chapter describes 9.4% as the government’s departure assumption, a source/version discrepancy that the existing research does not fully reconcile.[55][49]

The defence’s **4.8%** is a downturn-adjusted estimate from the Viacom/Suddenlink benchmark, not a directly observed post-merger Turner departure rate.[49] IV.C.

**Main-slide wording:** “Departure losses may be overstated: the defence’s correction removes industry-wide decline from the historical blackout benchmark.”

**Optional detail in notes/backup:** “Original report: Turner 9%; Suddenlink/Viacom 9.4%. Chapter: corrected benchmark 4.8%. Different objects and source specifications.” Do not present these as a controlled one-for-one parameter replacement that reproduces the −$0.48 forecast. The [original-report check](../research-at-t-time-warner/08-primary-report-checks.md), §3, should travel with any exact numerical comparison.

### C. The 10% and 20% figures are outside-option calibration inputs

**Current physical slide 12:** “about 10% of leavers quit pay TV” versus “about 20% of leavers quit pay TV.” That upgrades a market-share allocation assumption into an established content-specific switching fact.

**Use instead:** “Outside-option share used in the diversion allocation: about 10% in the government calibration; 20% from the industry-share source in the defence alternative.” Under the model’s proportional allocation rule, increasing that outside option reduces the share sent to DIRECTV.[49] IV.C.

Neither number is DIRECTV’s diversion rate. A household share without pay TV is not automatically the conditional probability that a household deprived of Turner leaves pay TV. Make that distinction audible once, not just a fine-print disclaimer.

### D. $1,324 and $821 are lifetime values—not the monthly m in the fee equation

The trial discusses these as customer lifetime values used in constructing subscriber contribution. They are not dollars per customer per month.[46] p.142; see also [court-economics analysis](../research-at-t-time-warner/03-court-outcome.md), §3.

**Main-slide wording:** “Older, higher subscriber-value information versus newer, lower information.” If retained in backup, label the figures “customer lifetime value,” with dates, rather than putting them directly into a monthly-margin row. Do not divide them by an invented customer lifetime.

Explain the economics: the relevant m is the **additional contribution from the recaptured subscriber**, at an appropriate future renewal horizon. Lower company profits or a failed acquisition do not independently measure it.[49] IV.C; [topic guide](../research-at-t-time-warner/09-findings-by-economic-topic.md), T01.

### E. Arbitration does not mathematically imply an equal split

The current game is internally solvable, but its 50/50 result comes from the assumed continuation value and discrete offers. The arbitrator’s fair-market-value criterion is not “choose an equal division of firm profits.” The defendants’ answer describes choosing one of the parties’ offers according to fair market value; the complete contract has not been audited.[54][7]

**Replace:** “We assume the arbitrator picks the low fee” as the headline explanation.

**With:** “For illustration, suppose arbitration is worth 45 to each party after costs and delay. That makes accepting the low offer better for Turner in our two-offer game.” Then explicitly state that the continuation value is assumed, not estimated. Show the procedure separately from this reduced-form payoff assumption.

The outcome is a subgame-perfect equilibrium of a teaching game, not the Nash-bargaining solution used to calibrate the expert forecast. The [technical companion](MODEL-AND-VISUAL-SPEC.md), §§1–3, supplies the exact limits and full matrices.

### F. Keep revised inputs and arbitration as separate arguments

The chapter’s **−$0.48** is its reported joint alternative-assumption retail forecast. It is not an estimate of arbitration’s causal effect and is not calculated from a fallback of 45 in the teaching tree.[49] IV.C.

The trial’s **−$0.52** is a separate combined scenario. Do not reconcile the two by asserting rounding; the underlying versions have not been fully matched.[46] p.120 n.38.

Replace the current notes’ “only the mark-up saving is left, and the bill falls” with: “Smaller recapture gains can reduce the upward pressure on rivals’ costs; with the model’s other assumptions, efficiency savings can then dominate the average retail prediction.” A continuous fee model can still predict a positive but smaller wholesale increment when the coarse two-offer game no longer changes offers.

### G. The court outcome and fee graph do not prove the defence’s causal forecast

The appeal distinguishes acceptance of bargaining theory generally from rejection of the prediction on this record; arbitration was relevant additional support, not the sole basis for clearance.[7] pp.16–18, 22–23, 32–34.

The chapter shows Turner’s aggregate affiliate-fee measure rising through 2019 and falling in 2020, including relative to other basic cable networks.[49] V.B.2, Figures 1–2.

**Use:** “The early fee evidence is consistent with a weaker or constrained recapture mechanism, but does not isolate the merger effect.” Do not say “fees fell after the merger” as if the entire post-merger period declined, or “the data prove arbitration worked.” The transaction observed included contractual protections and staggered renewals.

### H. Make the scope and benchmark objections substantive

DOJ did not accept arbitration as an agreed remedy; Turner nevertheless made irrevocable offers, with continued carriage once invoked. The trial also describes existing terms pending a later payment true-up.[7][46] Trial p.41; appeal pp.11, 22–23.

Add one fair challenge: **would the award benchmark reproduce the no-merger bargain?** DOJ’s posttrial brief questioned nationwide fair-market benchmarks and the suitability of broad bundles for virtual distributors. These are the government’s objections, not proven defects.[52] printed p.25 n.21.

The right did not cover every product or every possible harm forever. The seven-year horizon is historical; this review does not establish an operative expiry date, surviving rights or protection in November 2026. HBO is not a clean test of the Turner model or Turner protection.[49] note 7; [later-study horizon discussion](../research-at-t-time-warner/aftermath-20261108/later-studies/NOTE.md), §6.

### I. Do not oversell elementary oligopoly or pass-through

Keep “few large distributors” and the DOJ’s entry allegation, with attribution. Do not claim that fewer firms invariably means higher prices across every game, or that entry barriers prove this merger raised rivals’ fees. Cournot gives a conditional comparison, not the calibrated television-market result.

Similarly, replace “higher costs, so its retail price rises” with **“higher costs create upward pricing pressure under the differentiated-price model.”** Demand, competitive responses and efficiency changes matter. The toy retail matrix illustrates one mechanism, not universal or dollar-for-dollar pass-through. See [topic guide](../research-at-t-time-warner/09-findings-by-economic-topic.md), T03 and T05.

## 4. Proposed talk: 14 content slides, five equal speaking blocks

The assignment allows 15 minutes, requires everyone to speak, and prohibits notes or handheld devices.[58] The proposal targets **14:05 including handovers**, leaving **55 seconds** for pauses and slippage. Each speaker gets 2:45; the title opening is included in Joel’s allocation. These are planning allowances, not measured rehearsal times.

| Proposed content slide | Speaker | Seconds | Purpose |
|---|---|---:|---|
| R01 — Who buys whom, and why the market matters | Joel | 45 | Combine case facts and a focused market setup. |
| R02 — Before integration: the low offer is accepted | Joel | 100 | Teach the players, timing, payoff order and backward induction once. |
| R03 — Integration makes rejecting low credible | Jack | 60 | Change only the disagreement payoff. |
| R04 — A higher content cost can change retail prices | Jack | 45 | Restore the retail-price payoff matrix. |
| R05 — One less mark-up pushes the other way | Jack | 60 | Show the simple efficiency mechanism and net government forecast. |
| R06 — What baseball arbitration actually does | Ethan | 45 | Explain the process before assuming payoffs. |
| R07 — Replace the blackout branch with arbitration | Ethan | 60 | Re-solve the same game; disclose the assumed continuation. |
| R08 — Two distinct challenges to the original forecast | Ethan | 60 | Separate lower-input simulation from the commitment argument. |
| R09 — Four inputs: what is being challenged? | Siheon | 85 | Analyse the factors and evidence, using the fee expression as an organising device. |
| R10 — A shrinking industry reduces recapture gains | Siheon | 45 | Connect outside options and marginal contribution to the fallback. |
| R11 — The early fee evidence—and what the court decided | Siheon | 35 | Show one actual chart and distinguish observation from verdict. |
| R12 — Our view: protection strengthens the case for clearance | Matteo | 55 | Compare outcomes and state the conditional position. |
| R13 — What the one-round game leaves out | Matteo | 55 | Explain future payoffs, linked bargains and limits of inference. |
| R14 — When should we trust the protection? | Matteo | 55 | State operational conditions and the bounded Comcast comparison. |

Joel also has 20 seconds for the title/opening. Four handovers get five seconds each. The arithmetic is checked in [model-checks.json](support/model-checks.json). If a rehearsal runs long, cut secondary examples and numeric detail—not the pre-merger tree, arbitration definition, four mechanisms or causal caveat.

### R01 — Who buys whom, and why the market matters

**Visual:** a two-level map: Turner channels above; DIRECTV/U-verse and rival distributors below; households at the bottom. After introducing the original supplier–customer relationship, show the post-merger common-ownership boundary around Turner and the AT&T distribution businesses shown: DIRECTV and U-verse. Label Turner→distributor arrows “wholesale carriage fee” and distributor→household arrows “subscription.”

**On-slide copy:** “Vertical integration: a channel supplier joins one distributor.” Add “Few large distributors; entry unlikely, DOJ alleged.” Use one compact date strip: agreement → challenge → clearance, without retelling the litigation later in full.

**Say:** Turner’s content matters because rivals buy it while competing with DIRECTV for subscribers. This is not a horizontal reduction in the number of distributors. Show the market structure as the setting in which the recapture mechanism could matter, not its proof.

**Source:** chapter II; current baseline physical slides 4–5. Keep HBO outside the model’s highlighted channel bundle.[49]

### R02 — Before integration: the low offer is accepted

**Visual:** the pre-merger tree in companion §1. Players are the rival proposer and the Turner-side responder. DIRECTV is not a third strategic player in this collapsed game.

**On-slide copy:** “Turner accepts either offer; the rival therefore offers low.” Label the outcome 50/50, payoff units hypothetical.

**Say:** define the payoff order before reading a number. Solve Turner’s responses first, then the rival’s offer. A zero fallback is a normalisation in the example, not a finding that either business literally earns zero in a blackout.

**Keep:** the full pre-merger setup. Do not shorten it so far that subsequent speakers repeatedly reteach the game. Keep the historical absence of long Turner blackouts, if used, as context rather than a proof that disagreement payoffs cannot affect fees.[7]

### R03 — Integration makes rejecting low credible

**Visual:** exactly the same geometry as R02, with both rejection leaves changed from 0/0 to 55/0. Highlight reject-low and accept-high; then the high-offer equilibrium path.

**On-slide copy:** “Low is rejected: 55 > 50. High is accepted: 60 > 55.” Outcome 60/40; no blackout on the selected path.

**Say:** the first payoff now includes the merged owner’s relevant DIRECTV contribution, net of the losses associated with disagreement. “Forced” means high is the rival’s best response to a credible rejection, not that it lacks a choice.

**Nash bargaining, one sentence:** “The expert’s Nash-bargaining model formalises the same fallback intuition by sharing gains above disagreement; our tree uses a different, deliberately simpler bargaining protocol.” Equal weights do not imply equal total payoffs when fallbacks differ.[49] Appendix.

The full contingent-strategy matrix can move to backup. If shown, use the complete 2×4 matrix, not a misleading 2×2 accept/reject table.

### R04 — A higher content cost can change retail prices

**Visual:** Jack’s two retail-price matrices from companion §4, with the selected cell outlined. They compare equal costs with a higher cost for the rival distributor.

**On-slide copy:** “Higher input cost changes the rival’s best response.” Label “retail profit points—not Turner fees.” No on-slide demand algebra is necessary.

**Say:** in this teaching example the rival switches from the low retail price to the high one. This supplies the missing bridge from a wholesale bargain to consumer prices. It is not the same matrix as the bargaining game, and it leaves out the integrated firm’s own efficiency change.

**Source asset:** `Group Work/Slide Draft 1 - Base.pptx`, physical slide 8; supporting model in Jack’s Plaintiff Economic Models, §7. Values and equilibria were recalculated for this handoff.

### R05 — One less mark-up pushes the other way

**Visual:** two uncluttered horizontal chains. Separate firms: resource cost 4 → wholesale 6 → retail 9. Integrated firm: resource cost 4 → retail 6. All teaching values; keep the constant-elasticity assumptions in backup.

**On-slide copy:** “Removing the second mark-up can lower DIRECTV’s price.” Beneath it: “The government already included this countervailing incentive: +$0.27 average retail prediction.”

**Say:** DIRECTV’s internal payment is no longer an external marginal charge for the joint owner. Real costs do not disappear. The net result also depends on the upward rival-cost effect. The original expert report predicts DIRECTV −$0.26, rivals +$0.22–$0.60 and overall +$0.27 relative to no merger.[55] Figure 15, printed p.68.

**Cut from main:** the $352m headline unless needed. If retained, it is a saving to AT&T, only partly passed through—not a verified $352m consumer benefit.[7] pp.33–34. Keep the older 80→60 EDM example out of this version so the audience sees only one teaching scale.

### R06 — What baseball arbitration actually does

**Visual:** four steps: cannot agree → distributor invokes protection → carriage continues and both submit final terms → arbitrator chooses one binding offer. Put a small “not the midpoint” annotation beside the final step.

**On-slide copy:** “Rejecting a proposed fee need not mean losing Turner.” Add “Turner offer; seven-year protection described in the appeal.”

**Say:** it is a contractual route to resolving the carriage dispute, not a promise of voluntary kindness and not a court-imposed divestiture. The award selects a proposal, not an equal-profit split.[54][7]

**AT&T’s incentive:** “Offering protection could help obtain clearance for a merger that remained worthwhile.” Label this an economic interpretation. Do not say arbitration necessarily increases AT&T’s payoff conditional on already being merged: it constrains some of the very leverage the original theory identified.

### R07 — Replace the blackout branch with arbitration

**Visual:** replace both 55/0 leaves with 45/45; retain accepted allocations and proposer. Add “Expected continuation after costs and delay: assumed.”

**On-slide copy:** “Turner accepts low: 50 > 45. The rival offers low.” Selected outcome 50/50; arbitration is off-path in this example.

**Say:** availability can change a settlement even when the procedure is not used. This is the mirror of the blackout mechanism: an off-path option can matter. Do not claim the procedure itself guarantees 45/45 or an equal settlement.

**One limitation kept on the slide:** “Outcome depends on the award benchmark and available offers.” The companion explains why an unrestricted offer menu need not return exactly 50/50.

### R08 — Two distinct challenges to the original forecast

**Visual:** a comparison table with two clearly separated rows/arguments:

| Argument | What changes | What may follow |
|---|---|---|
| Alternative inputs | Smaller contribution, departures/diversion; other specification/timing changes | Chapter’s joint retail forecast: −$0.48, versus original +$0.27; both in $/subscriber/month, relative to no merger. |
| Arbitration commitment | Continued carriage and binding determination replace a blackout confrontation | The original blackout quantification needs modification; no causal cents-per-month estimate supplied here. |

**Small game callback:** blackout 55/0 → smaller-recapture example 45/0; separately, arbitration 45/45. Same accepted offers, different continuation mechanisms. Their outcomes coincide in the discrete example, but their economic meanings differ.

**Say:** the tree is an illustration of incentives, not the worksheet that generated either forecast. A wholesale increment smaller than the base estimate is not automatically a negative increment. The 48-cent scenario is chapter-attributed; put the unreconciled trial 52-cent version in backup.[49][46]

**Handover to Siheon:** “DOJ did not accept arbitration as an agreed remedy, but Turner’s binding offer still mattered. The remaining dispute is how much recapture profit the original model should have assumed.”

### R09 — Four inputs: what is being challenged?

**Visual:** a readable formula at the top, then four short rows. Use consistent notation throughout: Δw = (1 − α) × m × L̄ × d. Define Δw as the merger-induced wholesale fee increment in dollars per rival subscriber per month; L̄ is the discounted-equivalent departure object, not generic monthly churn.[49] Appendix.

| Factor | Economic meaning | Defence challenge | Necessary caveat |
|---|---|---|---|
| 1 − α | How the fallback gain affects the bargain under the chosen weights | Equal weights require support; the prediction is sensitive | No estimated 70/30 replacement. |
| L̄ | Relevant subscriber loss after losing content | Remove ordinary industry decline from the blackout benchmark | Benchmark transport and time horizon matter. |
| d | Share of departures recaptured by DIRECTV | Allow a larger outside option in the share-based allocation | Market shares are not measured conditional switching. |
| m | Incremental contribution per recaptured customer | Use newer, lower and forward-looking subscriber-value information | Lifetime values are not monthly margins. |

**Say:** fewer people leaving, fewer choosing DIRECTV, and less contribution per arrival each reduce recapture gains, other terms fixed. Discuss the bargaining-weight effect separately; it affects how the fallback improvement changes the agreed payment, not the physical number of recaptured customers.

Do not split this into four additional main slides. Restore the substance through four evidence-to-mechanism explanations, not four paragraphs of unqualified “correct” numbers.

### R10 — A shrinking industry reduces recapture gains

**Visual:** two converging arrows, rather than a list of streaming statistics:

- Stronger outside options / cord-cutting → lower DIRECTV diversion **under the allocation model**.
- Lower incremental contribution → less profit from each recaptured subscriber.
- Together → smaller fallback improvement → smaller predicted wholesale uplift.

Then mark the discrete tree’s illustrative fallback moving from 55 to 45, crossing the low-offer acceptance threshold of 50.

**Say:** the threshold is an artefact of two possible offers. In a richer bargaining model, a smaller fallback can reduce the fee increase without eliminating it. Streaming growth motivates reassessing substitution; it does not identify a Netflix-specific effect or prove the true value of d.[49] IV.C and V.B.1.

If using the chapter’s 48.1% non-MVPD household figure, label the population and year. Do not present it as the percentage of Turner-blackout leavers choosing streaming.[49] V.B.1.

### R11 — The early fee evidence—and what the court decided

**Visual:** the original chapter Figure 2, not a fabricated editable reconstruction. Caption: “Affiliate revenue index, 2014=100; other basic cable networks exclude NBCU. Descriptive chapter evidence.”

**On-slide copy:** “Turner’s series fell in 2020 relative to the comparison. Protection and existing contracts were in place.”[49] V.B.2.

**Say:** “The courts allowed the merger, but that is not a consumer-welfare estimate. This early chart is consistent with constrained or weaker leverage; it cannot tell us separately whether arbitration prevented harm or the original incentive was small.”[7][49]

No extended legal chronology here. Keep disputes about the survey and individual judicial findings in backup. If 35 seconds is insufficient, give this slide time by cutting numeric detail from R09, not its causal caveat.

### R12 — Our view: protection strengthens the case for clearance

**Visual:** the same three outcome bars: 50/50 before; 60/40 after without protection; 50/50 with the assumed arbitration continuation. Label “our fixed-total teaching example.”

**On-slide copy:** “We favour clearance with credible, lasting access protection—not an unconditional presumption.” This is a proposed group judgment, not a verified case fact.

**Say:** producer payoff totals remain 100 on the selected agreement paths because the example holds agreement profit fixed. That is not an estimate that arbitration leaves actual industry profit or consumer welfare unchanged. Lower rival wholesale costs can reduce retail pricing pressure; how much reaches households is a separate question.

Clarify the market-structure condition: substitutes **away from DIRECTV** can reduce its recapture share; closer competition can also compress margins. More substitutability is not always less recapture—if DIRECTV itself is the closest alternative, the mechanism can be stronger.

### R13 — What the one-round game leaves out

**Visual:** today’s agreement/rejection → discounted future contracts → linked negotiations with other distributors. Label the relevant additions, rather than saying only “real life is complex.”

**Say:** reputation or future concessions can change current disagreement values. They may support a tougher threat or restrain opportunism; repetition does not determine the sign. The opposing expert gives a recursive bargaining defence, so “negotiations repeat” is not a refutation of Nash bargaining.[41] printed pp.310–311; [critical evaluation](../research-at-t-time-warner/05-critical-evaluation.md), §3.

Keep MFNs as one optional example of linked bargains, explained as clauses tying one distributor’s terms to others. Avoid a new formal repeated-game model. If HBO/Dish is mentioned, say it illustrates the limit of Turner-only coverage—not that its occurrence proves a reputation strategy or validates the Turner fee forecast. Prefer keeping it for questions.

### R14 — When should we trust the protection?

**Visual:** three operational tests, plus one compact evidence note:

1. **Usable and binding:** eligible rivals can invoke the option, carriage continues and enforcement/costs/delay do not make it hollow.
2. **A meaningful benchmark:** awards are grounded in suitable comparisons, not simply an equal split or a potentially distorted benchmark.
3. **Relevant for long enough:** coverage matches the channels, contracts and renewal horizon that generate the concern.

**Evidence note:** “Comcast/NBCU: fee evidence under protection is consistent with constrained leverage, but cannot isolate arbitration’s effect.” Ford finds no systematic fee increase detected; that is not proof of zero or an AT&T estimate.[50] pp.11–22.

**Final spoken sentence:** “The case supports testing the calibration and the actual contracting institutions. It does not show that a court victory, a fee trend or a failed acquisition settles consumer welfare.”

Keep consumer pass-through and remaining double marginalisation as **additional welfare tests**, not supposed legal features of the arbitration agreement. A two-part tariff can remove the marginal distortion in a restrictive model; whether it was feasible here is not established.[41][49] See companion §5.

## 5. Map every existing physical slide to an editing action

| Current physical / talk number | Action in a later editing pass |
|---|---|
| 1 / title | Keep names and case; remove “draft for Prof Valletti” only when preparing the assessed edition. |
| 2 / plan | Move to working appendix, or hide; do not spend oral time reading the allocation table. |
| 3 / nine models | Move to backup; drop the model-count claim as an objective. Use a few genuine course connections in the argument. |
| 4 / 1 | Combine with physical 5 into R01; simplify chronology and remove the broad spoken “nobody loses a rival.” |
| 5 / 2 | Keep distributor oligopoly/entry context in R01; distinguish DOJ allegation from established market definition. Cut satellite-share statistics here. |
| 6 / 3 | Retain as R02, enlarge tree; call zero a normalisation and give definitions once. |
| 7 / 4 | Retain tree as R03; move the bargaining 2×4 matrix to backup unless specifically needed. Insert R04 retail matrix after it. |
| 8 / 5 | Expand the double-mark-up visual into R05. Keep net forecast; transfer detailed four-factor definitions to R09 and secondary dollar figures to backup. |
| 9 / 6 | Split procedure from game into R06 and R07; replace equal-award implication with an explicit assumed continuation payoff. |
| 10 / 7 | Rebuild as R08, clearly separating revised-input forecasts from arbitration; remove “only the saving is left” claim. |
| 11 / 8 | Condense the institutional point into the R08 handover and one court sentence on R11; preserve detail in backup. |
| 12 / 9 | Rebuild as R09; fix lifetime-value units, outside-option denominator and source-specific departure figures. |
| 13 / 10 | Divide its functions: mechanism on R10; actual Figure 2 on R11. Do not substitute corporate decline for an estimate of m. |
| 14 / 11 | Retain as R12, with conditional equal split, correct payoff scope and no automatic consumer-welfare inference. |
| 15 / 12 | Retain as R13; qualify reputation inference and move HBO detail to questions. |
| 16 / 13 | Rebuild as R14 with operational conditions. Keep Comcast as bounded adjacent evidence; separate welfare assumptions from remedy conditions. |
| 17 / lecturer questions | Keep in the working file or hide for assessment; not part of the talk. |

The editing pass must update slide numbers, source notes and speaker notes together. It must not leave obsolete 10/90, 30/70, 20/0 or 80→60 material in the assessed narrative by accident.

## 6. Cover the feedback without deleting the economics

| Feedback/request | Where this proposal addresses it |
|---|---|
| Players and pre-merger decision tree, most important | R01–R02; definitions and fixed tree geometry. |
| Oligopoly and barriers to entry | R01; attributed and tied to substitution/recapture rather than generic labels. |
| Post-merger tree; why the rival is pushed into higher terms | R03; backward-induction comparisons and no on-path blackout. |
| Nash bargaining briefly; split outcome, not maths | R03 verbal distinction; optional small outcome visual specified in companion §3. |
| AT&T’s arbitration preference and how it resolves the problem | R06–R07; clearance incentive distinguished from conditional bargaining profit. |
| Same table/game with different values | R08 and R10; changed leaves, not invented empirical calibration. |
| DOJ rejection plus binding contractual offer | R08 handover; retained primary-source detail in backup. |
| Turner fee decline and shrinking-industry mechanism | R10–R11; original figure and causal caveat. |
| Bargaining weights, departures, diversion, recaptured customer value | R09; four distinct mechanisms, not unqualified replacement estimates. |
| Streaming broadly rather than Netflix attribution | R10. No source-specific Netflix causal claim. |
| Conditional clearance; fixed combined profit in the example | R12; explicitly a maintained producer-payoff assumption. |
| Price-setting payoff matrix | R04; distinct from the tree’s normal-form matrix. |
| Simplified double mark-up | R05; one consistent teaching example. |
| Individual terms of the wholesale-price factor | R09 plus companion §6; do not remove to make the deck cleaner. |
| Baseball-arbitration definition | R06 before R07. |
| Assumptions and limitations of equation and arbitration | R09, R13–R14; technical backup with failure consequences. |
| “Looks too AI” | Section 7: fewer template panels and long sentence-headings; more actual economic objects and deliberate spoken transitions. |

## 7. Presentation style: less templated, not less precise

This is not a rendered-slide audit: LibreOffice is not available, so no claim is made about final line wrapping, collisions or exact projection legibility. The diagnosis below is grounded in extracted text and explicit font sizes.

The current deck often places entire explanatory sentences in the title, repeats the section/speaker/source furniture, and places a tree, worked comparisons and sometimes a matrix on one canvas. Physical slide 7 contains 247 extracted words including labels/footer; the explicit type sizes include many 11.5–13.5pt runs. That makes the “too AI” feedback actionable without assuming a particular aesthetic preference.

### Design specification for the later edit

- Use short titles that say the economic action: “A better fallback,” “The arbitrator chooses one offer,” “Fewer customers reach DIRECTV.” Avoid mechanically repeating “The X does Y, so Z” on every slide.
- Give each slide one dominant object: map, tree, matrix, markup chain or actual source figure. Do not replace the argument with a grid of generic cards.
- Use stable colour meanings: Turner-side, rival distributor, and the changed fallback. Highlight only the changed branches/cells. Do not colour every label differently.
- Aim for roughly 24pt or larger for main audience-readable text, subject to actual render checks. Sources may be smaller; essential qualifications must not be reduced to unreadable footnotes.
- Reduce on-slide prose to what must be seen. Keep one short limitation beside the exact claim it qualifies. Put detailed evidence locators and derivations in backup.
- Retain natural speech. “The threat can change the deal even if it is never carried out” is clearer than “the disagreement-payoff mechanism induces a revised equilibrium allocation.” Define technical terms once, then use them consistently.
- Remove internal editing comments, draft instructions and unresolved ownership notes from the assessed speaker notes only after the team resolves them. Preserve a separate working copy.
- Do not add stock photos, artificial visual metaphors or decorative icons to make the topic seem human. Use the actual firms, choices, payoffs and evidence.

### What not to cut to save space

Do not delete the four-factor analysis, the arbitration procedure, or the assumptions that make the example work. Cut duplicate exposition, full on-slide scripts, the two planning pages, the extra bargaining matrix and secondary statistics first.

## 8. Backup pack and research triage

Recommended backups are: full 2×4 normal forms; formula definitions/units; exact departure-source comparison; lifetime values and their proper role; original-report forecast table; arbitration benchmark/cost/duration tests; the two-part-tariff counterfactual; and source locators.

Keep these later-research findings available for questions rather than extending the main talk:

- The published 2022 paper is now locally available, but is not independent corroboration of its authors’ chapter; its Comcast tables are not Turner treatment estimates.[57]
- Corporate separations changed the original ownership configuration. Business-strategy failure does not identify consumer harm or validate the original recapture forecast. Use the [later-aftermath supplement](../research-at-t-time-warner/aftermath-20261108/LATER-ECONOMIC-AFTERMATH.md), §§2–3 and 9, for the separately cited chronology.
- Later streaming list prices, ARPU, subscribers and network revenue are different objects with changing definitions. Do not splice them onto the early Turner series. The supplement’s §§5–6 explains why a revenue decline can coexist with higher contractual rates.
- Do not claim protection remains active today or that expiry caused a later price change: the operative terms and successor rights remain unresolved in the retained research.
- Crawford et al. provides independent regional-sports evidence that efficiencies and rival-fee increases can coexist, with heterogeneous welfare outcomes. It is not an AT&T retrospective.[51]

These findings improve the presentation mainly by preventing overclaiming. “Use the research” does not mean reading every later financial headline aloud in a 15-minute chapter presentation.

## 9. Evidence locators and genuine course connections

| Claim/tool | Retained locator for the editing agent |
|---|---|
| Four factors and weight convention | Assigned chapter IV.C, Appendix and note 19; dossier `02-defendants-economic-case.md`, §§2–3. |
| Original wholesale and retail forecast | Shapiro original report printed p.60 / physical p.66 and Figure 15 printed p.68 / physical p.74; dossier `08-primary-report-checks.md`, §1. |
| Departure-source distinction | Original report printed p.52 n.202 / physical p.58; printed p.128 / physical p.134; original-report checks §3. |
| Lifetime values | Trial printed/physical p.142; dossier `03-court-outcome.md`, §3. |
| Arbitration, carriage and finite protection | Trial p.41, pp.149–150 n.51; appeal pp.11, 22–23, 32–33; defendants’ answer p.5 para.8. |
| DOJ benchmark objection | Government posttrial brief printed p.25 / physical p.26, n.21; economic-case §5. |
| Turner early fee evidence | Chapter Figures 1–2, physical chapter pp.6–7; dossier `04-retrospective-evidence.md`, §4. |
| Repeated-bargaining counterargument | Shapiro 2021 printed pp.310–311 / physical pp.8–9; critical evaluation §3. |
| Nash bargaining versus Nash equilibrium | Topic guide T14; module concepts M21/M25 are foundations, not coverage of the bargaining solution. |
| Backward induction / credibility | Verified module guide M25: §11.1–11.1.1, native lines 4179–4219, FULL printed p.117 / physical p.121. |
| Mark-ups and marginal incentives | M05: §2.2, native lines 493–541, FULL printed p.15 / physical p.19. Formal vertical EDM is the case extension. |
| Price best responses | M23: §§8.6–8.7, native lines 3522–3622, FULL printed pp.100 and 102 / physical pp.104 and 106. Differentiated calibrated pass-through is additional. |
| Two-part tariffs | M09: §3.3.1, native lines 1157–1192; qualifications 1232–1276; FULL printed p.35 / physical p.39. |
| Counterfactuals and controls | M11–M14 and M17 in the topic guide; formal DiD is supplementary, not a lecture claim. |
| Repeated games | M27–M29: §§12.1–12.7, native lines 4361–4572. Formal reputation extension M26 is marked non-assessed. |

Module locators above are inherited from the verified [topic guide](../research-at-t-time-warner/09-findings-by-economic-topic.md), not a new reading of all lecture originals. The local copied integrated notes are under `Group Work/Siheon Defendant + After Effects/Lecture Notes/mega-weeks-1-5-20261108T183353Z/`; some older dossier links still point to the original `generated/runs` location. Preserve printed-versus-physical and clean-versus-FULL distinctions. Lecture 6 & 7 remains out of scope.

## 10. Approval and acceptance checklist for the next editing pass

### Team choices still needed

- Confirm a single game across Joel, Jack, Ethan and Matteo. This brief recommends keeping v3’s 50/50, 60/40, 55/0 and 45/45 **for continuity**, not because they are empirically more valid than Jack’s scale.
- Accept or revise the proposed 14-content-slide order and the division between main and backup. The repository outline remains a proposal; this review does not freeze it.
- Have each speaker replace or approve the draft script attributed to Matteo, especially Siheon’s currently unapproved block.
- Agree the exact conditional concluding position and whether the separate Nash-outcome inset is worth oral time.

### Acceptance tests

1. Original PPTX remains preserved; edit a separately named copy only after approval.
2. Every main numerical claim is tagged as original expert prediction, chapter-reported alternative, observed descriptive measure, or teaching illustration.
3. No 70/30 estimated split, monthly $1,324/$821 margins, or 20% DIRECTV diversion claim remains.
4. Pre/post/arbitration trees have the same proposer, payoff order and accepted outcomes. Both rejection leaves change together.
5. A listener can explain baseball arbitration before interpreting R07.
6. Revised-input simulation and arbitration are separate; neither the tree nor the remedy is said to generate −$0.48.
7. Retail-price matrices and the double-mark-up example are visible and correctly labelled; lower wholesale fees are not equated with equal consumer savings.
8. The Turner chart retains its axes, source, comparator exclusion and causal limitation; no invented point data are added.
9. At least one meaningful failure condition is attached to the equation, the toy game and the remedy, rather than only a generic “limitations” list.
10. Render every edited slide and check text, trees, table cells and graph labels at presentation size. This review has **not** performed that rendering.
11. Verify the actual slideshow excludes planning and lecturer-question pages; inspect hidden-slide flags rather than relying on notes saying “not part of the talk.”
12. Rehearse aloud without notes, measure each block, and finish under 15 minutes with every member speaking.[58]

### Verification already performed for this handoff

- Read-only OOXML extraction and speaker-note review of the supplied baseline and comparison office files.
- Exact comparison of the supplied and reference-repo baseline decks.
- Executed backward induction, complete payoff matrices and pure-strategy equilibrium checks for the proposed teaching games.
- Recomputed Jack’s retail-price matrices, the 4→6→9 versus 6 markup example, and the proposed time budget.
- Source-preservation, citation and local-link checks are recorded in `support/final-verification.json` after final review.
- An [independent economics review](support/independent-review.md) returned a qualified pass on this editing brief; its two minor wording corrections were applied and mechanically rechecked. The companion was not available at the reviewer's check and is not covered by that independent verdict.

These checks do not establish empirical arbitration effectiveness, confidential model inputs, causal consumer welfare or final slide-layout quality.

## Sources

[7] https://media.cadc.uscourts.gov/opinions/docs/2019/02/18-5214.pdf — United States Court of Appeals FOR THE DISTRICT OF COLUMBIA CIRCUIT
[41] https://faculty.haas.berkeley.edu/shapiro/verticalmergers.pdf — Shapiro (2021) Vertical Mergers and Input Foreclosure
[46] https://www.uschamber.com/assets/documents/Memorandum20Opinion20-20United20States20v.20AT26T20Inc.2028USDC20-20District20of20Columbia29.pdf — district-opinion
[49] file:///home/siheon/projects/OneDrive/Microeconomics%202/source/project/Micro%202%20Group%20Project%20-%20Chapter%205.md — Assigned Chapter 5, Carlton, Giozov, Israel and Shampine
[50] https://www.justice.gov/atr/page/file/1046221/dl?inline= — Ford (2017), Phoenix Center Policy Bulletin 43; DOJ-hosted submission with cover letter
[51] https://web.stanford.edu/~ayurukog/ECTA14031.pdf — Crawford, Lee, Whinston and Yurukoglu (2018), Econometrica 86:891-954
[52] https://www.justice.gov/atr/case-document/file/1061076/dl — United States post-trial brief, May 8 2018, Document 126
[54] https://business.cch.com/ald/ATTanswer11292017.pdf — Defendants Answer, November 28 2017
[55] https://www.justice.gov/atr/case-document/file/1081336/dl — Carl Shapiro, public redacted expert report, 192 physical PDF pages
[57] https://web.archive.org/web/20240723174700id_/https://chicagounbound.uchicago.edu/cgi/viewcontent.cgi?article=2753&context=jle — Carlton et al. (2022), published retrospective, retained full-text archive
[58] file:///home/siheon/projects/OneDrive/Microeconomics%202/source/project/Instructions.txt — Microeconomics II group assignment instructions 2026–2027

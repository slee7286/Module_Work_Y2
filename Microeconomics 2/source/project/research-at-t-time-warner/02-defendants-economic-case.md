# 02. The defendants’ economic case: what survives adversarial testing?

## Scope and evidential stance

The economically defensible position is not that a vertical merger cannot harm competition. It is that a particular prediction of harm must survive credible alternative inputs, an appropriate contracting counterfactual and the institutions of the transaction actually assessed. The assigned chapter itself accepts the theoretical possibility of vertical harm, describes opposing efficiency and raising-rivals’-cost forces, and reports that different maintained assumptions reverse the simulated average retail effect.[49] This chapter develops that defence while testing its weak points against Carl Shapiro’s account, the 27-scholar amicus brief, Margaret Slade’s survey and additional empirical scholarship. Shapiro was the government’s trial economist, not a neutral retrospective observer; the assigned chapter’s four authors worked for AT&T, with Carlton testifying for it.[41][49]

**Reading convention.** Numeric citations use the unified dossier ledger. Physical and printed pages are distinguished in the evidence register. Nash bargaining, formal EDM and the merger simulation are supplementary case economics, not taught Weeks 1–5 formulas. Lecture 6 & 7 is excluded.

## 1. A net-effect defence, not an assertion that vertical is automatically good

Turner licenses programming to rival distributors; DIRECTV sells downstream television subscriptions. Integration can make supplying a rival less attractive because some viewers would otherwise move to DIRECTV. This opportunity-cost channel can increase negotiated licensing fees. At the same time, integration can remove a per-subscriber markup previously paid by DIRECTV to an outside programmer, creating an incentive to expand DIRECTV’s subscriptions through a lower retail price. These forces work through different customers and different margins. The relevant question is their joint effect on downstream consumers, not whether either force exists in isolation.[49] (III–IV.A, physical pp.2–3)

This distinction is important because the chapter reports that the government’s own simulation predicted DIRECTV prices **falling** by $0.26 per subscriber per month, while rival distributors’ prices rose by $0.22–$0.60, giving an overall average increase of approximately $0.27. It reports a $0.76 increase in Turner wholesale fees to rivals, or 16.2%, under the chapter’s stated base specification.[49] (IV.B, physical p.3) These are model predictions relative to a no-merger counterfactual, not observed post-merger changes or a forecast that every nominal bill would stop rising. A $0.27 average increase is approximately 0.193% of the chapter’s illustrative $140 bill, independently checked in `calculation-results.json`. Its small proportional size does not make it zero: the chapter also reports an aggregate government claim of roughly $24 million per month.[49]

The defence reports an alternative **joint scenario**, incorporating different assumptions and contract timing, that produces a $0.48 average retail reduction.[49] (IV.C, physical p.4) The 75-cent gap between these chapter scenarios establishes sensitivity within the model as described; it is not a confidence interval, an identified treatment effect, or evidence that every disputed input independently reverses the result. There is a separate unresolved source difference: the trial opinion’s p.120 note38 reports a 52-cent benefit from four changes described in testimony, whereas the chapter reports 48 cents and cites Carlton’s rebuttal report paragraph72. These should not be reconciled by assuming rounding or identical specifications.[46][49] See the targeted discrepancy note below. Nor should it be confused with later versions of the expert’s calculations: Shapiro’s 2021 account gives a $1.00 wholesale increase, 18.4%, citing his rebuttal report. Those figures and the chapter’s $0.76/16.2% must retain their source and specification labels rather than be silently harmonised.[41] (printed p.320/physical p.18)

The actual course bridge is to opportunity cost, marginal pricing, welfare and equilibrium: module M03 (§1.5–1.5.2), M05 (§2.2), M04/M07 (consumer surplus and transfers) and M21/M23 (strategic-variable choice). A licensing payment can be a private incremental cost for one firm without being a real resource cost for the integrated group. A redistribution between firms is not itself consumer welfare. And a cost change cannot be translated into a retail-price change without assumptions about downstream substitution and strategic response.

## 2. Why a threat can change a price without ever becoming an actual blackout

Under the bargaining account, disagreement is not an observed event that must occur after the merger. It is the continuation outcome used to assess what each party sacrifices by refusing a deal. Before integration, Turner loses licensing and advertising profits if a rival distributor ceases carrying its channels. After integration, some of the rival’s departing subscribers may buy DIRECTV. Recaptured downstream contribution offsets part of the loss. A higher disagreement payoff can therefore induce a higher agreed fee even when both parties ultimately settle and programming never goes dark.[49][41] (chapter IV.A; Shapiro printed pp.309–311/physical pp.7–9)

The defence should not argue that an expensive permanent blackout is inherently incredible and therefore all bargaining leverage disappears. Shapiro explicitly answers the “one-shot model in a repeated industry” objection: under the particular alternating-offer and recursive bargaining conditions he discusses, frequent renegotiation converges to the payoff from a Nash solution using discounted never-agree payoffs. The economically relevant action today can be refusing today’s offer and bargaining again tomorrow, not irrevocably abandoning trade forever.[41] (printed pp.310–311/physical pp.8–9) That is a substantive counterargument to a blanket dismissal of the mechanism. It does not independently establish that all its assumptions or its subscriber-loss calibration describe this industry.

Module M25 (§11.1–11.1.1, native T4179–4219; FULL printed p.117/physical p.121) teaches credible continuation actions and backward induction. That supplies a legitimate analogy: specify the actual choices available after disagreement rather than infer credibility from a verbal promise. It does **not** derive Nash bargaining, which is different from the module’s Nash equilibrium of mutual best responses. The defence becomes stronger when it identifies a concrete contractual right that changes the continuation branch, rather than denying the relevance of threat points.

### Derivation: preserve the chapter’s bargaining-weight convention

Let the agreed joint payoff be \(T\), with upstream and distributor disagreement payoffs \(t_u,t_i\). Let \(\alpha\) be the **upstream** share of transferable gains from agreement. For positive gains from trade, the generalised Nash solution is obtained from

\[
\max_{\pi_u+\pi_i=T}(\pi_u-t_u)^\alpha(\pi_i-t_i)^{1-\alpha}.
\]

Its first-order condition gives

\[
(1-\alpha)(\pi_u-t_u)=\alpha(\pi_i-t_i),\qquad
\pi_u=t_u+\alpha(T-t_u-t_i).
\]

This is an explanatory derivation of the convention printed in the chapter’s appendix, not a course formula.[49] (Appendix, physical p.8) If integration raises only \(t_u\) by \(h\), holding \(T,t_i,\alpha\) fixed, then

\[
\Delta\pi_u=h-\alpha h=(1-\alpha)h.
\]

An improved outside payoff both raises the upstream fallback directly and reduces the remaining cooperative surplus to split. That is why the incremental fee expression contains **\(1-\alpha\)**, despite \(\alpha\) being the upstream bargaining share. Calling that coefficient “Turner’s share” without declaring a different convention would reverse the comparative static. In this narrow experiment, more upstream bargaining weight means a higher baseline payoff but a smaller incremental transfer caused by the same improvement in its fallback. Changes in the total gains, the other side’s fallback or the weights themselves would require additional terms.

**Worked illustration—entirely invented payoffs, not an estimate.** Take \(T=600\), \(t_u=t_i=100\), and let integration improve the upstream fallback by 40. At \(\alpha=0.5\), each side initially gets 300; afterwards upstream gets 320 and the distributor 280. At \(\alpha=0.7\), upstream initially gets 380 and afterwards 392: the increment is 12, not 28. The independent script checks both allocations, their adding-up constraint and the formula \((1-\alpha)40\). The example explains the coefficient; it does not estimate either party’s bargaining strength.

## 3. The four inputs: define the objects before arguing over their values

The appendix reduces the incremental wholesale fee, holding its other terms fixed, to

\[
\Delta w_i=(1-\alpha)\underbrace{(p_d-c_d-w_d)}_{M_d}\bar L\gamma_{id}.
\]

Here \(M_d\) is the integrated distributor’s contribution per additional subscriber per month under the appendix’s cost convention; \(\bar L\) is the equivalent loss rate preserving the present discounted value of the rival’s lost subscribers; and \(\gamma_{id}\) is the fraction of departing subscribers moving to the integrated distributor.[49] (Appendix, physical pp.8–9) The units are dollars per rival subscriber per month. The formula makes clear that viewers must leave, some must move specifically to DIRECTV, and those marginal customers must be profitable for this recapture channel to be large.

### Departure is not diversion, and neither is a retail-price elasticity

The chapter’s 9.4% government departure input concerns loss of Turner content, a finite change in a bundle’s availability. **Targeted discrepancy check:** the trial opinion instead describes the low-end Turner input as 9% on p.121 and explicitly identifies 9.4% as a Suddenlink/Viacom estimate on p.129. These are preserved as different source objects; no assumption of rounding or identical specification is made.[46][49] The primary expert specification needed to reconcile them has not been recovered here. The illustrative sensitivity below deliberately uses the chapter-attributed 9.4% and labels it as such. It is not a dimensionless own-price elasticity estimated from a small retail-price change. Diversion answers a second question: conditional on leaving the rival, where does the viewer go? Departures to another distributor and departures to no traditional pay-TV subscription do not all generate DIRECTV contribution.[49] (IV.C and Appendix)

The chapter traces the 9.4% input principally to a Charter-commissioned survey. It reports objections concerning revisions to the Turner response and the treatment of a Viacom/Suddenlink blackout. Its competing 2.0–2.5% public-statement figure and 4.8% downturn-adjusted econometric figure are different evidence objects, not interchangeable measurements of one population and horizon.[49] (IV.C, physical pp.3–4) A survey can mismeasure hypothetical behaviour; a company statement to investors can also fail to identify causal excess churn. The sensible defence is to require the survey wording, time horizon, changes, comparison group and discounted-loss transformation to be justified—not to average the three numbers or declare the lowest one true.

Module M02/M06 distinguishes local own-price responses from firm-versus-industry demand. M19/M20 (§7.3–7.4) warns that switching after an availability shock is not automatically SSNIP substitution and that stated preferences require scrutiny. In this case a blackout experiment can be relevant **to the blackout loss object**, but transport from Viacom/Suddenlink to Turner still requires comparable content, customers, duration and contemporaneous conditions. The course’s causality and contemporaneous-control logic supports that test; it does not establish the chapter’s corrected estimate without the original estimation.

### A larger outside option weakens recapture only through the relevant substitution probabilities

The chapter contrasts an approximately 10% outside-good share with Carlton’s 20%, and later reports much greater cord-cutting. It also states that the government used share-proportional diversion.[49] (IV.C and V.B.1) A larger outside option can reduce DIRECTV recapture under that mapping, so this objection has a coherent economic direction. But a stock of households without MVPD service is not the conditional probability that a Turner-dependent departing customer chooses the outside option. Market shares are not a theorem about next-best alternatives. The defence needs either evidence on conditional switching or an explicit sensitivity analysis of the share-proportional assumption.

This distinction also prevents double counting. A lower overall subscriber-loss estimate may already reflect changes in what households do when deprived of channels. A separate change in diversion should be defined conditional on departure, not used to reduce the same loss twice. The two effects can both be valid, but their denominators and measurement need to be aligned.

### The margin is incremental and forward-looking, not an acquisition’s accounting return

The chapter criticises constant early-2016 DIRECTV margins and favours more recent, lower margins. It also acknowledges that the relevant financial data are not public.[49] (IV.C and V.B.1) The trial’s quoted $1,324 and $821 are **customer lifetime values used to construct the input**, not dollar margins per customer per month; converting them requires the appropriate retention, timing and discounting information, which is not reconstructed here.[46] (printed/physical p.142) The strongest economic point is about timing: a subscriber acquired at a future carriage renewal should be valued using an appropriate expected contribution at that horizon. Lower margins mechanically reduce recapture gains, all else equal. Falling aggregate profits or a later spinoff cannot by themselves recover that contribution: fixed costs, financing and acquisition valuations are not the extra cost of serving one more subscriber. That is the module’s M03 opportunity-cost distinction applied to a case parameter.

### Bargaining weight is not identified by calling a split “standard”

The chapter reports a 50–50 split and challenges the use of weighted-average-cost-of-capital ratios as support. It says Carlton did not offer a particular alternative weight; its endnote 19 reports that assigning Turner at least 71% of gains from trade would produce consumer benefits within the government model.[49] (IV.C and note19) This is a conditional sensitivity result, not an estimate that Turner’s true share was 71%. Equal division is transparent, but neither transparency nor a financing-cost ratio alone establishes the correct negotiated-surplus division. Conversely, the existence of some sign-reversing weight does not show that it is empirically plausible. Recovering the experts’ weight parameterisations remains a gap.

### Worked sensitivity—not a reconstruction of either expert’s simulation

The following uses the appendix’s functional form only. Apart from the two departure inputs echoed from the chapter, **all numerical assumptions are invented**: contribution $40, DIRECTV diversion 30%, upstream weight 0.50; then contribution $30, diversion 25%, and weight 0.71 in successive rows. The chosen changes are illustrative, not calibrated to reproduce $0.76, $0.27 or −$0.48.

| Illustrative scenario | Incremental wholesale fee, $/rival subscriber/month | Stylised average retail effect, $/subscriber/month |
|---|---:|---:|
| \(\alpha=.50,M=40,L=.094,\gamma=.30\) | 0.5640 | +0.10380 |
| Change departure only to .048 | 0.2880 | −0.02040 |
| Also lower contribution to 30 | 0.2160 | −0.05280 |
| Also lower diversion to .25 | 0.1800 | −0.06900 |
| Also raise upstream \(\alpha\) to .71 | 0.1044 | −0.10302 |

The retail column imposes a separate, deliberately reduced-form relation,

\[
\Delta\bar p=(1-s)\rho_r\Delta w-s\rho_d e,
\]

with invented integrated share \(s=.25\), rival share .75, both pass-throughs .60, and a $1 reduction \(e\) in the integrated firm’s effective incremental cost. It is not a solved differentiated-price equilibrium. It omits changing shares, cross-price feedback, heterogeneous bundles and feedback to bargaining. Its purpose is to show why a positive wholesale change can coexist with either sign of average retail effect, and why a jointly changed scenario is not an independently estimated confidence region. In this illustration, holding the baseline’s other inputs fixed, the retail sign switches at \(L=5.5556\%\). That threshold is **not** the actual merger’s break-even departure rate.

The script verifies the fee by a second accounting route: for an invented million-subscriber rival, compute lost subscribers, DIRECTV recapture and monthly contribution, then divide the negotiated increment by the rival’s initial subscriber base. This checks units rather than merely printing the same multiplication twice.

## 4. EDM: a real mechanism whose incremental magnitude still needs evidence

A lower effective marginal cost can produce a lower profit-maximising downstream price without any reduction in real resource use. This is the intuition behind EDM. It is also why the defence cannot treat every avoided internal payment as a dollar of consumer saving. The amount reaching consumers depends on demand and downstream competition, and some of the internalised upstream profit may be offset by lost licensing profits on rival platforms.[49][41] (chapter III–IV.A; Shapiro printed pp.321–325/physical pp.19–23)

**Worked teaching example—supplementary, not AT&T data.** Suppose demand is \(Q=100-p\), upstream resource cost is 20 per unit, and downstream resource cost is zero. With a linear wholesale price \(w\), the separate downstream monopolist chooses \(p=(100+w)/2\). The upstream firm chooses \(w=60\), leading to \(p=80,Q=20\). Upstream profit is 800, downstream profit 400 and consumer surplus 200. An integrated monopolist instead maximises \((p-20)(100-p)\), giving \(p=60,Q=40\), joint profit 1,600 and consumer surplus 800. Total surplus rises from 1,400 to 2,400 in this restrictive example. The script checks first-order conditions and independently searches a half-dollar grid for the upstream and integrated optima.

This example demonstrates a possible mechanism, not a general vertical-merger welfare theorem. Crucially, the same toy consumer outcome can be achieved **without integration** by setting the contractual variable fee to 20 and charging a fixed fee of 1,000. Downstream then chooses 60 and earns 600 after the fee; upstream receives 1,000. The parties’ combined profit is again 1,600. This is an appropriate bridge to the module’s M09 two-part-tariff result (§3.3.1, FULL printed p.35/physical p.39), while respecting its restrictions. A fixed fee, minimum guarantee and per-subscriber charge are not interchangeable in all real contracting environments.

Shapiro agrees that merger-specificity must be assessed separately from the incentive logic. Slade likewise distinguishes EDM from production efficiency and discusses evidence that contracts can sometimes accomplish it.[41][40] (Shapiro printed pp.322–323/physical pp.20–21; Slade physical pp.7–8) Hovenkamp and Sukhatme add an important adverse qualification: restrictive MFNs may obstruct low-variable/high-fixed-fee arrangements, but if a party’s own removable MFN commitment creates the distortion, merger-specificity is not established merely by observing double marginalisation. They expressly say confidential contracts prevent them identifying which particular MFNs bind the parties in an individual merger.[53] (physical pp.3, 5–7)

The correct defence therefore has two layers. In this case, the assigned chapter says EDM’s existence was not disputed, only its magnitude. More generally, it must not claim that every vertical merger yields fully realised, merger-specific EDM or that all prospective cost reductions reach households.[49] (IV.A) The appellate opinion makes the distinction concrete: it corrects a description of $352 million as consumer cost savings, stating those were savings to AT&T, not consumers.[7] (printed/physical pp.33–34)

## 5. Arbitration: the strongest transaction-specific objection

The defendants’ 2017 answer describes seven-year licensing protections: a distributor can invoke final-offer, “baseball-style” arbitration at an impasse, Turner cannot go dark during the proceeding, and the arbitrator chooses the offer best representing fair market value, subject to judicial review under the Federal Arbitration Act.[54] (physical/printed p.5, paragraph8) This is a **primary pleading describing the proposal**, not the full executed offer or a judicial finding that each claimed feature is effective. The appellate opinion independently describes irrevocable offers and continued carriage, and attaches significance to the commitment.[7] (printed/physical pp.11,17,22–23)

Economically, the right can change what happens when a rival rejects Turner’s proposed terms. If continued carriage and access to binding determination replace immediate content loss, the rival need not accept a fee merely to avoid the modelled blackout. The merged firm’s incremental DIRECTV recapture from that branch may be much smaller or absent. A model that quantifies an unremedied blackout fallback cannot automatically quantify the modified transaction.

This is not just the defence chapter’s account. Shapiro expressly says his analysis concerned the original proposal, not the modified transaction; quotes his testimony that neither existing contracts nor arbitration were included; and acknowledges that the government never adequately explained why the Comcast arbitration remedy was unacceptable here.[41] (printed pp.334–335/physical pp.32–33) This concession is especially probative because it comes from the opposing expert. It narrows the applicability of the numerical prediction. It does not amount to his endorsing the merger or proving the mechanism works perfectly.

A credible examination must also answer the government’s specific objections. Its posttrial brief questioned enforceability and consideration, disputed whether the unilateral offers could be withdrawn under applicable law, and argued that nationwide increases could leave no clean benchmark for “fair market value”; it also worried about inappropriate benchmarks for virtual distributors’ skinny bundles.[52] (printed pp.22 and25/physical pp.23 and26, notes17 and21) These were **litigation arguments**, not findings to substitute for the appellate treatment of irrevocability. Nevertheless, they identify economic design tests: costs and delays of invoking the remedy, appropriate comparable contracts, treatment of bundles and quality, scope, interim conditions and duration. The full agreement has not been recovered here, so its eligibility details, deadlines, costs and complete enforcement machinery remain unverified.

Final-offer selection can encourage moderate bids because an extreme proposal may lose entirely. It does not logically require an arbitrator to select the competitive pre-merger counterfactual. A final-offer process using benchmarks already influenced by integration can produce a different level from one using unaffected comparators. Private enforceability can change incentives, but pursuing a right is not necessarily costless. And a seven-year term is not perpetual separation of upstream and downstream ownership. The defence’s strongest claim is that the commitment substantially changes the specified leverage mechanism and therefore must be analysed; “arbitration eliminates every possible harm forever” exceeds the inspected record.

The module connection is commitment and credibility (M25), not a taught final-offer-arbitration theorem. Whether one labels the arrangement structural or behavioural is secondary to the actual feasible actions and payoffs it changes. The chapter’s argument for calling it structural is its authors’ classification, not a settled taxonomy.[49] (VI, physical p.8)

## 6. Dynamic, multilateral and equilibrium objections: important but not sign results

The defence is right to ask whether linked bargains and retail responses change a simplified calculation. An MFN can make a concession to one distributor trigger concessions elsewhere; retail discounts during a blackout can retain viewers but sacrifice margin; changing equilibrium retail prices changes subscriber counts and bargaining gains. The relevant calculations must be mutually consistent rather than a sequence of unrelated substitutions.[49][41] (chapter IV.D; Shapiro printed p.329/physical p.27)

Shapiro acknowledges that computing raising-rivals’-costs and EDM at pre-merger rather than equilibrium prices was “not fully correct,” while reproducing Rogerson’s warning that the direction of the correction is difficult to determine.[41] The defensible inference is uncertainty about robustness, not that solving the full feedback necessarily lowers harm. Similarly, repeated interaction can restrain opportunism through future losses or sustain high prices through cooperation. Module M27–M29 supplies the discipline of specifying continuation payoffs, monitoring and deviation incentives. “Repeated and multilateral” is not an algebraic refutation by itself.

The 27-scholar brief is particularly useful here. Despite being formally **in support of neither party**, it criticises the district court’s treatment of Nash bargaining and corporate-wide profit maximisation, and expressly takes no position on the appeal’s ultimate outcome because its authors had not reviewed the full trial record.[47] (physical pp.9–13, printed pp.1–5) It is neither a defence brief nor an independent causal estimate. Its objection prevents an easy but inconsistent defence: one cannot assume complete cross-division internalisation to claim all EDM benefits while assuming no cross-division response when considering incentives to disadvantage rival distributors. Real organisational imperfections can be modelled, but the assumption must be applied coherently to both channels.

## 7. Defensible conclusion

The strongest case for the defendants is cumulative and qualified. The chapter’s reported harm is sensitive to disputed departure, diversion, margin and bargaining assumptions; long-term contracts alter timing; and the no-blackout commitment changes the continuation outcome underlying the original quantification.[49][41] Those points seriously weaken a claim that the base simulated average increase should be treated as a robust prediction of the implemented transaction. They do not prove that the alternative $0.48 reduction was the true causal effect.

The weaker defences should be abandoned: absence of an actual blackout does not refute a threat-point model; a generic claim that negotiations repeat does not defeat a specified recursive bargaining argument; and corporate financial failure does not identify consumer welfare. The evidence is most persuasive when the claim remains narrow: **the original quantified harm required more reliable inputs and a model of the transaction’s actual contractual protections; the inspected evidence does not establish either that every vertical-harm theory failed or that every household benefited.** The retrospective chapter tests how much additional weight the post-merger evidence can bear.

## Sources and verification

Source identities/URLs are generated from the separate worker ledger in [sources-reference.md](06-evidence-register.md); exact supporting excerpts, physical and printed locators, and status are in [evidence.json](economics/evidence.json). Original illustrative calculations and genuine execution output are [verify_calculations.py](economics/verify_calculations.py) and [calculation-results.json](economics/calculation-results.json). A numerical illustration is not empirical corroboration of a cited claim.


### Source-version cross-check

The [targeted original-report supplement](08-primary-report-checks.md) checks the base predictions, explicit recognition of contract-renewal timing, and the original report’s Turner/Viacom loss-rate distinction. Read it alongside these attributed chapter and later-expert accounts.[55]

## Sources

[7] https://media.cadc.uscourts.gov/opinions/docs/2019/02/18-5214.pdf — United States Court of Appeals FOR THE DISTRICT OF COLUMBIA CIRCUIT
[40] https://economics.ubc.ca/wp-content/uploads/sites/38/2020/09/VerticalMergers_2020.pdf — Running head: Vertical Mergers: Evidence and Evaluation Vertical Mergers:
[41] https://faculty.haas.berkeley.edu/shapiro/verticalmergers.pdf — Shapiro (2021) Vertical Mergers and Input Foreclosure
[46] https://www.uschamber.com/assets/documents/Memorandum20Opinion20-20United20States20v.20AT26T20Inc.2028USDC20-20District20of20Columbia29.pdf — district-opinion
[47] https://www.uschamber.com/assets/documents/Antitrust20Scholars20Amicus20Brief20-20United20States20v.20AT26T20Inc.2028D.C.20Circuit29.pdf — scholars-amicus
[49] file:///home/siheon/projects/OneDrive/Microeconomics%202/source/project/Micro%202%20Group%20Project%20-%20Chapter%205.md — Assigned Chapter 5, Carlton, Giozov, Israel and Shampine
[52] https://www.justice.gov/atr/case-document/file/1061076/dl — United States post-trial brief, May 8 2018, Document 126
[53] https://www.competitionpolicyinternational.com/wp-content/uploads/2018/08/CPI-Hovenkamp-Sukhatme.pdf — Erik Hovenkamp and Neel U. Sukhatme (2018), Vertical Mergers and the MFN Thicket in Television
[54] https://business.cch.com/ald/ATTanswer11292017.pdf — Defendants Answer, November 28 2017
[55] https://www.justice.gov/atr/case-document/file/1081336/dl — Carl Shapiro, public redacted expert report, 192 physical PDF pages

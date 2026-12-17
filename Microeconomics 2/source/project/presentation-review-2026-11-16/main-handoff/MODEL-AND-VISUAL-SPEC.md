# Model and visual specifications — Main-based contract

> Current Main-based edition. Authority: the delivered Main - Reconciled.pptx and its read-back, not the earlier 15-slide proposal. 20 visible slides, 39 hidden backups, 59 total. Planned 14:15 including handovers; not measured rehearsal.

## 1. Authority and units

These are specifications for understanding and maintaining the delivered deck, not a demand to rebuild it. All numerical games are teaching illustrations, not AT&T empirical profits or calibrated price forecasts. The deck retains Main's native editable diagrams and tables; the original Figure 2 is an image because underlying observations were not recovered. Read [the reconstruction](SLIDE-RECONSTRUCTION.md) for the actual current geometry and copy, with images of every slide.

## 2. One sequential offer game, four continuations

Editable diagram assets: [pre-merger](assets/tree-pre-merger.svg), [unprotected](assets/tree-unprotected.svg), [lower recapture](assets/tree-lower-recapture.svg), [arbitration](assets/tree-arbitration.svg). The HTML edition also displays all four diagrams inline.

The rival distributor chooses Low or High; the Turner-side owner observes that choice and accepts or rejects. Payoff order is always (Turner-side owner, rival), although the rival moves first. Before integration the first objective is Turner's relevant profit; afterwards it includes the merged owner's net recapture contribution. DIRECTV is inside that objective, not a third strategic player. The net continuation must account for relevant lost licensing/advertising and incremental distribution profit, not gross recaptured revenue.

Accepted Low is (10,90); accepted High is (30,70). These accepted allocations stay fixed. The only regime change is what follows rejection:

| Regime / slide | Rejection | Turner after Low / High | Selected result |
|---|---|---|---|
| Pre-merger / M04 | (0,0) | Accept / Accept | Low,AA → (10,90) |
| Integrated, unprotected / M05 | (20,0) | Reject / Accept | High,RA → (30,70) |
| Weaker recapture / M09 | (5,0) | Accept / Accept | Low,AA → (10,90) |
| Assumed costless arbitration / M12 | (10,90) | Indifferent / Accept | Low,AA selected by accepting ties; Low,RA also SPE without selection |

AA means Accept after Low and Accept after High; AR means Accept then Reject; RA means Reject then Accept; RR means Reject both. Backward induction requires optimal replies at both observed-offer nodes, not just the node reached. Then the rival compares its own payoff from each offer under that complete response plan. In M05, a rejected Low gives the rival zero while accepted High gives 70. The blackout need never occur on the equilibrium path.

The arbitration example has a real indifference: accepting Low gives Turner 10, and rejecting into arbitration gives 10. If we select acceptance on a tie, Low,AA is the selected SPE. Without the selection, Low,RA is also SPE. It leads to arbitration, not negotiated acceptance, though both outcomes pay (10,90) in this intentionally costless example. Do not call the equilibrium uniquely strict, or say the right works off-path in every equilibrium.

## 3. Complete contingent-strategy normal forms

Every cell has the same Turner-first order. The following tables and equilibrium sets are freshly recomputed in [model-checks.json](support/model-checks.json). Normal-form Nash equilibrium can rely on an irrational off-path response; subgame perfection rules that out. The arbitration indifference is retained, not patched away.

### Pre Merger

| Rival offer / Turner plan | AA | AR | RA | RR |
|---|---|---|---|---|
| Low | (10, 90) | (10, 90) | (0, 0) | (0, 0) |
| High | (30, 70) | (0, 0) | (30, 70) | (0, 0) |

Pure Nash profiles: Low,AA; Low,AR; High,RA. Pure subgame-perfect profiles: Low,AA.

### Unprotected

| Rival offer / Turner plan | AA | AR | RA | RR |
|---|---|---|---|---|
| Low | (10, 90) | (10, 90) | (20, 0) | (20, 0) |
| High | (30, 70) | (20, 0) | (30, 70) | (20, 0) |

Pure Nash profiles: Low,RR; High,RA. Pure subgame-perfect profiles: High,RA.

### Lower Recapture

| Rival offer / Turner plan | AA | AR | RA | RR |
|---|---|---|---|---|
| Low | (10, 90) | (10, 90) | (5, 0) | (5, 0) |
| High | (30, 70) | (5, 0) | (30, 70) | (5, 0) |

Pure Nash profiles: Low,AA; Low,AR; High,RA. Pure subgame-perfect profiles: Low,AA.

### Arbitration

| Rival offer / Turner plan | AA | AR | RA | RR |
|---|---|---|---|---|
| Low | (10, 90) | (10, 90) | (10, 90) | (10, 90) |
| High | (30, 70) | (10, 90) | (30, 70) | (10, 90) |

Pure Nash profiles: Low,AA; Low,AR; Low,RA; Low,RR. Pure subgame-perfect profiles: Low,AA; Low,RA.

## 4. Thresholds, richer offers and arbitration costs

With blackout payoff (a,0), a < 10 implies strict acceptance of both offers and Low. For 10 < a < 30, Turner rejects Low and accepts High, so the rival chooses High. For a > 30, Turner rejects both. At a = 10 or a = 30, explicitly solve the ties. These are thresholds of this finite classroom menu, not estimated Turner values.

For general arbitration continuation (a,b), Turner compares a with 10 and 30; the rival's fallback b matters if rejection is anticipated. If a is strictly below 10, both available offers are accepted and Low is optimal because 90 exceeds 70. At a = 10, rejection of Low is also optimal; whether the rival still chooses Low depends on comparing b with 70. Our assumed b = 90 produces the second SPE. Award changes, costs and delay can alter these comparisons. If costs lower Turner's continuation below 10, Low becomes strictly acceptable, but that does not prove a costlier process improves welfare.

An unrestricted offer menu generally gives different allocations: a rival able to offer any split of 100 would try to leave Turner at its participation threshold, subject to tie handling. It does not voluntarily select our Low allocation merely because it exists. Neither this restricted ultimatum game nor final-offer arbitration implies equal bargaining weights.

## 5. Nash bargaining is a different model

A weighted Nash bargain allocates gains above disagreement. With agreement total S, fallbacks d_T and d_R, and upstream weight alpha, the supplier receives d_T + alpha(S − d_T − d_R), provided the feasible surplus is positive and the standard transferable-payoff assumptions apply. The rival receives the remainder. This is not a backward-induction result for the two-offer tree.

For a separate equal-weight example S = 100, zero fallbacks give (50,50), and a supplier fallback 20 with rival fallback zero gives (60,40). Those numbers are supplementary Nash-bargaining arithmetic, not active tree allocations. The active tree with the same fallback selects (30,70), not (60,40). Label the protocol; never infer a measured Turner bargaining weight from either toy.

## 6. Retail competition — two separate Main slides, M06 and M07

Players A and B simultaneously select prices from {8,10}. Payoff order is (A retail profit,B retail profit). Demand is q_A = 13 − p_A + 0.25p_B, and symmetrically for B. Profit is (price − own marginal cost) × own quantity. A's cost remains 2; only B's cost changes from 2 to 4. These are invented units, unrelated to the offer-game profit points.

Before the cost increase:

| A price / B price | B = 8 | B = 10 |
|---|---|---|
| A = 8 | (42,42), equilibrium | (45,40) |
| A = 10 | (40,45) | (44,44) |

After only B's cost increases:

| A price / B price | B = 8 | B = 10 |
|---|---|---|
| A = 8 | (42,28) | (45,30), equilibrium |
| A = 10 | (40,30) | (44,33) |

A prefers 8 against either B price in both games. Initially B also prefers 8. Afterwards B prefers 10 because 30 > 28 against A = 8 and 33 > 30 against A = 10. The pure Nash equilibrium changes from (8,8) to (8,10). Check unilateral deviations holding the other player's price fixed; do not move along a diagonal as though both deviate together. Lower wholesale pressure need not reverse exactly this arbitrary cost change; no actual arbitration pass-through estimate is supplied.

## 7. Double marginalisation — M02

Demand Q = K / p³ has absolute elasticity 3. Interior monopoly pricing with constant marginal cost c yields p = [3/(3−1)]c = 1.5c. In the successive-monopoly example, real upstream cost 4 leads to wholesale fee 6, then downstream retail price 9. The upstream wholesale optimum also uses elasticity 3 because the downstream's optimal price is proportional to w; derived demand remains proportional to w raised to minus three. Joint profit maximisation sets retail price 6 from resource cost 4. Real production cost does not vanish.

Assumptions: constant-elasticity demand; successive monopolies; constant upstream marginal resource cost; no additional downstream marginal cost; linear per-unit wholesale pricing; no offsetting strategic response in this isolated calculation. A suitable fixed transfer plus variable charge at marginal resource cost can remove the marginal distortion without integration in this restrictive setting. Participation, information, heterogeneous buyers and linked clauses can prevent direct application. That is the merger-specificity question, not proof that real contracts already solved it. The numerical 9→6 saving is not an estimated AT&T consumer benefit.

## 8. Fee expression and source-specific forecasts — M08, M10, M13–M14

Δw_i = (1 − α) m L̄ d_i.

| Object | Meaning | Definition / units warning |
|---|---|---|
| Δw_i | Merger-induced wholesale increment | Dollars per rival subscriber per month in the source; not the whole carriage fee or retail bill |
| α | Upstream bargaining weight | Its complement enters this increment; not measured 70%, DIRECTV share or a tree profit share |
| m | DIRECTV incremental contribution | Monetary/time horizon must match the appendix; trial $1,324/$821 are lifetime values, not monthly m |
| L̄ | Discounted-equivalent departure loss | Preserve the chapter's construction and denominator; do not insert generic churn or an unmatched outage rate |
| d_i | DIRECTV fraction among relevant departures | Conditional diversion, not an aggregate outside-pay-TV household share |

A lower m, L̄ or d reduces this channel holding other terms fixed. Changing α changes bargaining transmission, not physical switching. A higher upstream weight can raise its baseline allocation yet lower the incremental effect of a fallback improvement in this convention. The empirical disputes concern input validity, not just arithmetic. The original report distinguishes adjusted Turner 9% from Suddenlink/Viacom 9.4%; defence 4.8% is a corrected benchmark, not observed post-merger Turner switching. The 71% threshold is conditional, not an estimated 70/30 split. Outside-option 10%/20% assumptions are not d or observed blackout-leaver shares.

Original report: +$0.76 per rival subscriber per month is wholesale; +$0.27 per subscriber per month is average retail relative to no merger. Main also displays rival retail pressure +$0.22 to +$0.60 and DIRECTV retail −$0.26; keep affected groups distinct. Chapter defence −$0.48 and trial testimony −$0.52 are separate reported retail specifications. They are neither observed savings nor estimates of the arbitration effect. EDM was already included in the net forecast; do not subtract it again. $352 million was AT&T's saving, not automatic consumer savings.

The retained sources do not supply a complete independent worksheet reproducing the joint defence scenario. Rejection values 20 and 5 are not calibrated from these dollar forecasts. Relevant contracts, MFNs, retail-price/subscriber feedback and horizon can change the bargain; a richer model has no preordained favourable sign. The original report explicitly recognised staggered renewals in note 223. Critique quantitative implementation rather than claiming it ignored contracts altogether.

## 9. Actual arbitration versus the collapsed continuation — M11–M12

Draw the process before substituting a payoff: negotiation → eligible invocation → continued carriage and separate final proposals → binding choice of one proposal, with payment true-up under the court summary. Baseball-style final-offer arbitration selects one submitted offer; it does not average them or split profits. The initial Low/High classroom choices are not the two parties' final proposals inside arbitration.

The historical irrevocable offer covered Turner programming and about a thousand distributors for seven years, not HBO or perpetual protection. DOJ did not accept an agreed remedy; the contractual offer nonetheless stood. The full operative contract, implementation and current successor rights were not recovered. A historical seven-year description alone establishes neither a universal precise expiry date nor later harm.

Tests: accessible and binding invocation; costs/delay that do not hollow out the right; a meaningful benchmark; coverage of relevant content/non-price terms and renewals; credible continued carriage. These are questions and failure conditions, not findings that defects occurred. A credible right can affect settlements without a hearing, just as a credible withdrawal threat can affect fees without a blackout.

## 10. Visual maintenance and readable assets

Keep Main's 16:9 canvas, blue/teal economic diagrams and native editable objects. Use the same tree geometry in M04, M05, M09 and M12: rival root, Low/High branches, separate observed-offer Turner nodes, Accept/Reject leaves. No information set joins the response nodes. Mark best responses at both nodes and separately outline the selected offer/path. Put payoff order and illustrative-unit labels next to the numbers; arbitration must visibly disclose the tie.

The HTML edition supplies supplemental editable SVGs, not replacements for the PowerPoint shapes:

- [Pre-merger tree](assets/tree-pre-merger.svg)
- [Unprotected tree](assets/tree-unprotected.svg)
- [Lower-recapture tree](assets/tree-lower-recapture.svg)
- [Arbitration tree](assets/tree-arbitration.svg)

Retail matrices retain separate slides and (A,B) order. The markup chain keeps resource cost visible. Source chart captions must remain outside the figure rather than obscuring axes. Do not reconstruct numerical data by eye.

![Original chapter Figure 2](assets/chapter-figure-2.png)

M15 uses Affiliate Revenue Index (2014=100), years 2014–2020, Turner and other basic cable (excluding NBCU). Turner rises through 2019 then falls in 2020. It is not a household bill, a constant-quality fee for every contract or a causal treatment coefficient. The vertical boundary does not supply a precise closing-date observation. Preserve source, axes, markers, years and aspect ratio; do not append unlike WBD revenues or streaming list prices.

M16 compares four continuations and their selected allocations. Accepted totals are 100 by construction; real consumer welfare also involves retail quantities/prices, quality, costs and the no-merger counterfactual. M17 reports litigation, not a welfare theorem. M18–M19 retain usable protection, duration, efficiency and pass-through as substantive conditions rather than fine print.

## 11. Maintenance checks and limits

### Layout contract and actual object geometry

The delivered slide canvas is 13.333 × 7.5 inches (16:9). Preserve Main's white background, dark blue text, teal mechanism emphasis and repeated native diagram positions. Use actual slide images as the appearance reference, not the earlier proposed generic layout. The [complete shape-geometry read-back](support/deck-readback.json) records each shape's name, kind, left/top coordinates, width and height in inches, text or table payload where relevant, and the slide's physical position and hidden flag. This is a reproducible maintenance specification rather than guessed replacement coordinates.

For the companion SVGs the viewBox is 1080 × 530: root at (540,110); Turner nodes at (255,215) and (825,215); payoff-box centres x = 140,370,710,940 at y = 384. Change only rejection labels and optimal branches across regimes. There is no information set joining the observed-offer response nodes. Labels distinguish best responses at both nodes from the chosen initial offer. The arbitration caption makes the tie and second SPE explicit. These SVG coordinates are a browser companion, not a claim that the original PowerPoint uses that pixel grid.

After any future model edit, recompute both normal forms and subgame-perfect profiles, including ties; update every tree, matrix, summary, script and companion. Read back actual notes and hidden flags, render every affected slide, and test source-image legibility. Model arithmetic, prior LibreOffice inspection and the HTML browser checks are different scopes. None replaces team approval, no-notes rehearsal or testing on the presentation machine.

Source routes: [evidence and verification](EVIDENCE-AND-VERIFICATION.md), [full theory](THEORY-EXPLAINED.md), [lecture connections](LECTURE-CONNECTIONS.md), and the retained [primary-report checks](../../research-at-t-time-warner/08-primary-report-checks.md).

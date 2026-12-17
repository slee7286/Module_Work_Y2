# Model and visual specification for the later PowerPoint edit

Companion to [EDITING-BRIEF.md](EDITING-BRIEF.md). All numerical games below are **teaching illustrations**, not AT&T profit estimates, prices, empirical bargaining weights or a replication of either expert’s simulation.

The examples were executed in [check_models.py](support/check_models.py); actual output is [model-checks.json](support/model-checks.json). Do not change the values in one visual without regenerating the corresponding trees, matrices, explanations and checks.

## 1. One offer game, four different continuation outcomes

### Players, timing and payoff scope

- **First mover:** rival distributor, choosing a low or a high wholesale carriage-fee offer.
- **Responder:** Turner-side decision-maker, accepting or rejecting the observed offer.
- **Payoff order:** `(Turner-side owner, rival distributor)`—even when the rival chooses the matrix rows.
- Before the merger, the first payoff is Turner’s relevant payoff. After the merger, it represents the integrated owner’s relevant payoff, including DIRECTV recapture. Treat all values as a consistent normalised illustration; do not claim a measured comparison of entire corporate earnings across ownership regimes.
- DIRECTV is internal to the post-merger first player’s objective, not a third decision node.
- The arbitrator is summarised by an assumed continuation value in the arbitration version. The two-player tree does not solve strategic final offers, invocation, selection or enforcement.

The accepted allocations are fixed in all versions:

| Initial offer | If accepted: Turner-side | If accepted: rival |
|---|---:|---:|
| Low | 50 | 50 |
| High | 60 | 40 |

Only the consequence of failure changes:

| Version | Payoff after either rejection | Turner after Low | Turner after High | Rival’s best offer | Selected outcome |
|---|---|---|---|---|---|
| Pre-merger | (0, 0), blackout | Accept: 50 > 0 | Accept: 60 > 0 | Low: 50 > 40 | (50, 50) |
| Integrated, unprotected | (55, 0), blackout | Reject: 55 > 50 | Accept: 60 > 55 | High: 40 > 0 | (60, 40) |
| Integrated, with assumed arbitration | (45, 45), continuation after costs/delay | Accept: 50 > 45 | Accept: 60 > 45 | Low: 50 > 40 | (50, 50) |
| Integrated, lower recapture, no arbitration | (45, 0), smaller blackout payoff | Accept: 50 > 45 | Accept: 60 > 45 | Low: 50 > 40 | (50, 50) |

These results are unique **pure-strategy subgame-perfect equilibria** under the specified strict payoff comparisons. Do not call them the only Nash equilibria of the normal form; see §2.

### Drawing specification

Use identical coordinates, node positions and accepted allocations on the four versions. The root is “Rival offers.” Draw Low left and High right. Each leads to a separate “Turner” node with Accept/Reject branches. There is no information set joining the two Turner nodes: the offer is observed.

In the pre-merger visual, teach the reading order. In later versions, show only the changed rejection leaves and the changed best responses. Mark the optimal action at **both** response nodes, not just the realised path. Use an additional outline for the equilibrium outcome so an off-path best response is not confused with actual play.

Required label: “Illustrative profit units; order = Turner-side, rival.” The 55 represents a **net continuation payoff**, not gross recaptured revenue before lost licensing and advertising income. Zero is a teaching normalisation, not a court estimate of literal blackout profit.

### What the example does and does not establish

It establishes that changing a continuation payoff can change the accepted offer without the continuation being reached. The post-merger threat and the arbitration option both work off-path in their selected equilibria.

It does not establish:

- the actual scale of recapture or an empirically estimated award;
- an exact link from 55 or 45 to the chapter’s wholesale or retail forecasts;
- that every fall in recapture changes the offer—the discrete game changes only when the fallback crosses a relevant threshold;
- that arbitration necessarily returns the pre-merger price;
- that accepted firm-payoff changes equal consumer-welfare changes.

### Sensitivity and the continuous-offer warning

With rejection payoff `(a, 0)` and the two accepted allocations above:

- `a < 50`: Turner strictly accepts either offer, and the rival chooses Low.
- `50 < a < 60`: Turner rejects Low and accepts High, and the rival chooses High.
- `a > 60`: Turner rejects both offers; both initial offers lead to the same fallback.
- At `a = 50` or `a = 60`, specify a tie rule; the strict examples deliberately avoid this.

For arbitration continuation `(a, b)`, **a < 50** is enough for strict acceptance of both available offers in this particular proposer-responder game, after which the rival chooses Low. Do not import the condition `40 < b < 50` from Ethan’s older **Turner-proposes** game: that is a different protocol. Here the rival’s fallback b helps explain the institutional protection but is not the pivotal comparison at a Turner acceptance node when both offers are accepted.

The exact 50/50 outcome depends on the available offers. If the rival can propose any division of 100 and the continuation is fixed at `(45,45)`, it would generally offer Turner just enough to beat 45, rather than voluntarily offer 50. With a pre-merger zero fallback, an unrestricted proposer would likewise offer close to zero, not necessarily 50. More offer choices therefore change the benchmark allocation as well as the post-merger result.

Use this caveat to delimit the teaching model—not to claim that real carriage bargaining is an unrestricted ultimatum game. To obtain an equal division in a richer model requires additional bargaining/benchmark assumptions; final-offer arbitration alone supplies none.

### Producer-payoff accounting

On the selected agreement paths, the totals are 100, 100 and 100. That is held fixed by construction. The assumed arbitration fallback sums to 90, but it is not reached in the selected equilibrium. Thus there is no contradiction between an off-path arbitration cost and unchanged realised producer-payoff total **in this illustration**.

Do not say arbitration is actually costless, preserves actual industry profit, or increases welfare merely because the distribution returns to equal. The retail model, quantities, quality and real costs are separate.

## 2. Full normal forms: optional backup, not another main-slide requirement

A Turner strategy specifies its reply to Low, then its reply to High. `AA` accepts both; `AR` accepts Low and rejects High; `RA` rejects Low and accepts High; `RR` rejects both. Each cell keeps the same payoff order, Turner-side first.

### Pre-merger

| Rival offer / Turner plan | AA | AR | RA | RR |
|---|---|---|---|---|
| Low | (50,50) | (50,50) | (0,0) | (0,0) |
| High | (60,40) | (0,0) | (60,40) | (0,0) |

Pure Nash equilibria: `(Low,AA)`, `(Low,AR)`, `(High,RA)`. Only `(Low,AA)` is subgame-perfect. The other profiles rely on a non-optimal response after the offer that is not made.

### Integrated, unprotected

| Rival offer / Turner plan | AA | AR | RA | RR |
|---|---|---|---|---|
| Low | (50,50) | (50,50) | (55,0) | (55,0) |
| High | (60,40) | (55,0) | (60,40) | (55,0) |

Pure Nash equilibria: `(Low,RR)` and `(High,RA)`. Only `(High,RA)` is subgame-perfect. `RR` would reject High for 55 even though accepting gives 60.

### Integrated, with assumed arbitration

| Rival offer / Turner plan | AA | AR | RA | RR |
|---|---|---|---|---|
| Low | (50,50) | (50,50) | (45,45) | (45,45) |
| High | (60,40) | (45,45) | (60,40) | (45,45) |

Pure Nash equilibria: `(Low,AA)` and `(Low,AR)`. Only `(Low,AA)` is subgame-perfect. The off-path instruction to reject High in AR is not optimal.

### Integrated, lower recapture without arbitration

| Rival offer / Turner plan | AA | AR | RA | RR |
|---|---|---|---|---|
| Low | (50,50) | (50,50) | (45,0) | (45,0) |
| High | (60,40) | (45,0) | (60,40) | (45,0) |

Pure Nash equilibria: `(Low,AA)`, `(Low,AR)`, `(High,RA)`. Only `(Low,AA)` is subgame-perfect.

The four changed rejection cells are Low–RA, Low–RR, High–AR and High–RR. Update all four if a matrix is used. A table with only “Low/High” against “Accept/Reject” does not list complete contingent strategies and should not be labelled the full normal form.

## 3. Nash bargaining: a separate optional outcome inset

The main talk needs one sentence, not a derivation: **“The bargain shares gains above what each party can obtain without agreement.”** Under the chapter’s convention alpha is Turner’s weight.[49] Appendix.

If a numeric Nash split is wanted, use this **separate** invented example:

| Item | Before | Improved supplier fallback |
|---|---:|---:|
| Total agreement payoff | 100 | 100 |
| Supplier fallback | 0 | 20 |
| Rival fallback | 0 | 0 |
| Equal-weight Nash allocation | (50,50) | (60,40) |

Show two stacked bars plus the fallback labels. Equal weights divide the residual gains equally; they do not require equal **total** profits once fallbacks differ. Do not put bargaining-product algebra on the main slide.

**Critical distinction:** the post-merger fallback here is **20**, not the tree’s 55. The same final 60/40 pair arises under different protocols and different illustrative inputs. It would be wrong to claim the tree’s fallback of 55 generates 60/40 under equal-weight Nash bargaining. Omit this numeric inset if the coincident allocations risk confusing the audience; a verbal split explanation is preferable to a second unlabelled game.

The verified calculation is in `nash_bargaining_separate_example` in the model-check output. This is not evidence that Turner’s true bargaining weight was one half or that arbitration should split actual profits evenly.

## 4. Retail-price matrix: retain Jack’s checked example

This is a **different game**. Distributor A and distributor B simultaneously choose retail prices from `{8,10}`. Payoff order is `(A retail profit, B retail profit)`, not `(Turner, rival)`.

For reproducibility, Jack’s demand and profits are:

- q_A = 13 − p_A + 0.25 p_B; q_B = 13 − p_B + 0.25 p_A.
- Profit = (own price − own marginal cost) × own quantity.
- A’s cost is 2 in both panels. B’s cost rises from 2 to 4.

These are invented units. The actual DOJ analysis is not this finite matrix. No wholesale dollar-to-retail dollar conversion is being estimated.

### Before the input-cost increase: costs (2,2)

| A price / B price | B = 8 | B = 10 |
|---|---|---|
| A = 8 | **(42,42), Nash equilibrium** | (45,40) |
| A = 10 | (40,45) | (44,44) |

A prefers price 8 against either B price. B also prefers 8 against either A price. Unique pure equilibrium: prices `(8,8)`.

### After B’s input cost rises: costs (2,4)

| A price / B price | B = 8 | B = 10 |
|---|---|---|
| A = 8 | (42,28) | **(45,30), Nash equilibrium** |
| A = 10 | (40,30) | (44,33) |

B now prefers 10: 30 > 28 if A chooses 8, and 33 > 30 if A chooses 10. A still prefers 8. Unique pure equilibrium: prices `(8,10)`.

### Drawing and delivery

Use the same cell positions, price labels and payoff order. Underline each player’s best-response component or use two distinct outlines; do not highlight a cell without explaining its two unilateral-deviation checks. On the main slide, show the two equilibrium cells and one comparison sufficient to explain B’s change. Put demand algebra and full calculations in backup.

A subsequent arrow may say “a smaller fee uplift reduces this cost pressure.” Do **not** put an “arbitration” label over a reverse transition from cost 4 to cost 2 as if the remedy’s actual dollar effect had been measured. Reversing the panel would require the additional invented assumption that B’s cost returns exactly to 2.

This isolates a rivals’-cost channel. Turner’s upstream profit and DIRECTV’s own EDM incentive are excluded. Do not sum these profit pairs with the bargaining-game totals, and do not use a fixed bargaining total of 100 to claim unchanged retail profits.

## 5. Simplified double mark-up: one consistent teaching scale

Use **cost 4 → wholesale 6 → retail 9** under separate ownership, compared with **cost 4 → retail 6** under joint profit maximisation. The markup multiplier is 1.5, corresponding to a constant absolute demand elasticity of 3. These values were recalculated in the checking script.

### Required assumptions in backup

- Successive monopolies, not the differentiated television oligopoly.
- Constant-elasticity demand, elasticity greater than one.
- Constant upstream marginal resource cost 4.
- No extra downstream marginal resource cost.
- Linear per-unit wholesale pricing; no fixed fee that already aligns marginal incentives.
- Integrated joint-profit maximisation with no offsetting effects in this isolated example.

The Lecture 2 markup tool supplies the foundation; the formal vertical application is additional case economics. Removing an internal markup does not remove production cost. Actual pass-through and consumer effects require the downstream model.[49] III–IV.A.

### Two-part tariff caveat

In the restrictive example, a contract with variable charge equal to resource marginal cost and an appropriate fixed fee can remove the extra marginal-pricing distortion without a merger. The fixed fee must satisfy participation and other contractual constraints. This is a **contracting counterfactual**, not evidence that Turner’s real contracts achieved it or that such an arrangement was feasible.[41] printed pp.322–323.

Do not combine this 9→6 example with Jack’s older 80→60 linear-demand example on main slides. Both can be coherent separately; mixing scales obscures rather than strengthens the economic argument.

## 6. Fee expression: definitions, units and failure conditions

Use one notation across speakers:

**Δw_i = (1 − α) m L̄ d_i**

This is the simplified case expression under held-fixed terms, not the retail-price equation or the finite tree’s payoff calibration.[49] Appendix.

| Object | Meaning | Unit/definition warning |
|---|---|---|
| Δw_i | Merger-induced wholesale fee increment charged to rival i | Dollars per rival subscriber per month in the source formulation; not the entire content price. |
| α | Turner’s upstream bargaining weight | Not DIRECTV share, profit share in the tree, or an estimated 70%. |
| m | DIRECTV incremental contribution under the appendix’s cost convention | Use monetary/time definitions consistent with the source; not an accounting return or an unconverted lifetime value. |
| L̄ | Constant-equivalent loss object preserving the discounted subscriber-loss path | The appendix describes an annual-equivalent construction. Do not substitute raw monthly churn, an investor statement or a short blackout loss without aligning the source’s discounting and denominator. |
| d_i | Share of relevant lost subscribers recaptured by the integrated distributor | Conditional diversion, not the outside-option household share itself. |

**Explain all four mechanisms:** a lower m values each arrival less; a lower L̄ leaves fewer departures available to recapture; a lower d sends fewer of those departures to DIRECTV; changing alpha changes how the same fallback improvement affects the bargain. Do not portray higher alpha as another physical reduction in recaptured subscribers.

### Equation limitations that earn main-talk time

1. **Disagreement scenario:** a blackout branch is not automatically appropriate when protected carriage and arbitration are available.
2. **Measurement and transport:** a historical Viacom blackout is not automatically a Turner experiment; shares are not necessarily next-best alternatives.
3. **Held-fixed components:** other bargains, MFNs, retail prices and subscribers can feed back into gains from agreement. A richer solution does not have a known favourable sign merely because it is richer.[41] printed p.329.
4. **Time horizon:** actual contract renewals and expected future margins matter. The original report explicitly recognised staggered renewals in note 223; distinguish recognition from quantitatively incorporating the actual schedule.[55] printed p.60.
5. **Net consumer result:** the expression measures an upward wholesale channel. EDM, strategic pricing and demand responses must be analysed separately to obtain a retail forecast.

A compact limitations table should state **what changes if an assumption fails**, not merely name an omitted feature.

## 7. Arbitration process: what to draw before the tree

Four boxes and arrows are enough:

1. **Negotiation:** Turner and a rival try to agree carriage terms.
2. **Impasse / invocation:** an eligible distributor invokes its contractual option.
3. **Continued carriage and final offers:** channels remain available during the proceeding; each side submits a final proposal.
4. **Binding selection:** the arbitrator selects one proposal under the applicable criterion—not an average of the proposals, not a free choice to divide profits equally.[54][7]

Use different labels for **the initial Low/High offers in the teaching tree** and **the parties’ final proposals within the arbitration procedure**. The collapsed 45/45 leaf summarises a continuation process; it does not say the arbitrator chooses between the tree’s two branches.

A note may explain existing carriage terms pending a payment true-up, based on the court summary.[46] p.41. This is not a permanent price freeze.

### Remedy-design tests

| Question | Failure mode to explain, not an alleged fact |
|---|---|
| Is invocation accessible and binding? | High costs, delay, eligibility gaps or unenforceability can make the nominal alternative less valuable. |
| Is the benchmark informative? | Matching comparison contracts need not recover the no-merger bargain if comparisons are poorly matched or affected by the same incentive. |
| What does the protection cover? | Turner protection does not automatically cover HBO, unrelated quality issues or every future distribution format. |
| Does it last through relevant renewals? | A finite right may not constrain later bargains; current successor rights cannot be inferred from the historical seven-year description alone. |

The court record supports the existence and importance of the historical commitment; it does not estimate all these continuation payoffs.[7] The full executed contract, operative expiry/survival provisions and implementation remain gaps in the retained research. Present government benchmark objections as objections, not established failures.[52]

## 8. The evidence visual: use the original image, not invented chart data

Preferred asset: [original chapter Figure 2](../research-at-t-time-warner/assets/chapter-figure-2.png). It was visually inspected for this handoff.

Visible elements to preserve:

- Horizontal years **2014–2020**.
- Vertical label **“Affiliate Revenue Index (2014=100)”**, with its original scale.
- Solid square-marker series **“Turner Networks”**.
- Dashed triangle-marker series **“Other Basic Cable Networks”**.
- Source **“SNL Kagan data.”**
- The existing vertical boundary between 2018 and 2019. The crop does not print a “merger date” label on that line; do not relabel it as a precise closing-date observation.

The Turner line rises through 2019 and falls in 2020; the comparison rises through the displayed period. Individual point values are not printed. The source prose specifies exclusion of NBCU from the comparison.[49] V.B.2.

Use the image at large size, with a new readable caption outside the image if necessary. The source is legible for identifying these features at inspection size, but its final projection quality must still be checked in the edited slide. Do not draw a new chart from guessed numbers or Jack’s approximate digitisation as if it were underlying Kagan data. A clearly labelled qualitative schematic is possible, but should not masquerade as a measured series.

Suggested caption:

> Descriptive chapter evidence: Turner’s affiliate-fee index fell in 2020 relative to other basic cable networks. The comparison excludes NBCU; the implemented transaction included arbitration protection and existing contracts. This is not a separately identified causal effect.

Never append later WBD revenue, affiliate rates or streaming list prices to these lines. Their products, units, population and ownership regimes differ.

## 9. Implementation checks

Before accepting a later slide edit:

- Read the actual PPTX text, notes, tables and hidden-slide flags back.
- Compare every tree leaf and matrix cell with `support/model-checks.json`.
- Keep the two payoff orders explicit: bargaining `(Turner-side,rival)` and retail `(A,B)`.
- Check thresholds and tie rules if values change. Never substitute the older Turner-proposes logic into the rival-proposes tree.
- Check that the spoken explanation distinguishes a model prediction, descriptive evidence, court outcome and group judgment.
- Render all edited slides; inspect type, arrows, tables, labels and source captions. No render of the current or future deck has been completed by this review.
- Rehearse the complete talk without speaker notes. A mathematically consistent model is not enough if the listener cannot identify the players or the empirical claim being tested.

## Sources

[7] https://media.cadc.uscourts.gov/opinions/docs/2019/02/18-5214.pdf — United States Court of Appeals FOR THE DISTRICT OF COLUMBIA CIRCUIT
[41] https://faculty.haas.berkeley.edu/shapiro/verticalmergers.pdf — Shapiro (2021) Vertical Mergers and Input Foreclosure
[46] https://www.uschamber.com/assets/documents/Memorandum20Opinion20-20United20States20v.20AT26T20Inc.2028USDC20-20District20of20Columbia29.pdf — district-opinion
[49] file:///home/siheon/projects/OneDrive/Microeconomics%202/source/project/Micro%202%20Group%20Project%20-%20Chapter%205.md — Assigned Chapter 5, Carlton, Giozov, Israel and Shampine
[52] https://www.justice.gov/atr/case-document/file/1061076/dl — United States post-trial brief, May 8 2018, Document 126
[54] https://business.cch.com/ald/ATTanswer11292017.pdf — Defendants Answer, November 28 2017
[55] https://www.justice.gov/atr/case-document/file/1081336/dl — Carl Shapiro, public redacted expert report, 192 physical PDF pages

STUDY GUIDE 01 / PLAINTIFF CASE

The Plaintiff’s Economic Case
AT&T / Time Warner  •  Sequential games, Nash bargaining, Bertrand competition and consumer harm

ONE-SENTENCE THESIS
The DOJ argued that integration improved Turner’s disagreement payoff, raising negotiated fees for rival distributors and ultimately increasing average retail pay-TV prices, even after accounting for DirecTV efficiencies.

How to use this guide
•  Use the game trees to explain incentives before attempting the equations.
•  Solve the toy games by backward induction; treat their payoffs as illustrations, not evidence.
•  Keep the DOJ’s official forecasts separate from hypothetical calculations and defence counterfactuals.

SOURCE BASIS
Assigned Chapter 5: Carlton, Giozov, Israel & Shampine, “Evaluating a Theory of Harm in a Vertical Merger: AT&T/Time Warner” (2023); uploaded Micro2_ATT_TimeWarner_Presentation, main slides 1–17 and technical appendices A1–A14; Imperial Microeconomics II Lectures 2, 4 and 5.
Evidence labels: DOJ estimate = government forecast; chapter finding = authors’ reported analysis; teaching illustration = invented values for explaining course concepts. The chapter authors disclose previous work for AT&T.

1 | The market and the precise allegation
AT&T distributed pay-TV through DirecTV and U-verse; Time Warner supplied upstream programming through Turner (including CNN, TNT and TBS). Turner licensed to DirecTV and rival multichannel video programming distributors (MVPDs), including Comcast and DISH. The proposed combination, valued at about $85bn in the chapter, was vertical rather than a merger of two direct downstream pay-TV rivals.

Figure 1. Same content licences, different owner incentives. The case’s quantified model centres on Turner basic cable networks, not HBO.
The government’s concern was input foreclosure through bargaining, not necessarily a literal exclusion of rivals. After integration, losing a rival’s carriage agreement may cause households to move to DirecTV, so the merged company becomes more willing to risk disagreement.
COURSE ANCHOR
Vertical complements upstream can be inputs into competing differentiated downstream products. The anti-competitive mechanism is raising rivals’ costs (RRC), not a direct reduction in the number of retail distributors.

SOURCE  Presentation slides 1–3; Chapter 5 §§II–IV.A.
2 | Two stages in the government’s model

Figure 2. Teaching sequence. The official implementation combined upstream bilateral Nash bargaining with a differentiated-demand retail price simulation.
Stage 1: Turner and distributor i bargain over a per-subscriber content fee wᵢ. The negotiated price depends on what each side earns with and without carriage. Stage 2: distributors choose retail subscription prices given their content costs, and households substitute between services.
When explaining the logic, work backwards: retail profits and subscriber diversion establish the agreement and no-agreement payoffs; those payoffs then influence the fee. This is a pedagogical use of backward induction. The government did not solve a single finite extensive-form game with fully endogenous bargaining–retail feedback.
Concept
Where it appears
What you should explain
Subgame / backward induction
Retail continuation outcomes
Later profits influence today’s bargaining incentives.
Nash bargaining
Wholesale content fee
The parties divide gains relative to disagreement payoffs.
Bertrand best responses
Downstream retail prices
Higher input costs can shift a rival’s optimal price upward.
EDM / vertical complements
Integrated DirecTV
Removing double mark-ups creates a countervailing price reduction.

SOURCE  Presentation slide 3; Chapter 5 §IV.A; Lecture 4.
3 | The toy sequential game: pre-merger
Assumptions: the rival proposes either Low or High; Turner then accepts or rejects; both observe the offer; a rejected offer causes a blackout; agreement profit totals 100 hypothetical units. Payoffs are ordered (Turner, rival). The offer-maker is chosen only for teaching: it is not the actual DOJ Nash bargaining protocol.

Figure 3. Pre-merger offer game; rejection pays (0, 0).
Backward induction: Turner accepts Low because 10 > 0 and High because 30 > 0. Anticipating acceptance in both subgames, the rival prefers Low because 90 > 70. Therefore the subgame-perfect equilibrium (SPE) is Low, with Turner accepting after either possible offer.
WHY A PAYOFF MATRIX ALONE IS NOT ENOUGH
An SPE specifies rational actions even following a hypothetical offer that is not made. We use the tree to reveal that every threatened rejection must actually be optimal at that node.

4 | Post-merger without arbitration: only the fallback changes
Under the DOJ mechanism, if a rival loses Turner content, some customers leave and some switch to DirecTV. As part of the integrated owner, Turner now gains from those switching customers. Change the supplier’s rejection payoff from 0 to 20, holding all illustrative agreement payoffs fixed.

Figure 4. Post-merger offer game: the merged supplier receives 20 if the rival loses content.
Turner rejects Low because 20 > 10, but accepts High because 30 > 20. Anticipating those decisions, the rival prefers High, earning 70 rather than zero. New SPE: High; reject Low, accept High. The credible possibility of a blackout changes the fee, even though a blackout never occurs in equilibrium.
SOURCE  Presentation slides 5–6 and appendix A1. Both trees and all profit units are teaching illustrations.
5 | Nash bargaining: the actual fee-setting framework
The government used Nash bargaining rather than a one-off proposer–responder game. For Turner u and rival i, let π denote profits under agreement, t profits under disagreement, and α Turner’s bargaining weight. The negotiated fee maximises:
max over wᵢ    (πᵤ − tᵤ)^α × (πᵢ − tᵢ)^(1−α)
With transferable profit and fixed total agreement surplus S, write x as Turner’s agreed payoff. Solving the weighted Nash product gives:
x = tᵤ + α(S − tᵤ − tᵢ)       ⇒       Δx = (1 − α)Δtᵤ

Figure 5. Equal bargaining weights α = 1/2. A 20-unit increase in the supplier’s fallback moves its agreed payoff from 50 to 60.
Illustrative calculation
Before merger
After merger
Agreement profit S
100
100
Turner fallback tᵤ
0
20
Rival fallback tᵢ
0
0
Negotiated Turner payoff x
50
60
Negotiated rival payoff S − x
50
40

The two teaching protocols produce different numerical shifts: under Nash bargaining the improved fallback adds 10 to Turner’s fee-related payoff; under the simplified discrete offer game it moves the offer from 10 to 30. This is expected: the games impose different bargaining rules.
SOURCE  Presentation slide 4 and A3; Chapter 5 Technical Appendix.
6 | The government’s predicted fee uplift
The relevant post-merger price-change expression in the chapter’s Technical Appendix is:
Δwᵢ = (1 − α) × (pᴅ − cᴅ − wᴅ) × (|Δᴅ⁻ⁱ| / Dᵢ)
In compact form, Δwᵢ = (1 − α) m L d. Here m is DirecTV’s incremental contribution margin per recaptured customer, L the discounted-equivalent departure rate after losing Turner, and d the share of those departures diverted to DirecTV. The ratio |Δᴅ⁻ⁱ| / Dᵢ captures recapture relative to the rival’s subscriber base, with discounted subscriber effects embedded in the source model.
Factor
Why it matters
Higher value means…
1 − α
Weight on the supplier fallback uplift
Larger fee uplift, conditional on the specified bargaining solution.
m = pᴅ − cᴅ − wᴅ
Contribution from a recaptured DirecTV customer
The blackout alternative is more profitable.
L
Customers departing a rival without Turner
More scope for lost rival demand.
d
Fraction of departures who switch to DirecTV
More profitable subscriber recapture.

IMPORTANT NUMERICAL DISTINCTION
The chapter reports the DOJ’s forecast of +$0.76 per rival subscriber per month (+16.2%), but does not disclose enough of the underlying distributor-specific dollar margins and recapture calculations to re-create exactly that forecast from first principles.

Calibrated illustration (not DOJ parameter estimates): take α = 0.5, m = $20 and recapture ratio = 7.6%. Then 0.5 × $20 × 0.076 = $0.76. Alternatively, with 100 rival subscribers and 10 switching to DirecTV at $20 margin, the simple one-month illustrative fee uplift would be $1.00, not the official prediction.
SOURCE  Chapter 5 §IV.B–C, Technical Appendix; presentation slides 8, 12 and A4/A8.
7 | Bertrand: from wholesale costs to retail prices
The course-level payoff matrices on slide 7 use two differentiated distributors, A and B, each choosing retail price 8 or 10. They assume qᵢ = 13 − pᵢ + 0.25 pⱼ and πᵢ = (pᵢ − cᵢ)qᵢ. Positive 0.25pⱼ represents substitution: the rival’s higher price raises my demand.
Before the cost increase: cₐ = 2 and cᵦ = 2
A’s price / B’s price
B = 8
B = 10
A = 8
(42, 42)  ★
(45, 40)
A = 10
(40, 45)
(44, 44)

Example: if both choose 8, qₐ = 13 − 8 + 0.25(8) = 7; πₐ = (8 − 2) × 7 = 42. Each firm prefers 8 against either price of its rival. The unique Nash equilibrium is (8, 8).
After B’s input cost increases: cₐ = 2 and cᵦ = 4
A’s price / B’s price
B = 8
B = 10
A = 8
(42, 28)
(45, 30)  ★
A = 10
(40, 30)
(44, 33)

B now earns 30 > 28 against A = 8 and 33 > 30 against A = 10, so B prefers the higher price. A still prefers the lower price. New Nash equilibrium: (8, 10).
Continuous-price best response:    pᵢ = (13 + 0.25 pⱼ + cᵢ) / 2
This formula makes the mechanism clear: a higher cᵢ shifts up firm i’s preferred retail price. The toy grid excludes the upstream Turner profit and EDM; the actual DOJ used a calibrated differentiated logit demand simulation with an outside option, not this 2×2 matrix.
SOURCE  Presentation slide 7 and appendix A5; Lecture 4 Bertrand oligopoly.
8 | The countervailing force: eliminating double marginalisation
EDM is not a defence assumption that all harm disappears; it is a genuine countervailing pricing mechanism. Your separate teaching example uses Q = 100 − p, supplier marginal cost 20, retailer marginal cost zero, and a linear wholesale fee.

Figure 6. Two separate mark-ups produce p = 80; vertical integration reduces the chosen price to p = 60 in the classroom example.

Separate firms
Integrated firm
Wholesale fee / retail price
w = 60 / p = 80
Internal fee irrelevant / p = 60
Quantity
20
40
Total combined profit
1,200
1,600
Consumer surplus
200
800

Work backwards pre-merger: retailer max (p − w)(100 − p) ⇒ p(w) = (100 + w)/2. Supplier then max (w − 20)(100 − w)/2 ⇒ w* = 60. After integration: max (p − 20)(100 − p) ⇒ p* = 60. This ignores downstream rivals and the possibility of non-linear contracts; it isolates only EDM.
SOURCE  Presentation slide 9 and appendix A6; Lectures 2 and 4.
9 | Put RRC and EDM together: official prediction

Figure 7. The competing mechanisms have opposite signs. Their relative magnitude is empirical.
Reported DOJ forecast
Per subscriber per month
Turner fee increase to rival distributors
+$0.76  (+16.2%)
Rival distributors’ retail prices
+$0.22 to +$0.60
DirecTV retail price, accounting for EDM
−$0.26
Market-average retail price
+$0.27  (about 0.19% of a $140 bill)
Estimated aggregate extra consumer payments
About $24m per month

These are model forecasts compared with a hypothetical no-merger scenario at the same point in time, not necessarily nominal price changes observed after closing. The DOJ’s quantified forecast included its EDM estimate but did not include AT&T’s later no-blackout arbitration commitment.
CONSUMER WELFARE
Higher rival retail prices reduce consumer surplus for customers who keep those subscriptions and can lead to switching or reduced consumption. But market-wide welfare depends on the net change in price, quantity, quality and costs; a $0.27 average bill increase is not itself a formal full consumer-surplus calculation.

SOURCE  Presentation slide 8 and appendix A9; Chapter 5 §IV.B.
10 | Assumptions, sensitivity and what the plaintiff must establish

Figure 8. Both bars are predictions from different packages of assumptions; −$0.48 is not the effect of arbitration alone.
Input / limitation
DOJ model
Dispute / sensitivity in chapter
Turner bargaining weight α
50%
A weight ≥ 71% could flip net predicted effect, other assumptions held fixed.
Departure rate L
9.4%
Defence industry adjustment 4.8%; other past-provider statements 2–2.5%.
Customer diversion
Proportional subscriber shares, ~10% outside option
Defence argued ~20% cord-cutting outside option.
DirecTV margin m
Early-2016 profit margins
Defence used more recent declining margins.
Disagreement event
Blackout after failed negotiation
No-blackout arbitration changes the counterfactual payoff.
Contracts / feedback
Several other determinants fixed
Long-term licences, MFNs and retail feedback may affect fees and timing.

The burden of economic proof is not simply showing that the RRC mechanism is possible. The DOJ must establish that its parameters and bargaining counterfactual are credible enough for the predicted harm to exceed EDM and any other efficiencies. Sensitivity is especially important because modest changes in inputs can change the net sign of the prediction.
SOURCE  Presentation slide 12 and appendices A7–A8; Chapter 5 §IV.C–D.
11 | Course concept map and one-minute explanation
Microeconomics II concept
Case application
Lecture 2: monopoly pricing and marginal cost
A distributor maximises (p − MC)q; upstream and downstream mark-ups can compound.
Lecture 4: sequential games / SPE
The offer game solves Turner’s acceptance decisions before the rival’s offer.
Lecture 4: Bertrand oligopoly
Retail prices are simultaneous best responses; a cost increase can move the equilibrium.
Lecture 4: Cournot best-response intuition
A competitor’s strategic response matters, but pay-TV retail pricing is modelled in prices, not Cournot quantities.
Lecture 5: repeated games
Long-term contract renewal, reputation and bargaining relationships complicate one-shot models.
Welfare / counterfactual reasoning
Balance RRC against EDM; compare merger with no-merger outcomes, not against a raw price trend.

SUGGESTED 60-SECOND EXPLANATION
The DOJ’s theory begins at the disagreement outcome. Before the merger, losing a Turner deal is mainly costly to Turner. After integration, a blackout at a rival may divert households to DirecTV, so the merged firm earns some profit even without a deal. Nash bargaining therefore assigns Turner a better position and predicts higher wholesale fees. Rivals facing higher input costs may raise retail prices under Bertrand competition. DirecTV can lower prices through EDM, but the government estimated that the rival cost increases would dominate, generating a net $0.27 monthly retail-price increase. The empirical controversy is whether the blackout fallback and diversion parameters capture the actual market.

SOURCE  Case study synthesis based on uploaded presentation; Chapter 5 §§III–IV.

Appendix | How the different game representations fit together
A. Complete contingent strategies in the sequential offer game
A complete Turner strategy must specify its action after Low and after High, even though only one offer is observed. AA = accept both; AR = accept Low, reject High; RA = reject Low, accept High; RR = reject both. Each cell is (Turner, rival).
Before merger (rejection pays 0, 0)
Rival \ Turner
AA
AR
RA
RR
Low
(10,90)
(10,90)
(0,0)
(0,0)
High
(30,70)
(0,0)
(30,70)
(0,0)

After merger (rejection pays 20, 0)
Rival \ Turner
AA
AR
RA
RR
Low
(10,90)
(10,90)
(20,0)
(20,0)
High
(30,70)
(20,0)
(30,70)
(20,0)

Pure Nash equilibria can include noncredible off-path threats. SPE refines the solution: before merger (Low, AA); after merger (High, RA). These grids are from the deck’s teaching model, not government case payoffs.
B. A compact mathematical check of the bargaining rule
Let the supplier get x and the rival S − x; maximise α ln(x − tᵤ) + (1 − α) ln(S − x − tᵢ). The first-order condition is α/(x − tᵤ) = (1 − α)/(S − x − tᵢ), which yields x = tᵤ + α(S − tᵤ − tᵢ). Holding S and tᵢ fixed, ∂x/∂tᵤ = 1 − α.
C. Questions likely to come up
Why does Comcast propose the fee in the toy game?
Only to illustrate a simple proposer–responder sequential game. The actual DOJ model uses bilateral Nash bargaining.
Why can fees rise without any blackout?
The credible disagreement payoff shifts the negotiated allocation even when agreement occurs.
Does higher wholesale price mean retail prices rise by the same amount?
No. Price pass-through depends on demand elasticities, strategic responses and the retailer’s margin.
Why is the predicted net effect small?
RRC is partly offset by EDM, and $0.27 is a forecasted market average.
Does the toy payoff matrix prove merger harm?
No. It explains a mechanism under specified hypothetical parameters; empirical evidence is needed to quantify harm.
# Worked mathematics and evidence boundaries

The five additions occupy visible positions 4, 10, 17, 18 and 21. Equations are editable slide text with native subscript formatting, not pictures of equations. These are teaching models, not a new empirical calibration.

## Visible 4: demand and double marginalisation

Let resource cost be c=4, demand Q=K/p³ and each separate firm apply a single uniform per-unit price. The retailer maximises π=(p−c)Q, with its relevant marginal input cost substituted for c.

π′ = Q + (p−c)Q′ = K(−2p+3c)/p⁴.

The interior FOC gives (p−c)/p=1/3 and p*(c)=3c/2. The derivative is positive below 3c/2 and negative above it, so this is the maximum over positive prices for positive c. A retailer facing wholesale w sets p=1.5w. Its quantity demand is K/(1.5w)³, with the same elasticity 3. The upstream seller therefore sets w*=1.5×4=6; the downstream retailer sets p=1.5×6=9. Integration instead sets p=1.5×4=6.

What changes: the integrated retail decision uses resource cost 4, rather than a wholesale price 6 containing the first markup. What does not change: teaching elasticity 3, K, and resource cost. This is not a measured merger saving or proof that every vertical merger lowers prices. A suitable two-part tariff can remove this distortion without merger; demand, contracts and pass-through remain conditions.

Course link: the verified Lecture 2 mark-up rule and elasticity. Exact lecture locators and the full two-part-tariff explanation remain in ../main-handoff/LECTURE-CONNECTIONS.md and THEORY-EXPLAINED.md.

## Visible 10: recalculate the retail best response when w_B changes

Use q_i=13−p_i+0.25p_j, π_i=(p_i−w_i)q_i; choices p_i∈{8,10}. Keep A's input cost at 2.

Against A's price 8, B's quantity is 7 at price 8 and 5 at price 10. The profit difference, high minus low, is

5(10−w_B) − 7(8−w_B) = 2w_B−6.

At w_B=2 it is 40−42=−2, so B chooses 8. At w_B=4 it is 30−28=+2, so B chooses 10. The threshold for this comparison is w_B=3; equality would make B indifferent.

Against A's price 10, quantities are 7.5 and 5.5; the difference is 5.5(10−w_B)−7.5(8−w_B)=2w_B−5. Its threshold is 2.5, which the same cost change also crosses. A strictly prefers 8 against either B choice in both regimes. Exhaustively checking both 2×2 games therefore gives unique Nash prices (8,8) before the input-cost change and (8,10) after it.

What changes: B's wholesale input cost 2→4. What stays fixed: the demand function, discrete prices and A's cost. These are teaching points and prices, not AT&T affiliate fees, retail estimates or a welfare calculation. Course link: differentiated price competition and best-response/Nash reasoning, with exact source mapping retained in the existing theory guide.

## Visible 17: restored comparison of the four disputed inputs

The case shorthand is Δw=(1−α)mLd. Keep α as Turner's bargaining weight, 1−α as the rival's weight, m as comparable incremental contribution for the recaptured customer over the relevant monetary horizon, L as the relevant departure fraction, and d as the conditional share of those departures diverted to DIRECTV. Match definitions and units before substituting numbers.

- α=0.50 was an assumption. The chapter's 71% is a conditional sensitivity threshold, not an observed weight and not a licence to impose a 70/30 split. The full joint defence worksheet is not public.
- Turner's model input 9% differs from the 9.4% Suddenlink–Viacom benchmark. The reported trend-corrected 4.8% is another benchmark calculation, not observed Turner departures. Do not treat those as interchangeable estimates for the same sample/specification.
- 10%/20% outside-option allocation assumptions are not the conditional diversion fraction d. Preserve denominators.
- $1,324/$821 are customer lifetime values, not directly monthly m. A documented conversion/monetary horizon is needed. The slide explicitly refuses to substitute lifetime dollars into a monthly fee formula.

Sources: existing research-at-t-time-warner/08-primary-report-checks.md, the retained assigned chapter/technical appendix and the source notes preserved on the restored slide. Full empirical uncertainty is retained; this update adds no external evidence.

## Visible 18: change a variable, then follow the algebra

For a positive baseline increment and comparable definitions,

Δw_new/Δw_old = [(1−α_new)/(1−α_old)] × (m_new/m_old) × (L_new/L_old) × (d_new/d_old).

Holding m,L,d fixed, an illustrative α change 0.50→0.70 changes 1−α from 0.50 to 0.30; the multiplier is 0.30/0.50=0.60. This is not a defence estimate or the chapter's 71% threshold. Holding the other terms fixed, halving comparable m halves Δw. Multiplying L by λ and d by η multiplies Δw by λη; changing m as well would add its own multiplicative factor.

The general formula allows several simultaneous changes; the numeric rows deliberately change only the labelled input(s), holding the others fixed. These are comparative statics of the wholesale-fee increment. They do not identify a retail bill, negate EDM twice, or imply equivalent consumer-welfare changes.

## Visible 21: restored four-continuation comparison

The rival chooses Low or High. Acceptance yields (10,90) or (30,70), with owner/Turner first. Let b denote the owner's payoff after rejection. The owner's sequential comparisons are 10 against b after Low and 30 against b after High.

- Before merger: rejection (0,0). Both offers are accepted. Rival chooses Low: (Low,AA), payoff (10,90).
- Unprotected merger: rejection (20,0). Reject Low, accept High. Rival chooses High: (High,RA), payoff (30,70).
- Lower recapture: rejection (5,0). Both offers are accepted again. Rival chooses Low: (Low,AA), payoff (10,90).
- Illustrative arbitration: continuation (10,90), not a blackout. The owner is indifferent at Low and strictly accepts High. Low,AA and Low,RA are both SPE absent an acceptance-on-indifference convention. Accepting on a tie selects Low,AA. Neither profile is unique without that convention.

Arbitration changes both continuation payoffs, not merely b, and it is not an equal-division rule. Actual final-offer arbitration, continued carriage, coverage, costs and contractual duration are distinct from the selected costless teaching award. The existing real-world arbitration slide remains in the visible show. Profits are not consumer surplus.

## Executed verification and limits

support/check_math.py uses exact rational arithmetic and enumerates both retail price games and all sequentially rational response plans. support/verify_deck.py verifies the actual saved package, visibility and all native PDF text. Printed equations and values were also inspected in the actual render; table/callout collisions found in the first render were corrected. The longer verified theory and lecture guides remain linked, rather than being silently relabelled as a new empirical analysis.

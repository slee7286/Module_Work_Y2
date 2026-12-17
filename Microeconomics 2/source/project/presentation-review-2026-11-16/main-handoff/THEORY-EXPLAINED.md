# Theory explained: AT&T / Time Warner

## How to use this companion

This is the developed economics behind the **Main-based reconciled deck**, for self-study rather than an oral script. It preserves the substantive theory of the earlier companion but uses the active Main payoffs, continuation values, slide IDs and institutional interpretation throughout. Read it alongside [the model and visual specification](MODEL-AND-VISUAL-SPEC.md) and [the lecture connections](LECTURE-CONNECTIONS.md). The Main [blueprint](../reconciliation-main/main-blueprint.json), [build manifest](../reconciliation-main/build-manifest.json) and [speaker scripts](../reconciliation-main/SPEAKER-SCRIPTS.md) determine slide order, ownership and preparation timing. Earlier reconstruction instructions and their numerical model-check file are not authorities for this edition's offer game.

The deck is [A6 Comprehensive Development Deck - Main - Reconciled.pptx](../../Group%20Work/A6%20Comprehensive%20Development%20Deck%20-%20Main%20-%20Reconciled.pptx). It has **20 visible physical slides** (T01, then M01–M19), **39 genuinely hidden development/source slides**, and **59 physical slides in total**; all 55 original Main slides are retained. Speech budgets total **835 seconds**, plus **20 seconds** for handovers, giving **855 seconds / 14:15**. These are unrehearsed allowances, not measured delivery times. Hidden slides are not additional timed exposition or permission to revive incompatible historical examples.

Every offer-game profit point, retail-game price unit and successive-monopoly numerical assumption below is invented teaching material—not AT&T earnings, an arbitration award or either expert's confidential simulation. The active offer game uses Low **(10,90)** and High **(30,70)**, always in **(Turner-side owner, rival)** order. Its rejection regimes are pre-merger **(0,0)**, integrated/unprotected **(20,0)**, weaker recapture **(5,0)**, and an assumed costless arbitration continuation **(10,90)**. Sections 2–3 explain all continuations and the arbitration tie rather than assuming a unique unselected path.

## Contents

1. [Players, market structure and integration](#1-players-market-structure-and-the-two-effects-of-integration)
2. [The offer game and its four regimes](#2-the-offer-game-solve-every-continuation-not-just-the-observed-path)
3. [Nash equilibrium, subgame perfection and bargaining](#3-nash-equilibrium-subgame-perfection-and-nash-bargaining-are-different)
4. [Weighted Nash bargaining derivation](#weighted-nash-bargaining)
5. [Recapture, wholesale fees and units](#5-from-recaptured-subscribers-to-the-wholesale-fee-expression)
6. [Double marginalisation and contracting alternatives](#6-double-marginalisation-derive-wholesale-6-retail-9-integrated-retail-6)
7. [The separate retail game](#7-retail-price-competition-a-separate-checked-matrix)
8. [Real arbitration and the collapsed leaf](#8-actual-baseball-arbitration-versus-the-collapsed-leaf)
9. [Dynamics, linked bargains and feedback](#9-repeated-games-linked-bargains-and-equilibrium-feedback)
10. [Forecasts, observations and identification](#10-sensitivity-observed-outcomes-and-what-the-case-actually-establishes)
11. [Welfare and conditional judgment](#11-consumer-welfare-producer-welfare-and-a-conditional-conclusion)
12. [Main slide reading map](#12-main-slide-reading-map)
13. [Local sources and unresolved gaps](#local-reading-map-and-unresolved-ambiguities)

Three kinds of statement must remain separate: **a theoretical mechanism**, **a forecast conditional on assumptions**, and **an empirical finding about a counterfactual**. A mechanism can be correct while its calibration is poor; a protected transaction can perform differently from an unprotected one. The chapter’s authors worked for AT&T, and Shapiro was the government’s economist: both provide substantive arguments, not interchangeable independent confirmations.[49][41] Chapter endnote 1; Shapiro introduction.

Numeric citations retain the existing ledger’s identities. Section and page locators identify the supporting material; the [local reading map](#local-reading-map-and-unresolved-ambiguities) links the dossier. Backward induction, best responses, marginal pricing and surplus are course foundations. Formal Nash bargaining, vertical merger simulation and the causal notation below are supplementary case economics, not claims that every formula appeared in the taught notes.

## 1. Players, market structure and the two effects of integration

The relevant chain runs from programming to distribution to households. Turner licenses basic cable networks, including TNT, TBS and CNN, to distributors. AT&T owned DIRECTV and U-verse, which sold subscriptions to viewers. Other distributors bought Turner while competing with AT&T’s distribution businesses. The transaction therefore joined a supplier to one of its customers, rather than directly merging two rival distributors. HBO was outside the specific Turner model; an HBO dispute is not automatically a test of its predictions.[49] II, IV.A and endnote 7.

Market structure matters because substitution determines the consequences of lost programming. A distributor whose subscribers can easily obtain comparable content elsewhere may lose customers in a blackout. Whether those customers choose DIRECTV, another rival or no pay-TV subscription determines recapture. “Oligopoly” is useful context, not a sufficient explanation: the number of firms alone does not determine negotiated fees, retail pass-through or the sign of this merger’s effect. The chapter’s mechanism depends on the pattern of substitution and the profitability of marginal customers, not merely concentration.[49] III–IV.A.

Before integration, Turner values licensing and advertising income from serving a distributor. After integration, it also values DIRECTV’s profits. Losing a rival’s carriage still sacrifices upstream business, but some departing viewers may now generate downstream contribution within the same group. This can improve the integrated owner’s **net disagreement payoff**, making a tough bargaining position more attractive. Equivalently, supplying a rival has a new opportunity cost: it helps that rival retain customers who might otherwise buy DIRECTV.[49] IV.A; Appendix.

Integration also internalises a different externality. Before integration, DIRECTV can regard Turner’s per-subscriber markup as an external marginal expense. Cutting its retail price generates additional subscriptions and extra Turner profits that DIRECTV does not fully capture. Joint ownership can make those upstream profits relevant to the retail decision, encouraging expansion and lower prices: **elimination of double marginalisation**, or EDM.[49] III–IV.A.

These forces are compatible. A merged firm may want a lower effective input cost for its own distributor and higher fees from competing distributors. A defensible model must include both incentives consistently. It cannot assume complete corporate integration to obtain all EDM benefits while asserting, without organisational evidence, that Turner ignores DIRECTV when bargaining with rivals. Shapiro explicitly links both effects to joint-profit maximisation.[41] Printed pp.323–324; local capture `captures/shapiro.txt`, lines 1009–1045.

## 2. The offer game: solve every continuation, not just the observed path

### Timing and payoff definitions — M04–M05, M09, M12 and M16

The presentation uses a two-player, perfect-information teaching game. The **rival distributor moves first**, offering Low or High. Turner observes that offer and accepts or rejects. The payoff order is always **(Turner-side owner, rival distributor)**, even when the rival chooses table rows. Before integration the first payoff concerns Turner; afterwards it concerns the integrated owner's relevant objective, including net DIRECTV recapture. DIRECTV is not a third strategic node.

Accepted Low gives **(10,90)**; accepted High gives **(30,70)**. Agreement payoffs sum to 100 by construction. Only rejection payoffs change across regimes. The integrated fallback of 20 is already net of relevant losses, not gross recaptured revenue before subtracting licensing and advertising losses. Zero is a normalisation, not a claim that real firms earn literally nothing during disagreement. The model holds accepted allocations fixed to isolate the continuation channel; it does not compare whole-company profits across ownership structures or estimate bargaining weights from a payoff split.

Backward induction starts at the last decision. At each Turner node, compare accepting that particular offer with rejecting it. Then let the rival choose its best offer given those responses. A complete solution specifies what Turner would do after **both** offers, including an offer never made in equilibrium. Write **AA** for accepting after both offers and **RA** for rejecting Low but accepting High; section 3 includes the other complete plans.

### Regime 1: before integration, rejection gives (0,0) — M04

After Low, Turner accepts because 10 exceeds 0. After High, it also accepts because 30 exceeds 0. Anticipating acceptance either way, the rival compares its own 90 from Low with 70 from High and offers Low. The unique pure-strategy subgame-perfect equilibrium is **(Low, AA)**. The realised payoff is **(10,90)**.

There is no reason for the proposer to offer High when Low is accepted. The allocation follows from this restricted menu and fallback, not a theorem about actual negotiated shares or an equal division of gains.

### Regime 2: integrated and unprotected, rejection gives (20,0) — M05

After Low, Turner rejects because 20 exceeds 10. After High, Turner accepts because 30 exceeds 20. The rival must therefore compare Low followed by rejection, yielding it 0, with High followed by acceptance, yielding it 70. It chooses High. The unique pure-strategy subgame-perfect equilibrium is **(High, RA)** and the realised payoff is **(30,70)**.

The important result is not an actual blackout. None occurs on this equilibrium path. Instead, a credible willingness to reject Low changes the accepted offer. Both sides still prefer the selected agreement to disagreement. Thus “a blackout remains costly” and “integration increases bargaining leverage” are not contradictions: the relevant comparison is how disagreement changes the parties' relative incentives, not whether disagreement becomes better than every possible agreement.[49] IV.A; [41] printed pp.309–311.

### Regime 3: integrated with weaker recapture, rejection gives (5,0) — M09

Turner accepts Low because 10 exceeds 5 and accepts High because 30 exceeds 5. The rival chooses Low because 90 exceeds 70. The unique pure-strategy subgame-perfect equilibrium is **(Low, AA)**, with payoff **(10,90)**.

The reduction from 20 to 5 illustrates fewer DIRECTV arrivals or lower future contribution per arrival. Five is **not calculated from the wholesale-fee formula**, and neither fallback is calibrated from the retail forecasts. The classroom Low acceptance threshold is **10**. Showing that an invented value crosses it establishes a possible direction, not the actual magnitude of the merger's incentive.

### Regime 4: integrated with assumed costless arbitration continuation (10,90) — M12

Suppose rejection after either offer now leads to continued carriage and an arbitration continuation worth **10 to Turner and 90 to the rival**, with zero arbitration costs in this teaching example. Turner strictly accepts High because 30 exceeds 10. After Low it is **indifferent**: acceptance and rejection both give it 10.

The Main slide explicitly selects **acceptance on a tie**. With that convention Turner uses AA, and the rival chooses Low because 90 exceeds 70. The selected subgame-perfect equilibrium is **(Low, AA)**, yielding **(10,90)** through an accepted Low offer.

Without that selection convention, **(Low, RA)** is another pure-strategy subgame-perfect equilibrium. Turner rejects Low while indifferent and accepts High; the rival still prefers Low, since arbitration gives it 90 rather than High's 70. The realised payoff is again **(10,90)**, but the path now goes through arbitration. **Same payoff does not mean same path.** More generally, mixing acceptance and rejection after Low also preserves subgame perfection here, because both parties' Low-continuation payoffs are identical across those actions. Main selects one pure path for exposition; it does not establish uniqueness for the unselected game.

The continuation total is 100, as are accepted allocations: this is an **assumed costless** continuation, not a measured award, a midpoint or an equal split. It collapses invocation, final proposals, arbitral selection and enforcement. The initial Low/High menu is not the pair of final proposals submitted to the arbitrator. Different awards, costs or delays can change the comparisons and the equilibrium.

Weaker recapture and arbitration can therefore give the same low-fee payoff for different reasons. Under weaker recapture disagreement is still a blackout and the rival receives zero. Under arbitration disagreement is a protected process, and the rival's continuation changes too. The defence's alternative-input simulation is not an estimate of arbitration's effect.

### Thresholds and the restricted-menu limitation

If rejection gives `(a,0)`, Turner accepts both offers when `a < 10`; rejects Low and accepts High when `10 < a < 30`; and rejects both when `a > 30`. At **10 or 30**, indifference requires retaining the available optimal actions or stating a tie rule. In the middle interval the rival chooses High; below 10 it chooses Low; above 30 both offers end in disagreement and the rival is indifferent. Consequently, a reduction in recapture need not change the chosen offer unless it crosses a menu threshold. A continuous bargaining model can still predict a smaller positive fee increment without such a discrete switch.

With a fixed arbitration continuation `(a,b)`, `a < 10` makes both offers strictly acceptable to Turner, so the rival chooses Low. At Main's `a = 10`, Turner's Low action is tied. If Low is rejected, the rival compares its arbitration payoff `b` with the 70 from an accepted High. Main's **b = 90** therefore supports Low even on the reject-Low path; it cannot be replaced with the blackout rival payoff of zero without changing the game.

If every division of 100 were available, a rival proposer would offer Turner only enough to meet its continuation value, subject to the acceptance convention. With a zero fallback this approaches zero for Turner; with a fixed costless fallback of `(10,90)` and acceptance at indifference, `(10,90)` remains feasible. This protocol does not generate equal profits or solve a final-offer-arbitration game. The exact allocations depend on the offer set, timing, continuation assumptions and tie selection; the robust teaching point is that changing an off-path option can change the settlement.

## 3. Nash equilibrium, subgame perfection and Nash bargaining are different

A **Nash equilibrium** is a strategy profile in which neither player benefits from changing its own complete strategy while the other's is fixed. Turner's strategy is not simply “Accept”: it must say what happens after Low and after High. Write **AA**, **AR**, **RA** and **RR**, in that order of contingencies. For example, AR accepts Low but rejects High; RA rejects Low but accepts High.

A **subgame-perfect equilibrium** additionally requires optimal play in every subgame. Here that means Turner's action must be optimal after each observed offer, even an off-path offer. This eliminates profiles supported by an irrational instruction that is never tested along the proposed path. Indifference is different from irrationality: either tied action can be optimal.

The full normal forms below retain payoff order `(Turner-side owner, rival)` in every cell. These are the contingent-strategy representations of the same sequential game, **not** the retail-price matrices on M06–M07:

| Regime / rival offer | AA | AR | RA | RR |
|---|---|---|---|---|
| Pre / Low | (10,90) | (10,90) | (0,0) | (0,0) |
| Pre / High | (30,70) | (0,0) | (30,70) | (0,0) |
| Integrated / Low | (10,90) | (10,90) | (20,0) | (20,0) |
| Integrated / High | (30,70) | (20,0) | (30,70) | (20,0) |
| Weaker recapture / Low | (10,90) | (10,90) | (5,0) | (5,0) |
| Weaker recapture / High | (30,70) | (5,0) | (30,70) | (5,0) |
| Arbitration / Low | (10,90) | (10,90) | (10,90) | (10,90) |
| Arbitration / High | (30,70) | (10,90) | (30,70) | (10,90) |

The **pure** Nash and subgame-perfect profiles, before imposing Main's arbitration tie-selection convention, are:

| Regime | Pure Nash equilibria | Pure subgame-perfect equilibria |
|---|---|---|
| Pre | `(Low,AA)`, `(Low,AR)`, `(High,RA)` | `(Low,AA)` |
| Integrated | `(Low,RR)`, `(High,RA)` | `(High,RA)` |
| Weaker recapture | `(Low,AA)`, `(Low,AR)`, `(High,RA)` | `(Low,AA)` |
| Arbitration | `(Low,AA)`, `(Low,AR)`, `(Low,RA)`, `(Low,RR)` | `(Low,AA)`, `(Low,RA)` |

For example, before integration `(High,RA)` is Nash: given RA, switching to Low leads to rejection and gives the rival zero. Yet RA instructs Turner to reject Low for zero when accepting would yield 10. Subgame perfection removes that non-credible off-path instruction. Conversely, integrated `(Low,RR)` is Nash but relies on rejecting High for 20 instead of accepting 30. Arbitration's AR and RR profiles fail subgame perfection because they reject High for 10 instead of accepting 30; RA survives because rejecting Low is optimal **at a tie**.

Thus the first three regimes each have a unique pure-strategy SPE. The unselected arbitration game has two pure SPE, and also tied mixed continuations; **accept-on-tie selects `(Low,AA)`** for the active slides. It is incorrect to infer a unique unselected equilibrium from the fact that both pure SPE have the same payoff.

**Nash bargaining** is a different solution concept. It selects an agreement by dividing gains above disagreement according to specified weights and a feasible payoff set. It is not obtained by relabelling the tree's equilibrium. A connection to a strategic bargaining game requires additional assumptions about offers, timing and disagreement. The chapter uses bargaining to determine upstream fees and a separate retail model to determine downstream prices.[49] IV.A; Technical Appendix.

<a id="weighted-nash-bargaining"></a>

## 4. Deriving weighted Nash bargaining—and the apparently surprising 1 − alpha

Let total transferable agreement payoff be `T`. Let upstream and rival disagreement payoffs be `t_u` and `t_i`. Define `alpha` as **Turner’s upstream bargaining weight**, with `0 < alpha < 1`. If `S = T − t_u − t_i > 0`, individually rational agreement gives each side a non-negative gain over its fallback. The weighted Nash solution maximises

\[
(\pi_u-t_u)^\alpha(\pi_i-t_i)^{1-\alpha},
\qquad \pi_u+\pi_i=T.
\]

Taking logs and substituting `pi_i = T − pi_u` gives

\[
\max_{\pi_u}\;\alpha\log(\pi_u-t_u)
 +(1-\alpha)\log(T-\pi_u-t_i).
\]

The first-order condition is

\[
\frac{\alpha}{\pi_u-t_u}
 =\frac{1-\alpha}{T-\pi_u-t_i},
\quad\text{so}\quad
(1-\alpha)(\pi_u-t_u)=\alpha(\pi_i-t_i).
\]

The log objective is strictly concave on the positive-gain interval, so this interior condition determines the unique allocation:

\[
\boxed{\pi_u=t_u+\alpha S,\qquad
\pi_i=t_i+(1-\alpha)S.}
\]

Each party first receives its fallback, then its weighted share of the residual surplus. This derives the chapter’s weight convention rather than assuming that “equal bargaining” means equal total profit.[49] Technical Appendix, physical pp.8–9.

For a **separate supplementary calculation**, take `T = 100`, `alpha = 0.10` and initial fallbacks `(0,0)`. The Nash allocation is `(10,90)`. Raising only `t_u` to 20 leaves residual surplus 80, so upstream receives `20 + 0.10 × 80 = 28` and the rival receives `0.90 × 80 = 72`: **(28,72)**, not the offer game’s `(30,70)`. The invented weight is chosen to illustrate the distinction, not to estimate bargaining power or fit the deck. An initially matching `(10,90)` allocation does not make this continuous bargaining protocol the same model as the restricted offer game. The expert’s equal-weight assumption is an empirical calibration question, not something inferred from either teaching allocation.

Now increase only `t_u` by `h`, holding `T`, `t_i` and `alpha` fixed. Since upstream payoff can also be written

\[
\pi_u=\alpha T+(1-\alpha)t_u-\alpha t_i,
\]

we obtain

\[
\boxed{\Delta\pi_u=(1-\alpha)h.}
\]

The improved fallback directly adds `h`, but also reduces the residual surplus by `h`, of which upstream would have received `alpha h`. Its net gain is therefore `h − alpha h`. This is why the incremental fee contains **1 − alpha**, even though alpha is upstream strength.

Two comparative statics coexist. Holding fallbacks fixed, `∂pi_u/∂alpha = S > 0`: greater upstream weight increases its baseline payoff. But holding the fallback improvement `h > 0` fixed, `∂(Delta pi_u)/∂alpha = −h`: greater upstream weight makes that particular improvement add less. A supplier already extracting nearly all agreement surplus has little extra surplus to capture through a better fallback. This is a distributional effect, not fewer physical departures.

If total agreement payoff, rival fallback or weights also change, the simple increment is incomplete. For fixed alpha the more general change is `alpha Delta T + (1−alpha) Delta t_u − alpha Delta t_i`. If no positive residual surplus exists, the interior derivation does not establish a mutually beneficial agreement.

The chapter reports a net-consumer-benefit result at Turner weight **71% or more**, holding other assumptions fixed; it expressly says Carlton did not propose a specific replacement weight. This is sensitivity, not evidence that actual bargaining was 70/30, and 70% is not its stated threshold.[49] IV.C and endnote 19.

## 5. From recaptured subscribers to the wholesale-fee expression

The simplified case expression is

\[
\boxed{\Delta w_i=(1-\alpha)m\bar Ld_i.}
\]

Here `Delta w_i` is the **increment** in the rival’s wholesale carriage fee, not its full fee and not a household retail-price change. The chapter’s notation writes `d_i` as `gamma_id` and `m` as `p_d − c_d − w_d`. These are DIRECTV’s price minus direct and content costs under the appendix’s convention; one must preserve that convention rather than independently double-counting internal payments.[49] Technical Appendix.

An accounting route explains the denominator. If rival `i` has `D_i` subscribers and disagreement generates `G_i` relevant recaptured subscriber equivalents, the additional contribution is `h_i = m G_i`. Under the maintained bargaining assumptions, the upstream payoff increase is `(1−alpha)h_i`. Dividing by the rival subscriber base gives

\[
\Delta w_i=(1-\alpha)m\frac{G_i}{D_i},
\qquad \frac{G_i}{D_i}=\bar Ld_i.
\]

`m` is contribution per additional subscriber in the appropriate period. `Lbar` summarises the loss path in a discounted-equivalent object. `d_i` is the fraction of relevant departures recaptured by DIRECTV. Thus fewer departures, less DIRECTV diversion or less contribution per arrival each reduces this channel, other terms fixed.[49] Appendix, physical pp.8–9.

### Time units are part of the economics

The source reports wholesale fees in **dollars per rival subscriber per month** and describes `Lbar` through a constant annual subscriber-loss construction preserving present value. An annual-equivalent construction is not a raw monthly churn input. It summarises a path and requires consistent normalisation with the contribution measure and subscriber denominator. One must not simply multiply a monthly margin by an arbitrary annual percentage, or divide a source percentage by twelve without reconstructing its definition.[49] Appendix; [the model specification’s fee-expression and units discussion](MODEL-AND-VISUAL-SPEC.md).

A safe general formulation first values all incremental subscriber contributions over a common discounted horizon, then divides by consistently discounted rival subscriber-month exposure to obtain dollars per subscriber-month. The simple formula is a compression of those aligned objects. The retained materials do not provide a full independent unit reconstruction of the confidential implementation, so this companion does not manufacture one.

The trial’s **$1,324** and **$821** are customer **lifetime values**, from the older 2016 information and newer June 2017 information respectively, used in constructing subscriber contribution. They are not monthly margins.[46] P.142; dossier `03-court-outcome.md`, §3.

Conceptually, lifetime value has the form `sum over future months of discounted expected contribution, weighted by retention`, with acquisition or other costs handled according to the source definition. Converting it to a flow requires the actual retention, discounting and cost assumptions. Neither dividing by an invented lifetime nor inserting lifetime dollars directly as monthly `m` is legitimate. Acquisition losses, debt expense and falling corporate profits likewise do not identify the incremental contribution from one recaptured viewer.

### Departure, diversion and outside share have different denominators

**Departure** asks how many of the rival’s subscribers leave because Turner is unavailable. **Diversion** asks where those leavers go, conditional on departure. An **outside-option share** measures the weight assigned to no pay-TV service in a calibration or the stock of households using that option; it is not automatically either conditional probability.[49] IV.C; Appendix.

The chapter describes share-proportional diversion and roughly **10% versus 20% outside-good calibration shares**. Under that mapping, allowing more weight on the outside option can reduce the allocation to DIRECTV. But these figures do not mean that observed Turner-blackout leavers quit pay TV at those rates, and neither is DIRECTV’s diversion rate.[49] IV.C; dossier `02-defendants-economic-case.md`, §3.

The original report’s adjusted **9% Turner loss rate** appears on printed p.52, note 202; **9.4%** on printed p.128 is the Suddenlink/Viacom benchmark calculation. The chapter attributes 9.4% to the government departure assumption; the retained research does not fully reconcile versions. The defence’s **4.8%** is its downturn-adjusted Viacom/Suddenlink benchmark, not measured post-merger Turner loss.[55][49] Dossier `08-primary-report-checks.md`, §3; chapter IV.C.

Transporting a benchmark requires comparable content, viewers, duration, competitive alternatives and contemporaneous conditions. A fall in industry subscriptions can contaminate an uncontrolled blackout comparison. Conversely, a short-run investor statement cannot automatically replace a discounted permanent-loss object. Lower departure and lower diversion may both matter, but must not reduce the same loss twice through inconsistent denominators.

## 6. Double marginalisation: derive wholesale 6, retail 9, integrated retail 6

**Main deployment: M02 (derivation in preparation), M08 (EDM already in the net forecast), M18 (contracting alternative).**

This is a deliberately restrictive **successive-monopoly** example, not the differentiated television market. Let demand be

\[
Q(p)=Kp^{-3},\qquad K>0.
\]

Absolute price elasticity is 3. Upstream resource marginal cost is 4, downstream has no additional marginal resource cost, and firms use a linear per-unit wholesale charge `w`.

A monopolist facing effective marginal cost `c` maximises `(p−c)Kp^(−3)`. Its derivative is

\[
Kp^{-4}[p-3(p-c)]
 =Kp^{-4}(3c-2p).
\]

It is positive below `p = 3c/2` and negative above, establishing the optimum. Equivalently the Lerner condition is `(p−c)/p = 1/3`, giving markup multiplier **1.5**.

The separate retailer faces cost `w`, so `p(w)=1.5w`. The upstream firm anticipates quantity `K(1.5w)^(−3)` and maximises

\[
(w-4)K(1.5w)^{-3}.
\]

Apart from the positive constant `K(1.5)^(−3)`, its derivative is `w^(−4)(12−2w)`. Thus upstream chooses **w = 6**, after which retail price is **p = 9**. Integration instead maximises `(p−4)Kp^(−3)` directly and chooses **p = 6**. The consistent chains are therefore **resource cost 4 → wholesale 6 → retail 9**, versus **resource cost 4 → integrated retail 6**.

Resource cost does not disappear. What disappears is the extra marginal-pricing distortion from an external wholesale markup. Quantity rises because demand slopes downward. But this demonstration assumes monopoly at each level, constant elasticity, no other downstream costs and full joint maximisation. It cannot be added numerically to the unrelated retail matrix or used to assert the actual merger cut bills by three dollars.[49] III–IV.A; [the model specification’s successive-markup example](MODEL-AND-VISUAL-SPEC.md).

### Can a contract achieve the same result without ownership integration?

A **two-part tariff** charges `wQ + F`: a variable payment plus a fixed fee. Set `w = 4`. The retailer then chooses `p = 6`, exactly the integrated price, since the fixed fee does not alter its marginal decision. The upstream supplier recovers part of the resulting joint surplus through `F` instead of distorting the per-unit charge.

Participation still matters. Let separate-ownership profits be `pi_u^S` and `pi_r^S`, and joint profit at the integrated price be `Pi^I`. With variable charge equal to resource cost, the supplier receives `F` and the retailer receives `Pi^I−F`. Both can accept if

\[
\pi_u^S\le F\le \Pi^I-\pi_r^S.
\]

Such an interval exists when coordination creates sufficient surplus. This is a contracting counterfactual, not evidence that Turner used this arrangement or could implement it costlessly. Risk, information, monitoring, liquidity, bargaining and linked contractual clauses may prevent a feasible fixed fee. The economic test of **merger-specificity** is whether a practical no-merger contract could obtain the claimed benefit, not whether a textbook contract can be imagined.

Shapiro discusses precisely this distinction and reports that he credited some Turner/DIRECTV EDM as merger-specific after reviewing actual per-subscriber contracting practices. The existence of a theoretical two-part tariff alone did not lead him to reject it.[41] Printed pp.322–323; local capture lines 942–1021. The chapter says EDM’s existence in this case was not disputed, only its magnitude.[49] IV.A.

## 7. Retail price competition: a separate, checked matrix

**Main deployment: M06 before the cost change; M07 after it.**

The bargaining model does not itself determine consumer bills. To illustrate a downstream channel, distributors A and B simultaneously choose retail prices from **{8,10}**, with

\[
q_A=13-p_A+0.25p_B,\quad
q_B=13-p_B+0.25p_A,\quad
\pi_j=(p_j-c_j)q_j.
\]

These invented demand functions make products substitutes: a higher rival price raises own demand. A’s cost remains 2. B’s rises from 2 to 4. Payoff order now means **(A retail profit, B retail profit)**, not Turner and rival.

| Before: costs (2,2) | B = 8 | B = 10 |
|---|---|---|
| A = 8 | **(42,42)** | (45,40) |
| A = 10 | (40,45) | (44,44) |

At prices `(8,8)`, each sells 7 and earns `(8−2)×7 = 42`. A prefers 8 against B’s 8 because 42 exceeds 40, and against B’s 10 because 45 exceeds 44. Symmetrically B also prefers 8 against either action. The unique pure Nash equilibrium is **prices (8,8)**.

| After: costs (2,4) | B = 8 | B = 10 |
|---|---|---|
| A = 8 | (42,28) | **(45,30)** |
| A = 10 | (40,30) | (44,33) |

A’s comparisons are unchanged. B now prefers 10 against A’s 8 because 30 exceeds 28, and against A’s 10 because 33 exceeds 30. Thus the unique pure equilibrium is **prices (8,10)**, with profits **(45,30)**. At that equilibrium, A sells 7.5 and B sells 5: multiplying their margins of 6 by those quantities checks the selected cell.

This demonstrates how an increased rival input cost can change its retail best response and benefit its competitor. It does **not** estimate pass-through. The apparent matching two-unit changes in B’s cost and selected price are properties of this discrete menu, not evidence of general dollar-for-dollar pass-through. A remains at 8 because only two prices are available; continuous-price strategic responses need not look like this.

More generally, an interior price setter satisfies `q_i + (p_i−c_i)∂q_i/∂p_i = 0`. The response to costs depends on demand slope and curvature and on rivals’ responses. With differentiated competition one must solve those conditions together. The actual government analysis also included DIRECTV’s efficiency incentive, which this matrix deliberately omits.[49] IV.A. Its profits cannot be summed with the offer game’s fixed 100, and arbitration cannot be said to restore B’s cost exactly to 2 without a separate assumption.

## 8. Actual baseball arbitration versus the collapsed leaf

**Main deployment: explain the institution on M11 before applying the assumed continuation on M12.**

The historical commitment was an irrevocable offer of final-offer arbitration to approximately 1,000 distributors, described as exercisable over seven years and covering Turner programming, not HBO. At an impasse, an eligible distributor could invoke the option; carriage continued pending arbitration. The trial describes existing terms during the proceeding subject to a later payment **true-up**, not a permanent price freeze.[7][46] Appeal pp.11, 22–23; trial p.41; dossier `03-court-outcome.md`, §4.

Each side submits a final proposal; the arbitrator selects **one** proposal rather than averaging them. The defendants’ answer describes the selection criterion as fair market value. That pleading supplies primary evidence of the proposed design, while the appeal independently describes irrevocability and continued carriage.[54][7] Answer p.5, paragraph 8; appeal pp.11, 22–23.

The tree’s initial Low/High offers are not these final arbitration proposals. Its **(10,90)** leaf collapses invocation, offer preparation, selection and enforcement into one assumed continuation value, with **zero costs and no payoff-reducing delay** for the illustration. It does not solve the arbitrator’s information problem or the parties’ strategic final bids. After Low, acceptance and arbitration give Turner the same 10, so the selected accept-on-tie path and the alternative arbitration path must remain distinct. Final-offer rules can discourage extreme bids when extremity increases the chance of losing, but neither that intuition nor “fair market value” implies equal firm profits.

This was Turner’s contractual offer: the DOJ did not accept it as an agreed remedy, and it was not a court-imposed settlement or divestiture.[7][46] Appeal pp.11, 22–23; trial pp.41, 149–150.

The commitment can constrain a profit-maximising integrated firm because rejection no longer necessarily generates the same blackout recapture. Its availability may affect a negotiated settlement even without an observed arbitration—just as an available blackout can affect a fee without occurring. AT&T could rationally offer a constraint to help secure clearance for a still-worthwhile merger; this is an incentive interpretation, not a claim that arbitration improves its bargaining profit conditional on already being integrated.

Protection must nevertheless be usable, enforceable and relevant in scope and duration. Costs or delay could reduce its value. A benchmark drawn from unsuitable or already affected contracts might fail to reproduce the no-merger bargain. DOJ raised benchmark and virtual-distributor bundle objections; these remain objections to test, not proven defects.[52] Printed p.25, note 21; dossier `02-defendants-economic-case.md`, §5.

The retained record does not establish the full executed agreement, every eligibility condition, operative expiry or surviving successor rights. Historical seven-year protection cannot be asserted to operate today. Turner protection is not permanent separation and does not automatically cover HBO, all quality changes or every future format. These limits explain why replacing one leaf is useful pedagogy but insufficient institutional evaluation.

## 9. Repeated games, linked bargains and equilibrium feedback

**Main deployment: M18; distinguish its dynamic argument from M14’s shrinking-market recapture argument.**

Actual negotiations recur, but repetition alone does not refute Nash bargaining. A party may reject today and bargain tomorrow rather than commit never to agree. Shapiro supplies alternating-offer and recursive arguments under which, as bargaining intervals shrink, payoffs converge to a Nash solution using discounted never-agree payoffs. That supports the relevance of long-horizon disagreement values without predicting that a permanent blackout actually happens.[41] Printed pp.310–311; dossier `05-critical-evaluation.md`, §3.

Future consequences can restrain opportunism if today’s gain sacrifices valuable future business. They can also support tougher demands, reputation for resistance or coordinated high prices. To claim a reputation effect, specify the current deviation, monitoring, future responses and discounted loss that makes the response credible. A generic continuation has the form `current flow payoff + beta × expected future value`; **beta**, the discount factor, is not **alpha**, the bargaining weight. No case-specific discount factor or reputation strategy is estimated here.

Bargains are also linked. An MFN clause can tie one distributor’s terms to contracts elsewhere, making a concession more expensive than its bilateral transfer. Retention discounts during lost carriage may reduce departures while sacrificing margin. Retail prices change subscriber counts; changed counts alter bargaining gains. These features require revised payoffs or jointly solved conditions, not the assertion that complexity automatically helps the defence.[49] IV.D.

Shapiro acknowledges that calculating some RRC and EDM components at pre-merger rather than equilibrium prices was “not fully correct”; the associated discussion says the direction of a fully consistent correction is difficult to determine.[41] Printed p.329. Thus a substantive objection names the omitted feedback and tests its magnitude. It does not replace an uncomputed model with a confidently favourable sign.

## 10. Sensitivity, observed outcomes and what the case actually establishes

**Main deployment: M08 (original forecast), M10 (alternative scenario), M13–M14 (inputs and industry), M15 (observed chart), M17 (judgment).**

The original report predicts an average Turner wholesale increase of **$0.76 per rival subscriber per month**, or **16.2%**. Figure 15 predicts DIRECTV retail **−$0.26**, rivals **+$0.22 to +$0.60**, and overall **+$0.27 per subscriber per month**, relative to no merger—not nominal changes over calendar time.[55] Printed p.60 and Figure 15, p.68; dossier `08-primary-report-checks.md`, §1.

The chapter reports a joint alternative-assumption average retail forecast of **−$0.48**. This is not an observed treatment effect, an uncertainty interval or the causal effect of arbitration. The trial’s **−$0.52** combined scenario is separately sourced and remains unreconciled; it must not be explained away as rounding. Shapiro’s later article also describes a different rebuttal-report wholesale specification, which must not silently replace the original.[49][46][41] Chapter IV.C; trial p.120, note 38; Shapiro printed p.320.

Sensitivity teaches which assumptions are load-bearing. It does not determine which parameter combination is true. A credible alternative should fit baseline behaviour, use consistent units and plausible jointly varying inputs, and state its horizon. The original report explicitly recognised staggered contract expirations in note 223; the criticism is not complete ignorance of contracts, but the distinction between recognising delay and quantitatively incorporating actual renewals into a forecast.[55] Printed p.60; original-report checks §2.

M15 reproduces the chapter’s **Figure 2, “Affiliate Revenue Index (2014=100)”**. Turner rises through 2019 and falls in 2020; the other-basic-cable comparison, excluding NBCU, continues rising. The chapter’s Figure 1 separately labels its series in dollars per subscriber per month. Neither graph is a household bill or a verified constant-quality price for every carriage contract. That is descriptive evidence relevant to a large obvious wholesale-increase narrative. It does not isolate the merger’s causal effect, and the charts do not supply exact observation values for reconstruction.[49] V.B.2, Figures 1–2; dossier `04-retrospective-evidence.md`, §4.

A proper test needs a counterfactual path, comparable products and an exposure horizon. Changing quality, content rights, bundles, renewal timing or measurement can affect an aggregate series; these are possible confounders to investigate, not established explanations. The chapter’s account of no Turner blackouts is time-bounded and explicitly supplies no new departure-rate evidence. No blackout therefore neither validates 4.8% nor falsifies the higher loss estimate.[49] V.B.1–2.

It helps to distinguish three potential outcomes. Let `Y(m,a)` denote the relevant price or welfare with integration status `m` and access protection `a`. The package effect is `Y(1,1)−Y(0,0)`; unprotected integration is `Y(1,0)−Y(0,0)`; protection conditional on integration is `Y(1,1)−Y(1,0)`. Algebra gives

\[
Y(1,1)-Y(0,0)
=[Y(1,0)-Y(0,0)]+[Y(1,1)-Y(1,0)].
\]

Even an excellent estimate of the package does not separately identify the two components without further variation or assumptions. Effective protection can offset a real underlying harm mechanism. Conversely, weak underlying incentives could produce benign outcomes even with little remedial effect. This is the central identification limit, developed locally in `04-retrospective-evidence.md`, §1.

Ford’s Comcast/NBCU comparison does not detect systematic fee increases under that transaction’s conditions; it estimates a package including protections, not arbitration’s isolated effect. Statistical non-significance is not proof of exactly zero or exclusion of material harm.[50] Printed pp.11–22; dossier `04-retrospective-evidence.md`, §2. The recovered 2022 Carlton article is by the same defence author team; its econometric tables concern Comcast, while its Turner evidence is principally descriptive. Later publication is not independent Turner identification.[57] Local `aftermath-20261108/later-studies/NOTE.md`, §§1–4.

### Why clearance does not reject the theoretical mechanism

The appeal explicitly states that the trial accepted Nash bargaining generally but rejected its specific prediction on the evidence credited. It also identifies arbitration and contracts as relevant omitted institutions. Its clear-error review was not a fresh estimation of every parameter or an experimental measure of consumer welfare.[7] Pp.16–18, 32–34; dossier `03-court-outcome.md`, §§1, 4 and 6.

There are therefore several distinct reasons the outcome cannot refute the mechanism: the theory is conditional; the inputs and forecast were disputed; the implemented transaction changed disagreement through protection; threats can work off-path; and the retrospective record does not identify unrestricted integration. A court’s finding that the presented case did not establish harm cannot logically prove that improved disagreement payoffs never raise agreed fees. The chapter itself accepts the theoretical mechanism in appropriate circumstances.[49] VI.

## 11. Consumer welfare, producer welfare and a conditional conclusion

**Main deployment: M16 (producer-payoff limit), M17 (firm-versus-consumer saving), M19 (conditional group view).**

Producer profit, consumer surplus and total surplus answer different questions. A wholesale payment redistributes money between firms; its welfare importance also depends on induced prices, output, quality and investment. An internal cost reduction may increase profits, benefit households through lower prices or improve quality. It is not automatically a consumer saving. The appeal specifically corrects **$352 million** as savings to AT&T, not consumers, only part of which would pass through.[7] Pp.33–34.

On **M16**, selected firm payoffs sum to 100 in every regime because the example fixes that total. Moving from **(30,70)** to **(10,90)** redistributes producer payoff; it does not calculate consumer surplus. The assumed costless arbitration continuation also sums to **100**. Under accept-on-tie it stays off-path; under `(Low,RA)` it is reached and delivers the same producer payoff. Neither path measures actual industry totals, resource efficiency or household outcomes, and neither allocation implies equal bargaining weights.

The retail matrix supplies quantities and profits but no complete welfare calculation; no consumer-surplus number should be invented from its cells. The successive-monopoly example establishes an isolated price and output channel under its assumptions, not this case’s net result. Actual welfare assessment requires quality-adjusted effective prices, household substitution, access, relevant costs and a consistent time horizon.

A favourable average can conceal harm to particular rivals’ customers, locations or bundles. Independent regional-sports modelling shows that efficiencies and rival-fee increases can coexist, with heterogeneous welfare outcomes; that is evidence about those settings, not an AT&T treatment estimate.[51] Printed pp.932–938; dossier `04-retrospective-evidence.md`, §5. Likewise, corporate acquisition failure does not identify consumer harm or benefit: integration costs, financing and strategic disappointment can outweigh market-power rents, or a profitable merger may reflect genuine efficiencies.

The defensible policy judgment is **conditional support for clearance with credible, usable, appropriately benchmarked and sufficiently durable access protection, alongside verified efficiencies and downstream consumer benefits**. It is a judgment about the protected package, not an unconditional presumption for vertical mergers. It weakens if invocation is hollow, benchmarks are unsuitable, protection misses relevant products or renewals, or claimed EDM could practically be achieved without integration. It also requires attention to quality, choice, entry and innovation rather than treating a fee graph as the whole welfare test.

The case’s durable lesson is demanding but balanced: test the calibration and actual institutions, do not confuse a forecast with an observation, and do not infer harmless unrestricted ownership from apparently benign protected outcomes. The supplied evidence supports scrutiny of the original quantitative prediction more strongly than it supports a uniquely identified favourable consumer effect.

## 12. Main slide reading map

The sequence below is the active visible show, not the order of this longer study document. Physical positions are those in the reconciled PPTX. Full speaker/seconds/course deployment is in [Lecture connections, Main deployment](LECTURE-CONNECTIONS.md#10-slide-by-slide-deployment-main-based-reconciled-deck).

| Main ID / physical | Topic | Developed economics here |
|---|---|---|
| T01 / 1 | Title and question | Reading contract; mechanism versus forecast versus finding |
| M01 / 2 | Case and vertical chain | §1 |
| M02 / 3 | Successive markups / EDM | §§1, 6 |
| M03 / 4 | Differentiation and bargaining power | §§1, 5, 7 |
| M04 / 5 | Pre-merger offer game | §§2–3 |
| M05 / 6 | Post-merger recapture | §§1–5 |
| M06 / 7 | Retail pricing before | §7 |
| M07 / 8 | Retail pricing after B’s cost rise | §7 |
| M08 / 9 | Original net forecast and four-factor expression | §§4–6, 10–11 |
| M09 / 10 | Weaker recapture | §§2–3, 5 |
| M10 / 11 | Alternative retail forecast | §§5, 10 |
| M11 / 12 | Real final-offer arbitration | §8 |
| M12 / 13 | Re-solved arbitration tree and tie | §§2–3, 8 |
| M13 / 14 | Four disputed inputs | §§4–5, 10 |
| M14 / 15 | Shrinking market | §§5, 9–10 |
| M15 / 16 | Affiliate Revenue Index | §10 |
| M16 / 17 | Four regimes and producer-payoff limit | §§2–3, 11 |
| M17 / 18 | Court result and limits | §§10–11 |
| M18 / 19 | Dynamics, coverage and contracting tests | §§6, 8–9 |
| M19 / 20 | Conditional final judgment | §§10–11 |

## Local reading map and unresolved ambiguities

Paths below are relative to this companion; numbered source IDs retain the inherited source ledger’s identities and refer to original sources, not new registrations for dossier summaries. This is a reconciliation of existing evidence, not new web research or a replication. The earlier economics/retrospective dossiers retain some superseded access-gap wording; use the original-report supplement for report-version distinctions and the later-study note for the recovered published article, without treating those updates as independent causal identification.

- [Assigned chapter](../../Micro%202%20Group%20Project%20-%20Chapter%205.md): II–IV for structure and mechanisms; IV.C and note 19 for assumptions; IV.D for institutions; V for descriptive outcomes; Technical Appendix, physical pp.8–9, for weights and fee formula.[49]
- [Defendants’ economic case](../../research-at-t-time-warner/02-defendants-economic-case.md), §§2–6: bargaining derivation, measurement, EDM, arbitration and feedback.[41][49][54]
- [Court outcome](../../research-at-t-time-warner/03-court-outcome.md), §§1–6: exact limits of the judgment, lifetime values, interim carriage and consumer-savings correction.[7][46]
- [Retrospective evidence](../../research-at-t-time-warner/04-retrospective-evidence.md), §§1–5: package identification, Ford, Turner graphs and regional-sports evidence.[49][50][51]
- [Critical evaluation](../../research-at-t-time-warner/05-critical-evaluation.md), §§2–8: strongest opposing arguments, repeated games, symmetric internalisation and welfare boundaries.[41][49]
- [Original-report checks](../../research-at-t-time-warner/08-primary-report-checks.md), §§1–4: original forecasts, note 223, Turner/Viacom distinction and broader evidence base.[55]
- [Later-study note](../../research-at-t-time-warner/aftermath-20261108/later-studies/NOTE.md), §§1–4 and 6: recovered publication versus independent identification; unresolved protection horizon. Its own citation namespace is separate: this companion uses inherited ID 57 for the published article.[57]

**Unresolved, not silently repaired:** original-report Turner 9% versus chapter-attributed 9.4%; chapter −$0.48 versus trial −$0.52 specifications; full conversion of confidential subscriber-value/loss objects into consistent monthly fees; complete arbitration terms and surviving rights; actual renewal schedules; and independently identified consumer effects. None is filled with invented data. The active offer-game normal forms, pure equilibrium sets, retail matrices and markup prices have been independently recalculated for this edition. This verifies the teaching arithmetic and equilibrium logic, not empirical inputs. Original `complete-pack` documents remain unchanged provenance, not active deployment instructions.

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

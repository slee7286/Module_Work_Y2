# Slide-by-slide reconstruction of the proposed presentation

This is the complete content blueprint, not an edited or generated PowerPoint. It contains exact visible copy, visual instructions, proposed scripts, transitions and source locators. All scripts are recommendations, not approved statements by the named speakers. Use the [model/visual specification](MODEL-AND-VISUAL-SPEC.md) for exact values and geometry.

The assessed main sequence is T00 plus R01–R14. Backup modules B01–B06 are not timed main slides. Some modules need more than one appendix slide to remain legible; no fixed total backup slide count is promised.

## Running order and timing

| Slot | Title | Speaker | Seconds | Script words |
|---|---|---|---:|---:|
| T00 | AT&T / Time Warner | Joel | 20 | 45 |
| R01 | Who bargains with whom? | Joel | 45 | 93 |
| R02 | Before the merger | Joel | 100 | 160 |
| R03 | A better fallback | Jack | 60 | 111 |
| R04 | From wholesale cost to retail price | Jack | 45 | 88 |
| R05 | One less markup | Jack | 60 | 106 |
| R06 | What baseball arbitration does | Ethan | 45 | 94 |
| R07 | Changing the fallback | Ethan | 60 | 107 |
| R08 | Two different challenges | Ethan | 60 | 104 |
| R09 | What the court decided | Siheon | 45 | 85 |
| R10 | Which inputs change the prediction? | Siheon | 65 | 122 |
| R11 | What happened to Turner's fees? | Siheon | 65 | 112 |
| R12 | Our judgment | Matteo | 55 | 109 |
| R13 | What would weaken our argument? | Matteo | 65 | 121 |
| R14 | What this case teaches | Matteo | 55 | 137 |

Planned speech/visual blocks plus handovers: 14:25; reserve: 35 seconds. These are not measured rehearsal times. Word counts exclude transitions, which should fit within each block. Four five-second handovers are additional. The assignment prohibits notes/handheld devices, so scripts are for preparation.[58]

Speaker allocations: Joel: 165 seconds; Jack: 165 seconds; Ethan: 165 seconds; Siheon: 175 seconds; Matteo: 175 seconds.

## T00 — AT&T / Time Warner

**Speaker:** Joel · **Target:** 20 seconds · **Baseline physical slide(s):** 1

### Exact visible copy

- Can vertical integration lower costs without raising rivals' costs?
- Joel · Jack · Ethan · Siheon · Matteo

### Visual construction

Title-only layout. No chronology, stock photograph or corporate-logo wall. Use the subtitle as the question the ending must answer.

### Proposed spoken explanation

Our question is whether combining a channel supplier with a distributor lowers costs, raises rivals' costs, or does both. We will follow one bargaining game before and after the merger, show how arbitration changes it, and then explain the court outcome and our own judgment.

**Transition:** First, who is bargaining with whom?

**Course anchors:** M01, M04. Read the lecture companion for exact passages and taught-versus-extension boundaries.

**Provenance:** original teaching illustration or proposed framing; no empirical case estimate is claimed.

## R01 — Who bargains with whom?

**Speaker:** Joel · **Target:** 45 seconds · **Baseline physical slide(s):** 4, 5

### Exact visible copy

- Turner supplies channels
- DIRECTV / U-verse and rivals distribute them
- Households buy subscriptions
- Vertical merger: supplier and one distributor share an owner

### Visual construction

Market-map layout. Turner top, AT&T distribution and rival distributor middle, households bottom. Arrows distinguish wholesale carriage fee from retail subscription. Enclose Turner and both AT&T businesses shown in the post-merger boundary. Keep HBO outside the highlighted channel bundle. Add a small label: 'Few large distributors; entry barriers alleged by DOJ'.

### Proposed spoken explanation

Turner supplies channels to distributors. DIRECTV, U-verse and rival distributors package those channels for households. A distributor pays Turner a wholesale carriage fee; the household pays a retail subscription. The merger brings Turner and AT&T's distribution businesses under common ownership. It does not directly remove a competing distributor. But common ownership can still change bargaining incentives. In a market with a few large distributors and entry barriers, the important question is where customers could go if their distributor lost Turner. We therefore need the players' alternatives, not just the label vertical merger.

**Transition:** Start with the same negotiation before common ownership.

**Course anchors:** M02, M06, M21. Read the lecture companion for exact passages and taught-versus-extension boundaries.

### Evidence for the case statements

- Source [49].
- Source [7].

Locator: Chapter II; appeal p.6 for accepted market and competitive context.

## R02 — Before the merger

**Speaker:** Joel · **Target:** 100 seconds · **Baseline physical slide(s):** 6

### Exact visible copy

- Rival offers Low or High; Turner observes and replies
- Accepted Low = (50,50); accepted High = (60,40)
- Either rejection = (0,0)
- Backward induction: accept both → offer Low

### Visual construction

Full tree with fixed coordinates defined in the visual spec. Root: Rival offers. Low left, High right. Each goes to a separate Turner node with Accept/Reject branches. Payoffs ordered Turner-side, rival. Highlight both acceptance best responses, then the Low path. Large visible disclosure: 'Illustrative profit units, not estimated prices'.

### Proposed spoken explanation

Our teaching game has two players. The rival distributor makes a low or high fee offer, and Turner sees the offer before accepting or rejecting it. The first payoff belongs to Turner, the second to the rival. A low accepted offer gives fifty each. A high accepted offer gives Turner sixty and the rival forty. Rejection gives zero each in this normalised example; zero is not an estimate of real blackout earnings. Solve backwards. After a low offer, Turner prefers fifty to zero, so accepts. After a high offer, it prefers sixty to zero, so also accepts. Knowing both responses, the rival compares the payoff from the two accepted offers: fifty under Low and forty under High. It chooses Low. So the selected outcome is fifty, fifty. We need those off-path responses as well as the final path: they tell us whether the rival's expectation is credible. These numbers illustrate the protocol, not an estimated Nash-bargaining split in the case.

**Transition:** Jack now changes just what rejection is worth after integration.

**Course anchors:** M21, M25. Read the lecture companion for exact passages and taught-versus-extension boundaries.

**Checked model reference:** `offer_games.pre_merger` in [model checks](support/pack-verification.json).

**Provenance:** original teaching illustration or proposed framing; no empirical case estimate is claimed.

## R03 — A better fallback

**Speaker:** Jack · **Target:** 60 seconds · **Baseline physical slide(s):** 7

### Exact visible copy

- Same offers and timing
- Either rejection now = (55,0)
- Turner: reject Low, accept High
- Rival: High gives 40; rejected Low gives 0

### Visual construction

Same tree geometry and accepted leaves as R02. Change both rejection leaves to (55,0); highlight net recapture in the changed fallback. Show the comparison 55 > 50 and 60 > 55 next to Turner nodes. Selected path ends at (60,40). Keep payoff-order and illustration disclosures.

### Proposed spoken explanation

After integration, some customers leaving a rival without Turner could move to DIRECTV. That offsets some lost licensing and advertising income, improving the integrated owner's disagreement payoff. In our illustration, rejection now gives that owner fifty-five rather than zero. Turner therefore rejects Low, because fifty-five beats fifty, but accepts High, because sixty beats fifty-five. The rival anticipates this. Offering Low now gives it zero, while High gives it forty, so it chooses High. That is the sense in which it is pushed into paying more. There is no blackout on the selected path: the changed threat affects the agreement. The fifty-five is an assumed net continuation payoff, not measured recapture revenue.

**Transition:** A higher wholesale charge can then change the rival's retail pricing.

**Course anchors:** M25. Read the lecture companion for exact passages and taught-versus-extension boundaries.

**Checked model reference:** `offer_games.post_merger` in [model checks](support/pack-verification.json).

### Evidence for the case statements

- Source [7].
- Source [49].

Locator: Appeal pp.18–23; chapter III and Appendix.

## R04 — From wholesale cost to retail price

**Speaker:** Jack · **Target:** 45 seconds · **Baseline physical slide(s):** 7, 8

### Exact visible copy

- Different game: A and B choose retail prices simultaneously
- B's cost 2 → 4; A's cost stays 2
- Checked equilibrium: (8,8) → (8,10)
- Illustrates cost pressure, not actual pass-through

### Visual construction

Two checked 2×2 matrices from model spec section 4. Order is (A retail profit, B retail profit), not the bargaining order. Underline each player's best responses. Highlight (8,8) in the first and (8,10) in the second. Put demand equations only in backup B06.

### Proposed spoken explanation

This is a different game: two distributors choose retail prices at the same time. With both costs at two, each prefers price eight, giving equilibrium eight, eight. Now B's input cost rises to four. If A charges eight, B earns twenty-eight at price eight but thirty at price ten. B changes its best response; A still chooses eight. The new equilibrium is eight, ten. This shows how an input-cost increase can reach customers through strategic pricing. It does not estimate the actual fee increase or imply dollar-for-dollar pass-through.

**Transition:** But integration also creates an incentive pushing costs the other way.

**Course anchors:** M21, M23. Read the lecture companion for exact passages and taught-versus-extension boundaries.

**Checked model reference:** `retail_baseline; retail_higher_rival_cost` in [model checks](support/pack-verification.json).

**Provenance:** original teaching illustration or proposed framing; no empirical case estimate is claimed.

## R05 — One less markup

**Speaker:** Jack · **Target:** 60 seconds · **Baseline physical slide(s):** 8

### Exact visible copy

- Separate: cost 4 → wholesale 6 → retail 9
- Integrated: cost 4 → retail 6
- A cost-saving channel, not the net case result
- Original net retail forecast: +$0.27 / subscriber / month

### Visual construction

Two horizontal markup chains. Use the constant-elasticity illustration, not another scale. Label assumptions succinctly: 'Successive monopolies; elasticity 3; linear wholesale pricing'. Put the forecast in a separate source-labelled strip, not as a calculation from 9→6. Footnote: 'relative to no merger; original expert-report specification'.

### Proposed spoken explanation

Separate firms each add a markup. In this simplified example, resource cost four becomes wholesale six and retail nine. An integrated owner internalises both margins and chooses retail six. This uses successive monopolies and constant-elasticity demand; it is not our TV-market forecast. A two-part contract can also remove that distortion under restrictive assumptions, so the real efficiency must be established. The original government expert's average retail forecast was a twenty-seven-cent monthly increase relative to no merger, after combining the model's upward and downward channels. That forecast is not the same as the seventy-six-cent wholesale increase charged to rival subscribers. The net consumer question needs both channels.

**Transition:** Ethan introduces a contractual option that changes the alleged harmful channel itself.

**Course anchors:** M05, M09. Read the lecture companion for exact passages and taught-versus-extension boundaries.

**Checked model reference:** `double_markup` in [model checks](support/pack-verification.json).

### Evidence for the case statements

- Source [55].
- Source [41].
- Source [49].

Locator: Original report printed pp.60,68 / physical pp.66,74; Shapiro2021 pp.322–323.

## R06 — What baseball arbitration does

**Speaker:** Ethan · **Target:** 45 seconds · **Baseline physical slide(s):** 9

### Exact visible copy

- Impasse → eligible distributor invokes option
- Turner carriage continues during the proceeding
- Each side submits a final proposal
- Arbitrator chooses one; binding award and payment true-up

### Visual construction

Four-step process rather than another tree. Clearly distinguish the final proposals inside arbitration from the tree's initial Low/High offers. Bottom line: 'Historical seven-year offer; not a permanent price freeze or automatic equal split'.

### Proposed spoken explanation

Arbitration is an alternative way to settle an impasse. Under the offered arrangement, an eligible distributor could invoke it while Turner channels continued to be carried. Each side submits a final proposal, and the arbitrator selects one under the applicable criterion. That is baseball arbitration: not averaging the two offers and not dividing profits equally. The award is binding, with payments adjusted afterwards. This matters because the rival need not immediately lose Turner while the dispute is resolved. The historical offer ran for seven years; it was not a promise of permanently frozen fees.

**Transition:** We can now show the changed continuation option in the same tree.

**Course anchors:** M25. Read the lecture companion for exact passages and taught-versus-extension boundaries.

### Evidence for the case statements

- Source [54].
- Source [46].
- Source [7].

Locator: Defendants' answer para.8; trial p.41 and pp.149–150; appeal pp.11,22–23,32–33.

## R07 — Changing the fallback

**Speaker:** Ethan · **Target:** 60 seconds · **Baseline physical slide(s):** 9

### Exact visible copy

- Assume arbitration continuation = (45,45)
- Turner accepts Low: 50 > 45
- Rival prefers accepted Low: 50 > 40
- Outcome returns to (50,50) in this example

### Visual construction

Same tree as R02/R03. Both rejection leaves become (45,45). Label the leaf 'assumed continuation after procedure costs/delay'. Do not depict the arbitrator as choosing between the root Low and High branches. Both Turner best responses are Accept. Disclosure: 'Equal outcome depends on this offer menu and continuation assumption'.

### Proposed spoken explanation

Collapse the arbitration process into an assumed continuation payoff of forty-five each, after costs and delay. That is our teaching assumption, not a measured award. Turner now prefers accepting fifty to continuing for forty-five, and it also accepts the high offer. The rival therefore chooses Low and the outcome returns to fifty, fifty. Arbitration is not reached on this path; the credible alternative changes the bargain. The accepted total remains one hundred because we hold agreement profit fixed. That says nothing about actual industry profits or consumer welfare. And with unrestricted offers, the rival need not offer exactly fifty: the equal split depends on our restricted menu.

**Transition:** A different institution is not the same argument as smaller recapture inputs.

**Course anchors:** M25. Read the lecture companion for exact passages and taught-versus-extension boundaries.

**Checked model reference:** `offer_games.arbitration` in [model checks](support/pack-verification.json).

### Evidence for the case statements

- Source [7].
- Source [46].

Locator: Appeal pp.22–23,32–33; actual procedure not a calibration of our leaf.

## R08 — Two different challenges

**Speaker:** Ethan · **Target:** 60 seconds · **Baseline physical slide(s):** 10

### Exact visible copy

- Calibration: a smaller recapture gain weakens the blackout fallback
- Institution: arbitration replaces the relevant continuation process
- Chapter alternative forecast −$0.48 is a model output, not an arbitration estimate
- A robust forecast must describe the implemented transaction

### Visual construction

Two clearly labelled routes, not one blended number: 'Lower recapture, no arbitration' using rejection (45,0), and 'Arbitration continuation' using (45,45). Use small changed-leaf callouts, not two complete new full trees. Keep the same accepted offers. Forecast strip labels chapter−0.48 vs trial−0.52 as distinct specifications; detailed table in B02.

### Proposed spoken explanation

The defence had two different arguments. First, the blackout gain may be smaller: fewer customers leave, fewer reach DIRECTV, or each is worth less. In our separate lower-recapture version, the rejection payoff falls to forty-five, zero, and Low is accepted. Second, an enforceable arbitration option changes the continuation process, rather than merely lowering an estimate inside the blackout model. The chapter's forty-eight-cent predicted retail saving is an alternative-input simulation, not an estimate of arbitration's effect; the trial reports a separate fifty-two-cent scenario. Neither is observed consumer savings. A forecast of an unrestricted merger cannot simply be treated as a forecast of the protected transaction.

**Transition:** Siheon now separates what the court decided from what the later evidence shows.

**Course anchors:** M01, M25. Read the lecture companion for exact passages and taught-versus-extension boundaries.

**Checked model reference:** `offer_games.lower_recapture` in [model checks](support/pack-verification.json).

### Evidence for the case statements

- Source [49].
- Source [46].
- Source [7].

Locator: Chapter IV.C; trial pp.119–120 n.38; appeal pp.32–34.

## R09 — What the court decided

**Speaker:** Siheon · **Target:** 45 seconds · **Baseline physical slide(s):** 11

### Exact visible copy

- 2018: injunction denied; 2019: affirmed
- The predicted leverage increase was not established on the accepted record
- Disputed calibration · actual contracts · earlier-merger evidence
- Not a finding of zero consumer harm

### Visual construction

Compact two-date strip plus one central causal chain. Mark the disputed inference between common ownership and the predicted higher negotiated cost. Add a small note: 'Turner's binding offer remained despite DOJ rejecting it as an agreed remedy'. No scales-of-justice imagery or long legal chronology.

### Proposed spoken explanation

The district court refused to block the merger in June 2018, and the appeal upheld that in February 2019. The government had not established the predicted leverage and cost increase on the record the courts accepted. Disputed inputs, actual contracts and earlier-merger evidence mattered; arbitration was additional support. DOJ had rejected the offer as an agreed remedy, but Turner's binding option remained. The judgment did not reject bargaining theory or prove zero harm. Nor was it a finding that established consumer benefits outweighed established harms.

**Transition:** The crucial numerical question is how much the fallback really improves.

**Course anchors:** M01, M11. Read the lecture companion for exact passages and taught-versus-extension boundaries.

### Evidence for the case statements

- Source [46].
- Source [7].

Locator: Trial pp.70–71,149–150; appeal pp.18–23,32–34.

## R10 — Which inputs change the prediction?

**Speaker:** Siheon · **Target:** 65 seconds · **Baseline physical slide(s):** 12, 13

### Exact visible copy

- Δwᵢ = (1 − α) m L̄ dᵢ
- L̄: departures · dᵢ: DIRECTV recapture · m: contribution · α: bargaining weight
- More alternatives away from DIRECTV → less recapture
- Lower contribution → less value per arrival

### Visual construction

Four labelled factors with the equation as an organising line, not a numerical substitution. Under the physical factors draw departures → DIRECTV arrivals → contribution. Keep alpha separate as the bargaining transmission factor. Show '$ / rival subscriber / month' under Δw. Do not place lifetime values in the monthly margin row. Numerical source distinctions go in B02.

### Proposed spoken explanation

The fee increment has four distinct inputs. Departures determine how many customers are available to recapture; diversion determines how many of them reach DIRECTV; contribution determines what each arrival is worth. The bargaining weight determines how that fallback improvement changes the negotiated fee. As streaming alternatives grow, fewer leavers may choose DIRECTV. Lower future contribution also makes each arrival less valuable. Both weaken the channel, but household market shares do not directly measure content-specific switching. And stronger Turner weight can reduce this increment under the chapter's convention; seventy-one percent is a conditional threshold, not an estimated split. Finally, the dollar figures in the dispute are lifetime values, not monthly margins. The defence challenges robustness; it does not independently identify every replacement parameter.

**Transition:** What can the actual early fee evidence add?

**Course anchors:** M02, M03, M06, M19, M20. Read the lecture companion for exact passages and taught-versus-extension boundaries.

### Evidence for the case statements

- Source [49].
- Source [55].
- Source [46].

Locator: Chapter IV.C,Appendix,n.19; original report pp.52n.202,128; trial p.142.

## R11 — What happened to Turner's fees?

**Speaker:** Siheon · **Target:** 65 seconds · **Baseline physical slide(s):** 13

### Exact visible copy

- Original chapter chart: Affiliate Revenue Index, 2014=100
- Turner falls in 2020 relative to the comparison
- Observed package: integration + protection + existing contracts
- Weak underlying leverage and effective protection can both fit this pattern

### Visual construction

Large original chapter Figure2 at ../../research-at-t-time-warner/assets/chapter-figure-2.png. Preserve legend, axis years2014–2020, SNL Kagan source and aspect ratio. Caption outside image: comparison excludesNBCU; descriptive not an identified causal effect. No guessed points, exact percentage decline or later WBD data appended. Place two possible interpretations beside chart without numeric weights.

### Proposed spoken explanation

The chapter's chart shows Turner's affiliate-revenue index rising through 2019 and falling in 2020, while the comparison continues upward. The comparison excludes NBCUniversal. This is useful evidence against an obvious, sustained fee increase in this measure. But it is not a household bill or a merger treatment effect. We observe integration with protection and existing contracts, not the unprotected merger or the no-merger counterfactual. Limited increases could mean weak underlying leverage, effective protection, or both. The comparison needs comparable content and contract timing, and the authors worked for AT&T. So the chart supports caution about the forecast, not proof that arbitration caused the decline or consumers gained the defence's predicted amount.

**Transition:** Matteo now states what we think those findings justify.

**Course anchors:** M11, M14, M17. Read the lecture companion for exact passages and taught-versus-extension boundaries.

### Evidence for the case statements

- Source [49].
- Source [57].

Locator: Chapter V.B.2,Figures1–2; later-studies note §§2–4.

## R12 — Our judgment

**Speaker:** Matteo · **Target:** 55 seconds · **Baseline physical slide(s):** 14

### Exact visible copy

- We favour credible, protected clearance—not an unconditional presumption
- Before: 50 / 50 · unprotected: 60 / 40 · protected example: 50 / 50
- The right changes the fallback, not just a promise of good behaviour
- Fixed total 100 is a teaching assumption

### Visual construction

Three equal-width stacked outcome bars in stable Turner/rival colours. Label 'Our selected agreements; illustrative profit units'. Under each bar identify the relevant fallback. Do not imply bars estimate consumer surplus, actual profits or arbitral awards. Small separate consumer link: 'Less rival-cost pressure can affect retail pricing; pass-through must be tested'.

### Proposed spoken explanation

Our judgment is that credible protection strengthens the case for allowing this merger. It directly addresses the alleged channel: the rival has an alternative to losing Turner and handing subscribers to DIRECTV. In our game, that restores the low accepted offer. The total remains one hundred only because we hold agreement profit fixed; an even split is not a welfare test or an arbitration rule. The defence also raises serious calibration questions, while integration can remove a real markup distortion. Together those arguments make protected clearance more defensible. We are not claiming a measured consumer gain, and we would not carry the same conclusion automatically to an unprotected merger.

**Transition:** The strongest challenge is whether the protection and the welfare mechanism really work.

**Course anchors:** M04, M07, M25. Read the lecture companion for exact passages and taught-versus-extension boundaries.

### Evidence for the case statements

- Source [7].
- Source [49].

Locator: Group judgment informed by appeal and chapter; bars are original illustration.

## R13 — What would weaken our argument?

**Speaker:** Matteo · **Target:** 65 seconds · **Baseline physical slide(s):** 15, 16

### Exact visible copy

- Can rivals actually use and enforce the right?
- Does the benchmark discipline the relevant fee?
- Does coverage last through the relevant renewals?
- Also test consumer pass-through and genuine additional efficiency

### Visual construction

Three operational questions down the page with one concrete failure consequence each. Small distinct bottom line for the two welfare tests. Do not mix 'illustrative payoffs' with real-world conditions. No main-slide HBO chronology. Benchmarks and fees/rights problems are possible failure modes, not established case facts.

### Proposed spoken explanation

The strongest objection is that we have not proved this procedure reproduces the appropriate no-merger bargain. First, the right must be usable and binding: eligibility, costs or delay must not make it hollow. Second, the benchmark must be meaningful. Matching other contracts is not enough if those contracts are poorly matched or affected by the same incentive. Third, coverage must reach the relevant channels and renewals. The historical offer lasted seven years, not forever. Repeated negotiations can also change incentives, but repetition alone does not tell us the direction. Finally, lower costs must reach consumers, and the efficiency must be genuinely additional to feasible contracting. Evidence against any of those would weaken our position; we are not claiming those failures occurred.

**Transition:** That gives us a clear, bounded answer to the original question.

**Course anchors:** M09, M25, M27, M28, M29. Read the lecture companion for exact passages and taught-versus-extension boundaries.

### Evidence for the case statements

- Source [7].
- Source [46].
- Source [52].
- Source [41].

Locator: Appeal pp.22–23,32–34; government posttrial p.25 n.21; Shapiro2021 pp.310–311,322–323.

## R14 — What this case teaches

**Speaker:** Matteo · **Target:** 55 seconds · **Baseline physical slide(s):** 16

### Exact visible copy

- A credible commitment can change the bargaining game
- Test calibration and the actual transaction—not a hypothetical unprotected one
- Favour protected clearance only with meaningful safeguards and a consumer mechanism

### Visual construction

One clean closing slide with three short claims. Small evidence note: 'Protected Comcast experience is consistent, not conclusive; not an AT&T estimate'. Do not end with financial headlines, an empty thank-you slide or a fresh formal model.

### Proposed spoken explanation

Our conclusion is conditional, but it is a conclusion. The arbitration commitment strengthens the case for allowing this merger because it changes the fallback behind the alleged fee increase: a rival need not lose Turner while the dispute is resolved. The court rejected the government's showing of harm, not bargaining theory itself. The later Turner chart is consistent with weaker or constrained leverage, but it does not prove a consumer benefit or isolate arbitration. We therefore favour protected clearance when the right is usable, the benchmark meaningful and the protection covers the relevant bargaining horizon. Lower costs must still reach consumers, and the efficiency must be real. The lesson is to evaluate the transaction with its actual contracts and market conditions—not to treat either a model forecast or a court victory as the final welfare answer.

**Transition:** Questions.

**Course anchors:** M01, M04, M11, M25. Read the lecture companion for exact passages and taught-versus-extension boundaries.

### Evidence for the case statements

- Source [7].
- Source [49].
- Source [50].

Locator: Qualified synthesis, not a quotation or empirical estimate.

## Backup modules, outside the timed talk

### B01 — Complete bargaining strategies

- Turner plan lists its reply to Low, then High: AA, AR, RA, RR
- Use the four exact 2×4 matrices in the model specification
- Pure Nash equilibrium is not always subgame perfect

Read every contingency, including offers not reached. Pre-merger pure NE: Low/AA, Low/AR, High/RA; only Low/AA is subgame-perfect. Unprotected: Low/RR and High/RA; only High/RA is subgame-perfect. Arbitration: Low/AA and Low/AR; only Low/AA is subgame-perfect. Lower recapture: same pure NE pattern as pre-merger; only Low/AA is subgame-perfect. A single backup page may use an outcome summary and direct the editor to separate appendix pages if full matrices are too small. Never shrink all four to unreadable type.


### B02 — Inputs, units and model versions

- Original report: wholesale +$0.76 per rival subscriber/month; retail overall +$0.27 per subscriber/month
- Chapter alternative −$0.48; trial testimony −$0.52: distinct specifications
- Turner9% vs Suddenlink/Viacom9.4%; adjusted benchmark4.8%
- $1,324/$821 are lifetime values; 71% is a conditional weight threshold

All forecasts are relative to no merger, not observed changes. Wholesale and retail populations differ. Keep discounted subscriber-loss horizons distinct from short-run churn; outside-option household shares are not conditional diversion. Do not average the 48/52-cent outputs or silently reconcile9/9.4%. Original report explicitly recognises contract timing in n.223; recognition is not quantifying actual renewals.

- Source [55].
- Source [49].
- Source [46].

### B03 — What the remedy must do

- Binding invocation, continued carriage and payment true-up
- Fair benchmark, eligibility, practical costs and coverage
- Historical seven-year offer; full operative contract not recovered

The contract changed feasible continuation choices. A benchmark contaminated by the same incentive is a conceptual risk, not an established observed failure. An offer remains binding despite DOJ refusing it as an agreed remedy. Do not claim uniform current expiry, successor rights or perpetual protection. The court did not impose a divestiture or consent decree in this transaction.

- Source [54].
- Source [46].
- Source [7].
- Source [52].

### B04 — Repeated bargaining and coverage

- Future gains can strengthen or constrain today's threat
- Specify credible rewards/punishments; repetition alone does not sign the effect
- HBO/Dish is a coverage illustration, not a Turner treatment estimate

A stylised present-plus-discounted-future payoff can explain the issue, but no industry discount factor is estimated. The opposing expert offers a recursive bargaining justification, so do not call Nash bargaining inherently one-shot. HBO was outside the Turner offer; the dispute cannot establish reputation motives or validate the Turner fee projection. Detailed dates only if the later editor verifies them against retained sources.

- Source [41].
- Source [49].

### B05 — What the retrospective identifies

- Protected package ≠ unrestricted integration ≠ incremental arbitration effect
- Comcast studies are not AT&T treatment estimates
- Corporate disappointment and later ownership changes do not identify consumer welfare

The later Carlton2022 full text is available, but its regression tables concern Comcast/NBCU; the authors worked for AT&T and the study is not independent replication. Turner's graph is descriptive. Later business separations mean later years are not simply an unprotected continuation of the original transaction. Use the retained aftermath and later-studies note for chronology; do not splice later WBD revenue into the Turner index.

- Source [57].
- Source [50].
- Source [49].

### B06 — Derivations and source ledger

- Retail: qA=13−pA+0.25pB; qB=13−pB+0.25pA; profit=(p−c)q
- Markup: elasticity3 gives multiplier1.5; cost4→6→9 vs integrated6
- Weighted Nash bargaining is separate from our offer game
- All full source URLs and locators are in the document pack

Separate the full derivations into multiple appendix slides if needed for legibility. The demand and markup scales are teaching assumptions, not empirical case estimates. A fixed fee plus marginal-cost per-unit price can align incentives in the restrictive markup example. The separate equal-weight Nash example uses fallback20, not the offer game's55. Preserve full citations in the reconstructed deck's notes/source appendix.

- Source [49].
- Source [41].
- Source [55].

## Editor acceptance checklist

- Build a separately named copy only after team approval; preserve the baseline.
- All exact model values and payoff orders must match the companion and executed checks.
- Separate main show from backups and working pages using actual slide flags and slideshow settings.
- Preserve the original figure and source definitions; no guessed chart data.
- Read text/notes back, render all slides and rehearse without notes before submission.
- The document pack supplies content and instructions, not a claim of final-slide rendering or rehearsal.

## Sources

[7] https://media.cadc.uscourts.gov/opinions/docs/2019/02/18-5214.pdf — United States Court of Appeals FOR THE DISTRICT OF COLUMBIA CIRCUIT
[41] https://faculty.haas.berkeley.edu/shapiro/verticalmergers.pdf — Shapiro (2021) Vertical Mergers and Input Foreclosure
[46] https://www.uschamber.com/assets/documents/Memorandum20Opinion20-20United20States20v.20AT26T20Inc.2028USDC20-20District20of20Columbia29.pdf — district-opinion
[49] file:///home/siheon/projects/OneDrive/Microeconomics%202/source/project/Micro%202%20Group%20Project%20-%20Chapter%205.md — Assigned Chapter 5, Carlton, Giozov, Israel and Shampine
[50] https://www.justice.gov/atr/page/file/1046221/dl?inline= — Ford (2017), Phoenix Center Policy Bulletin 43; DOJ-hosted submission with cover letter
[52] https://www.justice.gov/atr/case-document/file/1061076/dl — United States post-trial brief, May 8 2018, Document 126
[54] https://business.cch.com/ald/ATTanswer11292017.pdf — Defendants Answer, November 28 2017
[55] https://www.justice.gov/atr/case-document/file/1081336/dl — Carl Shapiro, public redacted expert report, 192 physical PDF pages
[57] https://web.archive.org/web/20240723174700id_/https://chicagounbound.uchicago.edu/cgi/viewcontent.cgi?article=2753&context=jle — Carlton et al. (2022), published retrospective, retained full-text archive
[58] file:///home/siheon/projects/OneDrive/Microeconomics%202/source/project/Instructions.txt — Microeconomics II group assignment instructions 2026–2027

# 04. Retrospective evidence: what happened, what was estimated, and what is still unidentified?

## 1. Define the experiment before interpreting the outcome

The chapter’s defence gains plausibility from evidence after integration, but a retrospective needs a precisely defined counterfactual. Three questions are different: the effect of integration without arbitration, the effect of the implemented merger with arbitration and existing carriage contracts, and the incremental effect of arbitration holding ownership fixed. The assigned chapter itself recognises for Comcast/NBCU that unchanged prices could reflect weak underlying incentives to increase prices, an effective remedy, or both.[49] Ford states that his estimated treatment effect includes the merger’s behavioural conditions; it does not separate the effect of integration from those conditions.[50] That limitation applies even to a well-executed comparison, not merely to a weak one.

Using potential-outcome notation as a **supplementary empirical organising device**, let \(Y(m,a)\) be a price or welfare outcome with integration status \(m\) and arbitration/access protection \(a\). The implemented-policy effect relative to no integration without the merger-specific protection is

\[
\tau_{\mathrm{package}}=Y(1,1)-Y(0,0).
\]

An unremedied integration effect would instead be \(Y(1,0)-Y(0,0)\), while the remedy’s incremental effect conditional on integration is \(Y(1,1)-Y(1,0)\). The identity

\[
\tau_{\mathrm{package}}=[Y(1,0)-Y(0,0)]+[Y(1,1)-Y(1,0)]
\]

shows why observing the package cannot separately recover its two components. A positive integration effect could be offset by a negative remedy effect. The notation assumes the relevant outcomes and policy regimes are well defined; it does not manufacture an observed control group or rule out spillovers to other firms.

The actual module connection is M01 and M11–M17: interventions, simultaneity, controls, selection and causal pathways. The inspected notes do **not** teach a formal difference-in-differences estimator. The empirical methods below are supplementary tools used to interrogate outside studies, not lecture formulas. In particular, a rising nominal bill is not automatically a positive merger effect, and a falling fee is not automatically a negative one.

**Checked illustration—not observed data.** If a bill rises from 140 to 144, the observed change is +4. If the credible no-merger price would have been 146, the merger effect is −2; if it would have been 143, the effect is +1. Both stories fit the same observed increase. `verify_calculations.py` checks the decomposition into counterfactual trend plus treatment effect. Counterfactual reasoning must be applied symmetrically when a graph seems to favour the defence.

## 2. Ford’s Comcast/NBCU study: full body obtained, not just its abstract

### Provenance and what the study actually estimates

George S. Ford’s *A Retrospective Analysis of Vertical Mergers in Multichannel Video Programming Distribution Markets: The Comcast-NBCU Merger* is a December 2017 Phoenix Center Policy Bulletin, numbered 43 on its cover. The retained DOJ-hosted PDF includes a March 2018 submission letter followed by the complete 23-page bulletin: 24 physical pages in all.[50] It is not a DOJ-authored empirical finding simply because DOJ hosts the submission. Some running headers inside the bulletin say “No.16”; this internal inconsistency is retained, not silently corrected. The title page, author and cover identify the work used here. No claim of journal peer review or verified funding independence is made.

Ford uses SNL Kagan estimates of average affiliate fees for basic cable networks, comparing Comcast-affiliated networks with other networks before and after the 2011 transaction. He describes his source as S&P Global Market Intelligence, identifies the dependent variable as average affiliate revenue per subscriber-month, and notes that prices paid by individual distributors per channel are unavailable; the principal data run from a 2001–2010 pre-period to 2012–2016 or 2013–2016, with transition years excluded.[50] (printed p.13/physical p.14) He estimates both difference-in-differences (DiD) and lagged-dependent-variable (LDV) specifications, disaggregating general-interest, news, national-sports and regional-sports categories.[50] These are wholesale network-fee measures, not household retail bills and not a complete direct estimate of consumer welfare.

His DiD equation uses the log fee, a post-merger treated-network indicator, time-varying covariates, network fixed effects and time fixed effects. He interprets the treatment coefficient as the effect of the merger **including behavioural conditions**. He uses network-clustered standard errors to address serial correlation and recognises problems when there are few network clusters.[50] (printed pp.11–12/physical pp.12–13) Fixed effects remove time-invariant network differences and common year shocks under the model; they do not remove arbitrary time-varying differences between treated and comparison networks.

The identification requirement is that, absent the transaction package, the relevant fee paths would have evolved comparably after conditioning on the maintained covariates. Similar pre-trends can make that claim more credible, but cannot prove what would have happened after integration. Ford inspects pre-treatment plots, tests differences in growth and uses pseudo-treatment dates in 2008–2010. He also removes networks to improve comparability and includes programming expenses as a regressor, expressing fees in real dollars.[50] (printed pp.15–17/physical pp.16–18)

Those choices deserve economic scrutiny, not automatic rejection. Programming expenses can capture changing content costs, but to the extent a merger itself changes investment or programming spending, controlling for that variable changes the estimand and can condition away part of the total effect. This is an application of the module’s mediator warning, M17 (especially native T2655–2708), **not a finding that Ford’s specification is necessarily invalid**. Likewise, selecting samples by 2016 audience size, as the study does for some groups, makes the post-treatment selection rule worth testing. Alternative definitions and pre-treatment selection rules would show whether the result depends on the chosen comparators.[50]

### Results: the qualified finding is stronger than “there is no paper,” weaker than “zero effect proved”

The inspected tables give concrete support for the statement that Ford did not detect systematic fee increases. In Table2, the all-general-interest DiD coefficient excluding 2011 is +0.039 with a network-clustered t-statistic of 0.35; excluding 2011–2012 gives +0.045 with t=0.38. Thus not every estimate is negative. In Table3, moderately sized general-interest point estimates are +0.010, +0.004 and −0.040 across specifications. Table4’s USA Network estimates are all negative, and Table5’s pooled moderately sized/USA estimates are also negative. Ford reports these treatment estimates as not statistically distinguishable from zero.[50] (printed pp.16–20/physical pp.17–21)

This detail matters because the chapter’s description of predominantly negative, sometimes significantly negative results refers to **Carlton’s separate analyses**, not a license to attribute that precise pattern to Ford. Ford’s broader conclusion is that no systematic increase is detected and that either net pricing incentives were not positive or the conditions constrained them. That is potentially useful corroboration for the **implemented-policy package**, while retaining source-specific distinctions.[49][50]

Ford is unusually explicit about a weak part of his evidence: the news-network comparisons. He says acceptable treatment/control groups could not be constructed and that treatment effects would be poorly estimated; he later assigns little credibility to those news results despite non-rejection of zero.[50] (printed pp.20–21/physical pp.21–22) A defence that quotes only the abstract’s coverage of news networks while suppressing this qualification overstates its support. The national-sports estimates are negative but not significant; regional-sports estimates are small positive coefficients, also not significant in the reported specifications.[50] (printed pp.21–22/physical pp.22–23)

Nor does a large number of network-year observations guarantee narrow uncertainty when treatment varies across relatively few networks. The study itself discusses 12 networks in one comparison and six in the USA comparison.[50] (printed pp.18–19/physical pp.19–20) A failure to reject zero could mean a small effect, weak measurement, heterogeneous effects, few independent units, or a valid design with an imprecise estimate. To claim harmlessness within a policy-relevant range would require an equivalence-style argument or an appropriately bounded interval, not merely a p-value above a conventional threshold.

### Independently checked uncertainty demonstration using one printed table entry

This calculation uses a real reported coefficient and t-statistic, but it is **an explanatory approximation, not a re-estimation or a confidence interval published by Ford**. Using Table2’s rounded \(\hat\delta=.039\) and \(t=.35\), an implied approximate standard error is

\[
\widehat{SE}\approx .039/.35=.11143.
\]

Using the illustrative normal critical value 1.96 gives a log-point interval \([-.1794,.2574]\). Exponentiating its endpoints gives approximately **−16.42% to +29.36%**. The proper finite-/few-cluster critical value, unrounded estimates and the underlying model would be needed for an actual inferential assessment. The result should not be presented as a precise limit of the paper, nor can it be transferred to a different merger. It simply makes the logical point concrete: a point estimate close to zero with a small t-statistic need not exclude economically meaningful increases. The checked illustration includes a 16.2% increase inside this approximate range, but **does not compare like-for-like causal parameters** with the AT&T prediction.

### How much should the defence rely on Ford?

Ford is more informative than a raw post-merger graph because he constructs comparison groups, tests some design implications and models common shocks. It is relevant evidence that substantial unconstrained wholesale increases were not plainly detected in the Comcast setting under its conditions. It cannot establish that arbitration caused that result, that the same result must hold for national DIRECTV, that all confidence bounds are small, or that retail consumers necessarily gained. His own caution about news and his combined-treatment interpretation are essential parts of the finding.[50]

## 3. The chapter’s other Comcast analyses: useful attribution, incomplete independent verification

The assigned chapter reports that Carlton used SNL Kagan and confidential DIRECTV, DISH and Charter data; that its described DiD and cross-sectional estimates were generally negative; and that no statistically significant increase attributable to vertical integration was found. It gives different observation windows for different distributors, reflecting the available data.[49] (V.A, physical p.5) The appellate opinion records the trial court’s reliance on evidence about earlier integration, including Comcast/NBCU.[7] (printed/physical pp.16,25)

That establishes what the chapter asserts and what evidence the court credited. It does not make the confidential analysis independently reproducible here. The underlying contracts, sample definitions, estimates, standard errors, covariates and checks have not been recovered in this worker’s corpus. Accordingly, the correct wording is “the defence authors report” or “the court credited,” not “our replication found.” Corporate executives’ testimony that ownership did not alter negotiation is evidence about their stated experience, not an exogenous ownership experiment.

The chapter also discusses fee behaviour after the Comcast decree expired on September 1, 2018, while noting continued DOJ monitoring and gradual contract renewal. It says 2018 increases largely reflected contracts signed under the decree and that 2019–2020 fees were relatively flat.[49] (V.A) These are reasons not to treat the formal expiry date as a clean withdrawal experiment. A credible expiry design would distinguish continuing regulatory scrutiny, rights surviving in contracts, new renewals and the timing of the actual rate changes. An immediate flat path can coexist with a delayed effect because older contracts remain in force.

The 2022 article by Carlton, Giozov, Israel and Shampine is a related retrospective by the **same author team** as the assigned chapter, not an independent confirmation. The parent located its published DOI metadata, 10.1086/721268, but the publisher PDF and a draft route were blocked. This worker’s further bounded search again surfaced the same authors’ paper and metadata, not an independently inspected case-specific causal estimate. No unpublished draft marked not for quotation is used, and no missing full-text regression result is invented. The assigned chapter remains the source for the author team’s claims in this dossier.

## 4. AT&T/Time Warner after the merger: what is genuinely observed in the assigned material?

### Fee paths and the alleged wholesale mechanism

The chapter’s Figure1 plots the sum of Turner network affiliate-revenue measures through 2020: it rises through 2019 and falls in 2020. Figure2 indexes Turner and other basic cable network measures to 2014=100; the prose says the comparison excludes NBCU. Turner falls in 2020 while the comparison continues rising. The plots do not print exact observation values, so this dossier does not manufacture a table of graph readings.[49] (V.B.2, physical pp.6–7; module map’s verified visual/transcription record)

The downward comparison is evidence against a crude prediction that a large, sustained wholesale increase would be visibly apparent in the measured Turner series. It is not sufficient to identify the causal fee change. The relevant counterfactual is not necessarily “all other networks” or an extrapolated straight line. Networks differ in programming rights, genre, bargaining arrangements, viewers, bundling and renewal dates. Nor is an affiliate-revenue-per-subscriber series necessarily identical to a constant-quality, negotiated marginal fee for a given distributor. The chapter identifies SNL Kagan as its source, but the full underlying data vintage, construction, network weights and transaction-level allocation are not supplied here.[49]

The defence correctly demands that critics not read a causal effect from rising DIRECTV bills without controls. The same standard must be applied to its own 2020 wholesale decline. Pandemic-related rights, sports, advertising, bundle composition or accounting changes are candidate confounders to investigate, **not explanations established by this research**. Even if the comparison path were valid for the aggregate fee measure, it would speak to the policy package in that period, not isolate the unremedied ownership effect or every individual contract.

### No blackouts: consistent with access protection, not a departure-rate validation

The chapter states that there had been no Turner blackouts since the merger as of its account, and expressly says it had no new departure-rate evidence. Arbitration proceedings are not public, so it cannot establish whether a proceeding was actually invoked to affect the plotted rates.[49] (V.B.1–2, physical pp.5–6) These are time-bounded chapter observations; this research does not update them to the present.

The absence of a blackout can be consistent with effective arbitration: a credible right can influence negotiation without being used. But it does not measure how many subscribers would leave if Turner disappeared. It therefore does not validate 4.8%, falsify 9.4%, or establish a zero threat-point effect in an unremedied transaction. That is the mirror image of the leverage argument: unobserved off-path options can matter, whether the option is content withdrawal or invocation of arbitration.

### Forward-looking inputs: suggestive directions, not retrospective parameter estimates

The chapter reports declining satellite shares and much greater cord-cutting by 2021, including 48.1% of television households without MVPD subscriptions. It argues these developments favour Carlton’s lower-recapture assumptions.[49] (V.B.1) They do challenge a maintained forecast of constant satellite importance and little outside-option growth. But the total satellite share includes more than DIRECTV, household non-MVPD status is not switching conditional on losing Turner, and declining company performance is not a direct measurement of incremental subscriber contribution.

The strongest claim is thus that the industry evolved in directions warranting re-calibration and renewal-aware forecasting. The stronger chapter assertion that newer inputs would generate still greater retail benefits requires an actual documented rerun with all definitions and other inputs held appropriately. This worker has not run that proprietary simulation and does not treat the statement as an independently verified model output.

### Retail prices and welfare

The chapter is right that the stated mechanism predicted lower DIRECTV prices relative to the no-merger benchmark, not higher DIRECTV or wireless prices. Therefore an immediate nominal increase in one of those services does not validate the specific model as described. But it would be equally wrong to declare retail effects “irrelevant” solely because an aggregate wholesale graph falls.[49] (V.B.3) The wholesale comparison is not yet an identified causal estimate; retail quality, discounts, customer selection and other pathways could change; and the retail welfare target remains different from a network-fee average.

An appropriate retail retrospective would need comparable, quality-adjusted bundles and effective prices—including promotions, expiration of introductory offers and mandatory fees—rather than one advertised price. It would distinguish existing and new customers, rivals and DIRECTV, and households who stop subscribing. These are **design requirements**, not claims about data recovered here. They follow from specifying the welfare population and counterfactual consistently (module M04/M07, M11 and M17).

### Checked contract-delay illustration—not observed renewals

Suppose an invented long-run fee effect is +$0.50 and one fifth of subscriptions becomes exposed at each annual renewal. With no anticipation or other changes, the average fee effect in years1–5 is $0.10, $0.20, $0.30, $0.40 and $0.50. The first two-year mean is $0.15, not $0.50. The script checks the arithmetic. This is not evidence for AT&T’s actual renewal distribution; it explains why an immediate merger-date discontinuity can understate a later effect, and why a long-run no-contract model is not a near-term price-path forecast. If a remedy remains effective, the relevant long-run effect itself may differ.

## 5. Independent empirical scholarship: integration can help on average and still harm particular markets

Crawford, Lee, Whinston and Yurukoglu’s 2018 *Econometrica* study is the strongest independently inspected empirical addition here. It estimates a structural model using 2000–2010 US cable and satellite data, combining viewer/subscriber choices, carriage, pricing and fee bargaining. It then simulates alternative ownership/access regimes for 26 regional sports networks active in 2007.[51] (printed pp.891,927–928/physical pp.2,38–39) It is **not** an AT&T/Time Warner retrospective, and its simulated policy effects are not raw observed before/after changes. The study’s demand and equilibrium construction is a maintained model, not an assumption-free causal experiment.

Its findings are valuable precisely because they resist either side’s slogan. With effective program-access rules, the model predicts average cable prices 1.2% lower and consumer welfare 1.5% higher than non-integration; the text reports an average retail reduction of $0.67.[51] (TableV and text, printed pp.932–934/physical pp.43–45) These are genuine evidence-based estimates supporting the possibility of EDM benefits, not a presumption that all fees become marginal cost.

Without those access restrictions, predicted affiliate fees to supplied rivals rise by 17.1% compared with non-integration, while point-estimated average consumer welfare still rises by 1.3%. The latter average consumer-welfare change is **not statistically distinguishable from zero** in the reported interval. Compared with integration **with** access protection, removing protection raises supplied rivals’ fees by 18.0% and lowers consumer welfare by 0.2%, reported as statistically significant.[51] (TableV; printed pp.933–936/physical pp.44–47) Different baselines explain why these numbers are not contradictory. A positive point estimate for the integration package does not mean foreclosure incentives are absent or harmless.

The average also conceals market heterogeneity. In the terrestrial-loophole settings, the authors’ model predicts welfare losses from foreclosure dominating efficiencies for some networks. TableIV gives CSN Philadelphia a negative net consumer-welfare point estimate without access rules, with uncertainty encompassing zero; the narrative reports losses of 8–18% of estimated willingness to pay for the relevant channel in the two loophole markets.[51] (printed pp.930–936/physical pp.41–47) Those are neither observed losses imposed by AT&T nor proof that such harm is universal. They do rebut the inference that average efficiencies imply every local market or group of viewers benefits.

The study also estimates incomplete internalisation: an integrated unit weights one dollar of its partner’s profit by approximately 0.79 in the specified pricing/carriage/bargaining decisions, rejecting complete joint-profit maximisation in that parameterisation.[51] (printed p.926/physical p.37) This challenges treating full internalisation as an empirical certainty. But it does **not** show zero cross-division incentives or justify claiming full EDM alongside no rivals’-cost effect. The authors model the parameters governing those decisions explicitly. A value estimated for regional sports in 2000–2010 should not be inserted into Turner’s post-2018 model as if it were a measured AT&T coefficient.

There are limits to the favourable average. The counterfactuals set the rival-foreclosure parameter at an estimated lower bound. At larger values, the authors’ robustness analysis reduces or reverses the average gain. They also acknowledge omitted investment effects, omitted strategic foreclosure of upstream rival channels, and assumptions about fee form and regulatory enforcement.[51] (printed pp.937–938/physical pp.48–49) This is a balanced empirical lesson: efficiencies and foreclosure can coexist; access conditions matter; full internalisation is contestable; and model-based results remain conditional.

## 6. What the broader survey adds—and what it does not

The retained 27-page *Vertical Mergers: A Survey of Ex Post Evidence and Ex Ante Evaluation Methods* is by **Margaret E. Slade alone**, not coauthored with Lafontaine. It cites Lafontaine and Slade’s earlier survey, which is a different work.[40] (physical pp.1,6) Correct attribution matters because an incorrect author identity can falsely suggest two independent readings or the wrong literature vintage.

Slade explains why broadly favourable evidence on vertical integration does not directly settle contested mergers: studied industries and organisational arrangements differ from concentrated sectors where challenges arise, and many studies examine only one side of the cost/benefit trade-off. She distinguishes consistency with EDM from a direct test, discusses the multiproduct qualification to simple EDM, and stresses heterogeneity and institutional detail.[40] (physical pp.6–10,19–21) Her treatment of the Crawford study matches the nuance above: significant gains with access protection; a positive but statistically uncertain average consumer gain without it; and heterogeneous foreclosure effects.[40] (physical pp.19–20)

The survey is independent general evidence and a guide to inference, not an AT&T-specific causal verdict. Studies it summarises but this worker did not retrieve must remain secondary attributions to Slade. In particular, references to beverage bottlers, hospitals or video games illustrate limits to blanket propositions; they are not additional inspected primary studies counted as independent confirmations of this merger’s outcome.

## 7. Overall evidential assessment

The inspected retrospective material weakens an assertion that large, immediate, persistent Turner fee increases are plainly established by public post-merger data. Ford adds an actual comparison-based Comcast analysis whose qualified conclusion is compatible with effective access protections. The chapter’s plotted Turner decline and industry evolution provide reasons to question rigid long-run calibration. These observations are economically relevant to the defence, but their weight depends on measurement, comparison design and timing.[49][50]

They do **not** identify the unremedied AT&T effect, separately establish the causal efficacy of arbitration, reproduce the defence’s −$0.48 simulation, or demonstrate zero retail or non-price harm. Independent regional-sports scholarship strengthens the case for considering both efficiencies and access rules, while supplying opposing evidence that fees to rivals and market-specific consumer harm can coexist with positive average gains.[51] The balanced conclusion is not that “nothing can be learned.” It is that the evidence better supports **doubt about a robust unqualified harm prediction and the relevance of institutional protections** than the chapter’s categorical claim that the post-merger record proves the original model wrong in every relevant sense.

## Sources and verification

See [sources-reference.md](06-evidence-register.md) for exact identities and URLs; [evidence.json](economics/evidence.json) for verbatim passages and page/line locators; [read-coverage.json](economics/read-coverage.json) for full versus targeted reading; and [calculation-results.json](economics/calculation-results.json) for executed illustrative arithmetic. Ford’s estimates and the Crawford simulations were inspected, not causally replicated. The inaccessible 2022 full text, confidential contract data and missing actual Turner offer remain explicit gaps.


### Source-version cross-check

The [targeted original-report supplement](08-primary-report-checks.md) checks the base predictions, explicit recognition of contract-renewal timing, and the original report’s Turner/Viacom loss-rate distinction. Read it alongside these attributed chapter and later-expert accounts.[55]

## Sources

[7] https://media.cadc.uscourts.gov/opinions/docs/2019/02/18-5214.pdf — United States Court of Appeals FOR THE DISTRICT OF COLUMBIA CIRCUIT
[40] https://economics.ubc.ca/wp-content/uploads/sites/38/2020/09/VerticalMergers_2020.pdf — Running head: Vertical Mergers: Evidence and Evaluation Vertical Mergers:
[49] file:///home/siheon/projects/OneDrive/Microeconomics%202/source/project/Micro%202%20Group%20Project%20-%20Chapter%205.md — Assigned Chapter 5, Carlton, Giozov, Israel and Shampine
[50] https://www.justice.gov/atr/page/file/1046221/dl?inline= — Ford (2017), Phoenix Center Policy Bulletin 43; DOJ-hosted submission with cover letter
[51] https://web.stanford.edu/~ayurukog/ECTA14031.pdf — Crawford, Lee, Whinston and Yurukoglu (2018), Econometrica 86:891-954
[55] https://www.justice.gov/atr/case-document/file/1081336/dl — Carl Shapiro, public redacted expert report, 192 physical PDF pages

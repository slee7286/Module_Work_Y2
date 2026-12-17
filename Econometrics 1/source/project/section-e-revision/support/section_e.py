# Single source for slide copy, exact speaker notes and supporting locators.
PAPER='Dinas et al. (2019)'
W5='Econometrics 1 FULL notes · Week 5 §§1.1–1.5 (PDF pp. 63–66)'
W6='Econometrics 1 FULL notes · Week 6 §1.1 (PDF p. 78)'
W7='Econometrics 1 FULL notes · Week 7 §§1.2–1.5 (PDF pp. 89–95)'

# (physical slide, display number, title, kicker, layout, content, takeaway, seconds, script, sources, Q&A)
SLIDES = [
(45,'12','What does the two-point estimate measure?','CRITICAL EVALUATION','estimate',[
 ('+2.079 pp','Municipal DiD · Table 1, col. (1)'),
 ('8.40% observed','versus 6.33% estimated without local arrivals'),
 ('Outcome and period','Golden Dawn’s share of valid votes in exposed municipalities in September 2015.'),
 ('What it does not measure','Individual vote switching, the effect of long-term settlement, or the effect of any reception policy.')],
 'The 6.33% comparison is estimated, not observed.',15,
 'So what exactly did we replicate? About two extra Golden Dawn votes per hundred valid ballots in the average exposed municipality, relative to an estimated September outcome without local arrivals.',
 PAPER+' · Table 1 (1), p. 250; Fig. 2, p. 248; draft slides 26–30; '+W7,
 'Under parallel trends, no relevant anticipation and no contamination of the comparison group, the municipal DiD estimates a short-run average effect of exposure on treated municipalities. The shares on screen are rounded means in the named-municipality regression sample. The raw September gap in Figure 2 is not the DiD. Do not re-label the 2.079-point estimate as an intention-to-treat effect from the merit-aid deck.'),
(46,'12.1','Parallel trends: what would September look like?','CRITICAL EVALUATION','columns',[
 ('Why the comparison is plausible','Stable pre-surge gap: 0.62–0.68 pp.\nAllowing local trends: +2.112 pp.'),
 ('What the checks cannot tell us','Without arrivals, would both groups have changed by the same amount?\nA new local shock could change September alone.')],
 'Municipality and election effects remove fixed local differences and shared swings, not new local shocks.',24,
 'The key assumption is that without arrivals, voting in both groups would have changed by the same amount. The stable pre-election gap and similar estimate with local trends support that story. Fixed effects take out permanent local differences and common election swings, but cannot remove a new shock that hits exposed ports harder.',
 PAPER+' · Fig. 2, p. 248; Table 1 (1)–(3), p. 250; draft slides 19–30; '+W6+'; '+W7,
 'Equal starting levels are not required. There are three pre-elections (two in 2012 and January 2015), so few pre-period contrasts with which to detect economically meaningful drift. Non-significant leads or a near-zero placebo are not proof. Municipality-specific trends absorb a specified smooth trend; they neither measure the missing counterfactual nor accommodate an arbitrary shock. In Table 1 the estimate is stable while the clustered SE rises from 0.351 to 0.674 pp.'),
(47,'12.2','Three ways a ferry queue can matter','CRITICAL EVALUATION','rows',[
 ('Confounder','A new ferry route independently changes both local jobs and exposure.'),
 ('Mediator','Arrivals cause queues; queues may then affect voting.'),
 ('Spillover','Delays spread to a comparison port with no landings.')],
 'Hypothetical examples. Check what caused the queue before deciding what to control for.',21,
 'The same ferry network gives us three different stories. A new route that changes jobs and exposure is a confounder. Queues caused by arrivals are a possible mediator, so controlling for them could remove part of the effect. Delays reaching comparison ports could contaminate the benchmark.',
 PAPER+' · Supplement §§S2.1, S5.1; draft slides 42–48; FULL notes Week 2 § on DAGs/omitted variables (PDF p. 22); '+W7,
 'A trade or ferry shock independent of arrivals can make the untreated trends differ; a queue caused by arrivals is on a possible causal path, not a baseline control. If spillovers push votes in the same direction in comparison ports, the measured contrast may shrink; the direction is not guaranteed. Early arrival or anticipatory responses could also contaminate January if voting responded before the coded post period. The paper gives grounds for limited spillovers, not a direct test ruling them out.'),
(48,'12.3','A strong instrument can still share the bias','CRITICAL EVALUATION','columns',[
 ('Relevance is supported','Log distance predicts exposure.\nBinary first-stage F = 46.21.'),
 ('Validity is a separate claim','Distance must not affect voting through other routes or proxy for independent shocks.\nDiD and IV both draw on the same geography.')],
 'DiD: +2.079 pp. IV: +2.080 pp. Similar estimates do not make the assumptions independent.',15,
 'Distance predicts arrivals well. But as the coastal-shock example showed, that doesn’t guarantee exclusion or rule out other causes linked to geography. The near match between DiD and IV is reassuring, not decisive.',
 PAPER+' · Fig. 4, p. 252; Supplement §S5.2, Table S3 (1)–(2); draft slides 34–44; '+W5,
 'The DiD uses three pre-elections; the main binary IV uses the January–September change. Its geography-driven variation need not recover the average for all exposed places when effects differ. Week 5’s binary-instrument LATE uses a complier interpretation under additional assumptions, including monotonicity; log distance is continuous, so do not define a literal binary complier group here. If distance itself opens another causal route to votes, that threatens exclusion; if distance correlates with an omitted independent shock, that threatens independence.'),
(49,'13','One election, several explanations','CRITICAL EVALUATION','rows',[
 ('Outcome','Ballots cannot separate switching, mobilisation and issue salience.'),
 ('Time','One post-election cannot show whether the response persisted.'),
 ('Place','Brief island transit in 2015 is not long-term settlement or a forecast for Europe.')],
 'Next test: link arrivals to service delays and surveys; follow later elections.',25,
 'The ballots cannot tell us who switched, who turned out, or whether it was about immigration or visible pressure on services. There is only one election after the surge began. And the result comes from brief island transit during Greece’s 2015 crisis, not permanent settlement. Those limits matter for what we recommend.',
 PAPER+' · §3.2 and conclusion, pp. 252–253; Supplement §§S2.1–S2.3, S6.5; draft slides 2–12, 27–31; '+W7,
 'Turnout and Nea Dimokratia estimates suggest mechanisms but cannot trace individuals between parties or measure beliefs. One post-election cannot distinguish a transient backlash from persistence. The paper argues that sustained contact and competition in local jobs, housing or education are less plausible in this short-stop setting; reception bottlenecks or perceived neglect are hypotheses, not tested pathways. A better study would combine arrivals, ferry/clinic data and representative surveys with later election returns and carefully model simultaneous reforms and other later shocks.'),
(50,'13.1','What the robustness checks do and do not buy','CRITICAL EVALUATION','rows',[
 ('Model and precision','Trends: +2.112 pp (SE 0.674) vs +2.079 pp (SE 0.351); stable size, less precision.'),
 ('Placebo checks','Lagged vote share: −0.040 pp (SE 0.392); no comparable rise among nonresidents.'),
 ('Exposure and scale','Townships: +2.272 pp; binary landings do not measure stay length or service demand.')],
 'A confidence interval measures statistical uncertainty, not bias from a faulty design.',0,
 'Q&A: These checks narrow the set of plausible alternatives, but they do not show the untreated September outcome or establish a mechanism. Townships are an informative finer-scale comparison, not a second independent experiment.',
 PAPER+' · Table 1 (1)–(5), p. 250; Supplement §§S3–S5, S6.4, S7, Figs. S5–S8; draft slides 30–41; '+W6+'; '+W7,
 'Municipal clustering allows dependence over elections within each municipality, not arbitrary dependence across ports linked by geography or ferries. District-level IV clustering uses 20 districts, and the supplement reports bootstrap alternatives. These are inference questions distinct from confounding. Transport or media spillovers can contaminate controls, even when landings are measured correctly. Multiple treatment cohorts are not the issue in this municipal baseline with a common September post period; do not copy the reference deck’s staggered-rollout critique as a direct objection.'),
(51,'14','Keep a short stay from becoming a bottleneck','POLICY RECOMMENDATION','flow',[
 ('On arrival','Local teams provide safe shelter, health triage, interpreters and clear information.'),
 ('While people wait','Greek authorities staff registration and book transport to confirmed reception places.'),
 ('When ready to travel','Provide safe, supported onward travel. Preserve access to asylum and family unity.')],
 'Trigger extra staff, space and transport when queues or occupancy rise. Do not impose a departure deadline.',18,
 'A short stay for each person can still mean a queue at the port every day. Keep shelter and triage working, and match registration and ferry bookings to confirmed beds on the mainland. The goal is less avoidable waiting, not a deadline for moving people.',
 'A6 policy proposal; case motivation: '+PAPER+' · Supplement §S2, pp. S2–S3; draft slides 2–12 and 51–54.',
 'The supplement describes stays on the islands as typically less than 48 hours in 2015; that is context, not a policy target. Measure where the bottleneck is: triage/registration, transport, or destination capacity. Offer legal information and assistance, keep families together, support people unable to travel and transfer only when safe, lawful and suitable. Publishing wait times and service information should help both arrivals and residents.'),
(52,'14.1','Who does what when arrivals peak?','POLICY RECOMMENDATION','rows',[
 ('Municipalities','Open reserve shelter and triage; protect ordinary clinic access; report capacity daily.'),
 ('Greece','Deploy surge staff, pre-finance councils and match ferries to available mainland beds.'),
 ('EU and Member States','Release emergency funds and staff; arrange eligible transfers to confirmed places.')],
 'The island handles first reception. Greece and its EU partners share costs and provide reception places.',17,
 'Councils run first reception and flag capacity. Greece sends staff and advances funds, so islands are not left paying upfront. EU partners contribute money, teams and reception places for eligible transfers. A ferry only helps if there is somewhere suitable to go.',
 'A6 policy proposal; case motivation: '+PAPER+' · Fig. 1, p. 246 and Supplement §S2.',
 'Funding alone does not create ferry departures, available beds or caseworkers in time. Assign an operations lead, a confirmed receiving site and a handover of records before transfer. Set triggers using arrivals, occupancy and queue times, with a weather/transport disruption contingency. This is a proposed responsibility split, not a statement of current EU rules or a relocation guarantee.'),
(53,'14.2','Share capacity and costs before the next surge','POLICY RECOMMENDATION','rows',[
 ('Municipalities','Keep reserve sites and trained teams; help people who stay access housing and schools.'),
 ('Greece','Agree a mainland reception network and transport contracts; fund services in receiving areas.'),
 ('EU and Member States','Commit multi-year funding, reserve staff and reception places. Share costs by need and capacity.')],
 'Support port and destination communities. Do not simply move the queue to another municipality.',16,
 'Before the next surge, councils keep reserve plans. Greece signs transport contracts and supports mainland services. The EU and Member States commit funding, staff and places in advance. People who stay need longer-term support, and so do the communities receiving them.',
 'A6 policy proposal; scope caveat: '+PAPER+' · conclusion, p. 253; Supplement §S2.3.',
 'Example allocation rule: advance funds when verified arrivals or occupancy rise relative to local capacity, then reconcile documented costs. Include municipalities of first arrival and receiving destinations. Pre-agree burden sharing among states in finance, deployable teams and actual staffed places. For those who remain, fund housing, school access, language support and employment services where eligible. Integration is a separate long-term objective, not an effect inferred from the paper.'),
(54,'14.3','Judge the plan by safety, delays and cost','POLICY RECOMMENDATION','columns',[
 ('Track both ends of the journey','Days to suitable placement; shelter occupancy; access to asylum and care.\nClinic waits and cost by port and destination.'),
 ('Evaluate incremental support','Compare credible rollout groups and pre-trends.\nTrack spillovers and follow later outcomes.')],
 'The study gives a reason to prepare for concentrated arrivals. It did not test our response.',14,
 'Measure safety, waiting times and costs at both ends, and compare credible rollout groups. The Aegean result gives us a reason to prepare and share responsibility. It does not tell us which policy works or whether it changes votes.',
 'A6 evaluation proposal; '+W7+'; '+PAPER+' · conclusion, p. 253 (scope).',
 'Track registration access, legal support, safety, family unity, normal clinic waiting times, nights in temporary accommodation, confirmed placements, transfer completion, and costs for both sending and receiving communities. Audit who actually receives support, cost per safely accommodated person/day and reimbursement speed. If additional capacity can be phased in fairly, use a pre-specified, credible comparison; if feasible randomise timing of non-essential add-ons among comparable sites, never withhold basic care. With staggered adoption use appropriate cohort/time comparisons, check anticipation, and measure spillovers rather than assuming all untreated sites are unaffected. Political outcomes are secondary, not the criterion of humanitarian success.'),
(55,'14.4','A surge plan the whole system can rehearse','POLICY RECOMMENDATION','rows',[
 ('Trigger','Occupancy or queues exceed local capacity: release staff, funds and extra transport.'),
 ('Handover','Match travellers to staffed places before departure; protect rights, safety and family unity.'),
 ('Review','Track time to placement, care, costs and pressure in destination areas; revise the plan.')],
 'Do not count a shorter stay as success if access to protection or conditions worsen.',0,
 'Q&A: Set triggers in advance using operational data. Do not send people to full facilities or treat a shorter wait as success if safety or rights deteriorate.',
 'A6 implementation proposal inspired by the assignment case. No current legal obligation or budget figure claimed.',
 'If boats cannot operate, fund safe temporary accommodation and regular updates rather than allowing crowding to become routine. Check destination capacity daily and audit quality and access alongside flows. Agree funding before a surge, reconcile actual costs afterwards, and make sure the allocation formula captures pressures outside ports as well. Drop unrelated election and public-opinion statistics: they are not measures of the study outcome or the proposed policy’s effects.'),
]

SHORT = '''Our DiD estimates about two extra Golden Dawn votes per hundred valid ballots in the average exposed municipality. That is relative to a September counterfactual, not an observed outcome. The pre-election gap was stable, but fixed effects and local trends can miss a new port-specific shock. Distance predicts arrivals; if it also picks up an independent coastal shock, both estimates could share a bias. Queues caused by arrivals, by contrast, are a possible mechanism. Spillovers to comparison ports could distort the estimate. Ballots cannot tell us who changed their mind, and one election cannot tell us whether the effect lasted.

Even a brief stay can produce a persistent queue when arrivals keep coming. Municipalities should provide safe shelter and triage. Greece should advance funds and match registration and ferries to confirmed mainland places, without compromising access to asylum. The EU and Member States should commit staff, funding and reception places before the next surge. Support the destination communities as well as the ports. Judge the plan by safety, access, waits and costs at both ends. The paper estimated an electoral response to arrivals. It did not test these policies.'''

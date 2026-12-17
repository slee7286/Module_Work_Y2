"""Deterministic accounting for the inspected Week 1 lecture corpus."""
from pathlib import Path
import hashlib
import json
import re

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
BASE = 'source/lectures/2026-10-05_01/'
def dump(name, obj):
    (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
page_specs = [
 ('identity-navigation','micro2-w01-purpose','Title and lecturer identity; no independent economics assertion.'),
 ('identity-navigation','micro2-w01-purpose','Outline retained in topic sequence.'),
 ('identity-navigation','micro2-w01-purpose','Introduction divider.'),
 ('included','micro2-w01-course','Contacts and applied research/policy emphasis; biography compressed as nonessential sourceinfo.'),
 ('included','micro2-w01-purpose','Quantitative social science; rational agents, causation, business and policy decisions.'),
 ('principle-retained-artwork-omitted','micro2-w01-purpose','Meta/FCC/Google logos are decorative; auction applications retained.'),
 ('included','micro2-w01-purpose','Spectrum auction design, cumulative receipts and Nobel connection.'),
 ('included-deduplicated','micro2-w01-purpose','Spectrum repeated; advertising and Vickrey/design goals added.'),
 ('principle-retained-artwork-omitted','micro2-w01-purpose','Coupon pictures illustrate discounts; self-selection principle retained natively.'),
 ('included','micro2-w01-purpose','Inconvenience through coupons and digital codes.'),
 ('included-deduplicated','micro2-w01-purpose','Coupon self-selection and price-sensitive/insensitive segments.'),
 ('included','micro2-w01-course','All ten outline topics; later topics named for orientation, not authored.'),
 ('included','micro2-w01-course','Duration/break choice; Canvas; lectures and slides main resources.'),
 ('included','micro2-w01-course','Notes, readings, unassessed PS, tutorials, office hours and forum.'),
 ('included','micro2-w01-course','30/70 weights, deadline, groups, case briefs, oral assessment and exam format.'),
 ('included','micro2-w01-course','Attendance minimum and permitted/prohibited classroom devices/food.'),
 ('included-deduplicated','micro2-w01-course','Attendance repeated; participation and cold-calling added.'),
 ('included-deduplicated','micro2-w01-course','Ask early; decorative piecewise willingness-to-help joke compressed.'),
 ('included-native-principle','micro2-w01-course','Full study decision-tree logic expressed in prose, not slide screenshot.'),
 ('non-substantive-divider','micro2-w01-course','Questions slide; no question to solve.'),
 ('non-substantive-divider','micro2-w01-models','Models and maths divider.'),
 ('included','micro2-w01-models','Models simplify reality for understanding.'),
 ('principle-retained-artwork-omitted','micro2-w01-models','Geographic map: distances useful for engineering, unnecessary for simple route choice.'),
 ('principle-retained-artwork-omitted','micro2-w01-models','Schematic map: route-finding category explicitly contrasted.'),
 ('included-deduplicated','micro2-w01-models','Purpose-relative simplicity; more realistic need not mean better.'),
 ('included','micro2-w01-models','Maths precision and contact with data; intuition/graphics remain useful.'),
 ('included-with-labelled-correction','micro2-w01-maths','Functions, derivatives, optimisation and conditional FOC/SOC; false general equivalence corrected.'),
 ('non-substantive-divider','micro2-w01-maths','Questions slide; no missing question/answer.'),
 ('non-substantive-divider','micro2-w01-rents','Micro 1 recap divider.'),
 ('included-with-original-artwork','micro2-w01-rents','FT rental series; access via library; no causal identification inferred from time series.'),
 ('included-with-original-artwork','micro2-w01-rents','Fixed housing supply and initial equilibrium.'),
 ('included-animation-consolidated','micro2-w01-rents','Intermediate first-demand-shock animation retained through final p33 diagram/explanation.'),
 ('included-with-original-artwork','micro2-w01-rents','Final first-demand-shock chart: work from home/spacious accommodation.'),
 ('included-with-original-artwork','micro2-w01-rents','Mortgage rate/ownership-cost substitution shifts rental demand again.'),
 ('non-substantive-divider','micro2-w01-elasticity','Useful equations divider.'),
 ('included-with-labelled-qualification','micro2-w01-elasticity','Full elasticity definition, local percentage approximation and applications.'),
 ('included-with-labelled-qualification','micro2-w01-competition','Price taking, output FOC, supply and possible positive profits; shutdown/fixed-cost scope clarified.'),
 ('included','micro2-w01-surplus','Welfare, CS/PS areas and complete constant-elasticity expressions with restrictions/proofs from Note section 2.'),
]
pages=[]
for page,(status,sec,reason) in enumerate(page_specs,1):
    pages.append(dict(source=BASE+'Lecture 1.pdf', physical_page=page, status=status, section_ids=[sec], rationale=reason, text_inspected=True, render_inspected=True))
notes = [
 (1,'included-context-and-proof',['micro2-w01-surplus','micro2-w01-constant-elasticity'],'Section 1 explicitly supplements Lecture 2; section 2 opens Lecture 1 surplus proof. Introduction/exam-status metadata retained.', [], None),
 (2,'included',['micro2-w01-constant-elasticity','micro2-w01-cs-proof','micro2-w01-ps-proof'],'Section 2: equilibrium, CS integral/convergence and PS integral.',[],None),
 (3,'mixed-included-and-deferred',['micro2-w01-ps-proof'],'Section 2 ending PS formula included; section 3 starts optimal monopoly mark-ups.', ['section 3: Optimal Markups in Monopoly'],'micro2-w02-monopoly-markups'),
 (4,'deferred-to-week-2',[],'Section 3 ends; section 4 begins monopoly deadweight loss, local triangle approximation.', ['section 3 ending','section 4: Deadweight loss in monopoly'],'micro2-w02-monopoly-dwl'),
 (5,'deferred-to-week-2',[],'Section 4 continuation: Taylor expansions, elasticity allocation, second-order DWL and limits.', ['section 4 continuation'],'micro2-w02-monopoly-dwl'),
 (6,'deferred-to-week-2',[],'Section 5: two-part tariff optimality proof and numerical question (1).', ['section 5: Two-Part Tariffs; numerical example part (1)'],'micro2-w02-two-part-tariffs'),
 (7,'deferred-to-week-2',[],'Section 5 numerical example answers/parts (1)-(3); entry fee and demand rescaling.', ['section 5 numerical example parts (1)-(3)'],'micro2-w02-two-part-tariffs'),
 (8,'deferred-to-week-2',[],'Section 5 numerical example ending; source arithmetic discrepancy recorded, not silently adopted.', ['section 5 numerical example part (3) ending'],'micro2-w02-two-part-tariffs'),
]
for p,status,secs,reason,parts,target in notes:
    pages.append(dict(source=BASE+'Note 1.pdf',physical_page=p,status=status,section_ids=secs,rationale=reason,deferred_parts=parts,deferred_target=target,text_inspected=True,render_inspected=True))
# Inclusive, nonoverlapping line intervals, including blank lines and ASR noise.
t1=[
(1,18,'non-teaching','micro2-w01-course','ASR header, settling and greetings'),
(19,90,'included','micro2-w01-course','Canvas, notes supplementary, tutorial preparation and release of solutions'),
(91,192,'compressed-nonessential','micro2-w01-course','Lecturer/TA/admin identity; policy background retained, biography/music compressed'),
(193,308,'included','micro2-w01-purpose','Business/policy and auctions: lotteries, secondary markets, multidimensional bids and ad allocation'),
(309,342,'included','micro2-w01-purpose','Coupons, price sensitivity and revenue cannibalisation'),
(343,470,'included-with-incidental-chatter-compressed','micro2-w01-course','Market-structure continuum, outline, algorithmic pricing, policy, asymmetric information and exam revision'),
(471,516,'included','micro2-w01-course','Timings, supplementary notes, readings and office-hour arrangement'),
(517,602,'included-with-uncertainty-preserved','micro2-w01-course','Assessment, AI allowed for learning, no oral notes/devices, case swaps and uncertain group allocation'),
(603,658,'included-principle','micro2-w01-course','Class expectations and study support; psychological claims not promoted as evidence'),
(659,728,'included','micro2-w01-models','Model purpose; schematic versus geographic map; causation vs bundling forces'),
(729,794,'included-with-labelled-correction','micro2-w01-maths','Maths, functions, endogenous/exogenous and well-behaved interior optimisation'),
(795,890,'included','micro2-w01-rents','Rents, fixed supply, pandemic shift, ownership/rental substitution'),
(891,954,'included-with-labelled-qualification','micro2-w01-elasticity','Unitless elasticity; 20% times 1.5 first-order example'),
(955,1094,'included-with-labelled-qualification','micro2-w01-demand-caveats','Hoarding, Giffen, luxury, fixed quality and warranties'),
(1095,1137,'non-teaching','micro2-w01-course','Break announcement and ASR chatter'),
(1138,1206,'compressed-nonessential','micro2-w01-course','Break-side conversations about MSc/debate and cases; no new examinable economics derivation'),
(1207,1215,'non-teaching','micro2-w01-course','Resumption and seating'),
(1216,1334,'included-with-labelled-qualification','micro2-w01-competition','Competitive price taking, technology, fixed cost, FOC, aggregation and participation'),
(1335,1428,'included-with-labelled-correction','micro2-w01-inframarginal','Marginal/inframarginal and electricity merit order; PS versus net profit'),
(1429,1557,'included-with-conflict-preserved','micro2-w01-opportunity-cost','Ice cream business, accounting/economic costs, mixed units, time and capital'),
(1558,1664,'included-actually-taught-lecture2-introduction','micro2-w01-market-power','Monopoly/monopsony, hospitals/nurses, consumer constraint and examples'),
(1665,1763,'included-with-legal-qualification','micro2-w01-power-sources','Patent disclosure/innovation, generics, trade secrets, network infrastructure and regulation'),
(1764,1883,'included-principle','micro2-w01-power-sources','Search-data learning, network effects and communications lock-in; garbled share not asserted'),
(1884,1947,'included-with-attributed-case-values','micro2-w01-power-sources','Defaults/foreclosure, Android/Apple and slotting allowances conditional on market power'),
(1948,2078,'included-actually-taught','micro2-w01-monopoly-maths','Uniform-price monopoly objective, MR, product rule, inframarginal price loss and linear demand'),
(2079,2132,'included-with-labelled-correction','micro2-w01-monopoly-maths','MR=MC, one degree of freedom and shaded-area decomposition corrected for fixed costs'),
(2133,2179,'non-teaching','micro2-w01-course','Closing, conversation and ASR noise'),
]
t2=[
(1,39,'non-teaching','micro2-w01-course','ASR header, AV setup and greetings'),
(40,124,'included','micro2-w01-course','Canvas, slides main resource, supplementary notes and tutorial preparation'),
(125,256,'compressed-nonessential','micro2-w01-course','Identity, policy/academic background, contact channels; personal anecdotes compressed'),
(257,398,'included','micro2-w01-purpose','Business/policy, auction vs posted price, allocation, lotteries, scoring and ads'),
(399,456,'included','micro2-w01-purpose','Coupon self-selection incentive explanation'),
(457,600,'included','micro2-w01-course','Market power continuum, oligopoly, algorithmic collusion, asymmetric information and health/insurance applications'),
(601,718,'included','micro2-w01-course','Lecture timing, assessment, calculators, prior papers, oral-only and AI preparation rules'),
(719,808,'included-principle','micro2-w01-course','Classroom/study expectations and help; unsupported device claims not adopted'),
(809,872,'included','micro2-w01-models','Models/maps, purpose, demand/supply and causal reasoning'),
(873,930,'included-with-labelled-correction','micro2-w01-maths','Functions including production/utility, inverse-demand naming slip, exogenous/endogenous and interior optima'),
(931,1042,'included','micro2-w01-rents','Time series are equilibria; fixed stock, pandemic and mortgages'),
(1043,1099,'non-teaching','micro2-w01-course','Break, AV and casual chatter'),
(1100,1106,'included-orientation-only','micro2-w01-course','Principal-agent link to corporate finance; no new formal model'),
(1107,1165,'non-teaching','micro2-w01-course','Break-side personal/course-size conversation and restart'),
(1166,1254,'included-with-labelled-qualification','micro2-w01-elasticity','Petrol example; general elasticities; units and sign conventions'),
(1255,1438,'included-with-labelled-qualification','micro2-w01-demand-caveats','Fixed expectations/quality, Ferrari/Lamborghini, guarantees, status, Giffen and disputed potatoes'),
(1439,1516,'included','micro2-w01-competition','Price-taking objective, FOC, economic increment vs derivative'),
(1517,1574,'included-with-labelled-correction','micro2-w01-inframarginal','Cost heterogeneity, merit order, area and fixed integration constant'),
(1575,1695,'included-with-conflict-preserved','micro2-w01-opportunity-cost','Shop numbers, opportunity costs, yearly units, degree alternative and economic MC'),
(1696,1844,'included-actually-taught-lecture2-introduction','micro2-w01-market-power','Monopsony/nurses, monopoly constraint, local Tesco, water/transport/legal examples'),
(1845,1940,'included-with-legal-qualification','micro2-w01-power-sources','Patents, disclosure, generics, Coca-Cola, unique Kodak example and natural monopoly'),
(1941,2027,'included-principle','micro2-w01-power-sources','Search data and long tail; distinct social network effects and lock-in'),
(2028,2080,'included-with-attributed-case-values','micro2-w01-power-sources','Android/defaults/Apple and slotting-allowance analogy'),
(2081,2200,'included-actually-taught','micro2-w01-monopoly-maths','Uniform pricing, MR derivative, linear wedge, MR=MC and one degree of freedom'),
(2201,2221,'non-teaching','micro2-w01-course','Closing/ASR chatter'),
]
trans=[]
for stream,rows in [(1,t1),(2,t2)]:
    for start,end,status,sec,why in rows:
        trans.append(dict(source=BASE+f'lecture_transcript_{stream}.txt',line_start=start,line_end=end,status=status,section_ids=[sec],rationale=why))
inputs=[]
for f in ['Lecture 1.pdf','Note 1.pdf','lecture_transcript_1.txt','lecture_transcript_2.txt']:
    p=ROOT/'snapshot'/BASE/f
    inputs.append(dict(source=BASE+f,snapshot_path='snapshot/'+BASE+f,sha256=sha(p),bytes=p.stat().st_size,line_count=len(p.read_text().splitlines()) if p.suffix=='.txt' else None))
body=(OUT/'body.tex').read_text()
sections=re.findall(r'\\label\{(micro2-w01-[^}]+)\}',body)
deferred=[
 dict(id='micro2-w02-monopoly-markups',target_week=2,source=BASE+'Note 1.pdf',physical_pages=[3,4],source_section='3',scope='Full constant-elasticity monopoly markup derivation; begins p3 after section2; ends top p4.',reason='Not reached as a constant-elasticity markup derivation in these transcripts.',status='awaiting-week-2-permission'),
 dict(id='micro2-w02-monopoly-dwl',target_week=2,source=BASE+'Note 1.pdf',physical_pages=[4,5],source_section='4',scope='Entire local DWL approximation proof and limiting cases.',reason='Lecture 2 material beyond the introduction actually taught.',status='awaiting-week-2-permission'),
 dict(id='micro2-w02-two-part-tariffs',target_week=2,source=BASE+'Note 1.pdf',physical_pages=[6,7,8],source_section='5',scope='Entry-fee/usage-price proof and complete three-part numerical example.',reason='Pricing scheme not taught in either Week1 recording.',status='awaiting-week-2-permission',stable_problem_id='micro2-note1-two-part-example',subparts=['1','2','3'],source_error='p8: (1/2)*10*(135/8)=84.375, not the printed 168.75. Verify and label when Week2 authorised.'),
]
dump('coverage.json',dict(schema_version=1,component='lecture',event_id='micro2-w01-lecture',date=dict(value='2026-10-05',status='folder-derived-provisional'),authorisation=dict(week=1,later_weeks='awaiting-sequential-permission'),source_inputs=inputs,sections=sections,pdf_pages=pages,transcript_ranges=trans,deferred_sources=deferred,accounting=dict(pdf_pages=46,lecture_pages=38,note_pages=8,transcript_lines=4400,stream_lines={'1':2179,'2':2221}),interpretation='Every physical page and every transcript line has a disposition. Accounting completeness is not proof of semantic completeness; see review-gaps and verification scope.'))
dump('review-gaps.json',dict(status='authoring-complete-pending-parent-final-pdf-review',gaps=[
 dict(id='date-unverified',severity='review',section='micro2-w01-course',locator='folder source/lectures/2026-10-05_01',detail='5 October 2026 inferred from folder only; parent heading must mark provisional.'),
 dict(id='source-scope-mismatch',severity='resolved-by-explicit-scope',locator=BASE+'Note 1.pdf physical p1 section1',detail='Note explicitly supplements Lecture2. Include section2 linked Lecture1; defer sections3-5 with stable targets.'),
 dict(id='max-equivalence',severity='corrected-visible',locator=BASE+'Lecture 1.pdf physical p27',detail='FOC necessary interior; strict negative SOC sufficient local, not equivalent. Counterexample -x^4 included.'),
 dict(id='elasticity-finite-change',severity='corrected-visible',locator=BASE+'lecture_transcript_1.txt lines936-952; lecture_transcript_2.txt lines1174-1194',detail='30% is first-order response, not exact finite change. Constant elasticity gives 23.9274% fall.'),
 dict(id='profit-fixed-cost',severity='corrected-visible',locator=BASE+'lecture_transcript_1.txt lines1292-1320,2102-2126; lecture_transcript_2.txt lines1568-1572',detail='PS subtracts variable cost; net profit subtracts fixed cost. Unavoidable sunk fixed costs do not determine shutdown.'),
 dict(id='opportunity-cost-stream-numbers',severity='conflict-preserved',locator=BASE+'lecture_transcript_1.txt lines1466-1534; lecture_transcript_2.txt lines1600-1668',detail='Accounting profits 50 vs garbled 36/40; periods mixed in stream1. Do not manufacture missing component costs. Explicit annual normalisations labelled.'),
 dict(id='patent-term',severity='qualification-visible',locator=BASE+'lecture_transcript_1.txt lines1646-1652; lecture_transcript_2.txt lines1838-1844',detail='Spoken 25-year patent rule and 18/19 effective years not universal; no exact legal term asserted without jurisdictional evidence.'),
 dict(id='demand-status-warranty',severity='qualification-visible',locator=BASE+'lecture_transcript_2.txt lines1318-1438',detail='Status argument is not universal proof against Veblen demand; inferior not intrinsically low-quality; warranties need incentive conditions; potato historical example disputed.'),
 dict(id='source-product-rule',severity='corrected-visible',locator=BASE+'lecture_transcript_1.txt lines2016-2024; lecture_transcript_2.txt lines2116-2122',detail='Recordings call MR product differentiation chain rule; corrected terminology in clean prose.'),
 dict(id='unreliable-current-case-values',severity='attributed-not-verified',locator=BASE+'lecture_transcript_1.txt lines1766-1780,1906-1924; lecture_transcript_2.txt lines1944-1958,2050-2058',detail='Garbled market shares not reconstructed. Approx US$20bn default payment labelled lecture illustration, not current independently verified value.'),
 dict(id='note8-arithmetic',severity='deferred-correction-required',locator=BASE+'Note 1.pdf physical p8, section5 numerical example part3',detail='Printed CS/profit168.75 conflicts with (1/2)*10*(135/8)=84.375. Do not propagate error into Week2.'),
 dict(id='later-note3-notation',severity='deferred-review',locator=BASE+'Note 1.pdf physical p3 section3',detail='Inspect denominator parentheses in inverse-demand-elasticity substitution during Week2. No later-week derivation authored here.'),
 dict(id='final-rendering',severity='parent-verification-required',locator='lecture/body.tex',detail='Parent owns final six PDFs; inspect both editions and combined placement/selectability after assembly. Local validation is not final assembly review.'),
],review_scope=dict(source_text='All38+8 PDF pages and both full transcripts read; renders inspected as contact sheets, diagram/chart crops separately inspected.',semantic_review='Author-reviewed synthesis and independently coded calculations; no separate reviewer model.',external_sources='None; provided corpus only.',missing_week1_lecture_files='No known missing file in delegated lecture scope. Unavailable Lecture2 slides not claimed inspected.')))
dump('assembly-ledger.json',dict(event_id='micro2-w01-lecture',body='lecture/body.tex',event_parent_supplies_heading=True,ordering=['micro2-w01-lecture','micro2-w01-tutorial','micro2-w02-lecture','micro2-w02-tutorial'],scope='Authorised Week1 lecture only; ordering entries for later weeks are reserved, not generated.',section_ids=sections,problem_ids_in_lecture=[],deferred_problem_ids=['micro2-note1-two-part-example'],deferred_sources=deferred,practice_assembly='Parent/tutorial owner must retain PS1 stable IDs and question-immediate-answer pairs; later multiweek PS merger should sort by teaching-week/event then original problem order, not collect remote answer appendices.',required_packages=['amsmath','amssymb','graphicx','hyperref','fontspec','upquote','babel (british)','enumitem','url (obeyspaces; load before hyperref)'],recommended_parent_settings={'margin':'24mm','parindent':'0pt'},figure_unit='centre+minipage encloses graphic, caption and citation; each graphic precedes dependent explanation',source_citation_paths='Module-relative source/ paths; snapshot hashes in coverage.json',body_sha256=sha(OUT/'body.tex')))
print(json.dumps(dict(pdf_pages=len(pages),transcript_ranges=len(trans),transcript_lines=sum(x['line_end']-x['line_start']+1 for x in trans),section_ids=len(sections),deferred_topics=len(deferred))))

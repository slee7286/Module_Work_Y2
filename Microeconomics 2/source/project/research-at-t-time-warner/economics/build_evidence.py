"""Build an exact-substring evidence register from inspected source lines.
Local-only outputs; parent ledger is read-only. No network or model calls.
"""
from pathlib import Path
import re, json, hashlib, datetime
R=Path(__file__).resolve().parent
P=R.parent
local=json.loads((R/'sources-ledger.json').read_text())
parent=json.loads((P/'sources-ledger.json').read_text())
S={str(s['id']):s for s in local['sources']}
S.update({str(s['id']):s for s in parent['sources'] if s['id'] in [7,40,41,46,47]})
paths={s['id']:(R/s['capture_file']).resolve() for s in local['sources']}
paths.update({'7':P/'captures/appeal.txt','40':P/'captures/vertical-review.txt','41':P/'captures/shapiro.txt','46':P/'captures/district-ocr.txt','47':P/'captures/scholars-amicus.txt'})
# Source role is a classification of the inspected document, not a numerical evidence weight.
roles={'E1':'defence authors; attributed account and assigned source','E2':'Phoenix Center policy bulletin; DOJ hosts submission, not author','E3':'independent structural empirical scholarship; adjacent setting, no AT&T causal estimate','E4':'plaintiff posttrial advocacy; allegations not findings','E5':'independent mechanism commentary; confidential-case applicability expressly limited','E6':'defendants primary pleading; proposal description not full offer','7':'appellate opinion; judicial evaluation not causal estimation','40':'Margaret E. Slade sole-authored independent survey; general evidence','41':'DOJ trial economist retrospective argument; opposing advocate, not neutral','46':'district opinion OCR; targeted numerical discrepancy check only','47':'27 scholars; formally neither-party, critical of district economics; no ultimate-outcome position'}
claims=[]
def add(sid,label,start,end,status):
    sid=str(sid); path=paths[sid]; text=path.read_text(); lines=text.splitlines()
    quote='\n'.join(lines[start-1:end])
    assert quote and quote in text, (sid,label)
    pages=[]
    current=None
    for n,line in enumerate(lines[:end],1):
        m=re.match(r'=== PHYSICAL PDF PAGE (\d+) ===',line) or re.match(r'## Physical PDF page (\d+) of 10',line)
        if m:
            current=int(m.group(1))
        if start<=n<=end and current not in pages: pages.append(current)
    if sid=='E1': printed='No visible printed page number; chapter heading/endnote plus physical page'
    elif sid=='41': printed=[p+302 for p in pages]
    elif sid=='E2': printed=[p-1 if p>1 else 'cover letter' for p in pages]
    elif sid=='E3': printed=[p+889 if p>1 else 'cover sheet' for p in pages]
    elif sid=='E4': printed=[p-1 if p>1 else 'unnumbered cover' for p in pages]
    elif sid=='47': printed=[p-8 if 9<=p<=39 else (f'{p-42}a' if 43<=p<=50 else 'front/back matter') for p in pages]
    else: printed=pages
    claims.append(dict(claim_id=f'ECON-C{len(claims)+1:03}',claim=label,source_id=sid,url=S[sid]['url'],capture_file=str(path.relative_to(P)) if path.is_relative_to(P) else str(path),physical_pdf_pages=pages,printed_page_locator=printed,line_range=[start,end],quote=quote,quote_match='PASS: exact retained-capture substring',status=status,source_role=roles[sid]))

D='attributed chapter claim; not independently replicated'
A='opposing expert argument; inspect assumptions, not neutral verdict'
J='judicial record; describes assessment or correction, not observed causal effect'
F='reported econometric estimate/design; inspected but not replicated'
M='structural model estimate/simulation; not raw observed merger effect'
for label,a,b in [
('Author involvement disclosed',411,411),('Opposing vertical mechanisms and theoretical ambiguity',99,107),('Two-stage bargaining and retail model',115,137),('Base wholesale and retail predictions',143,145),('Margin disagreement',151,151),('Outside good and proportional diversion',153,153),('Bargaining-weight disagreement',155,155),('Departure survey, corrections, contracts and joint alternative',157,169),('Institutional remedy and model objections',177,187),('Comcast outcome/conditions ambiguity',199,203),('Carlton retrospective data and reported results',205,209),('Comcast expiry, monitoring and delay',211,213),('No new departure evidence and no blackouts as of chapter account',223,225),('Margin-data confidentiality',227,227),('Satellite shares, cord-cutting and asserted rerun',229,239),('Turner charts and nonpublic arbitrations',241,267),('Retail counterfactual argument',269,277),('Vertical harm possible and empirical specificity required',281,283),('Authors remedy taxonomy argument and conclusion',293,299),('Alpha convention and gains from trade',303,318),('Price-increment formula and departure/diversion definitions',337,359),('71 percent conditional sensitivity',447,447),('Rebuttal paragraph72 source for chapter alternative',461,461),('Final-offer definition and opposing model admission',465,475),('Same-team 2022 citation and contract-timing note',493,497),('Caveat on remedy effectiveness and appendix source',509,521)]: add('E1',label,a,b,D)
for label,a,b in [
('Ford authorship, bulletin number and date',55,88),('Cover letter shows submitted paper not DOJ-authored research',25,43),('Package estimand cannot separate conditions from incentives',568,575),('DiD equation and clustered inference',612,627),('Data construction and sample period/selection',730,751),('Comparator checks, costs, fixed effects and real prices',833,857),('Table2 point estimates and t statistics',893,915),('Post-period audience selection and visual exclusions',947,980),('Table3 results and few-cluster qualification',998,1022),('USA results and limitations',1055,1087),('Pooled general-interest Table5',1109,1127),('News comparison cannot be constructed reliably',1131,1139),('News evidence assigned little credibility',1166,1175),('Sports treatment estimates not significant',1192,1208),('Regional sports positive small estimates not significant',1225,1253),('Full conclusion and conditions ambiguity',1282,1301)]: add('E2',label,a,b,F)
for label,a,b in [
('Study data, model and simulated policy effects',55,64),('Incomplete internalisation estimate',2063,2076),('2007 RSNs and integration/access scenarios',2111,2166),('Three mechanisms and equilibrium ambiguity',2211,2258),('Individual Philadelphia welfare point estimate and uncertainty',2283,2301),('Average price change and weighted-percent caveat',2422,2437),('TableV different baselines and uncertainty',2453,2484),('Welfare with access rules',2513,2532),('Foreclosure and access-rule removal effects',2573,2601),('Average net effects and heterogeneity',2625,2661),('Foreclosure-parameter sensitivity',2675,2689),('Satellite repricing robustness',2696,2717),('Conclusions and omitted effects',2726,2761)]: add('E3',label,a,b,M)
for label,a,b in [('Enforceability and consideration critique',648,674),('Nationwide/skinny-bundle benchmark critique',763,773)]:add('E4',label,a,b,'plaintiff allegation/argument; not adopted finding')
for label,a,b in [('MFNs can have either sign; unconditional definition',34,49),('Confidentiality prevents case-specific MFN attribution',89,99),('Contracting alternative to integration',101,117),('MFN thicket obstructs fixed-fee contracting',227,239),('Unconditional MFNs can undo tariff gains',256,296),('Merger-specificity qualification and MFN caveats',324,355),('Cross-licensing/MFN mechanism',357,400)]:add('E5',label,a,b,'mechanism argument; expressly limited case-specific evidence')
add('E6','Seven-year, no-dark, best-offer, FMV and judicial-review proposal',228,242,'defendants pleading describes proposal; underlying offer not captured')
for label,a,b in [('Shapiro states he was DOJ trial expert',12,24),('Blackout timing and repeated bargaining issue',350,378),('Recursive/alternating-offer response to one-shot criticism',391,419),('Corporate-profit-maximisation criticism',440,474),('Contracts delay harms and need not delay EDM',807,819),('Rebuttal wholesale figure differs from chapter base',840,852),('EDM combined-profit incentive',888,928),('EDM merger-specificity is factual; quantitative size needs verification',942,977),('Acknowledged equilibrium feedback simplification',1289,1317),('Simplifications and limitations',1391,1407),('Government did not adequately explain rejection of Comcast remedy',1525,1538),('Original model omitted contracts/arbitration',1591,1619),('Remedy risks and focus on efficacy',1627,1647)]:add('41',label,a,b,A)
for label,a,b in [('Survey sole authorship',1,13),('Integration evidence transport limitations',158,167),('EDM is pricing not production efficiency; qualified literature',200,249),('Foreclosure and welfare can coexist with heterogeneity',278,305),('Structural evidence and partial internalisation',675,696),('Institutional detail and qualified use of tools',715,733)]:add('40',label,a,b,'independent general survey; primary studies not individually inspected unless separately cited')
for label,a,b in [('Cover says neither party',17,18),('No ultimate-outcome position and no party funding/authorship',253,273),('No automatic efficiencies presumption',288,311),('Critique of divisional independence',341,359),('Blackout probability versus bargaining stakes',982,1015),('Signatory addendum, first entries',1141,1161),('Further signatory entries, including economists',1193,1210),('Signatory entries including Scott Morton and Stiglitz',1264,1304)]:add('47',label,a,b,'neither-party amicus argument; not an independent AT&T outcome estimate')
for label,a,b in [('Arbitration offer and continued carriage',430,444),('Evidence credited and inputs questioned',614,684),('Review uncertainty and problematic statements',688,706),('Corporate-wide profit principle and caveat',1031,1061),('Nonprice harms and no universal quantification requirement',1262,1283),('Model omission and changing industry',1305,1335),('Firm/consumer savings correction and no balancing',1337,1355)]:add('7',label,a,b,J)
for label,a,b in [('52-cent trial scenario, four changes and testimony source',4132,4138),('Trial Turner low-end loss9 percent',4156,4165),    ('Trial9.4 percent is Suddenlink-Viacom benchmark',4425,4436),
    ('Lifetime values1324and821 are not monthly contribution margins',4867,4889),
]:add('46',label,a,b,J+'; OCR wording retained')

out={'schema_version':1,'scope':'economic defence, retrospective and balanced critical evaluation; local ECON IDs; no lecture6&7','quote_policy':'verbatim capture substrings, including extraction/OCR artefacts; no snippets used as body evidence','claim_count':len(claims),'claims':claims}
(R/'evidence.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
refs=['# Source identities for economics chapters','', 'Local E identifiers are deliberately separate from the parent numbered ledger; parent remaps without changing source identity.','']
for sid in sorted(S,key=lambda s:(not s.startswith('E'),int(s[1:]) if s.startswith('E') else int(s))):
    title=S[sid]['title']
    if sid=='40':title='Margaret E. Slade, Vertical Mergers: A Survey of Ex Post Evidence and Ex Ante Evaluation Methods (retained 2020 author manuscript)'
    if sid=='47':title='Brief for 27 Antitrust Scholars as Amici Curiae in Support of Neither Party (13 August 2018)'
    refs += [f'- [{sid}] {title}. {S[sid]["url"]}',f'  - Role/status: {roles[sid]}. Capture: `{paths[sid]}`.']
(R/'sources-reference.md').write_text('\n'.join(refs)+'\n')
print(json.dumps({'exact_quote_entries':len(claims),'all_substring_checks':'PASS','source_counts':{sid:sum(c['source_id']==sid for c in claims) for sid in S}},indent=2))

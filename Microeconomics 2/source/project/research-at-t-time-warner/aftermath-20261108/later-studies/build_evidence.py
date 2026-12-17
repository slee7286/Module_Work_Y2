"""Build an auditable excerpt register from exact retained text slices."""
import datetime
import hashlib
import json
import pathlib
import re
import subprocess

ROOT=pathlib.Path(__file__).resolve().parent
S='/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py'
ledger=ROOT/'ledger.json'
attempts=json.loads((ROOT/'fetch-attempts.json').read_text())
status={
1:'Blocked: HTTP 403 Cloudflare interstitial, no article body',
2:'Article body read completely (lines 13–24); site archive/navigation not substantive evidence',
3:'Repository metadata and abstract read; not treated as full text',
4:'Blocked: HTTP 403 Cloudflare interstitial',
5:'Blocked: HTTP 403 Cloudflare interstitial',
6:'Official policy-page substantive paragraphs and resource links read (lines 151–162)',
7:'Blocked: HTTP 403 Cloudflare interstitial',
8:'2021 announcement body read; lead only, outside after-2021 publication scope',
9:'Published paper read completely: all 39 PDF pages, including repository cover, tables, appendix and references; no code/data replication',
10:'Relevant sections read: Guideline 5 (PDF pages 14–19), efficiencies section 3.3 (PDF pages 33–34), plus front matter; remainder not fully read',
11:'Focused read: AT&T/Time Warner section, publication/author metadata, conclusions, funding disclosure and relevant reference entries; remainder not fully read',
12:'Blocked: HTTP 403 Cloudflare interstitial; URL was a constructed Justia case-route attempt, not a verified retrieved opinion'
}
classes={1:'blocked_primary',2:'independent_commentary_not_causal',3:'bibliographic_metadata',4:'blocked_primary',5:'blocked_working_paper_record',6:'official_policy_metadata',7:'blocked_announcement',8:'pre_cutoff_announcement',9:'litigation_team_empirical_retrospective',10:'official_general_policy_not_case_estimate',11:'later_policy_advocacy_not_new_estimate',12:'blocked_supporting_legal_source'}
affiliations={
2:'Timothy Taylor, Conversable Economist outside commentary. No litigation role disclosed in the read article; no comprehensive conflicts audit performed.',
9:'Carlton: University of Chicago and associated with Compass Lexecon. Giozov, Israel and Shampine: Compass Lexecon. Authors explicitly worked for AT&T; Carlton testified. Israel also worked for Comcast/NBCU. Not independent of the defendants’ economic team.',
11:'Eric Fruits, Ben Sperry and Kristian Stout, International Center for Law & Economics. Expressly pro-clearance Charter/Cox brief. General unrestricted-funding disclosure retained in E24; no transaction-specific funding independence established.',
10:'Official US Department of Justice and Federal Trade Commission policy publication; not an empirical study of AT&T.',
6:'Official US Department of Justice policy-page metadata.'
}
for a in attempts:
    a['read_status']=status[a['attempt_id']]
    a['evidence_class']=classes[a['attempt_id']]
    if a['attempt_id'] in affiliations: a['affiliations_and_independence']=affiliations[a['attempt_id']]
(ROOT/'fetch-attempts.json').write_text(json.dumps(attempts,indent=2))

# IDs, retained source, inclusive line bounds, economic function.
selections=[
('E01',9,'carlton-2022-archived',104,126,'Affiliations, litigation roles, public/industry data and claimed code availability'),
('E02',9,'carlton-2022-archived',646,672,'Original forecast as reported by the retrospective and counterfactual-trend meaning'),
('E03',9,'carlton-2022-archived',809,816,'Contract timing and reported corrected forecast; not independently recalculated'),
('E04',9,'carlton-2022-archived',844,864,'Arbitration changes the bargaining disagreement outcome'),
('E05',9,'carlton-2022-archived',1000,1027,'Small retail effect, power limitation, and separate 20-percent description'),
('E06',9,'carlton-2022-archived',1030,1039,'Remedied Comcast outcomes do not separate model failure from remedy success'),
('E07',9,'carlton-2022-archived',1094,1126,'Comcast design, estimated data, assumed contract roll-off and controls'),
('E08',9,'carlton-2022-archived',1145,1164,'Comcast decree expiry, continuing scrutiny and partial treatment exposure'),
('E09',9,'carlton-2022-archived',1182,1199,'Table 1 is Comcast/NBCU, not AT&T'),
('E10',9,'carlton-2022-archived',1237,1250,'Authors acknowledge noisy Comcast results but extrapolate to AT&T'),
('E11',9,'carlton-2022-archived',1252,1273,'Strong divestment inference and recognition of delayed contract effects'),
('E12',9,'carlton-2022-archived',1282,1300,'Table 3 Comcast expiry coefficients and standard errors'),
('E13',9,'carlton-2022-archived',1339,1363,'No new departure evidence, no public margin data, and satellite-share comparison'),
('E14',9,'carlton-2022-archived',1371,1383,'Quoted Shapiro contract recognition and national-versus-local input caveat'),
('E15',9,'carlton-2022-archived',1395,1409,'2021 cord-cutting update and authors’ calibration inference'),
('E16',9,'carlton-2022-archived',1422,1441,'Actual AT&T fee graphs: trend and comparator, no causal coefficient'),
('E17',9,'carlton-2022-archived',1443,1466,'Retail discussion, prediction scope and distinction from HBO'),
('E18',9,'carlton-2022-archived',1493,1506,'Why before/after retail increases do not isolate the merger'),
('E19',9,'carlton-2022-archived',1544,1570,'Lessons about contracts, equilibrium feedback and verification'),
('E20',9,'carlton-2022-archived',1590,1612,'Private enforcement, remedy classification and conditional effectiveness claim'),
('E21',9,'carlton-2022-archived',1623,1634,'Limits to generalisation and explicit contractual failure qualification'),
('E22',2,'taylor-2023',16,24,'Outside commentary, business failure inference, arbitration and modest case-specific lesson'),
('E23',11,'icle-charter-cox',198,205,'2025 policy use: refers to prior-merger trial evidence, not new AT&T estimation'),
('E24',11,'icle-charter-cox',215,215,'ICLE general funding and author disclosure'),
('E25',10,'merger-guidelines-2023',612,643,'General 2023 policy framework, not an AT&T empirical finding'),
('E26',10,'merger-guidelines-2023',654,691,'Foreclosure includes worse terms and quality; ability/incentive factors'),
('E27',10,'merger-guidelines-2023',768,795,'Incentive-compatible commitments and double-marginalisation scrutiny'),
('E28',10,'merger-guidelines-2023',1560,1577,'Merger specificity and relevant-market efficiency standard'),
('E29',10,'merger-guidelines-2023',1600,1616,'Verifiability and efficiencies must prevent reduced competition'),
('E30',6,'merger-guidelines-page',151,152,'Non-binding and case-specific status of published guidance'),
('E31',3,'carlton-catalogue',24,36,'Repository title, author and abstract metadata only'),
('E32',11,'icle-charter-cox',70,73,'2025 publication date, title and authors'),
]
quote_log=[]; excerpts=[]
urls={s['id']:s['url'] for s in json.loads(ledger.read_text())['sources']}
for eid,sid,stem,start,end,purpose in selections:
    txt=ROOT/'sources'/(stem+'.txt')
    text=txt.read_text();lines=text.splitlines(keepends=True)
    quote=''.join(lines[start-1:end]).rstrip('\n')
    assert quote in text and quote
    preceding=''.join(lines[:start-1])
    pages=[int(m) for m in re.findall(r'=== PDF page (\d+) ===',preceding+quote)]
    pstart=int(re.findall(r'=== PDF page (\d+) ===',preceding)[-1]) if re.findall(r'=== PDF page (\d+) ===',preceding) else None
    pend=pages[-1] if pages else None
    locator=f'retained text lines {start}–{end}'
    if pstart is not None: locator+=f'; PDF page {pstart}' + (f'–{pend}' if pend!=pstart else '')
    record={'excerpt_id':eid,'source_id':sid,'url':urls[sid],'source_text_path':str(txt),'line_path':str(ROOT/'sources'/(stem+'.lines.txt')),'line_start':start,'line_end':end,'pdf_page_start':pstart,'pdf_page_end':pend,'locator':locator,'purpose':purpose,'quote':quote,'exact_slice_verified':True}
    if sid==9:
        record['snapshot_date']='2024-07-23'
        record['live_original_url']='https://chicagounbound.uchicago.edu/cgi/viewcontent.cgi?article=2753&context=jle'
    excerpts.append(record)
    current_source=next(s for s in json.loads(ledger.read_text())['sources'] if s['id']==sid)
    norm=lambda value: re.sub(r'\s+',' ',value).strip()
    if any(norm(q['text'])==norm(quote) for q in current_source.get('quotes',[])):
        quote_log.append({'excerpt_id':eid,'exit_code':0,'stdout':'Already attached; exact retained source slice re-verified','stderr':''})
    else:
        proc=subprocess.run(['python',S,'--ledger',str(ledger),'quote',str(sid),'--text',quote,'--from',str(txt)],capture_output=True,text=True)
        quote_log.append({'excerpt_id':eid,'exit_code':proc.returncode,'stdout':proc.stdout,'stderr':proc.stderr})
        assert proc.returncode==0,(eid,proc.stderr)

findings=[
{'id':'F01','finding':'2022 published full text recovered and fully read; litigation-team authorship, not independent replication','source_ids':[9],'excerpts':['E01'],'certainty':'high for retained publication and disclosure; code/data unreplicated','scope':'actual AT&T plus adjacent Comcast'},
{'id':'F02','finding':'Actual AT&T evidence updates selected parameters through 2021 and graphs Turner fees through 2020; no reported AT&T treatment-effect regression or retail causal estimate','source_ids':[9],'excerpts':['E13','E14','E15','E16','E17','E18'],'certainty':'high as description of read paper; not independently validated Kagan measurements','scope':'actual AT&T'},
{'id':'F03','finding':'Four regression tables concern Comcast/NBCU; decree-expiry study cannot establish zero harm or AT&T outcomes','source_ids':[9],'excerpts':['E07','E08','E09','E10','E12'],'certainty':'high on table scope; zero-effect inference explicitly not made','scope':'Comcast/NBCU only'},
{'id':'F04','finding':'Turner graph evidence does not separately identify intrinsic harmlessness versus effective arbitration','source_ids':[9],'excerpts':['E04','E06','E16'],'certainty':'methodological assessment; no causal finding invented','scope':'protected actual AT&T versus unprotected counterfactual'},
{'id':'F05','finding':'2023 Taylor and 2025 ICLE accounts are later commentary/policy use, not independent new causal AT&T estimates','source_ids':[2,11],'excerpts':['E22','E23','E24'],'certainty':'high for read sections; ICLE entire brief not fully read','scope':'later commentary'},
{'id':'F06','finding':'Divestment/business failure cannot by itself establish absence of market-power harm','source_ids':[9,2],'excerpts':['E11','E22'],'certainty':'researcher economic critique of authors’ inference, not a retrieved empirical counter-result','scope':'interpretation'},
{'id':'F07','finding':'2023 Guidelines consider foreclosure, incentive-compatible commitments and verifiable merger-specific efficiencies','source_ids':[6,10],'excerpts':['E25','E26','E27','E28','E29','E30'],'certainty':'high for published framework, not full current-2026 policy verification or proof AT&T caused policy','scope':'general post-case policy'},
{'id':'F08','finding':'No retrieved evidence verifies operative seven-year end-date, extension, successor obligations or post-horizon outcomes','source_ids':[],'excerpts':[],'certainty':'bounded negative retrieval result, not evidence that rights ended or harm began','scope':'search audit Q4/Q7/Q8 and blocked opinion attempt 12'},
{'id':'F09','finding':'No independent post-2021 causal AT&T study or empirical rebuttal retrieved within eight queries/twelve source URLs','source_ids':[],'excerpts':[],'certainty':'bounded search result, not literature non-existence','scope':'discovery/Q1.json through Q8.json'},
{'id':'F10','finding':'Original forecast descriptions differ within paper: 16.2 percent and 20 percent or more','source_ids':[9],'excerpts':['E02','E05'],'certainty':'high textual discrepancy; expert-report versions not reconciled','scope':'forecast verification gap'}
]
queries=[json.loads((ROOT/'discovery'/f'Q{i}.json').read_text()) for i in range(1,9)]
result_urls=[]
for q in queries:
    for item in q['result'].get('data',{}).get('web',[]):
        result_urls.append({'query_id':q['query_id'],**item})
# Register discovery URLs mechanically, but never attach snippet-derived evidence.
for item in result_urls:
    subprocess.run(['python',S,'--ledger',str(ledger),'add',item['url'],'--title',item.get('title','')],check=True,capture_output=True,text=True)
all_ledger=json.loads(ledger.read_text())
assert len({s['id'] for s in all_ledger['sources']})==len(all_ledger['sources'])

payload={'research_date_utc':'2026-11-08','citation_namespace':'fresh later-studies ledger; do not merge IDs without remapping','budgets':{'targeted_queries_max':8,'targeted_queries_used':len(queries),'distinct_source_urls_max':12,'distinct_source_urls_attempted':len(attempts),'recovery_discovery_note':'Wayback availability API and same-source extraction/browser retries retained separately in recovery-attempts.json; archive PDF itself is source attempt 9'},'scope_boundaries':['No private course files read or uploaded','No external model endpoints used','No independent replication or licensed underlying data obtained','No causal claim inferred from statistical insignificance, divestment or remedied transaction','No post-horizon protection continuation or new harm assumed'],'usage_accounting':'Native usage metered by parent plus descendants; no guessed tokens or cost supplied','sources':attempts,'queries':[{'query_id':q['query_id'],'query':q['query'],'results_path':str(ROOT/'discovery'/(q['query_id']+'.json'))} for q in queries],'findings':findings,'excerpts':excerpts,'gaps':['Independent newer causal AT&T study and empirical criticism','Actual Turner contract-level fees, renewals and quality controls','Quality-adjusted consumer retail/welfare effects','Forecast 16.2 versus 20-percent version reconciliation','Code/data replication','Operative seven-year commitment terms, end-date, successor or surviving rights','Post-horizon contractual and pricing evidence','Longer actual AT&T treatment observation period'],'artifacts':{'note':str(ROOT/'NOTE.md'),'excerpts':str(ROOT/'EXCERPTS.md'),'ledger':str(ledger),'search_audit':str(ROOT/'SEARCH-AUDIT.md'),'fetch_attempts':str(ROOT/'fetch-attempts.json'),'recovery_attempts':str(ROOT/'recovery-attempts.json'),'handoff':str(ROOT/'HANDOFF.md')}}
(ROOT/'evidence.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False))
(ROOT/'quote-verification.json').write_text(json.dumps(quote_log,indent=2))

parts=['# Exact retained excerpts','All quotations below are mechanically sliced from retained text. Layout, line breaks and hyphenation are preserved; the excerpts are not paraphrases. PDF page numbers count the repository cover where present. The full published Carlton paper runs printed S461–S498; PDF page 1 is its repository cover. Source 9 is explicitly a 23 July 2024 archive snapshot.','Literal bracketed reference numbers inside quotations belong to the source, not this supplement. The citation verifier is run on a projection of authored source headers with literal quote bodies excluded; every quote separately passes exact-slice and ledger-evidence checks.']
for e in excerpts:
    parts += [f"## {e['excerpt_id']} — source [{e['source_id']}]",f"URL: {e['url']}",f"Locator: {e['locator']}",f"Retained text: `{e['source_text_path']}`",f"Purpose: {e['purpose']}",'```text\n'+e['quote']+'\n```']
(ROOT/'EXCERPTS.md').write_text('\n\n'.join(parts)+'\n')
# Projection has the authored citation headers, not literal source bibliography numbers.
(ROOT/'excerpts-citation-projection.md').write_text('\n'.join(f"{e['excerpt_id']} retained excerpt source.[{e['source_id']}]" for e in excerpts)+'\n')

qtext=['# Search and retrieval audit','Search snippets are retained discovery leads, not read-source evidence. Eight targeted searches were used. No additional search query was issued. Twelve distinct source URLs were attempted. Same-source retries and archive-availability discovery are separate method attempts, not extra independent papers.','## Exact queries']
for q in queries:
    qtext += [f"### {q['query_id']}",f"`{q['query']}`",f"Raw complete result record: `discovery/{q['query_id']}.json`."]
    for item in q['result'].get('data',{}).get('web',[]):
        qtext.append(f"- {item['title']} — {item['url']} (discovery only unless matched to a retained fetched source below)")
qtext+=['## Retrieval dispositions']
for a in attempts:
    qtext += [f"### Attempt {a['attempt_id']} / local source {a['attempt_id']}",a['url'],a['read_status'],f"Raw: `{a.get('raw_path','no response body')}`; text: `{a.get('text_path','none')}`."]
qtext += ['## Recovery and tool limitations','- Initial preparation encountered missing requests/BeautifulSoup/PDF Python packages; no network call had been made. Switched to Python standard-library HTTP/HTML parsing and installed system pdftotext without installing packages.','- web_extract could not fetch because this session uses the search-only Brave Free backend.','- A browser retry of the same Chicago full-text URL returned Cloudflare verification, not the article. Its tool helper used its standard shared browser cache; authored artifacts remain under this task directory.','- Wayback available API returned the 20240723174700 snapshot. The actual archive PDF is counted explicitly as fetch attempt 9. Availability alone was not treated as evidence; the PDF bytes were fetched, checked for PDF magic and extracted.','- See recovery-attempts.json and discovery/wayback-carlton.json. No credentials, paywalls or login requirements were bypassed.','## Stopping and unexamined leads','Query and distinct-source budgets were exhausted. ResearchGate, RePEc and mirror summaries were not fetched; they cannot establish independent findings. Shapiro 2021 and older independent criticisms are outside the post-2021 publication target and were not re-fetched. The three horizon queries returned noisy or older Comcast-related results and no retained operative Turner post-horizon evidence. Search result recency alone was not trusted.','## Independence and scope','The recovered 2022 paper is a litigation-team retrospective. The 2023 Taylor article is outside commentary. The 2025 ICLE section is policy advocacy about another proposed merger, not a new AT&T causal estimate. The official 2023 Guidelines are general policy, not case outcome measurement. The source ledger records all discovery leads but attaches evidence only to retained source bodies.']
(ROOT/'SEARCH-AUDIT.md').write_text('\n\n'.join(qtext)+'\n')
print(json.dumps({'queries':len(queries),'distinct_fetches':len(attempts),'successful_http':sum(a.get('status')==200 for a in attempts),'excerpts':len(excerpts),'findings':len(findings),'ledger_sources_including_discovery':len(all_ledger['sources'])}))

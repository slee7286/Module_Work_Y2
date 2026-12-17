"""Audit the economics deliverables and save scoped read/usage receipts.
Read-only outside this directory. All outputs stay in economics/.
This checks existence, exact quotations and IDs, not semantic truth by algorithm.
"""
from pathlib import Path
import json,re,hashlib,sqlite3,os,datetime,urllib.parse,py_compile
R=Path(__file__).resolve().parent
P=R.parent
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
source_paths={'E1':P.parent/'Micro 2 Group Project - Chapter 5.md','E2':R/'captures/ford-doj.txt','E3':R/'captures/crawford-et-al.txt','E4':P/'captures/government-posttrial.txt','E5':R/'captures/mfn-thicket.txt','E6':R/'captures/defendants-answer.txt','7':P/'captures/appeal.txt','40':P/'captures/vertical-review.txt','41':P/'captures/shapiro.txt','46':P/'captures/district-ocr.txt','47':P/'captures/scholars-amicus.txt'}
# Full sequential intervals reflect tool reads in this child session, including before compaction.
ranges={'E1':[(1,521)],'E2':[(1,1317)],'E3':[(1,330),(2045,2907)],'E4':[(632,811)],'E5':[(1,428)],'E6':[(1,322)],'7':[(1,1371)],'40':[(1,980)],'41':[(1,1998)],'46':[(4100,4175),(4420,4441),(4856,4920)],'47':[(1,1347)]}
coverage=[]
for sid,path in source_paths.items():
    lines=path.read_text().splitlines(); seen=set(); pages=set(); current=None
    for a,b in ranges[sid]:seen.update(range(a,min(b,len(lines))+1))
    for n,line in enumerate(lines,1):
        m=re.match(r'=== PHYSICAL PDF PAGE (\d+) ===',line) or re.match(r'## Physical PDF page (\d+) of 10',line)
        if m:current=int(m.group(1))
        if n in seen and current is not None:pages.add(current)
    full=len(seen)==len(lines)
    coverage.append(dict(source_id=sid,path=str(path),sha256=sha(path),total_lines=len(lines),read_line_ranges=ranges[sid],read_line_count=len(seen),status='full sequential body read' if full else 'targeted partial body read; no whole-paper claim',physical_pages_touched=sorted(pages),physical_page_count_touched=len(pages),note='Keyword searches supplement these intervals but do not count as full reading. Pages touched do not imply every line of those pages was read.'))
modulemap=P/'module/module-concept-map.md'
module_scope={'map_path':str(modulemap),'map_sha256':sha(modulemap),'map_read':'complete254-line verified map supplied by module worker','worker_integrated_body_read':'targeted only: lines270-509,1146-1205,4010-4109; full module coverage belongs to module worker','teaching_boundary':'formal Nash bargaining, formal EDM and formal DiD are supplementary; Lecture6&7 not opened or used'}
(R/'read-coverage.json').write_text(json.dumps({'captured_at':now,'coverage_basis':'tool-read intervals from this child-session history; partial remains partial','sources':coverage,'module_scope':module_scope},indent=2)+'\n')

local=json.loads((R/'sources-ledger.json').read_text())
parent=json.loads((P/'sources-ledger.json').read_text())
ids={s['id'] for s in local['sources']} | {str(x) for x in local['root_sources_used']}
e=json.loads((R/'evidence.json').read_text())
assert len(e['claims'])==e['claim_count']
assert len({c['claim_id'] for c in e['claims']})==e['claim_count']
for c in e['claims']:
    sid=c['source_id'];text=source_paths[sid].read_text()
    assert c['quote'] in text,(c['claim_id'],'not exact')
    a,b=c['line_range'];assert c['quote']=='\n'.join(text.splitlines()[a-1:b])
    assert c['physical_pdf_pages'] and None not in c['physical_pdf_pages']
    assert c['url']
evidence_ids={c['source_id'] for c in e['claims']}
reports=[]
for name in ['02-defendants-economic-case.md','04-retrospective-evidence.md','05-critical-evaluation.md']:
    path=R/name;text=path.read_text()
    cited=set(re.findall(r'\[(E\d+|\d+)\]',text))
    assert not cited-ids,(name,cited-ids)
    assert not cited-evidence_ids,(name,cited-evidence_ids)
    malformed=re.findall(r'\[(?:E\d+|\d+),[^\]]+\]',text)
    assert not malformed,(name,malformed)
    links=[]
    for dest in re.findall(r'\]\(([^)]+)\)',text):
        if '://' in dest or dest.startswith('#'):continue
        target=(R/urllib.parse.unquote(dest.split('#')[0])).resolve()
        assert target.exists(),(name,dest)
        links.append(dest)
    reports.append({'file':name,'words':len(text.split()),'bytes':path.stat().st_size,'sha256':sha(path),'cited_source_ids':sorted(cited),'local_links_checked':len(links),'checks':'PASS: known source IDs; cited source has exact evidence; linked files exist. Not a semantic proof.'})
q=json.loads((R/'query-log.json').read_text())
assert len({x['query'] for x in q})==len(q)<=8
assert len({x['query_id'] for x in q})==len(q)
# Per-returned-URL disposition preserves leads that were not opened, rather than claiming exhaustion.
accepted={'https://www.justice.gov/atr/page/file/1046221/dl?inline=':'full body captured/read asE2','https://web.stanford.edu/~ayurukog/ECTA14031.pdf':'body captured asE3; targeted reading only','https://www.competitionpolicyinternational.com/wp-content/uploads/2018/08/CPI-Hovenkamp-Sukhatme.pdf':'full body captured/read asE5','http://business.cch.com/ald/ATTanswer11292017.pdf':'HTTP/extraction route failed; HTTPS body captured asE6; targeted reading only'}
dispositions=[]
for entry in q:
    results=entry['results'].get('data',{}).get('web',[])
    for item in results:
        u=item['url'];status=accepted.get(u,'discovery lead only; body not opened; not cited as substantive evidence')
        if '721268' in u:status='same-author retrospective; parent has metadata and blocked full-text attempts; not retried or claimed independent'
        elif 'ssrn.com' in u and '3911492' in u:status='same-author draft lead; not fetched or quoted; no draft substitution for blocked published body'
        elif 'scholarship.law.georgetown.edu/facpub/2084' in u:status='landing extraction failed; publishedCPI body captured via returned alternateURL asE5'
        dispositions.append({'query_id':entry['query_id'],'url':u,'title':item.get('title'),'disposition':status})
(R/'query-dispositions.json').write_text(json.dumps({'distinct_queries':len(q),'query_budget':8,'stopping_rule':'bounded marginal research; no claim of exhaustion; main issues have supporting/opposing bodies or explicit gaps','returned_url_entries':len(dispositions),'unique_returned_urls':len({x['url'] for x in dispositions}),'entries':dispositions},indent=2)+'\n')

# Read native counters only. This is a cumulative child-session snapshot, NOT a batch delta.
sid=os.environ.get('HERMES_SESSION_ID')
conn=sqlite3.connect('file:/home/siheon/.hermes/state.db?mode=ro',uri=True);conn.row_factory=sqlite3.Row
usage=[dict(x) for x in conn.execute('select * from session_model_usage where session_id=?',(sid,))]
cols={x['name'] for x in conn.execute('pragma table_info(sessions)')}
keys=[x for x in ['id','session_id','parent_session_id','source','started_at','ended_at'] if x in cols]
idcol='id' if 'id' in cols else 'session_id'
session_record=[dict(x) for x in conn.execute('select '+','.join(keys)+' from sessions where '+idcol+'=?',(sid,))] if keys else []
raw_totals={k:sum(x[k] for x in usage) for k in ['api_call_count','input_tokens','output_tokens','cache_read_tokens','cache_write_tokens','reasoning_tokens']}
receipt={'captured_at':now,'session_id':sid,'session_record':session_record,'measurement':'native state.db read-only current-session cumulative counters, not model self-report','attribution':'focused economics child session; do not add to any parent receipt that already includes descendants; no begin/finish batch delta was established here','raw_rows':usage,'raw_totals':raw_totals,'inclusive_input_tokens':raw_totals['input_tokens']+raw_totals['cache_read_tokens']+raw_totals['cache_write_tokens'],'reasoning_policy':'reasoning is contained in output; not added again','api_equivalent_cost_usd':None,'cost_status':'unpriced: no verified published card for exact gpt-6.1-sol; native included/zero counters are not a claim of zero API-equivalent cost','tool_costs':'6 measured web search queries; search/extraction invoices unavailable; no external model endpoints used','cutoff_caveat':'snapshot excludes model/tool use after this capture; parent may refresh without treating cumulative snapshots as additive events'}
(R/'usage-snapshot.json').write_text(json.dumps(receipt,indent=2)+'\n')
for name in ['fetch_economics.py','verify_calculations.py','build_evidence.py','audit_economics.py']:
    py_compile.compile(str(R/name),doraise=True)
calc=json.loads((R/'calculation-results.json').read_text())
assert calc['status']=='PASS' and calc['check_count']==len(calc['checks'])
summary={'captured_at':now,'status':'PASS','reports':reports,'total_words':sum(x['words'] for x in reports),'quote_entries':len(e['claims']),'distinct_sources_with_quote_evidence':len(evidence_ids),'calculation_assertions':calc['check_count'],'distinct_web_queries':len(q),'query_budget':8,'returned_url_entries':len(dispositions),'full_source_reads':[x['source_id'] for x in coverage if x['status'].startswith('full')],'verification_limits':'Automated exactness/identity/link/arithmetic gates passed. Economic causal validity and every prose-to-passage implication require human/parent review. No statistical replication claimed.','scope':'Onlyeconomics/ written by this workflow; parent source ledger only read.'}
(R/'verification.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
print('USAGE',json.dumps(raw_totals))

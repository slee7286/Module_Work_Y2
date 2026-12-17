"""Verify retained research artefacts and source/quote provenance."""
import hashlib
import json
import pathlib
import re
import subprocess

ROOT=pathlib.Path(__file__).resolve().parent
S='/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py'
subprocess.run(['python',str(ROOT/'build_evidence.py')],check=True)
ledger=json.loads((ROOT/'ledger.json').read_text())
assert len({s['id'] for s in ledger['sources']})==len(ledger['sources'])
checks=[]
for draft,subset in [('NOTE.md','note-cited-ledger.json'),('excerpts-citation-projection.md','excerpts-cited-ledger.json')]:
    text=(ROOT/draft).read_text().split('## Sources')[0]
    ids={int(x) for x in re.findall(r'\[(\d+)\]',text)}
    derived={**ledger,'sources':[s for s in ledger['sources'] if s['id'] in ids]}
    assert {s['id'] for s in derived['sources']}==ids
    (ROOT/subset).write_text(json.dumps(derived,indent=2))
    # Do not append registrations to these sparse, cited-only ledgers.
    render=subprocess.run(['python',S,'--ledger',str(ROOT/subset),'render','--replace-in',str(ROOT/draft)],capture_output=True,text=True)
    assert render.returncode==0,render.stderr
    verify=subprocess.run(['python',S,'--ledger',str(ROOT/subset),'verify',str(ROOT/draft),'--strict','--evidence','--min-coverage','0.5'],capture_output=True,text=True)
    checks.append({'draft':draft,'ledger':subset,'exit_code':verify.returncode,'stdout':verify.stdout,'stderr':verify.stderr})
# Appendix has original literal [n] source references; verify its authored projection above.
subprocess.run(['python',S,'--ledger',str(ROOT/'excerpts-cited-ledger.json'),'render','--replace-in',str(ROOT/'EXCERPTS.md')],check=True,capture_output=True,text=True)
data=json.loads((ROOT/'evidence.json').read_text())
for excerpt in data['excerpts']:
    text=pathlib.Path(excerpt['source_text_path']).read_text()
    lines=text.splitlines(keepends=True)
    exact=''.join(lines[excerpt['line_start']-1:excerpt['line_end']]).rstrip('\n')
    assert exact==excerpt['quote'] and exact in text,excerpt['excerpt_id']
for source in data['sources']:
    raw=pathlib.Path(source['raw_path'])
    assert raw.exists()
    assert hashlib.sha256(raw.read_bytes()).hexdigest()==source['sha256']
for q in data['queries']:
    assert pathlib.Path(q['results_path']).exists()
assert len(data['queries'])==8 and len(data['sources'])==12
assert len({s['url'] for s in data['sources']})==12
body=(ROOT/'NOTE.md').read_text().split('## Sources')[0]
words=len(re.findall(r'\b[\w’/-]+\b',body))
assert 1500<=words<=3000,words
quote_pairs={(s['id'],q['text']) for s in ledger['sources'] for q in s.get('quotes',[])}
result={'status':'PASS' if all(c['exit_code']==0 for c in checks) else 'FAIL','note_words_before_generated_sources':words,'targeted_queries':8,'distinct_source_fetches':12,'successful_http_responses':sum(s['status']==200 for s in data['sources']),'exact_excerpt_records':len(data['excerpts']),'unique_ledger_quote_entries':len(quote_pairs),'all_excerpts_equal_retained_line_slices':True,'all_raw_capture_hashes_match':True,'all_source_ids_unique':True,'citation_checks':checks,'visual_check':{'path':str(ROOT/'sources'/'carlton-figures-7-8.png'),'source_id':9,'locator':'PDF page 32; printed S491, Figures 7 and 8','observation':'Visually inspected: Figure 7 spans 2010–2020 with dollar axis and sum of Turner network rates versus fitted quadratic (2010–18). Figure 8 spans 2014–2020 and compares Turner versus other basic cable networks indexed to 2014=100. Neither graph displays confidence intervals or causal treatment coefficients.','status':'researcher visual inspection, not a verbatim textual quote'},'limits':['Underlying code/data not obtained or executed','Guidelines and ICLE brief only partially read in declared sections','Exact quote text may contain original literal bracketed citation numbers; only authored appendix projection undergoes citation-number checking','No independent confirmation of operative Turner seven-year commencement, expiry, survival or extension','No independent newer causal AT&T finding retrieved; budget-limited search']}
(ROOT/'verification.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
print(json.dumps(result,indent=2,ensure_ascii=False))
assert result['status']=='PASS'

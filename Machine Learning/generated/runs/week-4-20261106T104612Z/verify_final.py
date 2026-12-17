"""Check final Week 4 artifacts and their exact input/provenance dependencies."""
from pathlib import Path
import hashlib
import json
import re
import unicodedata
import pymupdf

ROOT=Path(__file__).resolve().parent
MODULE=ROOT.parents[2]
PROJECT=Path('/home/siheon/projects/module-knowledge')

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save(path,data):path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
def pixelkey(pix):
    if pix.alpha:pix=pymupdf.Pixmap(pix,0)
    return (pix.width,pix.height,pix.n,hashlib.sha256(pix.samples).hexdigest())
def normalise(text):return re.sub(r'\s+',' ',unicodedata.normalize('NFKC',text)).strip()
def assetkeys(path):
    path=Path(path)
    if path.suffix.lower()=='.pdf':
        with pymupdf.open(path) as d:
            return {pixelkey(pymupdf.Pixmap(d,x[0])) for p in d for x in p.get_images(full=True)}
    return {pixelkey(pymupdf.Pixmap(str(path)))}

def main():
    generation=json.loads((ROOT/'generation-report.json').read_text())
    checks=[]
    def check(name,value,details=None):
        checks.append({'name':name,'passed':bool(value),'details':details})
    records=json.loads((ROOT/'source-manifest.json').read_text())
    check('Exactly seven explicit week-4 inputs',len(records)==7 and generation['weeks']==[4])
    check('All snapshots and original sources unchanged',all(sha(ROOT/'snapshot'/r['path'])==r['sha256']==sha(MODULE/r['path']) for r in records))
    check('Reviewed preference policy unchanged',sha(ROOT/'authoring-contract/note-preferences.json')==sha(PROJECT/'config/note-preferences.json'))
    inventory=json.loads((ROOT/'input-inventory.json').read_text())
    preview=json.loads((ROOT/'cli-scope-preview.json').read_text())
    selected={x['path'] for x in preview['modules'][0]['files'] if x['status']=='selected'}
    check('Scoped CLI preview agrees with frozen inputs',preview['dry_run'] is True and preview['weeks']==[4] and selected=={r['path'] for r in records})
    check('Input accounting selects precisely the frozen corpus',{x['path'] for x in inventory['sources'] if x['status']=='selected'}=={r['path'] for r in records})
    check('No full-source screenshot appendix',not generation['original_full_page_screenshots_appended'])
    check('Three matching clean/full PDF pairs',len(generation['compiled'])==6 and {x['edition'] for x in generation['compiled']}=={'full','clean'})
    assets=json.loads((ROOT/'figure-assets.json').read_text())
    check('Every figure asset matches its manifest',all(sha(x['path'])==x['sha256'] for x in assets))
    allowed={kind:set().union(*(assetkeys(x['path']) for x in assets if Path(x['path']).is_relative_to(ROOT/kind))) for kind in ('lecture','tutorial')}
    artifacts=[]
    for artifact in generation['compiled']:
        path=Path(artifact['pdf']);tex=path.with_suffix('.tex');log=path.with_suffix('.log').read_text(errors='replace')
        evidence=json.loads(tex.with_suffix('.evidence.json').read_text())
        check(path.name+' PDF digest',sha(path)==artifact['sha256'])
        check(path.name+' TeX sidecar digest',sha(tex)==evidence['output_sha256'])
        check(path.name+' component digests',all(sha(x['path'])==x['sha256'] for x in evidence.get('components',[])))
        check(path.name+' no overfull boxes','Overfull' not in log)
        check(path.name+' no missing output glyphs',not re.search(r'[Mm]issing character:',log))
        with pymupdf.open(path) as doc:
            pages=[page.get_text() for page in doc];text=normalise('\n'.join(pages));bounds=[];found=set()
            check(path.name+' page count',len(doc)==artifact['pages'])
            check(path.name+' navigation',bool(doc.get_toc()) and 'Contents' in pages[1])
            check(path.name+' explicit week-four cover','Week 4' in normalise(pages[0]))
            check(path.name+' no replacement characters','\ufffd' not in text and '[unrendered' not in text)
            kinds=['lecture'] if path.parent.name=='lecture' else ['tutorial'] if path.parent.name=='tutorial' else ['lecture','tutorial']
            required=set().union(*(allowed[k] for k in kinds))
            for i,page in enumerate(doc):
                for x in page.get_images(full=True):found.add(pixelkey(pymupdf.Pixmap(doc,x[0])))
                for block in page.get_text('dict')['blocks']:
                    for line in block.get('lines',[]):
                        for span in line['spans']:
                            x0,y0,x1,y1=span['bbox']
                            if span['text'].strip() and (x0<10 or y0<8 or x1>page.rect.width-10 or y1>page.rect.height-8):
                                bounds.append({'page':i+1,'text':span['text'],'bbox':list(span['bbox'])})
            check(path.name+' text within physical page bounds',not bounds,bounds)
            check(path.name+' only registered genuine figure pixels',found==required,{'embedded_unique':len(found),'registered_unique':len(required)})
            if artifact['edition']=='clean':
                check(path.name+' study-only edition',not re.search(r'\bsource\s*/\s*(?:lectures|tutorials)\s*/',text) and '[REVIEW:' not in text)
            else:
                check(path.name+' full citations present','source/' in text)
            if 'tutorial' in kinds:
                strip=lambda value:re.sub(r'\s+','',value)
                mono=strip(''.join(span['text'] for page in doc for block in page.get_text('dict')['blocks'] for line in block.get('lines',[]) for span in line['spans'] if 'Mono' in span['font']))
                code=json.loads((ROOT/'tutorial/source-code.json').read_text())
                pairing=json.loads((ROOT/'tutorial/practice-pairing.json').read_text())
                for block in code:
                    check(path.name+' exact native supplied code '+block['id'],block['text'] in tex.read_text())
                    check(path.name+' printable supplied code '+block['id'],strip(block['text']) in mono)
                for pair in pairing['pairs'][6:]:
                    check(path.name+' printable classroom code '+pair['id'],strip(pair['code']) in mono)
                for i in range(1,11):
                    matching=[normalise(p) for p in pages if re.search(r'Classroom question '+str(i)+r'\b',normalise(p))]
                    check(path.name+' classroom question and answer together '+str(i),any('Worked practice answer' in p and 'not an official solution.' in p for p in matching))
            warnings=[line.strip() for line in log.splitlines() if ('warning:' in line.lower() or 'Invalid UTF-8' in line)]
            artifacts.append({**artifact,'toc_entries':len(doc.get_toc()),'unique_figure_images':len(found),'out_of_bounds_spans':bounds,'nonfatal_package_warnings':warnings})
    authors={}
    for kind in ('lecture','tutorial'):
        data=json.loads((ROOT/kind/'verification-results.json').read_text());authors[kind]=data
        manifest=json.loads((ROOT/kind/'manifest.json').read_text())
        check(kind+' exact body and transcluded fragment dependencies',manifest['processing']['body_sha256']==sha(ROOT/kind/'body.tex') and all(sha(item['path'])==item['sha256'] for item in manifest['processing']['fragment_dependencies']))
        check(kind+' author verification passes',(data.get('status') in ('passed','pass','ok') or data.get('passed') is True) and not data.get('failures'))
        for name in ('coverage.json','review-gaps.json'):check(kind+' '+name+' present',(ROOT/kind/name).is_file())
    campaign=json.loads((MODULE/'generated/week-2-to-5-campaign-20261106.json').read_text())
    check('No later-week generation started',all(campaign['weeks'][str(w)]['generation_started'] is False for w in (5,)))
    failures=[x for x in checks if not x['passed']]
    report={'status':'passed' if not failures else 'failed','weeks':[4],'source_files_unchanged':len(records),
            'checks':checks,'check_count':len(checks),'failures':failures,'artifacts':artifacts,'authored_checks':authors,
            'pdfs_verified':len(artifacts),'pdf_pairs':3,'body_sha256':{k:sha(ROOT/k/'body.tex') for k in ('lecture','tutorial')},
            'human_source_review_required':True,'visual_review':'Pending explicit image inspection; see pdf-review/.',
            'later_weeks_started':[],'next_week_requires_user_permission':True}
    save(ROOT/'final-verification.json',report)
    print(json.dumps({'status':report['status'],'checks':len(checks),'failures':failures,'artifacts':[{'pdf':x['pdf'],'pages':x['pages']} for x in artifacts]},indent=2))
    if failures:raise SystemExit(1)

if __name__=='__main__':main()

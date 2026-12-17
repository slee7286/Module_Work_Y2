from pathlib import Path
import json,hashlib,re
import pymupdf
R=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
g=json.loads((R/'generation-report.json').read_text());checks=[]
def check(n,v):checks.append({'name':n,'passed':bool(v)})
for s in g['sources']:check('unchanged '+s['path'],sha(R/'snapshot'/s['path'])==sha(R.parents[2]/s['path'])==s['sha256'])
for kind in ['lecture','tutorial']:
 v=json.loads((R/kind/'verification-results.json').read_text());author_checks=v['checks'];check(kind+' author',bool(author_checks) and all(c.get('passed',c.get('pass',False)) for c in author_checks) and not v.get('failed') and (v.get('status') in [None,'pass','passed','passed-local-checks-final-assembly-pending']))
 manifest=json.loads((R/kind/'manifest.json').read_text());check(kind+' body',manifest['processing']['body_sha256']==sha(R/kind/'body.tex'))
 for dep in manifest['processing']['fragment_dependencies']:check('fragment '+dep['path'],sha(dep['path'])==dep['sha256'])
for a in g['compiled']:
 p=Path(a['pdf']);log=p.with_suffix('.log').read_text(errors='replace');check(p.name+' digest',sha(p)==a['sha256']);check(p.name+' overflow','Overfull' not in log);check(p.name+' glyphs','Missing character:' not in log)
 with pymupdf.open(p) as d:
  texts=[x.get_text() for x in d];t='\n'.join(texts);check(p.name+' navigation',bool(d.get_toc()) and 'Contents' in texts[1]);check(p.name+' cover','Week 4' in texts[0]);check(p.name+' replacement','\ufffd' not in t);check(p.name+' provenance',('source/' in t)==(a['edition']=='full'))
  if a['edition']=='full':check(p.name+' filename spaces','Lecture 4.pdf' in t if p.parent.name=='lecture' else 'Tutorial 4 - slides.pdf' in t)
  bad=[]
  for i,page in enumerate(d):
   for b in page.get_text('dict')['blocks']:
    for l in b.get('lines',[]):
     for s in l['spans']:
      x0,y0,x1,y1=s['bbox']
      if s['text'].strip() and (x0<8 or y0<8 or x1>page.rect.width-8 or y1>page.rect.height-8):bad.append(i+1)
  check(p.name+' physical bounds',not bad)
  sheetdoc=pymupdf.open();selected=sorted(set([0,1,2,len(d)//3,2*len(d)//3,len(d)-2,len(d)-1]));sheet=sheetdoc.new_page(width=1080,height=1530)
  for k,i in enumerate(selected):
   x,y=k%3*360,k//3*510;sheet.insert_image(pymupdf.Rect(x,y,x+360,y+510),stream=d[i].get_pixmap(matrix=pymupdf.Matrix(.65,.65)).tobytes('png'));sheet.insert_text((x+4,y+12),str(i+1),color=(1,0,0))
  sheet.get_pixmap().save(R/'pdf-review'/(p.stem+'.png'))
f=[x for x in checks if not x['passed']];report={'status':'passed' if not f else 'failed','check_count':len(checks),'failures':f,'checks':checks,'artifacts':g['compiled']};(R/'final-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':report['status'],'checks':len(checks),'failures':f},indent=2));assert not f

"""Audit the fresh source inventory, manifests, graphics, navigation and printed problem/exam pairs."""
from assemble import prior as r,m,L,save,load,name,sha,P,os,sys,re,events,check_note_input
from collections import Counter
import pymupdf as f,unicodedata,hashlib
compact=lambda s:re.sub('[^a-z0-9]','',unicodedata.normalize('NFKC',s).lower())
def inventory(root):
 a={}
 for folder,dirs,files in os.walk(root,followlinks=False):
  dirs[:]=[d for d in dirs if d.casefold() not in {'project','projects','generated'}]
  for fn in files:
   p=P(folder)/fn;relative=p.relative_to(root);check_note_input(relative,root);assert not p.is_symlink();a[str(relative)]=sha(p)
 return a
expected={a['path']:a['sha256'] for a in L.values()};assert inventory(m)==expected==inventory(r/'snapshot')
preview=load(r/'preview.json')['modules'][0];states={v['path']:v['status'] for v in preview['files']};assert set(states)<=set(expected)
out=P(__file__).resolve().parent/sys.argv[1]; doc=load(out/'checks.json');plan=load(out/'map.json');keys=[k['key'] for k in plan];partial='--partial' in sys.argv
if not partial:assert keys==[e['key'] for e in events]
assert doc['status']=='checks-passed' and all(not a['issues'] for a in doc['artifacts']) and len(plan)==len(doc['inputs'])
source_map={};source_refs=0;rasters=Counter();assets=set();flags=[];figs=[]
for e,z in zip(plan,doc['inputs'],strict=True):
 folder=r/e['key'];assert e['body_sha256']==sha(folder/'body.tex');assert sha(P(z['manifest']))==z['sha256'];assert not any(z[v] for v in ('skipped','uncited_sources','review_flags'))
 for k,loc in re.findall(r'\\sourcecite\{(s\d{3})\}\{([^{}]+)\}',(folder/'body.tex').read_text()):
  source_refs+=1;meta=L[k];source_map.setdefault(k,{}).setdefault(e['key'],[]).append(loc)
  for tag,first,last in re.findall(r'\b(pp?\.|lines?|slides?)\s*(\d+)(?:\s*(?:--|-|–)\s*(\d+))?',loc,re.I):
   maximum=meta.get('pages',meta.get('lines',9 if k in ('s003','s017') else 2000))
   if not 1<=int(first)<=int(last or first)<=maximum:flags.append([k,e['key'],loc,maximum])
 for p,dest in z['figures'].items():
  p=P(p);assert sha(p)==sha(folder/p.name)==sha(out/'publication'/dest)==P(dest).stem;assets.add(dest);figs.append(dest)
  if p.suffix=='.pdf':assert len(f.open(p))==1;continue
  px=f.Pixmap(str(p));px=f.Pixmap(px,0) if px.alpha else px;rasters[px.digest.hex()]+=1
if flags:print('citation locators',flags[:12]);assert not flags
if not partial:assert set(source_map)==set(L)
report={'full_scope':not partial,'files':len(expected),'hashes':len(set(expected.values())),'indexed':len(source_map),'references':source_refs,'figures':len(assets),'numerical':len(load(r/'numerical-checks.json')),'preview':dict(Counter(states.get(s,'outside preview') for s in expected)),'editions':{}}
save(out/'source-coverage.json',{k:{'path':L[k]['path'],'components':v,'preview':states.get(L[k]['path'],'outside preview')} for k,v in source_map.items()})
practices=dict(zip([f't{i:02}' for i in range(1,9)]+['ps09','ex1','ex2','ex3','ex4','review'],[84,86,90,92,96,98,102,106,108,5,7,9,11,13]))
heads={};samples={};rawmap={}
for k,i in practices.items():
 if k not in keys:continue
 raw='\n'.join(p.get_text() for p in f.open(r/'snapshot'/L[f's{i:03}']['path']));ss=re.split(r'(?m)^ *([1-9])\.\s+(?=\S)',raw);qq=list(zip(ss[1::2],ss[2::2]));qq=qq[:9] if i==108 else qq
 assert [int(n) for n,t in qq]==list(range(1,len(qq)+1));rawmap[k]=qq
 b=(r/k/'body.tex').read_text();pairs=list(re.finditer(r'\\(?:subsection|subsubsection|paragraph)\*?\{((?:Problem|Question) (\d+)\b[^}]+)\}',b))[-len(qq):];assert [x[2] for x in pairs]==[n for n,t in qq],k
 heads[k]=[];samples[k]=[]
 for j,ma in enumerate(pairs):
  piece=b[ma.end():pairs[j+1].start() if j+1<len(pairs) else None];assert 'Supplied' in piece,(k,j+1)
  heads[k].append(compact(ma[1].split('(')[0])[:26]);text=re.sub(r'\((?:\d+ (?:points?|marks?)(?: total)?|[a-z]|ii+)\)','',qq[j][1]);samples[k].append(''.join(re.findall('[a-z]{3,}',text.lower())[:4]))
for a in doc['artifacts'][-2:]:
 path=P(a['pdf']);assert a['sha256']==sha(path);pdf=f.open(path);toc=pdf.get_toc();top=[(s,p) for d,s,p in toc if d==1];assert len(top)==len(keys); first=top[0][1];assert all(1<=p<=len(pdf) for d,s,p in toc)
 side=load(P(a['evidence']));assert side['output_sha256']==sha(P(a['tex']));assert {s['path'] for s in side['sources']}=={L[k]['path'] for k in source_map}
 tex=P(a['tex']).read_text();assert '/home/' not in tex and not re.search(r'\\(?:input|include)\b',tex);assert tex.count('\\sourcecite{\\detokenize{')==(source_refs if a['full'] else 0)
 assert Counter(re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{(figures/[^}]+)\}',tex))==Counter(figs)
 photos=[];pgtexts=[];links=[];sparse=[]
 for pg in pdf:
  data=pg.get_text(); assert not re.search(r'\b(?:TODO|FIXME|TBD|UNRENDERED)\b|\?\?|\ufffd|Error! Bookmark|/home/|\[REVIEW:',data),(pg.number+1,'invalid text');assert data.strip()
  if not a['full']:assert not re.search(r'\[(?:sources/|Administrative Material/)',data)
  if len(compact(data))<160:sparse.append(pg.number+1)
  for im in pg.get_image_info(hashes=True):
   photos.append(im['digest'].hex());assert (pg.rect+(-1,-1,1,1)).contains(f.Rect(im['bbox']))
  links.extend((pg.number+1,ln.get('page',-1)+1) for ln in pg.get_links());pgtexts.append(compact(data))
 assert all(1<=p<=len(pdf) for i,p in links);assert set(p for i,p in links if i<first)>={p for s,p in top};assert Counter(photos)==rasters,(len(photos),len(rasters));assert len(a['reading_checks'])==len(a['anchor_pages'])
 if not partial:
  chapters=[int(mm[1]) for d,s,p in toc if d==2 and (mm:=re.match(r'Chapter (\d+)\b',s))];assert chapters==list(range(1,35)),chapters
 practice={};details={};misses=[]
 for k,qs in heads.items():
  idx=keys.index(k);base=top[idx][1];upper=top[idx+1][1] if idx+1<len(top) else len(pdf)+1; pages=pgtexts[base-1:upper-1];txt=''.join(pages);off=0;pairpages=[];details[k]=[]
  if k.startswith('t'):off=txt.index('problemset'+str(int(k[1:]))+compact(next(s for d,s,p in toc if d==2 and s.startswith('Problem Set '+str(int(k[1:]))+':')).split(':')[1])[:10])
  for j,head in enumerate(qs):
   st=txt.find(head,off);assert st>=0,(k,j+1,head,base,upper);end=txt.index('supplied',st+len(head));assert end>st+len(head) and (j+1==len(qs) or txt.find(qs[j+1],st+1)>end),(k,j+1)
   pos=lambda n:next(base+pg for pg in range(len(pages)) if sum(map(len,pages[:pg+1]))>n)
   pairpages.append((pos(st),pos(end)));off=end+8; segment=txt[st:end]
   words=re.findall('[a-z]{4,}',rawmap[k][j][1].lower());terms=sorted(set(words)-{'question','points','point','marks','examination','exam','section','total','solutions'},key=lambda x:(-len(x),x));hits=[x for x in terms if x in segment];details[k].append(dict(question=j+1,terms=len(terms),hits=len(hits),missing=[x for x in terms if x not in hits][:10]))
   if terms and len(hits)<.66*len(terms):misses.append((k,j+1,details[k][-1]))
  practice[k]=pairpages
 assert sum(len(v) for k,v in practice.items() if k.startswith(('t','ps')))==59 and sum(len(v) for k,v in practice.items() if k.startswith(('ex','review')))==25
 print(path.name,len(pdf),'pages',len(links),'links',len(toc),'bookmarks',len(photos),'raster placements','sparse',sparse,'review',misses[:4]);save(out/(path.stem+'-questions.json'),details)
 report['editions'][path.stem]=dict(pages=len(pdf),links=len(links),bookmarks=len(toc),rasters=len(photos),sparse=sparse,sha256=sha(path),practice=practice,top={k:{'title':s,'physical':p,'printed':p-first+1} for k,(s,p) in zip(keys,top)},anchors=len(a['anchor_pages']),review=misses)
print({k:v for k,v in report.items() if k!='editions'});save(out/'coverage.json',report)
from prepare import *
from module_knowledge.build import compile_pdf,compile_notes
from module_knowledge.latex import combine_latex_notes
from concurrent.futures import ThreadPoolExecutor
old=base/'earlier'; pattern=r'(\\includegraphics\s*(?:\[[^\]]*\])?)\{(?:\\detokenize\{)?(/[^}]+)\}\}?'
def earlier(suffix):
 return [next(base.parent.glob(f'week-{i}-'+('*feedback' if i<3 else '*')+f'/Machine_Learning_Week_{i}{suffix}.tex')) for i in range(1,6)]+[next(base.parent.glob(f'mock-{i}-*/Machine_Learning_Mock_{i}{suffix}.tex')) for i in range(1,3)]
def freeze_old():
 old.mkdir();(old/'figures').mkdir();ledger=[];rebuild=[]
 for suffix in ['','_FULL']:
  for i,p in enumerate(earlier(suffix),1):
   tex=p.read_text();d=json.loads(p.with_suffix('.evidence.json').read_text());matches=d['output_sha256']==digest(p);assert matches or i in [1,2];pdf=p.with_suffix('.pdf'); figs={}
   assert not re.search(r'\\(?:write18|openout|input|include|immediate|catcode)\b',tex)
   def sub(m):
    path=Path(m[2]);assert path.is_relative_to(gen) and not {'project','projects'}.intersection(x.lower() for x in path.relative_to(gen).parts)
    new=old/'figures'/(digest(path)+path.suffix);shutil.copy2(path,new);assert digest(path)==digest(new);figs[str(path)]=str(new.relative_to(old));return m[1]+'{'+figs[str(path)]+'}'
   body=re.sub(pattern,sub,tex);assert '/home/' not in body
   target=old/p.name;target.write_text(body)
   meta={'source':str(p),'sha256':digest(p),'pdf_sha256':digest(pdf),'source_sidecar_matches':matches,'figures':figs,'derivation':'Rebase figures, preserving bytes; old sidecar not relied on for revised weeks 1 and 2.'}
   if not matches:rebuild.append((target,pdf))
   ledger.append(meta)
   dump(target.with_suffix('.evidence.json'),dict(module='Machine Learning',format='latex',sources=d['sources'],output_sha256=digest(target),lineage=meta))
 with ThreadPoolExecutor(max_workers=2) as pool:
  for (target,pdf),result in zip(rebuild,pool.map(compile_pdf,[x[0] for x in rebuild])):
   if result['status']!='ok':print(result['log'][-800:]);raise ValueError(target)
   with fitz.open(pdf) as source,fitz.open(target.with_suffix('.pdf')) as check:
    print(target.name,len(source),len(check));assert len(source)==len(check)
    diffs=[];text=[]
    for j in range(len(source)):
     if source[j].get_text()!=check[j].get_text():text.append(j+1)
     if source[j].get_pixmap(colorspace=fitz.csGRAY).digest!=check[j].get_pixmap(colorspace=fitz.csGRAY).digest:diffs.append(j+1)
    print('different text',text[:8],'different pixels',diffs[:8],len(diffs));entry=next(x for x in ledger if Path(x['source']).name==target.name);entry.update(text_differences=text,render_differences=diffs,pages=len(source))
 dump(old/'reuse.json',ledger)
if __name__=='__main__':freeze_old()

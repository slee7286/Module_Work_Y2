"""Verify both actual editions, navigation, source identity and occurrence of original questions."""
from pathlib import Path as P
import os,sys,re,unicodedata,json,hashlib,collections,math,itertools
import pymupdf as f,docx
from assemble import r,l,load,dump,order,name
out=r/sys.argv[1];partial='--partial' in sys.argv
m=r.parents[2];digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def inventory(root):
    found={}
    for folder,dirs,files in os.walk(root,followlinks=False):
        dirs[:]=[x for x in dirs if x.casefold() not in {'project','projects'}]
        for fn in files:
            path=P(folder)/fn; assert not path.is_symlink(); found[path.relative_to(root).as_posix()]=digest(path)
    return found
allfiles={v['path'].removeprefix('source/'):v['sha256'] for v in l.values()}
assert allfiles==inventory(m/'source')==inventory(r/'snapshot/source')
report=load(out/('integrated-checks.json' if (out/'integrated-checks.json').exists() else 'build-report.json'));assert report['status']=='checks-passed'
coverage=load(out/'coverage.json');assert partial or set(coverage)==set(l)
assert all(not x['skipped'] and not x['uncited_sources'] and not x['review_flags'] for x in report['inputs'])
chapters=[P(x['manifest']).parent.name for x in report['inputs']];assert partial or chapters==[s[0] for s in order]
for i in report['inputs']:
    x=P(i['manifest']);assert digest(x)==i['sha256'];assert all(digest(x.parent/fn)==h for fn,h in i['fragments'].items())
    for orig,dest in i['figures'].items():assert digest(P(orig))==digest(out/dest)
for a in report['artifacts']:
    assert not a['issues'] and a['sha256']==digest(P(a['pdf']))
    side=load(P(a['evidence']));assert side['output_sha256']==digest(P(a['tex']))
    if 'template_sha256' in side:assert side['template_sha256']==digest(P(side['template']))
    for item in side.get('components',[]):assert digest(P(item['path']))==item['sha256']

def letters(x):return ''.join(c for c in unicodedata.normalize('NFKC',x).lower() if c.isalnum())
src=lambda key:r/'snapshot'/l[key]['path']
stems={};counts=[4,7,3,4,4,4]
for i,k in enumerate(['s38','s42','s44','s46','s52','s55'],1):
    stems['ps'+str(i)]=[re.sub(r'^\d+\.\s*','',s) for p in f.open(src(k)) for s in p.get_text().splitlines() if re.match(r'^[1-9]\. [A-Z]',s) and not s.startswith(('3. The productivity','6. If w denotes'))]
    assert len(stems['ps'+str(i)])==counts[i-1]
paper=f.open(src('s01'));stems['exam25']=[re.sub(r'^\d+\.\s*','',line) for p in paper[1:5] for line in p.get_text().splitlines() if re.match(r'^\d+\. [A-Z]',line)]
stems['exam25']+=['You manage Flying Scotsman','Consider a labour market with two types','Suppose that in a principal-agent relation']
word=docx.Document(src('s02'));stems['exam26']=[word.paragraphs[i].text for i in (45,53,62,73,81,92,100,108,116,125,133,141,149,159,167,184,196,209)]
assert len(stems['exam25'])==len(stems['exam26'])==18
sheets={};issues=[];results={};matches={}
for suffix in ['','_FULL']:
    stem=name+suffix;p=out/(stem+'.pdf');pdf=f.open(p);nav=pdf.get_toc();top=[(s,n) for level,s,n in nav if level==1];assert len(top)==len(chapters),(len(top),len(chapters)); starts=[n for _,n in top]+[len(pdf)+1];assert all(1<=n<=len(pdf) for e,s,n in nav)
    assert [x[2] for x in nav]==sorted(x[2] for x in nav)
    names=pdf.resolve_names();assert all(names['section.'+str(i+1)]['page']==pg-1 for i,(s,pg) in enumerate(top))
    pages=[];links=[];images=[];toc_dest=set();render_hash=[];thins=[]
    for j,q in enumerate(pdf,1):
        text=q.get_text();pages.append(letters(text));inks=q.get_pixmap(matrix=f.Matrix(.5,.5),colorspace=f.csGRAY);render_hash.append(hashlib.sha256(inks.samples).hexdigest());assert inks.samples.count(255)<len(inks.samples)-180,(j,'blank')
        if j>=starts[0] and len(text.strip())<240:thins.append(j)
        for link in q.get_links():
            if link['kind']==f.LINK_URI:continue
            dest=link.get('page',-1);assert 0<=dest<len(pdf),(j,link);links.append((j,dest+1));
            if j<starts[0]:toc_dest.add(dest+1)
        images+=[im['digest'].hex() for im in q.get_image_info(hashes=True)]
        if 'TODO:' in text:issues.append((suffix,j,'TODO:'))
        for s in ('supplied official answer unavailable','no standalone PS2','No Tutorial 5','No supplied official PS3','No official standalone PS3','future mega-document'):
            if letters(s) in pages[-1]:issues.append((suffix,j,s))
    assert all(n in toc_dest for level,s,n in nav if level<3)
    tex=p.with_suffix('.tex').read_text();assert '/home/' not in tex
    if not suffix:assert not re.search(r'\\sourcecite\{|\\sourceinfo\{|\\reviewflag\{',tex.split(r'\begin{document}',1)[1]);assert 'source/lectures/' not in tex and 'source/tutorials/' not in tex
    matches[stem]={};mapped={}
    for i,k in enumerate(chapters):
        lo,hi=starts[i:i+2];mapped[k]=[lo,hi-1,top[i][0]]
        if k not in stems:continue
        found=[];pos=lo
        for n,s in enumerate(stems[k],1):
            needle=letters(s)[:28];positions=[j for j in range(pos,hi) if needle in pages[j-1]]
            if positions:pos=positions[0];found.append(pos)
            else:issues.append((suffix,k,n,needle));found.append(None)
        matches[stem][k]=found
    results[stem]=dict(pages=len(pdf),sha256=digest(p),bookmarks=len(nav),internal_links=len(links),page_labels=pdf.get_page_labels(),chapter_map=mapped,thin_pages=thins,question_starts=matches[stem],raster_count=len(images),rendered=len(render_hash));sheets[stem]=dict(rasters=images,renders=render_hash)
    print(stem,len(pdf),'bookmarks',len(nav),'links',len(links),'raster placements',len(images),'short pages',thins,'questions',sum(len(a) for a in matches[stem].values()))
assert sheets[name]['rasters']==sheets[name+'_FULL']['rasters']
print('exceptions',issues[:25]);dump(out/'page-checks.json',sheets);dump(out/'verification.json',dict(complete=not partial,available_paths=len(allfiles),cited_paths=len(coverage),unique_sources=len(set(allfiles.values())),components=len(chapters),editions=results,issues=issues));assert not issues,issues[:3]

"""Check original option text, printed question/answer pairing, cover destinations and the pruned module inventory."""
from assemble import r, l as L, P, sys, os, load, dump, re, name
import hashlib,unicodedata,collections,pymupdf as f
out=r/sys.argv[1];m=r.parents[2];v=load(out/'verification.json');assert v['complete'] and not v['issues']
found={}
for root,dirs,files in os.walk(m):
    dirs[:]=[d for d in dirs if d.casefold() not in {'project','projects','generated'}]
    for fn in files:
        p=P(root)/fn;assert not p.is_symlink();found[str(p.relative_to(m))]=hashlib.sha256(p.read_bytes()).hexdigest()
assert found=={s['path']:s['sha256'] for s in L.values()}
src=lambda i:r/'snapshot'/L['s%02d'%i]['path'];body=lambda k:(r/k/'body.tex').read_text()
import docx
word=docx.Document(src(2)); pars=word.paragraphs
starts=[45,53,62,73,81,92,100,108,116,125,133,141,149,159,167,175]
opts26=[s for i,j in zip(starts,starts[1:]) for s in [x.text for x in pars[i+1:j] if x.text.strip() and x.style.name=='List Paragraph'][-5:]]
opts25=[a.strip() for p in f.open(src(1))[1:5] for a in re.findall(r'(?ms)^[A-E]\. (.+?)(?=^(?:[A-E]|[1-9][0-9]?)\. |^Questions continue|\Z)',p.get_text())]
def norm(x):return re.sub(r'[^a-zA-Z0-9./£+\-]','',unicodedata.normalize('NFKC',x).replace('\\pounds{}','£').replace('−','-').replace('–','-')).lower().strip('.')
result={};papers={}
for k,opts in [('exam25',opts25),('exam26',opts26)]:
    b=body(k);t=re.findall(r'\\item\[\\textbf\{[A-E]\.\}\] (.*)',b);assert len(t)==len(opts)==75
    assert list(map(norm,t))==list(map(norm,opts))
    labels=re.findall(r'\\item\[\\textbf\{([A-E]\.|[a-d]\))\}',b)
    assert ''.join(x[0] for x in labels)=='ABCDE'*15+'abcabcdabc'
    pairs=re.findall(r'\\noindent\\textbf\{(\d+\.|Question \d+\.?|Independent worked answer [AB]\d+\.)\}',b)
    expect=[]
    for part,n in [('A',15),('B',3)]:
        for i in range(1,n+1):expect+=[str(i)+'.' if part=='A' else 'Question '+str(i)+('.' if k=='exam25' else ''),f'Independent worked answer {part}{i}.']
    assert pairs==expect
    papers[k]=dict(matched_options=len(t),long_subparts=len(labels)-len(t),pairs=len(pairs)//2)
report=load(out/'build-report.json');assert all(a['status']=='ok' and not a['issues'] for a in report['artifacts'])
assert len(report['artifacts'])==46
chapters=[P(i['manifest']).parent.name for i in report['inputs']]
patterns=['officialstandaloneanswer','suppliedsolutionandtutorial','suppliedsolutiontops3q','suppliedsolutiontops4q','suppliedworkedsolution','suppliedworkedsolution']
def text(x):return ''.join(c for c in unicodedata.normalize('NFKC',x).lower() if c.isalnum())
for stem,ed in v['editions'].items():
    pdf=f.open(out/(stem+'.pdf')); pos=ed['chapter_map']; cover=[ln['page']+1 for ln in pdf[0].get_links()];assert cover==[2]+[pos[k][0] for k in ['revision','ps1','ps2','ps3','ps4','ps5','ps6','exam25','exam26']]
    for k in ['estimate','oligopoly']:assert len(pdf[pos[k][1]-1].get_text().strip())>=600,k
    details={}
    for key,qs in ed['question_starts'].items():
        lo,hi,_=pos[key];marker=patterns[int(key[2:])-1] if key.startswith('ps') else r'independentworkedanswer[ab]\d+'
        answers=[]
        for j in range(lo,hi+1):answers.extend([j]*len(re.findall(marker,text(pdf[j-1].get_text()))))
        assert len(answers)==len(qs) and all(q<=a<=n for q,a,n in zip(qs,answers,qs[1:]+[hi])),(key,qs,answers)
        combined=''.join(text(p.get_text()) for p in pdf[lo-1:hi]);where=chapters.index(key)*2+int(stem.endswith('_FULL'));standalone=f.open(report['artifacts'][where]['pdf']);first=next(n for lev,t,n in standalone.get_toc() if lev==1);alone=''.join(text(p.get_text()) for p in standalone[first-1:]);assert len(re.findall(marker,alone))==len(qs),(key,where,re.findall(marker,alone))
        if key in papers:
            for s in [combined,alone]:
                labels=re.findall(r'independentworkedanswer([ab]\d+)',s);assert labels==['a'+str(n) for n in range(1,16)]+['b1','b2','b3'],(key,labels)
        details[key]=dict(questions=qs,answers=answers)
    result[stem]=dict(cover=cover,practice=details);print(stem, 'pairs',sum(len(x['answers']) for x in details.values()),'cover',cover)
print(papers);dump(out/'practice-and-scope.json',dict(eligible=len(found),papers=papers,verified_outputs=len(report['artifacts']),editions=result))

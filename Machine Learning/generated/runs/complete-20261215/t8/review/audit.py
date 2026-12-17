from pathlib import Path
import re, hashlib, json, zipfile, csv
import pymupdf as fitz
root=Path.cwd().parent
D={8:root/'snapshot/tutorials/2026-11-26_08',9:root/'snapshot/tutorials/2026-12-03_09'}
T={n:root/f't{n}' for n in D}
sha=lambda data:hashlib.sha256(data).hexdigest()
inv=json.loads((root/'inventory.json').read_text())
files={n:{str(f.relative_to(root/'snapshot')):sha(f.read_bytes()) for f in D[n].iterdir() if f.is_file()} for n in D}
assert all(inv[f]==h for n in files for f,h in files[n].items())
for n in (8,9):
 text=(T[n]/'body.tex').read_text();report:dict={'inputs':files[n],'figures':{},'listing_line_checks':[],'body_lines':len(text.splitlines())}
 assert text.startswith('\\subsection{') and not re.search(r'\\(section|sourcecite|documentclass|input|include)\{',text)
 for filename in re.findall(r'\\includegraphics\[.*?\]\{(figures/[A-Za-z0-9-]+\.pdf)\}',text):
  path=T[n]/filename
  with fitz.open(path) as doc:
   assert len(doc)==1 and len(doc[0].get_text().strip())>0 and not doc[0].get_images();report['figures'][filename]={'sha256':sha(path.read_bytes()),'media_box':tuple(doc[0].rect),'vector':True}
 assert set(report['figures'])=={str(x.relative_to(T[n])) for x in (T[n]/'figures').glob('*.pdf')}
 pat=r'\\begin\{Verbatim\}\[([^\n]+)\]\n(.*?)\n\\end\{Verbatim\}'
 raw=list(re.finditer(pat,text,flags=re.S));assert all('breaklines=true' in m[1] for m in raw)
 assert len(raw)==text.count('\\begin{Verbatim}')==text.count('\\end{Verbatim}')
 report['verbatim_count']=len(raw)
 plain=re.sub(pat,'',text,flags=re.S)
 assert not re.search(r'(?<!\\)[#%]',plain)
 assert plain.count('\\[')-plain.count('\\\\[')==plain.count('\\]') and plain.count('$')%2==0 and plain.count('{')==plain.count('}')
 stack=[]
 for op,env in re.findall(r'\\(begin|end)\{([^}]+)\}',plain):
  if op=='begin':stack.append(env)
  else:assert stack.pop()==env
 assert not stack
 positions=[(text.count('\n',0,m.start())+1,m[1]) for m in re.finditer(r'Independent practice answer: ([^\.]+)\.',text)]
 answers=['A','A','A','A','B','A','C','A','B','A','C','A','D'] if n==8 else ['(3)','(1)','(4)','(2)','(3)','(1)','(4)','(2)']
 assert [v for j,v in positions]==answers
 pages=[3,5,9,*range(10,20)] if n==8 else list(range(1,9));report['polls']=[]
 for page,(end,key) in zip(pages,positions):
  first=next(j for j,x in enumerate(text.splitlines(),1) if x.startswith('\\sourceinfo{Tutorial '+str(n)+', p. '+str(page)+'.'))
  assert first<end and (not report['polls'] or report['polls'][-1]['answer_line']<first)
  block='\n'.join(text.splitlines()[first:end-1]);count=len(re.findall(r'\\item ',block)) if n==9 or page==3 else len(re.findall(r'\b[ABCD]\. ',block))
  assert count==4,(n,page,block,count)
  report['polls'].append(dict(physical_source_page=page,question_locator_line=first,answer_line=end,independent_key=key,option_count=count))
 for m in raw:
  val=m[2];i=text.count('\n',0,m.start())+2;report['listing_line_checks'].append({'first_line':i,'last_line':i+len(val.splitlines())-1,'opening':val.splitlines()[0][:80]})
 if n==8:
  report['member_hashes']={};allowed={}
  for name in ('cheatsheet.zip','weights.zip'):
   with zipfile.ZipFile(D[8]/name) as z:
    for f in z.namelist():
     if {'projects','project'}.intersection(p.lower() for p in Path(f).parts):continue
     content=z.read(f);report['member_hashes'][name+'!'+f]=sha(content);allowed[f]=content.decode()
  for k in (1,2):
   name=f'ps7_sol_{k}.py'; rows=(D[8]/name).read_text().splitlines();allowed[name]='\n'.join(rows[:57] if k==1 else rows)
  report['transcription']={}
  lines=text.replace(r'$\partial L/\partial W^1$','∂L/∂W¹').replace(r'$5\times5$','5×5').splitlines()
  for name,s in allowed.items():
   last=-1;ledger=[]
   for j,l in enumerate(s.splitlines(),1):
    if not l.strip():continue
    y=lines.index(l,last+1);assert any(q['first_line']<=y+1<=q['last_line'] for q in report['listing_line_checks']);ledger.append([j,y+1]);last=y
   report['transcription'][name]=ledger
  report['coefficients']=sum(len(row) for i in range(1,6) for row in list(csv.reader(allowed[f'layer{i}.csv'].splitlines()))[1:]);assert report['coefficients']==95
  report['measured_n']=len(list(csv.DictReader((T[8]/'review/timings.csv').open())));assert report['measured_n']==40
  assert text.index('Implement \\texttt{Fibonacci1}')<text.index('Return v(n+1).')<text.index('Supplied solution --- implementations')<text.index('Implement activation functions.')<text.index('Implement the backpropagation algorithm')<text.index('Part 1. Supplied solution')
 else:
  for fn,m in zip(('independent_check.py','independent_ols.py'),[0,2]):
   code=(T[9]/'review'/fn).read_text();assert raw[m][2]+'\n\n'+raw[m+1][2] in code
  assert text.index('Re-implement the feedforward network')<text.index('Compare these gradients')<text.index('Independent worked answer')<text.index('Read the tutorials')<text.index('Independent reading guide')
  report['cross_week']={f:v for f,v in files[8].items() if Path(f).name in ('weights.zip','PS7.pdf','ps7_sol_2.py')}
 print(n, len(report['inputs']),len(report['polls']),len(report['figures']),len(raw),[(f,len(v)) for f,v in report.get('transcription',{}).items()]);(T[n]/'review'/'audit.json').write_text(json.dumps(report,indent=2))

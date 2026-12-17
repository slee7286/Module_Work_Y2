from pathlib import Path
import re,json,hashlib,unicodedata,collections,subprocess,concurrent.futures
import pymupdf as fitz
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent
M=R.parents[2];P=Path('/home/siheon/projects/module-knowledge')
C=json.loads((M/'generated/week-1-to-5-campaign.json').read_text())
W={int(k):Path(v['run']) for k,v in C['weeks'].items()}
L=json.loads((R/'semantic-merge-ledger.json').read_text());body=(R/'body.tex').read_text()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(n,d):(R/n).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def expand(s,w):
 s=s.replace('\\lectureassetroot',str(W[w]/'lecture'))
 def inc(m):
  p=Path(m[1]);p=p if p.is_absolute() else W[w]/p
  if not p.suffix:p=p.with_suffix('.tex')
  return expand(p.read_text(),w)
 s=re.sub(r'\\input\{([^{}]+)\}',inc,s)
 def g(m):
  p=Path(m[2]);p=p if p.is_absolute() else W[w]/p
  return '\\includegraphics'+(m[1] or '')+'{'+str(p)+'}'
 return re.sub(r'\\includegraphics(\[[^\]]*\])?\{([^{}]+)\}',g,s)

def eat(s,pos):
 assert s[pos]=='{';level=1;j=pos+1
 while level:
  if s[j]=='{' and s[j-1]!='\\':level+=1
  if s[j]=='}' and s[j-1]!='\\':level-=1
  j+=1
 return j

def remove_macro(s,name,nargs):
 pat=re.compile(r'\\'+name+r'\s*\{')
 while m:=pat.search(s):
  end=eat(s,m.end()-1)
  for _ in range(nargs-1):
   while s[end].isspace():end+=1
   end=eat(s,end)
  s=s[:m.start()]+s[end:]
 return s

def canon(s):
 # Exact native-source preservation modulo documented typesetting/provenance only.
 s=re.sub(r'(?<!\\)%[^\n]*','',s)
 for name,n in [('sourceinfo',1),('sourcecite',2),('label',1),('Needspace',1)]:s=remove_macro(s,name,n)
 s=s.replace('\\mbox{}','')
 s=re.sub(r'\\(?:par|noindent|clearpage|allowbreak)\b','',s)
 s=re.sub(r'\\(?:begin|end)\{gathered\}','',s)
 s=s.replace('\\qquad','').replace('\\\\','')
 s=s.replace('\\nolinkurl','\\texttt')
 return re.sub(r'\s+','',s)

def answers(w):
 text=(W[w]/'tutorial/body.tex').read_text();out={}
 starts=list(re.finditer(r'^\\subsubsection\{',text,re.M))
 for i,m in enumerate(starts):
  b=text[m.start():starts[i+1].start() if i+1<len(starts) else len(text)]
  ids=re.findall(r'\\input\{tutorial/question-([^}]+)\.tex\}',b)
  if not ids:continue
  if w==4:a=b[b.index('\\end{minipage}')+len('\\end{minipage}'):]
  else:a=b[re.search(r'\\paragraph\{',b).start():]
  out[ids[0]]=a
 return out
A={w:answers(w) for w in [1,2,3,4]}
source_checks=[];refs=[]
for q in L['question_groups']:
 ident=q['id'];p=Path(q['canonical_question']);w=next(w for w,r in W.items() if p.is_relative_to(r))
 raw=expand(p.read_text(),w);count=canon(body).count(canon(raw))
 source_checks.append({'id':ident,'type':'question','canonical_native_occurrences':count,'complete':count==1,'sha256':sha(p)})
 refs.append((ident+'-Q',raw,'mega-q-'+ident))
 for auth in q['answer_authorities']:
  week=auth['week'];key='PS1-Q2a' if week==2 and ident=='PS1-Q2' else ident
  original=A[week][key];expanded=expand(original,week)
  count=canon(body).count(canon(expanded))
  source_checks.append({'id':ident,'week':week,'type':'answer authority','complete':count==1,'native_occurrences':count,'recorded_hash_agrees':hashlib.sha256(original.encode()).hexdigest()==auth['sha256']})
  refs.append((ident+'-W'+str(week),expanded,'mega-answer-'+ident+'-W'+str(week)))
dump('native-preservation-checks.json',source_checks)
assert all(x['complete'] for x in source_checks),[x for x in source_checks if not x['complete']]
# Compile an independent rendering of every original question and original answer fragment.
pre=(R/'Microeconomics_2_Weeks_1-5.tex').read_text().split('\\begin{document}')[0]
reference=[pre,'\\begin{document}\n']
for i,(ident,raw,label) in enumerate(refs):
 raw=remove_macro(raw,'label',1)
 raw=remove_macro(raw,'sourcecite',2);raw=remove_macro(raw,'sourceinfo',1)
 raw=raw.replace('\\end{minipage}','\\end{minipage}\\par').replace('\\begin{minipage}','\\par\\noindent\\begin{minipage}')
 raw=re.sub(r'(\\paragraph\{[^{}\n]*\})',lambda m:m[1]+'\\mbox{}\\par',raw)
 reference.append('\\clearpage\\section*{Reference '+str(i)+'}\\label{reference-'+str(i)+'}\n'+raw+'\n')
reference.append('\\end{document}\n')
(R/'independent-fragment-reference.tex').write_text(''.join(reference))
p=subprocess.run(['sh',str(P/'scripts/build-pdf.sh'),str(R/'independent-fragment-reference.tex')],capture_output=True,text=True,cwd=R)
(R/'independent-fragment-reference.build.stdout').write_text(p.stdout+p.stderr)
assert p.returncode==0,(p.stdout+p.stderr)[-2000:]
refdoc=fitz.open(R/'independent-fragment-reference.pdf')

def auxlabels(stem):
 s=(R/(stem+'.aux')).read_text();out={}
 for m in re.finditer(r'\\newlabel\{([^}]+)\}\{\{[^}]*\}\{([^}]+)\}\{[^\n]*?\}\{([^}]+)\}\{[^}]*\}\}',s):out[m[1]]={'printed_page':m[2],'destination':m[3]}
 return out

def locator(doc,labels,key):
 d=doc.resolve_names()[labels[key]['destination']]
 return {'page':d['page'],'top':doc[d['page']].rect.height-d['to'][1],'printed_page':labels[key]['printed_page']}

def region(doc,start,end=None,skip_title=False):
 end=end or {'page':len(doc)-1,'top':790}
 texts=[]
 for page in range(start['page'],end['page']+1):
  y0=start['top'] if page==start['page'] else 66
  y1=end['top'] if page==end['page'] else 785
  if y1<=y0:continue
  txt=doc[page].get_text(clip=fitz.Rect(60,y0,540,y1))
  texts.append(txt)
 return '\n'.join(texts)
def words(s):
 s=unicodedata.normalize('NFKC',s)
 s=re.sub(r'(?<=\w)[-\u00ad]\s*\n\s*(?=\w)','',s)
 return collections.Counter(re.findall(r'\w+|[£$€]|[∑∫≤≥≠]',s.lower()))

RL=auxlabels('independent-fragment-reference')
# reference destinations are section* names; get content after the heading's bottom.
ref_positions=[]
for i,_ in enumerate(refs):
 pos=locator(refdoc,RL,'reference-'+str(i));hits=refdoc[pos['page']].search_for('Reference '+str(i));pos['top']=hits[0].y1+2
 ref_positions.append(pos)
outputs=[];page_maps={};pdf_checks=[]
for suffix in ['', '_FULL']:
 stem='Microeconomics_2_Weeks_1-5'+suffix;doc=fitz.open(R/(stem+'.pdf'));labels=auxlabels(stem)
 names=doc.resolve_names();alltext='\n'.join(p.get_text() for p in doc)
 final_positions={key:locator(doc,labels,key) for _,_,key in refs}
 # native question/answer start locations, and next-group boundaries
 markers=[]
 for ident,raw,key in refs:markers.append((final_positions[key],key))
 markers.sort(key=lambda x:(x[0]['page'],x[0]['top']))
 positions_next={key:markers[j+1][0] if j+1<len(markers) else None for j,(_,key) in enumerate(markers)}
 result=[]
 for i,(ident,raw,key) in enumerate(refs):
  rp=ref_positions[i];rend={'page':ref_positions[i+1]['page'],'top':66} if i+1<len(refs) else None
  expected=words(region(refdoc,rp,rend))
  pos=dict(final_positions[key]);nxt=positions_next[key]
  # Skip inserted group/authority title, but preserve the full raw fragment.
  if ident.endswith('-Q'):
   found=doc[pos['page']].search_for('Complete original question.')
   eligible=[x for x in found if x.y0>=pos['top']-2]
   assert eligible,(stem,key,pos)
   pos['top']=eligible[0].y1+1
  else:
   # Heading height varies by wrapping; PDF words below its start include inserted heading,
   # which can only add tokens. This is a coverage subset check, not an equality claim.
   pass
  actual=words(region(doc,pos,nxt))
  missing=expected-actual
  result.append({'id':ident,'source_characters':sum(expected.values()),'missing_tokens':dict(missing),'complete_selectable_content':not missing})
 pdf_checks.append({'edition':'full' if suffix else 'clean','checks':result})
 mapping=[]
 for q in L['question_groups']:
  ident=q['id'];qp=final_positions['mega-q-'+ident]
  ans=[{'week':a['week'],**final_positions['mega-answer-'+ident+'-W'+str(a['week'])]} for a in q['answer_authorities']]
  mapping.append({'id':ident,'question':{**qp,'physical_page':qp['page']+1},'answers':[{**a,'physical_page':a['page']+1} for a in ans]})
 page_maps[stem]={'pages':len(doc),'questions':mapping,'topic_toc':[{'level':t[0],'title':t[1],'physical_page':t[2]} for t in doc.get_toc()]}
 log=(R/(stem+'.log')).read_text(errors='replace')
 overflows=re.findall(r'Overfull \\[hv]box[^\n]*',log);glyphs=re.findall(r'Missing character[^\n]*',log)
 out={'edition':'full' if suffix else 'clean','pdf':str(R/(stem+'.pdf')),'pages':len(doc),'sha256':sha(R/(stem+'.pdf')),'overflows':overflows,'missing_glyphs':glyphs,'toc_entries':len(doc.get_toc()),'selectable_characters':len(alltext),'source_path_leaks_clean':(re.findall(r'sources?/',alltext) if not suffix else []),'missing_reference_warnings':re.findall(r'(?:undefined references|Reference [^\n]*undefined|multiply defined)',log),'supplementary_algorithmic_status': 'not orally taught' in alltext,'nonassessed_reputation_status':'non-assessed' in alltext}
 outputs.append(out)
 (R/(stem+'.txt')).write_text(alltext)
 # Render every page and create medium contact sheets; key pages enlarged independently.
 visual=R/'pdf-review'/('full' if suffix else 'clean');visual.mkdir(parents=True,exist_ok=True)
 for offset in range(0,len(doc),12):
  sheet=Image.new('RGB',(1000,4*370),'#d9d9d9');draw=ImageDraw.Draw(sheet)
  for n in range(offset,min(offset+12,len(doc))):
   pix=doc[n].get_pixmap(matrix=fitz.Matrix(.38,.38),alpha=False);im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
   x=((n-offset)%3)*333;y=((n-offset)//3)*370;sheet.paste(im,(x+25,y+23));draw.text((x+25,y+5),f'Physical page {n+1}',fill='black')
  sheet.save(visual/f'contact-{offset+1:03d}-{min(offset+12,len(doc)):03d}.jpg',quality=86)
 keys={1,2,len(doc)}
 for m in mapping:
  keys.add(m['question']['physical_page'])
  for a in m['answers']:keys.add(a['physical_page'])
 for t in doc.get_toc():
  if any(x in t[1].lower() for x in ['reputation','tariff example','algorithmic','entry and','supply','correlation']):keys.add(t[2])
 for pn in sorted(keys):
  doc[pn-1].get_pixmap(matrix=fitz.Matrix(1.4,1.4),alpha=False).save(visual/f'key-{pn:03d}.png')

dump('physical-page-map.json',page_maps);dump('pdf-fragment-fidelity.json',pdf_checks)
# Recheck immutable dependency agreement after actual builds.
deps=json.loads((R/'dependency-hashes.json').read_text());dc=[{'path':x['path'],'agrees':sha(x['path'])==x['sha256']} for x in deps]
dump('dependency-agreement.json',dc)
failures=[{'edition':x['edition'],'id':c['id'],'missing':c['missing_tokens']} for x in pdf_checks for c in x['checks'] if not c['complete_selectable_content']]
report={'outputs':outputs,'question_groups':len(L['question_groups']),'unique_question_units':sum(len(q['units']) for q in L['question_groups']),'answer_authority_blocks':sum(len(q['answer_authorities']) for q in L['question_groups']),'native_exact_preservation_checks':len(source_checks),'native_exact_preservation_passed':sum(x['complete'] for x in source_checks),'independent_pdf_fragment_checks':sum(len(x['checks']) for x in pdf_checks),'fragment_failures':failures,'dependency_hashes':len(dc),'dependency_agreement':all(x['agrees'] for x in dc),'original_ledger_question_occurrences':len(L['original_question_occurrences']),'source_agreement':all(x.get('snapshot_agrees',True) and x.get('live_source_agrees',True) for x in json.loads((R/'source-agreement.json').read_text())),'status':'pending visual inspection and token-difference review' if failures else 'automated checks passed; visual review tracked separately'}
dump('verification-report.json',report)
print(json.dumps(report,indent=2))

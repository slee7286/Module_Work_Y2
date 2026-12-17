"""Local source-only preparation; authorised Week 1 inputs only."""
from pathlib import Path
import json, hashlib, re
import pymupdf as fitz
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'tutorial'
SRC=ROOT/'snapshot/source/tutorials/2026-10-08_01'
SLIDES='source/tutorials/2026-10-08_01/Tutorial 1 slides.pdf'
PS='source/tutorials/2026-10-08_01/PS 1.pdf'
def dump(name,obj): (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def esc(s):
    return ''.join({'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}'}.get(c,c) for c in s)
source=[]
for file in [SRC/'PS 1.pdf',SRC/'Tutorial 1 slides.pdf']:
    d=fitz.open(file)
    for i,p in enumerate(d):source.append({'source':str(file.relative_to(ROOT/'snapshot')),'physical_page':i+1,'text':p.get_text(),'source_sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
dump('source-text.json',source)
# PS question strings use the complete source wording, with layout whitespace only normalised.
pspages=[x['text'] for x in source if x['source']==PS]
psbody=re.sub(r'\n1\s*$', '', pspages[0]).replace('Microeconomics 2: Problem Set 1\nOctober 2026\n1\nMonopoly\n','')+'\n'+re.sub(r'\n2\s*$','',pspages[1])
starts=[m.start() for m in re.finditer(r'(?m)^[1-4]\. ',psbody)]
questions=[]
for k,start in enumerate(starts):
    text=' '.join(psbody[start:(starts[k+1] if k+1<len(starts) else len(psbody))].split())
    questions.append(text)
assert len(questions)==4
for i,text in enumerate(questions,1):
    tex=esc(text)
    tex=re.sub(r'\(([a-d])\)',lambda m:'\n\n\\textbf{('+m[1]+')} ',tex)
    (OUT/f'question-PS1-Q{i}.tex').write_text(tex+'\n')
extra='Extra Question: Why do you think the restaurant is a monopoly, and why it is not?'
(OUT/'question-T1-EX1.tex').write_text(esc(extra)+'\n')
# Remove only text: no raster screenshots and no redaction fill; original vector paths survive.
# Each crop contains the genuine graph, excluding titles, prose, formula panels and footer.
figspec=[('competition',13,[37,49,204,237]),('monopoly',13,[247,49,414,237]),('surplus',16,[220,54,435,230]),('mr-discrete',27,[43,86,211,211]),('mr-continuous',27,[245,86,411,211]),('restaurant-welfare',33,[54,45,402,224]),('variable-cost-welfare',35,[236,43,452,225])]
figs=[]
(OUT/'figures').mkdir(exist_ok=True)
for name,n,box in figspec:
    doc=fitz.open(SRC/'Tutorial 1 slides.pdf'); pg=doc[n-1]
    for b in pg.get_text('dict')['blocks']:
        for line in b.get('lines',[]):
            for span in line.get('spans',[]):pg.add_redact_annot(span['bbox'],fill=None,cross_out=False)
    pg.apply_redactions(images=0,graphics=0,text=0)
    art=fitz.open(); r=fitz.Rect(box); p=art.new_page(width=r.width,height=r.height);p.show_pdf_page(p.rect,doc,n-1,clip=r)
    file=OUT/'figures'/f'{name}-art.pdf';art.save(file,garbage=4,deflate=True)
    assert not art[0].get_text().strip(), name
    pix=art[0].get_pixmap(matrix=fitz.Matrix(2,2)); pix.save(OUT/'source-review'/f'{name}-art.png')
    figs.append({'id':name,'source':SLIDES,'physical_page':n,'crop_pdf_points':box,'asset':str(file.relative_to(ROOT)),'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'method':'Original PDF vector paths, text removed with transparent redactions; graphics/images preserved. Native LaTeX label overlay supplied separately.','contains_source_text':False,'not_full_slide':True})
dump('figure-provenance.json',figs)
# Pairing is by real source identity, not thematic resemblance.
deferred={'path':'source/tutorials/2026-10-22_03/PS1 solutions.pdf','week':3,'status':'deferred_permission_gate','read':False,'reason':'Week 3 not authorised. Do not import until permission.','future_merge':'Attach the later official answer to matching PS1-Qn/subpart; retain tutorial-written and independent answers, with conflicts explicit.'}
pairs=[]
for i,q in enumerate(questions,1):
    subs=re.findall(r'\(([a-d])\)',q)
    p={'id':f'PS1-Q{i}','heading':['Polish restaurant','Theme park and two-part tariffs','West End ticket discounts','Insurance bundling'][i-1],'complete_question':q,'question_tex':f'tutorial/question-PS1-Q{i}.tex','question_source_locators':[{'path':PS,'physical_pages':([1] if i==1 else [1,2] if i==2 else [2])}],'subpart_ids':[f'PS1-Q{i}{s}' for s in subs] or [f'PS1-Q{i}'],'answer_authority':('tutorial-written answers plus separately labelled independent checks' if i==1 else 'independent worked answer; nonofficial'),'answer_source_locators':([{'path':SLIDES,'physical_pages':list(range(25,28))+[29,30,32,33,35,36]}] if i==1 else []),'answer_anchor':f'ans:PS1-Q{i}','deferred_crossweek_links':[dict(deferred,problem_id=f'PS1-Q{i}')],'answer_file':'tutorial/body.tex'}
    pairs.append(p)
pairs.append({'id':'T1-EX1','heading':'Is the restaurant a monopoly?','complete_question':extra,'question_tex':'tutorial/question-T1-EX1.tex','question_source_locators':[{'path':SLIDES,'physical_pages':[24]}],'subpart_ids':['T1-EX1'],'answer_authority':'independent worked answer; nonofficial; no written answer supplied on slides','answer_source_locators':[],'answer_anchor':'ans:T1-EX1','deferred_crossweek_links':[],'answer_file':'tutorial/body.tex'})
dump('practice-pairing.json',{'version':1,'scope':'Week 1 only','date':{'value':'2026-10-08','authority':'provisional event-folder date; slides/PS corroborate October 2026 only'},'pairs':pairs,'official_answer_source_gap':deferred,'future_mega_ordering':'Pair each full problem with its available answers in PS number order, using stable IDs across teaching weeks, not folder/week equivalence.'})
ledger=[]
q1answers={'a':[25,26,27],'b':[29,30],'c':[32,33],'d':[35,36]}
for pair in pairs:
    subrecords=[]
    for sid in pair['subpart_ids']:
        suffix=sid[len(pair['id']):]
        question=pair['complete_question']
        if suffix:
            start=question.index('('+suffix+')')
            next_start=re.search(r'\([a-d]\)',question[start+3:])
            end=start+3+next_start.start() if next_start else len(question)
            question=question[start:end].strip()
        supplied=(pair['id']=='PS1-Q1')
        locators=([{'path':SLIDES,'physical_pages':q1answers[suffix]}] if supplied else [])
        entry={'id':sid,'problem':pair['id'],'heading':pair['heading']+(' ('+suffix+')' if suffix else ''),'complete_question_subpart':question,'complete_question_context':pair['complete_question'],'question_source_locators':pair['question_source_locators'],'answer_authority':('tutorial-written; independently checked and qualified' if supplied else 'independent worked answer; nonofficial'),'answer_source_locators':locators,'answer_anchor':pair['answer_anchor'],'deferred_crossweek_links':pair['deferred_crossweek_links']}
        ledger.append(entry);subrecords.append(entry)
    pair['subparts']=subrecords
dump('question-ledger.json',ledger)
dump('practice-pairing.json',{'version':1,'scope':'Week 1 only','date':{'value':'2026-10-08','authority':'provisional event-folder date; slides/PS corroborate October 2026 only'},'pairs':pairs,'official_answer_source_gap':deferred,'future_mega_ordering':'Pair each full problem with its available answers in PS number order, using stable IDs across teaching weeks, not folder/week equivalence.'})
dump('input-hashes.json',[{'path':x,'sha256':hashlib.sha256((ROOT/'snapshot'/x).read_bytes()).hexdigest()} for x in [PS,SLIDES]])
print(json.dumps({'source_pages':len(source),'practice_pairs':len(pairs),'ledger_entries':len(ledger),'genuine_graph_assets':len(figs)},indent=2))

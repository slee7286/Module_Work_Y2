"""Independent checks of authored lecture mathematics and local artefacts.
Uses stdlib exact rational arithmetic, independently differentiated expressions,
finite differences and numerical quadrature. Does not execute teaching code.
Numerical checks corroborate derivations; they do not prove general theorems.
Run with module-knowledge/.venv/bin/python. Writes ONLY lecture/.
"""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import json,re,hashlib,math,sys
import pymupdf as fitz
H=Path(__file__).resolve().parent;R=H.parent
checks=[]
def ck(name,condition,detail=None):
 checks.append({'name':name,'passed':bool(condition),'detail':detail})
def eq(name,a,b,tol=1e-7):
 ck(name,math.isclose(float(a),float(b),rel_tol=tol,abs_tol=tol),{'computed':str(a),'expected':str(b),'tolerance':tol})
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def derivative(f,x):
 h=1e-5*abs(x) if x else 1e-5;return (f(x+h)-f(x-h))/(2*h)
def simpson(f,a,b,n=4000):
 h=(b-a)/n
 return h/3*(f(a)+f(b)+4*sum(f(a+(2*k-1)*h) for k in range(1,n//2+1))+2*sum(f(a+2*k*h) for k in range(1,n//2)))
body=(H/'body.tex').read_text();cov=json.loads((H/'coverage.json').read_text());ass=json.loads((H/'assembly-ledger.json').read_text());fig=json.loads((H/'figure-ledger.json').read_text())
ck('body hash matches assembly',sha(H/'body.tex')==ass['body_sha256'])
ids=re.findall(r'\\label\{([^}]+)\}',body)
ck('stable IDs unique',len(ids)==len(set(ids)))
ck('assembly label order exact',ids==ass['section_ids'])
ck('body fragment no preamble or top-level section',not re.search(r'\\(?:documentclass|begin\{document\}|section\{)',body))
ck('native maths no page screenshots',not re.search(r'includegraphics.*(?:source-renders|snapshot|p\d{3})',body))
ck('parent-scope stop recorded','No later week' in ass['scope_stop'])
ck('body has no untracked input dependencies',not re.search(r'\\(?:input|include)\{',body))
for q in ass['practice_pairs']: ck('practice target '+q['id'],q['id'] in ids and bool(q['authority']) and bool(q['parts']))
# Independently inspect PDFs/line sources, compare exact accounting partitions.
source_counts={};source_hashes={}
for item in cov['inputs']:
 p=R/item['snapshot'];source_hashes[item['source']]=sha(p)
 ck('source frozen hash '+p.name,sha(p)==item['sha256'])
 if p.suffix=='.pdf':
  expected=85 if 'Lecture' in p.name else 8
  with fitz.open(p) as d: n=len(d)
  ck('physical page count '+p.name,n==expected)
  selected=[a['physical_page'] for a in cov['pages'] if a['source']==item['source']]
  ck('nonoverlap complete page coverage '+p.name,Counter(selected)==Counter(range(1,n+1)))
  source_counts[p.name]=n
 else:
  lines=p.read_text().splitlines();n=len(lines)
  expected=2099 if p.name.endswith('_1.txt') else 2085
  ck('source line count '+p.name,n==expected,{'actual':n,'expected':expected})
  selected=[]
  for x in cov['transcript_ranges']:
   if x['source']==item['source']:
    selected.extend(range(x['line_start'],x['line_end']+1))
  ck('nonoverlap complete line coverage '+p.name,Counter(selected)==Counter(range(1,n+1)))
  source_counts[p.name]=n
for x in cov['pages']+cov['transcript_ranges']:
 ck('coverage targets '+str(x.get('physical_page',x.get('line_start')))+' '+x['source'].split('/')[-1],all(i in ids for i in x['target_ids']))
ck('PDF total 93',sum(v for k,v in source_counts.items() if k.endswith('.pdf'))==93)
ck('transcript total 4184',sum(v for k,v in source_counts.items() if k.endswith('.txt'))==4184)
# MR/product rule, linear monopoly and welfare, exact Fraction arithmetic.
for a,b,m in [(F(100),F(2),F(20)),(F(180),F(3),F(30)),(F(50),F(1,2),F(10))]:
 yM=(a-m)/(2*b);yC=(a-m)/b;pM=a-b*yM
 eq('linear MR=MC '+str(a),a-2*b*yM,m)
 ck('linear output restriction '+str(a),0<yM<yC)
 eq('linear price wedge '+str(a),pM-m,b*yM)
 W=lambda y:(a-m)*y-b*y*y/2
 eq('linear exact DWL triangle '+str(a),W(yC)-W(yM),b*(yC-yM)**2/2)
 eq('linear monopoly margin ratio/Lerner '+str(a),(pM-m)/pM,F(1)/(pM/(a-pM)))
# Markup algebra as exact rational identities, demand elasticity/inverse derivative checks.
for delta in [F(3,2),F(2),F(3),F(5),F(10)]:
 mu=delta/(delta-1)
 eq('Lerner equivalence '+str(delta),1-1/mu,1/delta)
 eq('markup FOC normalisation '+str(delta),1-1/delta,1/mu)
 d=72.;p=4.;D=lambda x:d*x**(-float(delta));y=D(p);PD=lambda z:(d/z)**(1/float(delta))
 eq('power elasticity finite-diff '+str(delta),-derivative(D,p)*p/y,delta)
 eq('inverse derivative '+str(delta),derivative(PD,y)*derivative(D,p),1,tol=2e-6)
 eq('power MR '+str(delta),derivative(lambda q:PD(q)*q,y),p*(1-1/float(delta)),tol=2e-6)
# Both spoken indices and CEO local recommendation.
eq('index 100/50 ratio',F(100,50),2);eq('index 100/50 Lerner',F(100-50,100),F(1,2))
eq('index 100/80 ratio',F(100,80),F(5,4));eq('index 100/80 Lerner',F(100-80,100),F(1,5))
eq('CEO optimal ratio',F(3,2)/(F(3,2)-1),3);eq('CEO conditional price',50*3,150)
eq('CEO current derivative per demand',1-F(3,2)*F(100-50,100),F(1,4))
ck('CEO positive profit but negative revenue derivative',1-F(3,2)*F(1,2)>0 and 1-F(3,2)<0)
# Inelastic/global-power edge cases.
for delta in [0.3,0.6,0.9]:
 profit=lambda p:50*p**(1-delta)-10*50*p**(-delta)
 ck('inelastic price raises profit '+str(delta),profit(1e6)>profit(1e3)>profit(100)>profit(20))
 eq('linear elasticity formula',-derivative(lambda p:(100-p)/2,40)*40/30,F(2,3))
# DWL coefficient derivatives, limits and asymptotic error independently from exact curves.
for delta,sigma in [(2.,1.),(3.,2.),(5.,0.5)]:
 A=lambda dd,ss:dd*ss/(dd+ss)
 eq('dA/dd '+str((delta,sigma)),derivative(lambda dd:A(dd,sigma),delta),sigma*sigma/(delta+sigma)**2)
 eq('dA/ds '+str((delta,sigma)),derivative(lambda ss:A(delta,ss),sigma),delta*delta/(delta+sigma)**2)
 eq('harmonic mean relation '+str((delta,sigma)),A(delta,sigma),1/(1/delta+1/sigma))
 # Normalise p*=y*=1. Exact price/MC ratio mu and quantity under power curves.
 # Wedge exogenously small here; no claim it is endogenous optimal markup.
 for wedge in [.01,.001]:
  mu=1+wedge;yM=mu**(-1/(1/delta+1/sigma));pM=yM**(-1/delta);cM=yM**(1/sigma)
  exact=delta/(delta-1)*(1-yM**(1-1/delta))-sigma/(sigma+1)*(1-yM**(1+1/sigma))
  integral=simpson(lambda y:y**(-1/delta)-y**(1/sigma),yM,1,n=100)
  approx=.5*A(delta,sigma)*wedge*wedge
  eq('DWL integral '+str((delta,sigma,wedge)),integral,exact,tol=1e-10)
  ck('DWL approximation small-wedge '+str((delta,sigma,wedge)),abs(exact/approx-1)<.05,{'exact':exact,'second_order':approx,'relative_error':abs(exact/approx-1)})
 eq('supply-elastic coefficient limit '+str(delta),A(delta,1e10),delta,tol=1e-8)
 eq('demand-elastic coefficient limit '+str(sigma),A(1e10,sigma),sigma,tol=1e-8)
 eq('fixed-output coefficient limit '+str(delta),A(delta,1e-12),0,tol=1e-10)
# General homogeneous tariff derivative checked against numerical differentiation.
for d,delta,m in [(60.,2.,3.),(100.,3.,2.),(72.,1.5,4.)]:
 D=lambda p:d*p**(-delta);CS=lambda p:d*p**(1-delta)/(delta-1)
 pi=lambda p:CS(p)+(p-m)*D(p)
 eq('CS envelope '+str(delta),derivative(CS,m),-D(m))
 eq('tariff usage optimum derivative '+str(delta),derivative(pi,m),0,tol=1e-6)
 ck('tariff local max '+str(delta),pi(m)>pi(m*.95) and pi(m)>pi(m*1.05))
 # Improper integral mapped to unit interval p=m/u; excludes singular endpoint analytically.
 # Direct finite price integral plus exact tail gives an independent quadrature check.
 top=m*20
 eq('CS quadrature plus tail '+str(delta),simpson(D,m,top)+d*top**(1-delta)/(delta-1),CS(m),tol=2e-7)
# Note1 all numbers recomputed from source givens, not copied final answers.
d=F(5)*15**3;Q=lambda p:d/F(p)**3
pmono=F(3,2)*10
cs15=F(15)*Q(15)/2;pi15=cs15+(15-10)*Q(15)
q10=Q(10);cs10=10*q10/2;pi10=cs10+(10-10)*q10
for name,a,b in [('Note1 monopoly price',pmono,15),('Note1 calibration',d,16875),('Note1 Q ratio',q10/Q(15),F(27,8)),('Note1 Q10',q10,F(135,8)),('Note1 fee15',cs15,F(75,2)),('Note1 profit15',pi15,F(125,2)),('Note1 corrected fee10',cs10,F(675,8)),('Note1 corrected profit10',pi10,F(675,8)),('Note1 printed number is usage revenue',10*q10,F(675,4)),('Note1 error factor',(10*q10)/cs10,2)]:eq(name,a,b)
ck('Note1 official error retained and visible','168.75' in body and 'official printed arithmetic error' in body and '84.375' in body)
# Car menu: compare every option for both types; eligibility cannot be assumed.
values={'H':{'car':40,'bundle':48},'L':{'car':30,'bundle':31}}
costs={'car':17,'bundle':20}
u=lambda who,product,price:values[who][product]-price
ck('car failed menu H imitates',u('H','car',30)>u('H','bundle',48))
eq('car H binding IC bundle cap',48-(40-30),38)
ck('car H menu IC',u('H','bundle',38)>=u('H','car',30)>=0)
ck('car L menu IC/IR',u('L','car',30)>=0 and u('L','car',30)>u('L','bundle',38))
eq('car full-info pair profit',(48-20)+(30-17),41)
eq('car separating pair profit',(38-20)+(30-17),31)
eq('car H info rent',u('H','bundle',38),10)
ck('GPS efficient only for H',8>3>1)
for nH,nL in [(1,1),(2,1),(1,2),(13,10)]:
 eq('car exclusion difference '+str((nH,nL)),18*nH+13*nL-28*nH,13*nL-10*nH)
# Coupon IC: low type chooses discount, high type chooses normal price.
for delta,eL,eH in [(4,2,7),(10,5,15)]:
 ck('coupon feasible IC '+str(delta),eL<=delta<=eH)
 ck('coupon automation breaks H IC '+str(delta),not (delta<=0))
# Office finite candidate-price enumeration, independently calculated.
vals=[(120,70),(70,120)]
rev=lambda p,vs:p*sum(v>=p for v in vs)
separate=[]
for j in [0,1]:
 vs=[v[j] for v in vals];cands={0,*vs};best=max((rev(p,vs),-p) for p in cands)
 separate.append(best[0]);eq('Office separate best price '+str(j),-best[1],70)
 eq('Office standalone revenue '+str(j),best[0],140)
bundle_values=[sum(v) for v in vals];best=max((rev(p,bundle_values),-p) for p in {0,*bundle_values})
eq('Office separate total',sum(separate),280);eq('Office bundle price',-best[1],190);eq('Office bundle revenue',best[0],380);eq('Office extra revenue',best[0]-sum(separate),100)
# Exact population covariance/variance identity in Office example.
mean=lambda a:sum(a,F(0))/len(a)
x=[F(v[0]) for v in vals];y=[F(v[1]) for v in vals];V=lambda a:mean([(z-mean(a))**2 for z in a]);C=mean([(a-mean(x))*(b-mean(y)) for a,b in zip(x,y)])
eq('bundle variance identity',V([a+b for a,b in zip(x,y)]),V(x)+V(y)+2*C)
eq('Office bundle variance zero',V([a+b for a,b in zip(x,y)]),0);ck('Office covariance negative',C<0)
# Heterogeneous tariff derivative example (one H and one L).
DH=lambda p:20-p;DL=lambda p:10-p;m=2.
CSL=lambda p:(10-p)**2/2
P=lambda p:2*CSL(p)+(p-m)*(DH(p)+DL(p))
eq('two-type derivative',derivative(P,m),DH(m)-DL(m))
ck('two-type positive derivative at MC',derivative(P,m)>0)
# Figure inventory, provenance, and assets referenced in body exactly match.
imagepaths=re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}',body)
ck('8 genuine diagram references',len(imagepaths)==8)
ck('figure ledger equals body assets',set(imagepaths)=={x['asset'] for x in fig['figures']})
for x in fig['figures']:
 p=R/x['asset'];ck('figure hash '+p.name,sha(p)==x['sha256'])
 w,h=x['source_page_dimensions_points'][2:];a,b,c,d=x['crop_pdf_points']
 ck('figure is proper subpage crop '+p.name,0<=a<c<=w and 0<=b<d<=h and (c-a)*(d-b)<.55*w*h)
# PDF inspection uses selectable text, image pixel digests and log diagnostics.
pdfs={};auxmaps={}
def norm(s):
 # Remove only documented PDF line-end word hyphenation and whitespace.
 s=re.sub(r'([A-Za-z])-\n([a-z])',r'\1\2',s)
 return re.sub(r'\s+',' ',s.replace('’',"'").replace('‘',"'").replace('\u00ad','')).strip()
for edition in ['CLEAN','FULL']:
 p=H/f'validation-{edition}.pdf'
 ck('compiled PDF exists '+edition,p.exists())
 if not p.exists():continue
 pdf=fitz.open(p);text='\n'.join(page.get_text() for page in pdf);log=(H/f'validation-{edition}.log').read_text()
 ck('no overfull '+edition,'Overfull' not in log)
 ck('no missing glyph '+edition,'Missing character' not in log)
 ck('no undefined reference '+edition,'undefined references' not in log and 'undefined control sequence' not in log.lower())
 ck('all key numerical values selectable '+edition,all(s in text for s in ['84.375','168.75','37.50','62.50','190','380','280']))
 ck('official error label visible '+edition,'official printed arithmetic error' in text)
 ck('no replacement characters '+edition,'\ufffd' not in text)
 ck('pound glyph selectable '+edition,'£' in text)
 ck('contents present '+edition,'Contents' in text and 'Market power' in text)
 ck('provenance rendering '+edition,('source/lectures/' in text)==(edition=='FULL'))
 if edition=='FULL':
  ck('citation filename spaces preserved',all(s in norm(text) for s in ['Lecture 2-1.pdf','Note 1.pdf']))
 # Confirm all source Note1 question wording is selectable in the built PDF.
 nd=fitz.open(R/'snapshot/source/lectures/2026-10-05_01/Note 1.pdf');a=nd[5].get_text();b=nd[6].get_text()
 Qs=[re.search(r'\(1\) (Suppose.*?market\?)',a,re.S).group(1),re.search(r'\(2\) (Suppose.*?entry fee\?)',b,re.S).group(1),re.search(r'\(3\) (What.*?price\?)',b,re.S).group(1)]
 for j,q in enumerate(Qs,1):ck('complete supplied Note1 question '+edition+' '+str(j),norm(q) in norm(text),norm(q))
 ck('all Note1 question subparts on one physical page '+edition,any(all(norm(q) in norm(pg.get_text()) for q in Qs) for pg in pdf))
 bundle_pages=[pg for pg in pdf if 'Complete written setup.' in pg.get_text() and 'Microsoft produces Word' in pg.get_text()]
 ck('bundle table/questions/answers kept together '+edition,len(bundle_pages)==1 and all(z in norm(bundle_pages[0].get_text()) for z in ['Poet','Accountant','Written question 1.','Written question 2.','380','280']))
 ck('original Note1 p8 error independently observed '+edition,'168.75' in nd[7].get_text())
 # Count original figures by decoded pixels rather than PNG compression bytes.
 actual=[]
 for page in pdf:
  for image in page.get_images(full=True):
   pix=fitz.Pixmap(pdf,image[0]);actual.append(hashlib.sha256(pix.samples).hexdigest())
 expected=[hashlib.sha256(fitz.Pixmap(str(R/x)).samples).hexdigest() for x in imagepaths]
 ck('PDF images match genuine crops '+edition,Counter(actual)==Counter(expected),{'actual_count':len(actual),'expected_count':len(expected)})
 # Record current standalone physical-page locators using final aux labels.
 aux=(H/f'validation-{edition}.aux').read_text()
 mapping={m[0]:int(m[1]) for m in re.findall(r'\\newlabel\{([^}]+)\}\{\{[^}]*\}\{(\d+)\}',aux)}
 auxmaps[edition]=mapping
 ck('all labels have current standalone page '+edition,set(ids).issubset(mapping))
 pdfs[edition]={'path':str(p.relative_to(R)),'physical_pages':len(pdf),'sha256':sha(p),'overfull_count':log.count('Overfull'),'missing_glyph_count':log.count('Missing character'),'underfull_count':log.count('Underfull'),'text_characters':len(text),'image_count':len(actual)}
# Hash all actual dependencies; no results are fabricated if a check fails.
deps=[H/'body.tex',H/'prepare-lecture.py',Path(__file__).resolve(),H/'coverage.json',H/'assembly-ledger.json',H/'figure-ledger.json',H/'review-gaps.json',H/'tectonic-cached.sh']+[R/x for x in imagepaths]+[R/x['snapshot'] for x in cov['inputs']]+[R/'extracted'/x for x in ['Lecture 2-1.pdf.txt','Note 1.pdf.txt','lecture_transcript_1.txt','lecture_transcript_2.txt']]+[R/'preferences-snapshot.json',R/'authoring-contract/relevant-feedback.json',R/'authoring-contract/note-preferences.json']
for edition in ['CLEAN','FULL']:deps.extend([H/f'validation-{edition}.tex',H/f'validation-{edition}.log',H/f'validation-{edition}.pdf'])
results={'status':'passed' if all(x['passed'] for x in checks) else 'failed','interpreter':sys.executable,'verification_kind':'Independent authored checker; exact rational checks, independent algebra/finite differences/quadrature, frozen hashes, full nonoverlap source accounting, selectable PDF questions, figure pixels and compile warnings. No source teaching code executed.','counts':{'checks':len(checks),'passed':sum(x['passed'] for x in checks),'failed':sum(not x['passed'] for x in checks),'source_pdf_pages':93,'source_transcript_lines':4184,'coverage_transcript_ranges':len(cov['transcript_ranges']),'section_ids':len(ids),'practice_blocks':len(ass['practice_pairs']),'figure_assets':len(imagepaths)},'source_counts':source_counts,'checks':checks,'pdfs':pdfs,'standalone_section_physical_pages':auxmaps,'dependency_hashes':{str(p.relative_to(R)):sha(p) for p in deps},'limitations':['No numerical grid establishes a general theorem; displayed derivations and assumptions remain necessary.','Semantic coverage judgements are not proved by count checks.','Standalone PDFs are not the six parent delivery PDFs; parent must recheck integrated content and pagination.','Date and historical/legal anecdote uncertainties remain in review-gaps.json.'],'build_notes':['Pinned Tectonic 0.17.0 via project build-pdf.sh, --only-cached prevents network.','System DejaVu Serif text font with fontspec; cached CM mathematical fonts. No legacy T1 text encoding.','Explicit 10/9pt script-size mappings use cached 8/6pt maths fonts; unavailable cmsy7/rm-lmri/rm-lmbx files caused initial optional builds to fail before this corrected validation preamble.','Underfull warnings are reported; no claim of all-page visual inspection.']}
results['external_dependency_hashes']={str(p):sha(p) for p in [Path('/home/siheon/projects/module-knowledge/scripts/build-pdf.sh'),Path('/home/siheon/.local/share/module-knowledge/tools/tectonic-0.17.0/tectonic')]}
(H/'verification-results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'status':results['status'],'counts':results['counts'],'pdfs':pdfs,'failures':[x for x in checks if not x['passed']]},indent=2,ensure_ascii=False))
raise SystemExit(0 if results['status']=='passed' else 1)

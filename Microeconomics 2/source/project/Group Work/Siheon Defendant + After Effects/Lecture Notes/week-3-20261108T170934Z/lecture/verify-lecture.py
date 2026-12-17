#!/usr/bin/env python3
"""Independent executable checks, not teaching code or source-data reconstruction.
Run with project Python. Writes only this lecture directory. Finite-support exact
probability calculations independently test displayed covariance identities;
these checks are not proofs of causal assumptions or all pedagogical coverage.
"""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json,re,math,sys
import pymupdf as fitz
from PIL import Image
R=Path(__file__).resolve().parent.parent; O=R/'lecture'
checks=[]
def test(name,condition,detail=None):
 checks.append({'name':name,'passed':bool(condition),'detail':detail})
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def avg(x): return sum(x,F(0))/len(x)
def cov(x,y): return avg([(a-avg(x))*(b-avg(y)) for a,b in zip(x,y)])
def var(x): return cov(x,x)
# Compute equilibrium solutions on independent four-state finite supports.
cases=0
for delta in map(F,[1,2,3,6]):
 for sigma in [F(1,4),F(1),F(3),F(10)]:
  for a,b in [(1,1),(0,2),(2,0),(2,3)]:
   eps=[F(-a),F(-a),F(a),F(a)]
   eta=[F(-b),F(b),F(-b),F(b)]
   P=[(F(7)*sigma+F(2)+e+sigma*n)/(sigma+delta) for e,n in zip(eps,eta)]
   Y=[F(2)-delta*p+e for p,e in zip(P,eps)]
   A,B=var(eps),var(eta)
   actual=-cov(P,Y)/var(P)
   expected=delta-(sigma+delta)*A/(A+sigma*sigma*B)
   assert actual==expected
   assert cov(P,eps)==A/(sigma+delta)
   assert var(P)==(A+sigma*sigma*B)/(sigma+delta)**2
   for p,y,n in zip(P,Y,eta): assert p==F(7)+y/sigma+n
   cases+=1
   if a==0: assert actual==delta
   if b==0: assert actual==-sigma
# Explicit correlation case; do not carry the uncorrelated sign claim across.
e=[F(-1),F(-1),F(1),F(1)]; n=[F(-3),F(-1),F(1),F(3)]; s=F(2); d=F(3)
p=[(x+s*z)/(s+d) for x,z in zip(e,n)]
assert cov(p,e)==(var(e)+s*cov(e,n))/(s+d)
assert var(p)==(var(e)+2*s*cov(e,n)+s*s*var(n))/(s+d)**2
cases+=1
test('exact-simultaneous-equilibrium-and-covariance-cases',True,{'exact_fraction_cases':cases})
# IV: finite-support model with Z independent of structural error, endogenous P.
z=[F(-1),F(-1),F(1),F(1)]; e=[F(-2),F(2),F(-2),F(2)]
p=[3*x+y for x,y in zip(z,e)]; y=[4-6*x+v for x,v in zip(p,e)]
test('iv-identification-exact-distribution',-cov(y,z)/cov(p,z)==6 and cov(e,z)==0 and cov(p,e)!=0)
# Binary-instrument Wald identity with unequal group sizes.
z=list(map(F,[0,0,0,1,1])); a=list(map(F,[10,12,8,20,24])); t=[F(5)+F(1,2)*x for x in a]
diff=lambda v:avg([x for x,q in zip(v,z) if q==1])-avg([x for x,q in zip(v,z) if q==0])
test('binary-wald-cancellation',cov(t,z)/cov(a,z)==diff(t)/diff(a)==F(1,2))
# Small exact linear-algebra implementation, independent of note production.
def solve(A,b):
 M=[[F(x) for x in row]+[F(y)] for row,y in zip(A,b)]
 for j in range(len(b)):
  k=next(i for i in range(j,len(b)) if M[i][j]); M[j],M[k]=M[k],M[j]
  q=M[j][j]; M[j]=[x/q for x in M[j]]
  for i in range(len(b)):
   if i!=j:
    q=M[i][j]; M[i]=[x-q*y for x,y in zip(M[i],M[j])]
 return [row[-1] for row in M]
def ols(X,Y):
 k=len(X[0]); return solve([[sum(row[i]*row[j] for row in X) for j in range(k)] for i in range(k)],[sum(row[i]*y for row,y in zip(X,Y)) for i in range(k)])
base=[[F(1),F(p),F(x)] for p,x in [(1,0),(2,1),(3,0),(4,2),(5,1),(6,3)]]
y0=list(map(F,[2,5,4,9,8,13])); y1=list(map(F,[6,7,11,8,15,12]))
X=[row+[F(0)]*3 for row in base]+[[F(0)]*3+row for row in base]
pooled=ols(X,y0+y1); separate=ols(base,y0)+ols(base,y1)
test('full-interactions-equal-separate-ols-same-sample',pooled==separate,{'test_data':'deterministic algebra-test fixture only, not course observations','coefficient_count':len(pooled)})
# Numerical finite changes, kept separate from derivative approximations.
vals={'markup_naive':3/(3-1),'markup_iv_approx':6/(6-1),'price_change_naive':1.5/1.3-1,'restaurant_log_elasticity':-math.log(.94)/math.log(1.01),'uber_price_increase_percent':100*(1.3/1.2-1),'uber_percentage_elasticity':.1/(1.3/1.2-1),'uber_log_elasticity':-math.log(.9)/math.log(1.3/1.2),'tariff_stream_1_total':2*35+8+16,'tariff_stream_2_total':2*34+8+16,'separate_bundle_profit':2*70*2,'pure_bundle_profit':2*190}
test('numerical-markup-elasticity-bundle-and-spoken-arithmetic',vals['markup_naive']==1.5 and vals['markup_iv_approx']==1.2 and math.isclose(vals['uber_percentage_elasticity'],1.2) and vals['tariff_stream_1_total']==94 and vals['tariff_stream_2_total']==92 and vals['pure_bundle_profit']-vals['separate_bundle_profit']==100,vals)
test('spoken-tariff-surplus-inconsistency',not(8<=40-35<=10) and not(8<=40-34<=10),{'consistent_CS_at_price_2_interval':[30,32],'meaning':'Source-error check passes by detecting inconsistency, not by validating source example.'})
# Direct numerical profit comparisons independently test critical-loss inequality.
count=0
for L in [.1,.3,.8]:
 for dt in [.05,.1,.2]:
  for loss in [0,.02,.1,.4,.9]:
   p0,Q0=10,100; m=p0*(1-L)
   gain=(p0*(1+dt)-m)*Q0*(1-loss)-(p0-m)*Q0
   assert (gain>1e-8)==(loss<dt/(L+dt)-1e-12)
   count+=1
test('critical-loss-direct-profit-checks',True,{'cases':count})
# Metering derivative: actual demand integrals and finite differences.
qL=lambda p:10-p; qH=lambda p:15-p
csL=lambda p:(10-p)**2/2
profit=lambda p:3*csL(p)+(p-1)*(qL(p)+2*qH(p))
fd=(profit(1+1e-5)-profit(1-1e-5))/(2e-5)
test('metering-local-derivative',abs(fd-2*(qH(1)-qL(1)))<1e-6)
# Show bias slope can increase or decrease with sigma, independently via differences.
bias=lambda s:(s+3)/(1+s*s)
deriv=lambda s:(1-s*s-6*s)/(1+s*s)**2
for s in [.01,.1,1,10]: assert abs((bias(s+1e-6)-bias(s-1e-6))/2e-6-deriv(s))<1e-6
test('bias-comparative-static-not-monotone',deriv(.01)>0 and deriv(1)<0)
# Direct determinant of the source A-C-H correlation submatrix.
r,s,t=F('0.91'),F('-0.57'),F('0.25')
det=1+2*r*s*t-r*r-s*s-t*t
test('printed-correlation-table-psd-failure-detected',det==F(-9497,20000),{'principal_determinant':str(det),'not_a_valid_common_sample_matrix':det<0})
# Source hashes and source counts against frozen manifest, exact spaces preserved.
manifest=json.loads((R/'source-manifest.json').read_text()); source_counts={}; hashes=[]
for m in manifest:
 if m['component']!='lecture':continue
 p=R/'snapshot'/m['path']; hashes.append(h(p)==m['sha256'])
 if p.suffix=='.pdf': source_counts[m['path']]=len(fitz.open(p))
 else: source_counts[m['path']]=len(p.read_text().splitlines())
 test('frozen-source-'+p.name,hashes[-1] and source_counts[m['path']]==m.get('pages',m.get('lines')))
# Coverage accounting detects duplicates and gaps, not just declared totals.
coverage=json.loads((O/'coverage-ledger.json').read_text())['rows']; counted={}
for source,total in source_counts.items():
 rows=[x for x in coverage if x['source']==source]; expanded=[i for x in rows for i in range(x['start'],x['end']+1)]
 test('disjoint-exhaustive-coverage-'+Path(source).name,sorted(expanded)==list(range(1,total+1)) and len(expanded)==len(set(expanded)))
 counted[source]=len(expanded)
body=(O/'body.tex').read_text(); labels=re.findall(r'\\label\{([^}]+)\}',body)
test('native-body-no-preamble-or-top-level-section',not re.search(r'\\(?:documentclass|usepackage|section)\s*[{[]',body))
test('stable-unique-labels',len(labels)==len(set(labels)) and all(x.startswith('micro2-w03-') for x in labels),len(labels))
cites=re.findall(r'\\sourcecite\{\\nolinkurl\{([^}]+)\}\}\{([^}]+)\}',body)
test('source-citation-paths-exist-with-exact-spaces',bool(cites) and all((R/'snapshot'/p).is_file() for p,loc in cites),len(cites))
valid=[]
for p,loc in cites:
 nums=[int(x) for x in re.findall(r'\d+',loc.split(',')[0])]
 # Every locator here is a page or line range; numeric bounds exact.
 valid.append(bool(nums) and min(nums)>=1 and max(nums)<=source_counts[p])
test('source-locator-bounds',all(valid))
figures=json.loads((O/'figure-ledger.json').read_text())['figures']; allow={f['asset']:f for f in figures}
assets=re.findall(r'\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}',body)
test('all-body-graphics-are-provenanced-artwork',all(a in allow and h(R/a)==allow[a]['sha256'] for a in assets),len(assets))
inputs=re.findall(r'\\(?:input|include)\{([^}]+)\}',body)
test('body-has-no-unresolved-transcluded-dependencies',not inputs,inputs)
# Content requirements that an empty/stub body cannot pass.
for key,needle in {'all-supplement':'hydrocortisone','wald':'r(1-r)','shock-correlation':'A+2\\sigma K','iv-exclusion':'Exclusion and exogeneity','rd-continuity':'continuity of potential demand','log-caveat':'Finite changes are not exact derivatives','source-error-visible':'not a jointly consistent','nonoverlap-assembly':'fully interacted'}.items():
 test('content-obligation-'+key,needle in body)
# Wrapper PDF audit. Final six PDFs remain explicitly parent-owned.
pdf=O/'audit-wrapper.pdf'; log=O/'audit-wrapper.log'; pdfinfo={}
if pdf.exists():
 doc=fitz.open(pdf); text='\n'.join(p.get_text() for p in doc)
 warnings=log.read_text() if log.exists() else ''
 pdfinfo={'path':str(pdf.relative_to(R)),'pages':len(doc),'sha256':h(pdf),'extracted_characters':len(text),'images':sum(len(p.get_images()) for p in doc)}
 test('audit-pdf-native-selectable-content',len(text)>30000 and 'Hypothetical' not in text[:1] and '500' in text and '1000' in text)
 test('audit-no-overfull-or-missing-glyphs',not re.search(r'Overfull|Missing character',warnings))
 # Pixel hashes prove only artwork sources are embedded, not full-page screenshots.
 def rgbhash(im): return hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
 allowed_pixels={rgbhash(Image.open(R/a)) for a in assets}
 seen=set(); unexpected=[]
 from io import BytesIO
 for page in doc:
  for im in page.get_images():
   x=im[0]
   if x in seen:continue
   seen.add(x); blob=doc.extract_image(x)
   if rgbhash(Image.open(BytesIO(blob['image']))) not in allowed_pixels:unexpected.append(x)
 test('audit-pdf-only-allowlisted-decoded-image-pixels',not unexpected,{'unique_images':len(seen),'unexpected_xrefs':unexpected})
else: test('audit-pdf-exists',False)
result={'status':'passed-local-checks-final-assembly-pending' if all(c['passed'] for c in checks) else 'failed','checks_passed':sum(c['passed'] for c in checks),'checks_total':len(checks),'checks':checks,'verified_source_counts':source_counts,'coverage_units':{'pdf_physical_pages':sum(v for p,v in counted.items() if p.endswith('.pdf')),'transcript_physical_lines':sum(v for p,v in counted.items() if p.endswith('.txt'))},'body_sha256':h(O/'body.tex'),'dependencies':[{'path':a,'sha256':h(R/a)} for a in assets],'audit_pdf':pdfinfo,'visual_review':{'source':'All 118 source pages inspected on contact sheets; original-resolution empirical graphics/table also inspected','output':'Representative audit-wrapper pages inspected, not an all-page review of final six PDFs','final_parent_pdfs':'pending parent assembly and final review'},'limitations':['Checks independently test algebra/numerals and structural coverage; they cannot establish IV exclusion, RD continuity or pedagogical completeness.','No external model endpoints or supplied teaching code executed.','19 October 2026 provisional; external textbook/paper not supplied in frozen corpus.']}
(O/'verification-results.json').write_text(json.dumps(result,indent=2))
print(json.dumps({'status':result['status'],'passed':result['checks_passed'],'total':len(checks),'failed':[c['name'] for c in checks if not c['passed']],'source_units':result['coverage_units'],'pdf':pdfinfo},indent=2))
sys.exit(0 if all(c['passed'] for c in checks) else 1)

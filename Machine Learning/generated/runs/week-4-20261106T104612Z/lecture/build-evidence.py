"""Build lecture-only figure crops and explicit, auditable source accounting."""
from pathlib import Path
import json, hashlib, re
import pymupdf
R=Path(__file__).resolve().parent.parent
O=R/'lecture'; (O/'figures').mkdir(exist_ok=True)
S=R/'snapshot/source/lectures/2026-10-26_04'
def dump(name,obj): (O/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
# Fractions of the physical PDF page. Only genuine original diagrams/plots.
crops=[('canonical',8,[.20,.44,.80,.94],'lec:canonical'),('local-global',15,[.18,.28,.80,.90],'lec:local'),('grid',21,[.18,.23,.81,.91],'lec:grid'),('log-tangent',27,[.17,.49,.82,.94],'lec:gd'),('gd-contours',29,[.327,.18,.675,.835],'lec:gd'),('gd-worked',34,[.055,.19,.94,.88],'lec:q-gd'),('cubic-global',35,[.15,.30,.85,.94],'lec:q-gd'),('newton-root',39,[.325,.18,.675,.77],'lec:newton'),('convex-sets',47,[.15,.42,.90,.74],'lec:convex'),('convex-functions',48,[.10,.40,.90,.74],'lec:convex'),('convex-surface',55,[.24,.25,.78,.93],'lec:convex-problem'),('nonconvex-surface',56,[.24,.25,.78,.93],'lec:convex-problem')]
doc=pymupdf.open(S/'lecture4_sol.pdf'); figures=[]
for name,p,frac,anchor in crops:
 page=doc[p-1]; w,h=page.rect.width,page.rect.height
 rect=pymupdf.Rect(frac[0]*w,frac[1]*h,frac[2]*w,frac[3]*h)
 out=O/'figures'/f'{name}.png';page.get_pixmap(matrix=pymupdf.Matrix(3,3),clip=rect,alpha=False).save(out)
 figures.append(dict(asset=str(out),source='source/lectures/2026-10-26_04/lecture4_sol.pdf',physical_page=p,crop_fraction=frac,crop_pdf_points=list(rect),sha256=sha(out),note_anchor=anchor,kind='original diagram/plot crop',attribution=('Wikimedia user Hastati; CC-BY-SA-3.0' if name=='newton-root' else 'supplied lecture figure; contour diagram marked public domain' if name=='gd-contours' else 'supplied lecture figure')))
# Topic mapping uses the solution PDF's page sequence, then compensates for two extra worked GD figures.
ranges=[(1,4,'lec:motivation'),(6,8,'lec:canonical'),(9,12,'lec:q-canonical'),(14,15,'lec:local'),(17,19,'lec:orders'),(20,22,'lec:grid'),(23,25,'lec:q-grid'),(27,29,'lec:gd'),(30,31,'lec:rates'),(32,36,'lec:q-gd'),(38,40,'lec:newton'),(41,43,'lec:q-newton'),(45,48,'lec:convex'),(49,52,'lec:q-convex'),(53,57,'lec:convex-problem'),(58,59,'lec:dual'),(60,62,'lec:q-dual'),(63,63,'lec:weak-duality'),(64,65,'lec:slater'),(66,68,'lec:q-slater'),(69,70,'lec:kkt'),(71,72,'lec:envelope'),(73,76,'lec:q-kkt'),(77,80,'lec:appendix'),(81,84,'lec:q-lipschitz'),(85,86,'lec:appendix')]
def anchor(p):
 for a,b,s in ranges:
  if a<=p<=b:return s
 return 'lec:optimisation'
base_blank={11,24,33,40,49,59,65,72,73,81}
pages=[]
for name,n in [('lecture4.pdf',84),('lecture4_sol.pdf',86)]:
 extracted=json.loads((R/'extracted'/f'{name}.json').read_text());assert len(extracted)==n
 for e in extracted:
  p=e['page']; text=e['text'].strip(); equivalent=p if name=='lecture4_sol.pdf' or p<=33 else p+2
  if text=='Notes': kind='blank Notes sheet';reason='Visually checked: heading only; no written/raster answer.'
  elif name=='lecture4.pdf' and p in base_blank:kind='empty solution heading';reason='Visually checked heading-only page; answer comes from solution PDF, not this page.'
  elif 'How do you know you know?' in text or 'Now you know!' in text:kind='decorative transition';reason='Rhetorical image omitted; adjoining complete question/answer retained.'
  elif '\nOutline\n' in '\n'+text+'\n':kind='repeated navigation';reason='Topic sequence represented in section headings.'
  elif 'Lecture Plan' in text:kind='course plan';reason='Week 4 identification retained; repeated full course timetable not evidence for later-week content; pacing caveat retained in sourceinfo.'
  elif 'Solution:' in text:kind='supplied written solution';reason='Native equations/working paired immediately with question; extra GD plots retained.'
  elif 'Practice:' in text:kind='exercise question';reason='Complete native question and subparts precede corresponding answer.'
  else:kind='substantive teaching';reason='Synthesised with repeated teaching consolidated; complete mathematics and relevant plots retained.'
  pages.append(dict(source=f'source/lectures/2026-10-26_04/{name}',physical_page=p,note_anchor=anchor(equivalent),classification=kind,disposition=reason,extracted_text_sha256=hashlib.sha256(e['text'].encode()).hexdigest()))
# Non-overlapping exhaustive ranges. Whitespace, breaks and room talk included, not silently dropped.
segments1=[(1,54,'lec:motivation'),(55,100,'lec:canonical'),(101,173,'lec:q-canonical'),(174,244,'lec:local'),(245,352,'lec:orders'),(353,418,'lec:grid'),(419,460,'lec:q-grid'),(461,594,'lec:gd'),(595,666,'lec:rates'),(667,816,'lec:q-gd'),(817,866,'lec:newton'),(867,936,'lec:q-newton'),(937,947,'lec:q-newton'),(948,1012,'lec:convex'),(1013,1070,'lec:q-convex'),(1071,1106,'lec:convex-problem'),(1107,1208,'lec:dual'),(1209,1272,'lec:q-dual'),(1273,1302,'lec:weak-duality'),(1303,1318,'lec:slater'),(1319,1354,'lec:q-slater'),(1355,1424,'lec:kkt'),(1425,1583,'lec:q-kkt')]
segments2=[(1,36,'lec:motivation'),(37,68,'lec:canonical'),(69,126,'lec:q-canonical'),(127,174,'lec:local'),(175,238,'lec:orders'),(239,282,'lec:grid'),(283,326,'lec:q-grid'),(327,428,'lec:gd'),(429,500,'lec:rates'),(501,597,'lec:q-gd'),(598,621,'lec:q-gd'),(622,692,'lec:rates'),(693,727,'lec:q-gd'),(728,784,'lec:newton'),(785,847,'lec:q-newton'),(848,906,'lec:q-newton'),(907,988,'lec:convex'),(989,1054,'lec:q-convex'),(1055,1156,'lec:convex-problem'),(1157,1296,'lec:dual'),(1297,1422,'lec:q-dual'),(1423,1446,'lec:weak-duality'),(1447,1460,'lec:slater'),(1461,1490,'lec:q-slater'),(1491,1588,'lec:kkt'),(1589,1758,'lec:q-kkt'),(1759,1917,'lec:midterm')]
transcripts=[]
for stream,segs in [(1,segments1),(2,segments2)]:
 for a,b,anc in segs:
  disposition='Consolidated with parallel delivery and written slides; unique explanations retained. Whitespace and rhetorical classroom language compressed.'
  if stream==1 and a==937:disposition='Break logistics/room talk; no additional mathematical obligation.'
  if stream==2 and a==501:disposition='Exercise instructions retained; extended mostly unintelligible room talk during working time (523--597) not reconstructed as mathematics.'
  if stream==2 and a==848:disposition='Break logistics/room talk omitted; unique clarification at 890--900 about training-data randomness retained in sourceinfo.'
  if stream==1 and a==1425:disposition+=' Stream ends mid-feasibility check; completed written answer used explicitly. Negative multiplier was briefly miscorrected aloud then recognised as intentional.'
  if stream==2 and a==1759:disposition+=' Exam logistics retained with contradictory mark arithmetic quarantined in sourceinfo and review gaps; no invented date or exact mark split.'
  transcripts.append(dict(source=f'source/lectures/2026-10-26_04/lecture_transcript_{stream}.txt',first_line=a,last_line=b,note_anchor=anc,disposition=disposition))
qas=[]
for key,q1,q2,a2,sp in [('canonical',10,10,[11],[[1,101,173],[2,69,126]]),('grid',23,23,[24],[[1,419,460],[2,283,326]]),('gd',32,32,[33,34,35],[[1,667,816],[2,501,727]]),('newton',39,41,[42],[[1,867,936],[2,785,847]]),('convex',48,50,[51],[[1,1013,1070],[2,989,1054]]),('dual',58,60,[61],[[1,1209,1272],[2,1297,1422]]),('slater',64,66,[67],[[1,1319,1354],[2,1461,1490]]),('kkt',71,73,[74,75],[[1,1425,1583],[2,1589,1758]]),('lipschitz',80,82,[83],[])]:
 qas.append(dict(id=key,note_anchor='lec:q-'+key,question={'lecture4.pdf':[q1],'lecture4_sol.pdf':[q2]},answer={'lecture4_sol.pdf':a2},spoken_ranges=[dict(stream=s,first_line=a,last_line=b) for s,a,b in sp],authority='supplied written solution; spoken corroboration where listed; supplementary repairs individually labelled',layout='complete question immediately before corresponding worked answer',official_answer_available=True))
source_hashes={str(p.relative_to(R/'snapshot')):sha(p) for p in sorted(S.iterdir()) if p.name in ['lecture4.pdf','lecture4_sol.pdf','lecture_transcript_1.txt','lecture_transcript_2.txt']}
contract_hashes={str(p.relative_to(R)):sha(p) for p in [R/'authoring-contract/note-preferences.json',R/'authoring-contract/relevant-feedback.json',R/'preferences-snapshot.json']}
dump('coverage.json',dict(status='pass',scope='Lecture 4 only; exhaustive physical-page and transcript-line accounting is not a claim of pixel-identical slide reproduction.',pdf_pages=pages,transcript_ranges=transcripts,figures=figures,question_answer_mappings=qas,source_hashes=source_hashes,contract_hashes=contract_hashes,counts=dict(pdf_pages=len(pages),transcript_lines=3500,figures=len(figures),question_answer_pairs=len(qas)),visual_review='Original figure contact sheet and all heading-only solution/Notes pages inspected; final PDF rendering/integration delegated to parent.'))
gaps=[
 dict(id='kkt-necessity',severity='consequential mathematical correction',source='lecture4_sol.pdf',pages=[70],issue='Zero duality gap and primal attainment alone do not ensure a dual optimiser or KKT multipliers.',resolution='Both editions explicitly require dual attainment or suitable CQ such as Slater; independent x subject x^2<=0 counterexample and complete necessity/sufficiency proofs included.',unresolved=False),
 dict(id='newton-scope',severity='consequential mathematical qualification',source='lecture4_sol.pdf',pages=[38,42],issue='Broad convergence and quadratic-one-step wording lacks local/nondegeneracy/positive-definiteness restrictions; GD not universally linearly convergent.',resolution='Both editions state and prove local quadratic convergence under Lipschitz Hessian and bounded inverse with close start; one-step minimisation restricted to positive-definite quadratic; singular/indefinite caveats explicit.',unresolved=False),
 dict(id='gradient-direction-norm',severity='spoken error',source='lecture_transcript_2.txt',lines=[368,384],issue='Spoken steepest-descent/ascent reversals and any-norm wording.',resolution='Cauchy--Schwarz proof gives positive gradient ascent, negative descent in Euclidean norm; other norms and zero-gradient exceptions explicit.',unresolved=False),
 dict(id='newton-half',severity='spoken algebra error',source='lecture_transcript_2.txt',lines=[742,752],issue='A spurious one-half is spoken in the gradient linearisation.',resolution='Both editions state no one-half in gradient expansion; correct update retained.',unresolved=False),
 dict(id='finite-shadow-price',severity='consequential sensitivity qualification',source='lecture4_sol.pdf',pages=[71,75],issue='One-unit language may be read as an exact finite improvement rather than a marginal rate.',resolution='Explicit marginal-rate interpretation in both editions; independent v(b)=(1-b)^2/2 for additive relaxation, equivalent to V(B)=(4-B)^2/2 near B=3; finite one-unit improvement is 0.5.',unresolved=False),
 dict(id='grid-global-scope',severity='spoken scope error',source='lecture_transcript_2.txt',lines=[314,320],issue='The cubic grid solution called global without repeating interval restriction.',resolution='Global on [-2,2] only; on R unbounded below. Full roots and interval/global distinction retained.',unresolved=False),
 dict(id='convexity-not-existence',severity='spoken overstatement',source='lecture_transcript_2.txt',lines=[1072,1086],issue='Convexity can be misread to preclude unboundedness or ensure algorithm convergence.',resolution='Counterexamples and conditional algorithm claims included in both editions.',unresolved=False),
 dict(id='utility-domain',severity='domain qualification',source='lecture4_sol.pdf',pages=[11],issue='Negative square root objective displayed over R^2 despite intrinsic domain.',resolution='Non-negative-quadrant domain / extended-valued formulation stated explicitly.',unresolved=False),
 dict(id='dual-computation',severity='algorithm qualification',source='lecture4_sol.pdf',pages=[63],issue='Dual retains sign constraint; concavity does not imply smoothness or off-the-shelf unconstrained convergence.',resolution='Both editions retain sign/effective-domain and algorithm qualifications.',unresolved=False),
 dict(id='exam-marks',severity='unresolved source discrepancy',source='lecture_transcript_2.txt',lines=[1784,1810],issue='45 points for first question; phrase 45 plus 45 gives 80; coding 20. Cannot infer intended non-coding split.',resolution='Retain reliable format/topic guidance; inconsistent arithmetic flagged in full sourceinfo. No invented mark split or time-allocation table.',unresolved=True),
 dict(id='exam-topic-asr',severity='transcript wording discrepancy',source='lecture_transcript_2.txt',lines=[1784,1790],issue='Says unsupervised while listing previous supervised-learning topics.',resolution='Study prose labels the listed topics supervised; original discrepancy retained in sourceinfo.',unresolved=False),
 dict(id='truncated-deliveries',severity='unavailable spoken continuation',source='both transcripts',issue='Stream 1 ends at line1583 during KKT feasibility; stream 2 ends at1917 during exam coding-purpose example. Both defer multiplier interpretation.',resolution='Do not invent continuation. Complete supplied slide/written KKT answer and multiplier explanation retained with authority distinguished.',unresolved=True),
 dict(id='empty-headings',severity='source-edition difference',source='lecture4.pdf',pages=sorted(base_blank),issue='Solution headings have no answers; actual renders inspected, not inferred from empty extraction.',resolution='All nine exercise answer sets are supplied in lecture4_sol.pdf; no missing official written answer within supplied exercise scope.',unresolved=False),
 dict(id='date-and-mocks',severity='unverified logistics',source='event folder / transcript2',issue='Event-folder date provisional; relative exam/release dates and mentioned mock resources not corroborated by supplied corpus.',resolution='No invented timetable certainty; no later-week/mock files consulted.',unresolved=True)
]
dump('review-gaps.json',dict(status='pass',issues=gaps,unavailable_official_answers=[],all_nine_official_written_answer_sets_available=True,unresolved_mathematical_errors=0,extra_packages=[],final_pdf_review='Parent owns compilation, clean/full integration and final-render visual checks.'))
print(json.dumps(dict(figures=len(figures),pdf_pages=len(pages),transcript_ranges=len(transcripts),qa_pairs=len(qas)),indent=2))

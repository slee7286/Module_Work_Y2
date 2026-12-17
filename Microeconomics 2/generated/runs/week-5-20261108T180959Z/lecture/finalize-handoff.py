from pathlib import Path
import json,hashlib,re
import pymupdf as fitz
O=Path(__file__).resolve().parent;R=O.parent
qdetails={
'airline-model':(['T2:136-202'],'oral lecturer discussion; consolidated prompt','supplied lecturer explanation'),
'cost-candidates':(['T1:160-310','T2:222-390'],'oral sequence consolidated into all three candidates','supplied reasoning plus explicit independent tie/grid correction'),
'entry':(['T1:526-846','T2:582-882'],'complete oral game/NE/SPNE questions','supplied lecturer backward induction'),
'chain-store':(['T1:848-988','T2:944-1109'],'oral chain-store question','supplied lecturer backward induction'),
'pd-better':(['Lecture 5.pdf:p7'],'exact slide question','supplied slide value and lecturer explanation'),
'grim':(['Lecture 5.pdf:pp8-10','T1:1528-1666','T2:1494-1612'],'full strategy and both history contingencies retained','supplied values plus independently corrected weak boundary/SPNE justification'),
'airline-fares':(['Lecture 5.pdf:p12'],'complete case question, native wording','supplied model-based interpretation, not evidence of actual intent'),
'airline-deviation':(['Lecture 5.pdf:pp13-14','T1:1668-1775','T2:1614-1708'],'slide question with stated N-airline setup','supplied calculation plus independently checked boundary/supremum'),
'target':(['Lecture 5.pdf:pp20-22'],'related slide prompts consolidated, target-price strategy retained','supplied calculation; independent best-deviation scope correction'),
'asymmetry':(['Lecture 5.pdf:p25','T1:1820-1875','T2:1860-1900'],'complete slide question','supplied oral asymmetry/capacity; independent explicitly labelled growth answer'),
'concrete':(['Lecture 5.pdf:pp31-33'],'complete cumulative case facts and What went wrong prompt','supplied slide answer; not orally developed'),
'turbines':(['Lecture 5.pdf:pp27-28'],'complete cumulative case facts and how prompt','supplied slide answer; historical no-communication claim qualified'),
'algorithm-beliefs':(['Algorithmic Pricing.pdf:pp8-11'],'all off-equilibrium-belief question clauses retained','supplied slide mechanism; supplementary not orally taught'),
'adoption':(['Algorithmic Pricing.pdf:pp18-22'],'Why gasoline/Germany and identification prompts consolidated','supplied slide response plus independent identification caveat')}
rows=json.loads((O/'question-ledger.json').read_text())
for row in rows:
 key=row['id'].removeprefix('me2-w05-q-');src,word,auth=qdetails[key]
 row.update(source_locators=src,wording=word,authority=auth)
 # Current physical location by searching distinctive question prefix.
body=(O/'body.tex').read_text()
for row in rows:
 pos=body.index('\\label{'+row['id']+'}')+len('\\label{'+row['id']+'}')
 probe=body[pos:].split('\n')[0].strip()
 # all question statements begin with words before first math/control punctuation.
 probe=re.split(r'[\\$]',probe)[0][:45].strip()
 row['pdf_physical_pages']={}
 # Robust unique anchors for prompts containing TeX quotation marks or line wraps.
 special={'entry':'Is the pair','grim':'Consider the following strategy','airline-deviation':'Should you deviate from American'}
 probe=special.get(row['id'].removeprefix('me2-w05-q-'),probe)
 for name in ['lecture-audit.pdf','lecture-audit_FULL.pdf']:
  d=fitz.open(O/name)
  row['pdf_physical_pages'][name]=[i+1 for i,p in enumerate(d) if ' '.join(probe.split()) in ' '.join(p.get_text().split())]
  assert row['pdf_physical_pages'][name],(row['id'],name,probe)
(O/'question-ledger.json').write_text(json.dumps(rows,indent=2))
cover=json.loads((O/'page-coverage.json').read_text())
(O/'native-fidelity-ledger.json').write_text(json.dumps({'scope':'native study synthesis, not a verbatim facsimile or recovered original TeX','pages':[dict(source=r['source'],physical_page=r['physical_page'],target=r['target'],native_status='wording/mathematics/structured explanation authored in editable TeX; repeated slide overlays consolidated',exception=r['disposition']) for r in cover],'native_tables':3,'native_diagrams':2,'original_plot_images':6,'full_slide_screenshots_in_body':0,'supplied_teaching_code_blocks':0,'visual_source_review':'all 66 pages at contact-sheet scale, all extracted text; key figures enlarged','artwork_mask_repair':'Embedded images have soft masks. Extract image and original SMask together, composite on white, preserve native titles outside artwork where appropriate. Ignoring masks produced black strips and was repaired before final verification.'},indent=2))
# Add image disposition for source pages not extracted, and native figure provenance.
(O/'figure-provenance.json').write_text(json.dumps({'retained_original_plots':[dict(source='Algorithmic Pricing.pdf',page=p,asset=f'assets/ap-{p:02}.png',reason=r) for p,r in [(14,'price/profit reaction mechanism'),(15,'discount-factor comparative pattern'),(20,'structural-break adoption proxy'),(23,'one versus both duopolists adopting'),(27,'descriptive rent comparison'),(28,'event-time treatment effects')]],'native_figures':[dict(id='entry-tree',source=['T1:526-846','T2:582-882'],target='me2-w05-l-entry',status='native reconstruction from spoken game'),dict(id='hub-and-spoke',source=['Algorithmic Pricing.pdf:pp25-26'],target='me2-w05-l-realpage',status='native conceptual schematic; manager names illustrative')],'omitted_or_replaced':[dict(source='Lecture 5.pdf:pp27-28',asset='moon photograph',reason='decorative focal-signal illustration; exact allocation retained natively'),dict(source='Algorithmic Pricing.pdf:p4',asset='robot',reason='decorative; prediction-machine mathematics retained'),dict(source='Algorithmic Pricing.pdf:p5',asset='storefront screenshot',reason='book/title and useful prices transcribed natively; audit asset retained'),dict(source='Algorithmic Pricing.pdf:p9',asset='autonomous-driving article',reason='analogy retained natively; screenshot incidental'),dict(source='Algorithmic Pricing.pdf:pp10,16,17',asset='paper/report title screenshots',reason='native references and teaching claims retained; audit assets retained'),dict(source='Algorithmic Pricing.pdf:pp25-26',asset='hub/company graphic',reason='native hub schematic replaces screenshot; not a new empirical network claim'),dict(source='Algorithmic Pricing.pdf:p32',asset='litigation map',reason='useful axes/categories/caveats typeset natively; audit asset retained; not current verified legal status')],'mask_handling':'All 13 extracted audit assets combine original xref and original soft-mask xref then composite onto white; detailed hashes in artwork-ledger.json.'},indent=2))
review=json.loads((O/'review-queue.json').read_text());review['visual_review']='All source and both audit editions inspected at contact-sheet scale; key original artwork enlarged; final detailed pages clean6/19 and full10/18 examined. Repaired orphan question/heading, split hub caption and missing soft masks before final rebuild. Zero overfull/missing-character/reference warnings. This is not an all-pages full-resolution review.'
review['question_pair_locations']=rows
(O/'review-queue.json').write_text(json.dumps(review,indent=2))
# Supplement final dependency record without altering builder-produced hashes.
p=O/'dependency-ledger.json';deps=json.loads(p.read_text())
known={r['path'] for r in deps['inputs']}
extra=[O/'lecture-audit.tex',O/'lecture-audit_FULL.tex',O/'extract-artwork.py',O/'finalize-handoff.py',R/'preferences-snapshot.json',R/'authoring-contract/relevant-feedback.json',R/'source-manifest.json']
for f in extra:
 deps['inputs']=[r for r in deps['inputs'] if r['path']!=str(f)]
 deps['inputs'].append(dict(path=str(f),sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
p.write_text(json.dumps(deps,indent=2))
print('Handoff enriched:',len(rows),'question records;',len(cover),'native page mappings; 2 native diagrams; 6 original plots; 13 audit assets.')

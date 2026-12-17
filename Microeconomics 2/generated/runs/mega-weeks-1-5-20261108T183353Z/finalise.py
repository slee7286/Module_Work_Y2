from pathlib import Path
import json,re,hashlib,collections,unicodedata,subprocess,datetime
import pymupdf
from PIL import Image
R=Path(__file__).resolve().parent;M=R.parents[2]
def read(p):return json.loads(Path(p).read_text())
def dump(n,d):(R/n).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
C=read(M/'generated/week-1-to-5-campaign.json');W={int(k):Path(v['run']) for k,v in C['weeks'].items()}
L=read(R/'semantic-merge-ledger.json');V=read(R/'verification-report.json');body=(R/'body.tex').read_text()
# Explicitly enumerate every original native question-input occurrence; no inferred IDs.
occ=[];units=[]
canonical={q['id']:q for q in L['question_groups']}
for w,r in W.items():
 p=r/'tutorial/body.tex'
 if not p.exists():continue
 for i,line in enumerate(p.read_text().splitlines(),1):
  for ident in re.findall(r'\\input\{tutorial/question-([^}]+)\.tex\}',line):
   target='PS1-Q2' if ident=='PS1-Q2a' else ident
   q=r/f'tutorial/question-{ident}.tex'
   assert q.exists()
   occ.append({'week':w,'stable_original_id':ident,'native_body':str(p),'line':i,'original_fragment':str(q),'sha256':sha(q),'canonical_target':target,'disposition':'retained as separate tutorial extra' if target=='T1-EX1' else ('canonical complete question retained once; this occurrence folded into it; its full answer authority retained adjacently'),'answer_authority_retained':target=='T1-EX1' or any(a['week']==w for a in canonical[target]['answer_authorities'])})
for q in L['question_groups']:
 text=Path(q['canonical_question']).read_text()
 expected=q['units'];letters=[]
 for unit in expected:
  if unit!=q['id']:letters.append(unit[len(q['id']):])
 actual=re.findall(r'\\textbf\{\(([a-z])\)\}',text)
 # Existing native fragments also use plain (a), (b), etc.
 if not actual:actual=re.findall(r'(?:^|\n)\s*\(([a-z])\)',text)
 if not actual and letters:actual=re.findall(r'\\item\[\(([a-z])\)\]',text)
 units.append({'id':q['id'],'stable_units':expected,'expected_letters':letters,'native_letters':actual,'letter_completeness':not letters or actual==letters,'native_sha256_agrees':sha(q['canonical_question'])==q['canonical_sha256']})
# Native lecture question occurrences, including spoken prompts and worked practice headings.
lecture_prompts=[]
pat=re.compile(r'\\(?:paragraph|textbf|subsubsection)\{(?:[^{}]*(?:[Qq]uestion|[Pp]ractice|[Ss]cenario)[^{}]*)\}')
for w,r in W.items():
 p=r/'lecture/body.tex';text=p.read_text();lines=text.splitlines()
 for m in pat.finditer(text):
  line=text[:m.start()].count('\n')+1
  preceding=list(re.finditer(r'\\label\{([^}]+)\}',text[:m.start()]))
  anchor=preceding[-1][1] if preceding else None
  same_marker=m[0] in body
  lecture_prompts.append({'week':w,'path':str(p),'line':line,'original_heading':m[0],'nearest_stable_anchor':anchor,'source_excerpt':'\n'.join(lines[line-1:line+3]),'disposition':'native prompt retained in its topic' if same_marker else 'consolidated with same W4 entry/chain-store scenario and answer; W5 continuation explicitly retained','native_heading_retained':same_marker})
# Pixel identity of every reused PNG against the actual embedded PDF image streams.
pngs=[Path(x['path']) for x in read(R/'dependency-hashes.json') if Path(x['path']).suffix.lower()=='.png']
pixel=[]
def pixels(im):
 im=im.convert('RGB');return (im.size,hashlib.sha256(im.tobytes()).hexdigest())
for out in V['outputs']:
 d=pymupdf.open(out['pdf']);embedded=set();seen=set()
 for page in d:
  for info in page.get_images(full=True):
   xref=info[0]
   if xref in seen:continue
   seen.add(xref)
   try:
    pix=pymupdf.Pixmap(d,xref)
    if pix.colorspace and pix.colorspace.n!=3:pix=pymupdf.Pixmap(pymupdf.csRGB,pix)
    im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
    embedded.add(pixels(im))
   except Exception:pass
 checks=[]
 for p in pngs:
  with Image.open(p) as im:key=pixels(im)
  checks.append({'path':str(p),'pixel_size':list(key[0]),'pixel_sha256':key[1],'identical_embedded_pixels':key in embedded})
 pixel.append({'edition':out['edition'],'png_assets':len(checks),'checks':checks,'all_identical':all(x['identical_embedded_pixels'] for x in checks)})
# Enumerate original source-page locators, preserving every question occurrence from every ledger.
source_occ=[]
for x in L['original_question_occurrences']:
 rec=x['original_record'];locs=rec.get('question_source_locators',[])
 if 'source' in rec and 'source_pages' in rec:locs=locs+[{'path':rec['source'],'physical_pages':rec['source_pages']}]
 if not locs and rec.get('source_locators'):locs=rec['source_locators']
 source_occ.append({'week':x['week'],'original_id':x['id'],'canonical_target':x['canonical_target'],'source_locators':locs,'disposition':x['disposition']})
dump('question-occurrence-dispositions.json',{'native_tutorial_question_occurrences':occ,'lecture_prompt_occurrences':lecture_prompts,'all_original_pairing_and_lecture5_records':source_occ,'unit_checks':units,'counts':{'tutorial_native_occurrences':len(occ),'practice_native_occurrences':sum(x['stable_original_id'].startswith('PS') for x in occ),'unique_practice_groups':len(canonical),'unique_practice_units':sum(len(x['stable_units']) for x in units),'lecture_prompt_markers':len(lecture_prompts),'pairing_and_lecture5_ledger_records':len(source_occ)},'question_variants':'PS2 repeated Week3/Week4 original question fragments are byte-identical. Week2 PS1-Q2a is an explicitly partial occurrence of the full Week1 Q2; canonical Q2 includes all four subparts and the 200-rides calibration.'})
dump('embedded-artwork-pixel-checks.json',pixel)
# Toolchain and output hashes are recorded separately from immutable content dependencies.
paths=[Path('/home/siheon/.local/share/module-knowledge/tools/tectonic-0.17.0/tectonic')]
for out in V['outputs']:
 log=Path(out['pdf']).with_suffix('.log').read_text()
 paths += [Path(p) for p in re.findall(r'(/usr/share/fonts/[^\s\n]+\.(?:ttf|otf|pfb|t1))',log)]
# Explicitly record fonts selected by fontspec, even if the engine log abbreviates them.
paths += list(Path('/usr/share/fonts/truetype/liberation').glob('LiberationSerif-*.ttf'))
paths=list(dict.fromkeys(p for p in paths if p.exists()))
dump('toolchain-hashes.json',[{'path':str(p),'sha256':sha(p)} for p in paths])
assert all(x['answer_authority_retained'] for x in occ)
assert all(x['native_sha256_agrees'] and x['letter_completeness'] for x in units),units
assert all(x['all_identical'] for x in pixel),pixel
assert V['native_exact_preservation_passed']==38 and not V['fragment_failures']
assert all(not o['overflows'] and not o['missing_glyphs'] and not o['missing_reference_warnings'] for o in V['outputs'])
visual={'reviewer':'Hermes integration subagent; direct image inspection, not independent external reviewer','pdf_hashes':{o['edition']:o['sha256'] for o in V['outputs']},'contact_sheets':{'clean':[str(p) for p in sorted((R/'pdf-review/clean').glob('contact*.jpg'))],'full':[str(p) for p in sorted((R/'pdf-review/full').glob('contact*.jpg'))]},'reviewed_final_physical_pages':{'clean':[1,V['outputs'][0]['pages']],'full':[1,V['outputs'][1]['pages']]},'enlarged_key_pages_inspected':[{'edition':'clean','physical_page':53,'focus':'Complete PS1 Q4, original official £160 defect and separate nonofficial £180 correction'},{'edition':'full','physical_page':80,'focus':'PS2 DE Q2 Week3 independent answer and adjacent Week4 supplied authority; regression direction/assumptions'},{'edition':'clean','physical_page':112,'focus':'PS3 Q3 all subparts, independent label and exact best-response cases'},{'edition':'full','physical_page':123,'focus':'W5 reputation continuation and explicit nonassessed formal Note4 scope'}],'findings':['No clipped text, missing figures or glyph loss found in final contact-sheet and key-page review.','Side-by-side native figure pairs repaired by removing paragraph-creating transclusion sentinels.','Complete native questions and their headings kept as one layout unit.','No duplicate top-level Lecture 5 headings: repeated content is organised by topic, with a separately labelled supplementary deck.','Sparse continuation pages remain where original complete questions, figure units, protected headings or fresh topic starts require them; no source content was deleted to force compact pagination.'],'human_review':'Parent reviews final evidence; this is an integration/fidelity/layout verification, not a fresh independent re-solution of all course mathematics.'}
dump('pdf-review/visual-review.json',visual)
V.update({'status':'built and verified; ready for parent review','visual_review':'pdf-review/visual-review.json','question_occurrence_audit':'question-occurrence-dispositions.json','artwork_pixel_identity':'embedded-artwork-pixel-checks.json','source_manifest_entries':len(read(R/'source-agreement.json')),'png_asset_count':len(pngs),'original_native_tutorial_question_occurrences':len(occ),'all_subpart_checks_pass':all(x['letter_completeness'] for x in units),'scope':'Writes confined to this fresh mega run. Prior runs, sources, campaign, preferences and repository remain read-only. No teaching code or external model endpoint executed.'})
dump('verification-report.json',V)
dump('artifact-hashes.json',[{'path':str(p),'sha256':sha(p)} for p in sorted(R.glob('*.tex'))]+[{'path':o['pdf'],'sha256':sha(o['pdf'])} for o in V['outputs']]+[{'path':str(R/n),'sha256':sha(R/n)} for n in ['integrate.py','verify.py','finalise.py','body.tex']])
dump('generation-report.json',{'module':'Microeconomics 2','run':str(R),'status':V['status'],'outputs':V['outputs'],'verification_report':str(R/'verification-report.json'),'semantic_merge_ledger':str(R/'semantic-merge-ledger.json'),'physical_page_mapping':str(R/'physical-page-map.json'),'source_runs':{str(w):str(r) for w,r in W.items()},'content_method':'reuse reviewed native bodies/assets; deterministic fragment integration and small semantic bridges, not wholesale prose regeneration','answer_block_count_definition':'24 complete question-by-source-week answer blocks; internal official/tutorial/independent authorities remain distinct','question_counts':{'groups':14,'units':51,'source_week_answer_blocks':24,'tutorial_native_occurrences':25},'unresolved_source_gaps':['No Tutorial 5 or its official answers supplied','No official PS3 solution set supplied','No standalone PS2 official sheet; GT Q2/Q3 independent-only','Teaching dates provisional from event folders','Referenced external textbook sections/full readings not supplied','Historical exact legal/case details not independently verified'],'review_notes':['Sparse continuation pages intentionally retained when complete questions/figure units/topic starts need protection','Mathematical work reused with immutable hashes, not freshly re-solved wholesale'],'reproducibility':str(R/'REBUILD.md'),'writes_confined_to_fresh_run':True})
print(json.dumps({'status':V['status'],'pages':{o['edition']:o['pages'] for o in V['outputs']},'unit_checks':sum(len(x['stable_units']) for x in units),'native_question_occurrences':len(occ),'lecture_prompt_markers':len(lecture_prompts),'png_assets':len(pngs),'pixel_identity':all(x['all_identical'] for x in pixel)},indent=2))

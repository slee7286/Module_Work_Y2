from pathlib import Path
import json,hashlib,pymupdf
O=Path(__file__).resolve().parent;R=O.parent
ledger=json.loads((O/'practice-pairing.json').read_text())
coverage=json.loads((O/'coverage.json').read_text())
review=json.loads((O/'review-gaps.json').read_text())
coverage['obligation_count']=sum(len(v) for v in coverage['obligations'].values())
coverage['source_sha256']={f:hashlib.sha256((R/'snapshot/source/tutorials/2026-10-29_04'/f).read_bytes()).hexdigest() for f in ['ps3.pdf','PS3_sol.pdf','tutorial_w_c_26_10_26_-_ml.pdf']}
coverage['manual_inspection']={'source_pages':29,'scope':'All extracted source pages read; all source renders viewed in contact sheets; all ten raster classroom pages viewed individually; all three genuine source plots viewed individually and checked numerically.','native_reconstruction':'prose, mathematics, tables, options and code; only genuine plots retained as cropped images'}
(O/'coverage.json').write_text(json.dumps(coverage,ensure_ascii=False,indent=2))
anchorids=[['PS3-1'],['PS3-2'],['PS3-3','PS3-4','PS3-5','PS3-6'],['PS3-4'],['PS3-4','PS3-5'],['PS3-4'],['PS3-5'],['PS3-6'],[f'POLL-{i}' for i in range(1,11)]]
for row,anchors in zip(review['review_items'],anchorids):row['note_anchors']=anchors;row.pop('note_anchor',None)
review['local_render_review']={'full':'All 29-page local full edition reviewed as layout contact sheets; question6/answer transition rechecked at larger resolution after keep-together fix.','clean':'Representative mathematics/table and final classroom page visually inspected; all 28 pages receive automated text/code checks, not an all-page detailed visual review.','final_integrated_review':'Parent must recompile and inspect final clean/full tutorial and combined PDFs; local wrapper pages are not final physical-page references.'}
review['compiler_notes']=['Both local editions build successfully under pinned Tectonic 0.17.0.','Zero overfull boxes and zero missing-character warnings.','Two underfull paragraph warnings are harmless loose spacing.','Cached lineno.sty emits an invalid-UTF8 warning; no replacement characters occur in either produced PDF.']
(O/'review-gaps.json').write_text(json.dumps(review,ensure_ascii=False,indent=2))
manifest={}
for f in ['body.tex','author.py','source-code.json','independent-checks.py','run-experiments.py','independent-results.json','verify-tutorial.py','verification-results.json','coverage.json','practice-pairing.json','review-gaps.json']:
    manifest[f]=hashlib.sha256((O/f).read_bytes()).hexdigest()
(O/'artifact-hashes.json').write_text(json.dumps(manifest,indent=2))
print('Final audit: source pages',len(coverage['pages']),'pairs',ledger['pair_count'],'PS3 obligations',coverage['obligation_count'])

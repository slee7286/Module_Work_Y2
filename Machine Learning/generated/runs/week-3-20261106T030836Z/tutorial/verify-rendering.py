#!/usr/bin/env python3
"""Checks local PDFs; does not stand in for the parent's final integration review."""
from pathlib import Path
import re,json,hashlib
import pymupdf as fitz
O=Path(__file__).resolve().parent
B=O.parent
checks=[]
def test(name,value,detail=None):
    checks.append({'name':name,'passed':bool(value),'detail':detail})
    assert value,name
def compact(s):return re.sub(r'\s+','',s)
provided=(B/'snapshot/source/tutorials/2026-10-22_03/ps2_p4_sol.py').read_text()
result={}
for edition in ['full','clean']:
    f=O/f'validation-{edition}.pdf'
    d=fitz.open(f);text='\n'.join(p.get_text() for p in d)
    (O/f'validation-{edition}.txt').write_text(text)
    test(edition+'_nonempty_selectable',len(text)>25000)
    test(edition+'_14_nonofficial_labels',text.count('Worked practice answer')==14)
    test(edition+'_no_replacement_character','\ufffd' not in text)
    test(edition+'_unicode_pdf_quotes_retained','”' in text)
    test(edition+'_source_visibility',('Source: source/tutorials/' in text)==(edition=='full'))
    test(edition+'_provisional_date','22 October 2026 (provisional)' in text)
    test(edition+'_necessary_band_limitation','notjustifiedMSEintervals' in compact(text))
    test(edition+'_code_only_context','plotting-code continuation' in text)
    test(edition+'_literal_poll10_expression','np.sum(estimates[:,0]-Mu[m]**2,axis=1)' in compact(text))
    # Reconstitute printable code characters from wrapped selectable text.
    start=text.index('44-line Python file follows')
    start=text.index('import numpy as np',start)
    end=text.index('Supplied PDF code rendering',start)
    code=text[start:end]
    if edition=='full':code=code.split('Source: source/tutorials/')[0]
    code='\n'.join(x for x in code.splitlines() if not re.fullmatch(r'\s*\d+\s*',x))
    code=code.replace(',→','')
    test(edition+'_provided_code_printable_sequence',compact(code)==compact(provided))
    test(edition+'_no_full_page_raster',all(im[2]<1000 and im[3]<1000 for page in d for im in page.get_images()),'Only cropped source plot PNGs; authored plots are native vector PDF artwork.')
    log=(O/f'validation-{edition}.log').read_text(errors='replace')
    test(edition+'_zero_overfull_hboxes','Overfull \\hbox' not in log)
    test(edition+'_zero_missing_glyph_warnings','Missing character:' not in log)
    # Auxiliary label pages map directly to physical pages in these wrappers.
    aux=(O/f'validation-{edition}.aux').read_text()
    labels={m.group(1):int(m.group(2)) for m in re.finditer(r'\\newlabel\{((?:q:|a:|poll-context:)[^}]+)\}\{\{[^}]*\}\{(\d+)\}',aux)}
    test(edition+'_all_37_native_targets',len(labels)==37,labels)
    result[edition]={'physical_pages':len(d),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'label_physical_pages':labels,'upstream_warning':'lineno.sty invalid UTF-8 byte warning; no U+FFFD in PDF text','pdf_warning':'Independent vector figures are PDF 1.7; Tectonic output is PDF 1.5. Inclusion succeeded.'}
    d.close()
(O/'render-verification.json').write_text(json.dumps({'body_sha256':hashlib.sha256((O/'body.tex').read_bytes()).hexdigest(),'passed':all(x['passed'] for x in checks),'checks_count':len(checks),'checks':checks,'local_validation_pdfs':result,'visual_review':'All pages of both local editions reviewed at contact-sheet scale; enlarged original source panels and selectable wrapped-code preservation independently checked. Parent must review all six final integrated PDFs.'},ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'passed':True,'checks':len(checks),'pages':{k:v['physical_pages'] for k,v in result.items()}},indent=2))

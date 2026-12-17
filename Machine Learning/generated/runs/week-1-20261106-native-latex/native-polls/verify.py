#!/usr/bin/env python3
"""Compile and audit the native polls; never executes source teaching code.
Usage: /home/siheon/projects/module-knowledge/.venv/bin/python native-polls/verify.py
Runs from any directory. Writes only within native-polls/.
"""
from pathlib import Path
from collections import Counter
import hashlib,json,os,re,subprocess,sys,unicodedata
import pymupdf as fitz
from PIL import Image
ROOT=Path(__file__).resolve().parent
RUN=ROOT.parent

def norm(s):
    s=unicodedata.normalize('NFKC',s).replace('\u200b','').replace('∣','|').replace('−','-').replace('’',"'").replace('‘',"'")
    return re.sub(r'\s+','',s)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def visible_source(page):
    """Independently read source spans, excluding its 1.2pt duplicate result table."""
    prompt=[];options=[[] for _ in range(4)]
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            if l['bbox'][0]>500 and l['bbox'][1]<250:
                prompt.append((round(l['bbox'][1],1),l['bbox'][0],''.join(s['text'] for s in l['spans'])))
            lineopts={}
            for s in l['spans']:
                x,y,_,_=s['bbox'];text=s['text']
                if x>500 and y>645 and s['size']>5 and text.strip():
                    # Fixed column regions, not nearest-neighbour or PDF line merging.
                    col=0 if x<740 else 1 if x<950 else 2 if x<1170 else 3
                    lineopts.setdefault(col,[]).append(text)
            for col,parts in lineopts.items():options[col].append(''.join(parts))
    return '\n'.join(t for y,x,t in sorted(prompt)),['\n'.join(x) for x in options if x]

def main():
    checks=[]
    def check(name,ok,detail=None):checks.append({'check':name,'passed':bool(ok),'detail':detail})
    coverage=json.loads((ROOT/'coverage.json').read_text());ledger=coverage['pages']
    source=RUN/'snapshot'/coverage['source'];doc=fitz.open(source)
    body=(ROOT/'body.tex').read_text()
    check('source_hash',sha(source)==coverage['source_sha256'])
    check('all_43_native_blocks',len(doc)==len(ledger)==43 and [r['source_page'] for r in ledger]==list(range(1,44)) and all(r['native'] for r in ledger))
    check('43_exact_paragraph_headers',re.findall(r'\\paragraph\{Tutorial 1 poll, original PDF page (\d+)\.\}',body)==[str(n) for n in range(1,44)])
    check('42_clearpage_separators',body.count('\\clearpage')==42)
    expectedcite='\\sourcecite{\\detokenize{'+coverage['source']+'}}{physical PDF p.'
    check('43_exact_source_citations',all(expectedcite+str(n)+'}' in body for n in range(1,44)) and body.count('\\sourcecite')==43)
    graphics=re.findall(r'\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}',body)
    check('only_plot_artwork_graphics',graphics==['native-polls/assets/scatter-pair.png']*2)
    pagechecks=[]
    for r,p in zip(ledger,doc):
        prompt,opts=visible_source(p)
        pagechecks.append({'source_page':r['source_page'],'prompt_equal_to_source_text':norm(prompt)==norm(r['prompt']),'options_equal_to_source_text':list(map(norm,opts))==list(map(norm,r['options'])),'original_render_exists_and_hash_matches':sha(ROOT/r['source_render'])==r['source_render_sha256'],'raster_code_review':r['code']['verification'] if r['code'] else 'No raster code on this source page.'})
    check('source_prompt_and_option_comparison_all_43',all(r['prompt_equal_to_source_text'] and r['options_equal_to_source_text'] for r in pagechecks))
    check('all43_original_render_hashes',all(r['original_render_exists_and_hash_matches'] for r in pagechecks))
    trans=json.loads((ROOT/'code-transcriptions.json').read_text())
    codeblocks=re.findall(r'\\begin\{verbatim\}\n(.*?)\n\\end\{verbatim\}',body,re.S)
    codes=[r['code']['text'] for r in ledger if r['code']]
    check('all_native_verbatim_code_blocks_exact',codeblocks==codes,{'native_code_pages':len(codes),'code_executed':False,'comparison':'exact equality with visually transcribed source code ledger'})
    check('manual_code_transcriptions_cover_pages',all(any(c['code']==r['code']['text'] for c in trans.values()) for r in ledger if r['code']))
    check('source_faults_not_silently_repaired',ledger[12]['options'][0]==ledger[12]['options'][1] and 'he list' in ledger[15]['prompt'] and 'consqeuence' in ledger[20]['prompt'] and ledger[24]['options'][1].endswith('perfor') and '1000×21000×2' in ledger[26]['options'][1] and 'X1X1' in ledger[31]['options'][0] and ledger[41]['prompt'].endswith('corre'))
    check('blank_response_pages_not_fabricated',all(not ledger[p-1]['options'] for p in [18,20,26]) and not ledger[25]['scores'])
    check('scores_zero_not_key',all(all(v==0 for v in r['scores']) and r['score_interpretation']=='raw response scores, not an answer key' for r in ledger) and 'not an answer key' in body)
    for r in ledger:
        for fig in r['figures']:
            out=RUN/fig['path'];original=ROOT/fig['embedded_source_image']
            original_im=Image.open(original);crop=original_im.crop(tuple(fig['crop_pixels']));actual=Image.open(out)
            check(f'page{r["source_page"]}_plot_only_crop_hash_and_pixels',sha(out)==fig['sha256'] and sha(original)==fig['embedded_source_image_sha256'] and crop.size==actual.size and crop.tobytes()==actual.tobytes())
    tectonic=os.environ.get('TECTONIC','/home/siheon/.local/share/module-knowledge/tools/tectonic-0.17.0/tectonic')
    result=subprocess.run([tectonic,'-X','compile','-','--outdir',str(ROOT),'--keep-logs'],input=(ROOT/'verify-document.tex').read_text(),text=True,capture_output=True,cwd=RUN)
    (ROOT/'verification-build-output.txt').write_text(result.stdout+'\n'+result.stderr)
    check('actual_latex_compilation',result.returncode==0,{'exit_code':result.returncode})
    check('no_overfull_or_missing_glyph_warnings',not re.search(r'Overfull|Missing character',result.stdout+result.stderr))
    pdf=ROOT/'verification.pdf'
    if result.returncode==0:
        (ROOT/'texput.pdf').replace(pdf)
        rendered=fitz.open(pdf)
        check('compiled_43_physical_pages',len(rendered)==43,{'physical_pages':len(rendered)})
        compiledchecks=[]
        for r,p in zip(ledger,rendered):
            text=norm(p.get_text());code=r['code']
            compiledchecks.append({'source_page':r['source_page'],'heading_present':norm(f'Tutorial 1 poll, original PDF page {r["source_page"]}.') in text,'question_selectable':norm(r['prompt']) in text,'all_options_selectable':all(norm(o) in text for o in r['options']),'code_selectable':not code or norm(code['text']) in text,'only_allowed_plot_image':len(p.get_images())==(1 if r['source_page'] in [31,32] else 0),'no_text_outside_page':all(w[0]>=0 and w[1]>=0 and w[2]<=p.rect.width and w[3]<=p.rect.height for w in p.get_text('words'))})
        check('all_compiled_native_text_and_code_selectable',all(all(v for k,v in x.items() if k!='source_page') for x in compiledchecks))
        # Source line ranges remain in the ledger; gutters are not teaching code.
        for n in [1,5,13,14,15,21,25,27,31,34,35,42,43]:rendered[n-1].get_pixmap(matrix=fitz.Matrix(1.3,1.3)).save(ROOT/'renders'/f'native-{n:02d}.png')
    else:compiledchecks=[]
    report={'status':'passed' if all(x['passed'] for x in checks) else 'failed','all_native_pages':len(ledger),'expected_pages':43,'source':coverage['source'],'source_sha256':coverage['source_sha256'],'body_sha256':sha(ROOT/'body.tex'),'verification_pdf':str(pdf),'verification_pdf_sha256':sha(pdf) if pdf.exists() else None,'checks':checks,'source_comparison_by_page':pagechecks,'compiled_comparison_by_page':compiledchecks,'ocr_used':False,'raster_transcription_method':'Visual reading of all 43 original renders and enlarged unique context images; manual source-code transcription. OCR was not used.','visual_original_pages_reviewed':list(range(1,44)),'final_edition_build_owned_by':'parent agent','no_original_tex_claim':True}
    (ROOT/'verification-results.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({'status':report['status'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'native_pages':len(ledger),'pdf':str(pdf),'compiled_comparison_failures':[r for r in compiledchecks if not all(v for k,v in r.items() if k!='source_page')],'source_comparison_failures':[r for r in pagechecks if not r['prompt_equal_to_source_text'] or not r['options_equal_to_source_text']]},indent=2))
    return 0 if report['status']=='passed' else 1
if __name__=='__main__':sys.exit(main())

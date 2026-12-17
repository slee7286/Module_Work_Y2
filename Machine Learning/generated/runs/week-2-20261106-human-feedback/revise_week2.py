"""Patch Week 2 lecture prose; retain tutorial content and repair Unicode rendering."""
from pathlib import Path
import hashlib
import importlib.util
import json
import re
import subprocess
import pymupdf
from module_knowledge.latex import render_latex, combine_latex_notes
from module_knowledge.preferences import preference_context

ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'week-2-20261106'
PROJECT=Path('/home/siheon/projects/module-knowledge')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save(path,data):path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')


def main():
    baseline=json.loads((OLD/'generation-report.json').read_text())
    for item in baseline['sources']:
        assert sha(ROOT/'snapshot'/item['path'])==item['sha256']
        assert sha(ROOT.parents[2]/item['path'])==item['sha256']
    assert sha(ROOT/'tutorial/body.tex')==sha(OLD/'tutorial/body.tex')
    assert sha(ROOT/'tutorial/verifier.py')==sha(OLD/'tutorial/verifier.py')
    spec=importlib.util.spec_from_file_location('original_week2_builder',OLD/'build_week2.py')
    builder=importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)
    builder.RUN=ROOT
    builder.SNAPSHOT=ROOT/'snapshot'
    appendix,pages,assets=builder.original_appendix('lecture',baseline['sources'])
    body=(ROOT/'lecture/body.tex').read_text()
    body=re.sub(r'\\\((.*?)\\\)',lambda m:r'\('+m[1].replace(',',r',\allowbreak ')+r'\)',body,flags=re.S)
    (ROOT/'lecture/assembled-body.tex').write_text(body+'\n'+appendix)
    preferences={stage:preference_context(stage,module='Machine Learning') for stage in ('draft','outline','review')}
    save(ROOT/'preferences-snapshot.json',preferences)
    manifest=json.loads((OLD/'lecture/manifest.json').read_text())
    manifest['processing'].update({'mode':'Incremental feedback patches; original extraction and unaffected sections reused',
                                   'preferences':preferences,'preferences_sha256':sha(ROOT/'preferences-snapshot.json'),
                                   'builder_sha256':sha(__file__),'baseline_run':str(OLD)})
    manifest['original_page_assets']=pages
    save(ROOT/'lecture/manifest.json',manifest)
    compiled=[]
    for edition in ('full','clean'):
        suffix='_FULL' if edition=='full' else ''
        lecture=ROOT/'lecture'/f'Machine_Learning_Week_2_Lecture{suffix}.tex'
        tutorial=ROOT/'tutorial'/f'Machine_Learning_Week_2_Tutorial{suffix}.tex'
        assert sha(ROOT/'tutorial/assembled-body.tex')==sha(OLD/'tutorial/assembled-body.tex')
        tutorial_manifest=json.loads((OLD/'tutorial/manifest.json').read_text())
        tutorial_manifest['processing']['rendering_repair']='Unicode fonts restore curly apostrophes; body and source assets unchanged'
        save(ROOT/'tutorial/manifest.json',tutorial_manifest)
        render_latex(tutorial_manifest,tutorial,source_root=ROOT/'tutorial',evidence_root=ROOT/'snapshot',include_sources=edition=='full')
        render_latex(manifest,lecture,source_root=ROOT/'lecture',evidence_root=ROOT/'snapshot',include_sources=edition=='full')
        master=ROOT/f'Machine_Learning_Week_2{suffix}.tex'
        combine_latex_notes([lecture,tutorial],master,module='Machine Learning',academic_year='2026--27',include_sources=edition=='full')
        for tex in (lecture,tutorial,master):
            content=tex.read_text().replace(
                r'\newcommand{\sourcecite}[2]{{\footnotesize\textcolor{gray}{[#1, #2]}}}',
                r'\newcommand{\sourcecite}[2]{{\par\noindent\footnotesize\textcolor{gray}{[\expandafter\nolinkurl\expandafter{#1}, #2]}\par}}')
            tex.write_text(content)
            result=subprocess.run(['sh',str(PROJECT/'scripts/build-pdf.sh'),str(tex)],capture_output=True,text=True,timeout=240)
            tex.with_suffix('.build-output.txt').write_text(result.stdout+'\n'+result.stderr)
            assert result.returncode==0,tex
            log=tex.with_suffix('.log').read_text(errors='replace')
            with pymupdf.open(tex.with_suffix('.pdf')) as doc:
                compiled.append({'pdf':str(tex.with_suffix('.pdf')),'pages':len(doc),'edition':edition,
                                 'overfull_boxes':log.count('Overfull'),'status':'compiled','reused':False})
    assert len(compiled)==6
    def sections(path):
        chunks=re.split(r'(?=\\subsection\{)',path.read_text())
        return {re.match(r'\\subsection\{([^}]+)\}',s)[1]:s for s in chunks if s.startswith(r'\subsection{')}
    before,after=sections(OLD/'lecture/body.tex'),sections(ROOT/'lecture/body.tex')
    reused_sections=[title for title,s in after.items() if before.get(title)==s]
    revised_sections=[title for title in after if title not in reused_sections]
    report={**baseline,'output_root':str(ROOT),'compiled':compiled,'status':'compiled-feedback-revision-pending-verification',
            'baseline_run':str(OLD),'recompiled_pdf_count':6,'reused_pdf_count':0,'tutorial_content_reused':True,'tutorial_rendering_repaired':True,'reuse_exception':'Existing tutorial fonts dropped three literal curly apostrophes; all dependent PDFs required font-only recompilation','reused_lecture_sections':reused_sections,
            'revised_lecture_sections':revised_sections,'tutorial_body_unchanged':True,'transcript_extraction_reused':True,
            'content_workflow':'Targeted patches, not full-document re-generation','agent_token_usage':'Not instrumented; no savings percentage claimed'}
    save(ROOT/'generation-report.json',report)
    save(ROOT/'revision-build.json',report)
    print(json.dumps({'recompiled_pdfs':6,'reused_pdfs':0,'unchanged_lecture_sections':len(reused_sections),
                      'updated_lecture_sections':len(revised_sections),'artifacts':[{k:v for k,v in x.items() if k in ('pdf','pages','reused','overfull_boxes')} for x in compiled]},indent=2))


if __name__=='__main__':main()

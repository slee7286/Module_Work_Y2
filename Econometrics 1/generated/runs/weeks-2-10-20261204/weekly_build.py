"""Private manifest and native LaTeX builder for the authorised weekly notes."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import unicodedata
from pathlib import Path

RUN = Path(__file__).resolve().parent
ROOT = RUN.parents[2]
REPO = ROOT.parent.parent / 'module-knowledge'
TEMPLATE = REPO / 'src/module_knowledge/templates/module-notes.tex'
SRC = ROOT / 'source'
LECTURE = ['Ordinary Least Squares I', 'Ordinary Least Squares II', 'Randomised Controlled Trials', 'Instrumental Variables', 'Panel Data', 'Difference-in-Differences and Event Studies', 'Introduction to Maximum Likelihood', 'Binary Outcomes', 'Multinomial Outcomes']
DATES = ['13 October', '20 October', '27 October', '3 November', '10 November', '17 November', '24 November', '1 December', '4 December']
CLASS_DATES = ['15 October', '22 October', '29 October', '5 November', '12 November', '19 November', '26 November', '3 December']
CLASS = LECTURE[:7] + ['Binary Choice']
QUESTION_PAGES = [(5,7),(8,11),(12,14),(15,18),(19,23),(24,24),(25,27),(28,30)]
EXTRA = r'''
\usepackage{needspace,fancyvrb,multicol}
\setlength{\parindent}{0pt}
\setlength{\parskip}{4pt plus 1pt}
\fvset{fontsize=\small}
\hypersetup{hypertexnames=false}
'''


def digest(f):
    with f.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def dump(f, obj):
    temp = f.with_suffix(f.suffix + '.tmp')
    temp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')
    temp.replace(f)


def record(f, base):
    return {'path': f.relative_to(base).as_posix(), 'sha256': digest(f), 'bytes': f.stat().st_size}


def freeze(n, work):
    lecture = next((SRC / 'lectures').glob(f'*_{n:02}'))
    troot = SRC / 'tutorials'
    folders = list(troot.glob(f'*_{n:02}'))
    folder = folders[0] if folders else None
    files = {'slides': next(lecture.glob('*.pdf'))}
    files.update({f'caption{i}': f for i, f in enumerate(sorted(lecture.glob('*.txt')), 1)})
    secondary = [record(f, ROOT) for f in sorted(lecture.glob('Audio_overview*'))]
    missing = []
    if n <= 9:
        files['questions'] = troot/'Econometrics 1 Tutorial Questions.pdf'
        for role, pattern in [('solutions','*.pdf'),('code','*.R')]:
            hits = list(folder.glob(pattern)) if folder else []
            if hits:
                assert len(hits) == 1, hits
                files[role] = hits[0]
            else:
                missing.append(f'No separate Class {n} {role} file is staged.')
        dataset = {2:'PakistanMicrofinance.RData',3:'PakistanMicrofinance.RData',5:'HajjLottery.RData'}.get(n)
        if dataset:
            files['data'] = troot/dataset
        if n == 6:
            missing.append('FirmBonusPanel.RData is not staged; data-dependent computations cannot be reproduced from it.')
    else:
        missing.append('No Class 10 questions or solution materials are staged; the term handout ends at Class 9.')
    if n == 10:
        missing.append('Only one Lecture 10 caption stream is staged.')
    inputs = {}
    for key, f in files.items():
        rec = record(f, ROOT)
        rec['snapshot'] = (Path('snapshot')/key/f.name).as_posix()
        local = work/rec['snapshot']
        local.parent.mkdir(parents=True, exist_ok=True)
        if not local.exists():
            shutil.copyfile(f, local)
        assert digest(local) == rec['sha256'], (n, key)
        inputs[key] = rec
        if key == 'code':
            staged = work / f.name
            if not staged.exists():
                shutil.copyfile(f, staged)
            assert digest(staged) == rec['sha256'], (n, key, 'staged file')
    info = {'module':'Econometrics 1','week':n,'lecture_date':DATES[n-2]+' 2026','lecture_title':LECTURE[n-2],
            'class_handout_date':CLASS_DATES[n-2]+' 2026' if n <= 9 else None,'class_title':CLASS[n-2] if n <= 9 else None,
            'class_folder_date':folder.name.split('_')[0] if folder else None,
            'class_question_physical_pages':QUESTION_PAGES[n-2] if n <= 9 else None,
            'provided_inputs':inputs,'staged_gaps':missing,'secondary_audio_not_used_as_primary_evidence':secondary,
            'preferences':record(RUN/'preferences-snapshot.json',RUN)}
    dump(work/'source-manifest.json',info)
    return info


def squash(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', s))


def build(n, work, info, *, lecture_only=False):
    title = f'Econometrics 1: Week {n}'
    parts = ['lecture'] + (['tutorial'] if n <= 9 and not lecture_only else [])
    headings = {'lecture':f"Lecture {n}: {info['lecture_title']} ({info['lecture_date']})",
                'tutorial':f"Class {n}: {info['class_title']} ({info['class_handout_date']}, handout date)"}
    bodies = {p:(work/f'{p}.tex').read_text() for p in parts}
    if 'tutorial' in bodies:
        folder = info['class_folder_date']
        if folder:
            bodies['tutorial'] = r'\sourceinfo{The handout gives the date in the heading. The staged class folder is labelled ' + folder + '. Actual meeting date not independently confirmed.}\n'.replace(r'\n','\n') + bodies['tutorial']
    template = TEMPLATE.read_text().replace(r'\begin{document}', EXTRA+'\n'+r'\begin{document}',1)
    stem = f'Econometrics_1_Week_{n}'
    if len(parts)>1:
        documents = [(stem,parts)] + [(stem+'_'+p.title(),[p]) for p in parts]
    else:
        documents = [(stem + ('_Lecture' if n <= 9 else ''),parts)]
    output = []
    for name, components in documents:
        body = '\n\\clearpage\n'.join(r'\section{'+headings[p]+'}\n'+bodies[p] for p in components)
        refs = sorted(set(re.findall(r'\\sourcecite\{([^{}]+)\}',body)))
        assert refs and set(refs) <= set(info['provided_inputs']), (n,refs)
        for full in (False,True):
            basename = name + ('_FULL' if full else '')
            tex = work/(basename+'.tex')
            docbody = body
            doc = template
            if full:
                docbody += '\n'+r'\clearpage\section*{Source key and review notes}\addcontentsline{toc}{section}{Source key and review notes}\begin{description}'+'\n'
                docbody += '\n'.join(rf'\item[{key}] \path{{{Path(info["provided_inputs"][key]["path"]).name}}}' for key in refs)
                docbody += '\n'+r'\end{description}'+'\n'
                for gap in info['staged_gaps']:
                    if 'tutorial' in components or n == 10:
                        docbody += r'\par '+gap+'\n'
                if n == 4 and 'tutorial' in components:
                    docbody += r'\par Class 4 is dated 29 October in the question handout, 30 October on the supplied solutions, and 6 November in the staging folder. The actual meeting date was not independently verified.'+'\n'
            else:
                doc = doc.replace(r'\begin{document}',r'\renewcommand{\sourceinfo}[1]{}\renewcommand{\sourcecite}[2]{}\renewcommand{\reviewflag}[1]{}'+'\n'+r'\begin{document}',1)
            for token, value in {'TITLE':title + (' --- '+components[0].title() if len(components)==1 and len(parts)>1 else ''), 'MODULE':'Econometrics 1','DATE':'Autumn term 2026','EDITION':'Source and review edition' if full else 'Study edition','BODY':docbody}.items():
                doc = doc.replace(f'%%{token}%%',value)
            tex.write_text(doc)
            with (work/(basename+'.build.txt')).open('w') as log:
                subprocess.run(['sh',str(REPO/'scripts/build-pdf.sh'),str(tex)],cwd=work,stdout=log,stderr=subprocess.STDOUT,check=True)
            pdf = tex.with_suffix('.pdf')
            text = subprocess.check_output(['pdftotext','-layout',pdf,'-'],text=True).split('\f')[:-1]
            assert len(text)>2 and 'Contents' in text[1] and all(x.strip() for x in text), basename
            content = '\n'.join(text[2:])
            assert ('Source key and review notes' in content) == full
            assert bool(re.search(r'\[(slides|caption\d|questions|solutions),',content)) == full, basename
            for p in components:
                assert headings[p].split(' (')[0] in re.sub(r'\s+',' ',content), (basename,p)
            if not full:
                assert not re.search(r'\[REVIEW:|No separate Class|source/lectures|source/tutorials',content), basename
            audit = {'pdf':record(pdf,work),'tex':record(tex,work),'pages':len(text),'full':full,'components':components,
                     'body': [record(work/f'{c}.tex',work) for c in components], 'source_ids':refs}
            assets = {m.group(1) for m in re.finditer(r'\\(?:includegraphics|VerbatimInput|input)(?:\[[^\]]*\])?\{([^{}]+)\}',body)}
            audit['direct_asset_paths'] = [record(work/a,work) for a in sorted(assets) if (work/a).is_file()]
            audit['compiler_diagnostics'] = [l for l in tex.with_suffix('.log').read_text(errors='replace').splitlines() if re.search(r'Overfull \\[hv]box|Missing character|undefined references',l,re.I)]
            if 'tutorial' in components:
                tutorial_text = '\n'.join(text[next(i for i,page in enumerate(text[2:],2) if re.search(rf'Class {n}:',page)):])
                markers = list(re.finditer(r'(?m)^\s*Question\.',tutorial_text))
                replies = list(re.finditer(r'(?i)\bSupplied\s+class\s+solution\.',tutorial_text))
                audit['question_markers'] = len(markers)
                audit['supplied_answer_markers'] = len(replies)
                audit['paired_in_order'] = (len(markers)==len(replies)>0 and all(q.start()<a.start() and (i==len(markers)-1 or a.start()<markers[i+1].start()) for i,(q,a) in enumerate(zip(markers,replies))))
                if 'code' in info['provided_inputs']:
                    source = (work/info['provided_inputs']['code']['snapshot']).read_text()
                    code_pages = [re.sub(r'(?m)^\s*Econometrics 1[ \t]+Study notes[ \t]*$', '', p) for p in text[2:]]
                    without_furniture = '\n'.join(re.sub(r'\n[ \t]*\d+[ \t]*\s*$', '', p) for p in code_pages)
                    audit['complete_script_printable_sequence_found'] = squash(source) in squash(without_furniture)
            dump(pdf.with_suffix('.evidence.json'), audit | {'manifest':record(work/'source-manifest.json',work),'renderer':record(Path(__file__),RUN),'template_sha256':digest(TEMPLATE)})
            output.append(audit)
    result = {'week':n,'status':'compiled; inspect diagnostics and rendered layout before handoff','outputs':output,'gaps':info['staged_gaps']}
    dump(work/('lecture-build-report.json' if lecture_only and n <= 9 else 'generation-report.json'),result)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('weeks',nargs='*',type=int,choices=range(2,11))
    parser.add_argument('--freeze-only',action='store_true')
    parser.add_argument('--lecture-only',action='store_true')
    args = parser.parse_args()
    errors = []
    for n in args.weeks or range(2,11):
        work = RUN/f'week-{n:02}'
        try:
            info = freeze(n,work)
            if not args.freeze_only:
                result = build(n,work,info,lecture_only=args.lecture_only)
                print(n,len(result['outputs']),[(a['pdf']['path'],a['pages'],len(a['compiler_diagnostics'])) for a in result['outputs']],flush=True)
            else:
                print(n,list(info['provided_inputs']),info['staged_gaps'],flush=True)
        except (AssertionError,OSError,subprocess.CalledProcessError) as exc:
            errors.append(n)
            print(f'Week {n}: {type(exc).__name__}: {exc}',flush=True)
    if errors:
        raise SystemExit(f'Weeks with errors: {errors}')


if __name__ == '__main__':
    main()

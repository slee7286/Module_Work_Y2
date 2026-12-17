"""Freeze authorised inputs and build the six Week 1 PDFs with the shared template."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

RUN = Path(__file__).resolve().parent
ROOT = RUN.parents[2]
REPO = Path.home() / 'projects/module-knowledge'
TEMPLATE = REPO / 'src/module_knowledge/templates/module-notes.tex'
LECTURE = ROOT / 'source/lectures/2026-10-06_01'
TUTORIAL = ROOT / 'source/tutorials'
CLASS = TUTORIAL / '2026-10-16_01'
BASE = 'Econometrics_1_Week_1'


def digest(path):
    return hashlib.file_digest(path.open('rb'), 'sha256').hexdigest()


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def file_record(path, base):
    return {'path': path.relative_to(base).as_posix(), 'sha256': digest(path), 'bytes': path.stat().st_size}


def freeze():
    files = {
        'slides': LECTURE / 'Econometrics 1 - Lecture 1.pdf',
        'acex': next(LECTURE.glob('*ACEX*txt')),
        'icbs': next(LECTURE.glob('*ICBS*txt')),
        'overview': LECTURE / 'Audio_overview_-_Lecture_1.m4a',
        'overview_asr': ROOT / 'generated/transcripts/2026-10-06_01/Audio_overview_-_Lecture_1_transcript.txt',
        'questions': TUTORIAL / 'Econometrics 1 Tutorial Questions.pdf',
        'solutions': CLASS / 'class01_solutions.pdf',
        'code': CLASS / 'class01_code.R',
        'data': TUTORIAL / 'PakistanMicrofinance.RData',
        'data_duplicate': TUTORIAL / 'PakistanMicrofinance',
    }
    records = {}
    for key, path in files.items():
        rec = file_record(path, ROOT)
        dest = RUN / 'snapshot' / key / path.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            shutil.copyfile(path, dest)
        assert digest(dest) == rec['sha256'], f'Snapshot mismatch: {key}'
        rec['snapshot'] = dest.relative_to(RUN).as_posix()
        records[key] = rec
    asr = (RUN / records['overview_asr']['snapshot']).read_text()
    assert f"Audio SHA-256: {records['overview']['sha256']}" in asr
    code = RUN / 'class01_code.R'
    if not code.exists():
        shutil.copyfile(RUN / records['code']['snapshot'], code)
    assert digest(code) == records['code']['sha256']
    pref = RUN / 'preferences-snapshot.json'
    if not pref.exists():
        shutil.copyfile(REPO / 'config/note-preferences.json', pref)
    dump(RUN / 'source-manifest.json', {
        'module': 'Econometrics 1', 'week': 1, 'inputs': records,
        'scope': {'lecture': 'all slide pages and both complete caption streams; AI audio overview secondary',
                  'tutorial': 'Class 1 questions, Class 1 supplied written solutions, exact companion R file, Pakistan dataset',
                  'excluded': 'Classes 2 onward in the shared handout, all later lecture/tutorial material, unrelated Hajj datasets'},
        'date': {'lecture': '2026-10-06', 'class_printed': '2026-10-08', 'class_folder': '2026-10-16',
                 'disposition': 'Use 8 October as handout date, not as a independently verified teaching date.'},
    })


EXTRA = r'''
\usepackage{needspace,fancyvrb}
\setlength{\parindent}{0pt}
\setlength{\parskip}{4pt plus 1pt}
\DefineVerbatimEnvironment{Verbatim}{Verbatim}{fontsize=\small}
\fvset{fontsize=\small}
\hypersetup{hypertexnames=false}
'''


def build():
    freeze()
    manifest = json.loads((RUN / 'source-manifest.json').read_text())
    lecture = (RUN / 'lecture.tex').read_text()
    tutorial = (RUN / 'tutorial.tex').read_text()
    titles = {
        'lecture': r'\section{Lecture 1: Simple Linear Regression (6 October 2026)}',
        'tutorial': r'\section{Class 1: Simple Linear Regression (8 October 2026, handout date)}',
    }
    tutorial_date = r'\sourceinfo{The question handout lists 8 October. The directory containing the supplied solutions and R code is labelled 16 October; the actual meeting date was not independently confirmed.}'
    bodies = {'lecture': lecture, 'tutorial': tutorial_date + '\n' + tutorial}
    template = TEMPLATE.read_text().replace(r'\begin{document}', EXTRA + '\n' + r'\begin{document}', 1)
    docs = [(BASE, ('lecture', 'tutorial')), (BASE + '_Lecture', ('lecture',)), (BASE + '_Tutorial', ('tutorial',))]
    outputs = []
    for stem, components in docs:
        body = '\n\\clearpage\n'.join(titles[key] + '\n' + bodies[key] for key in components)
        refs = sorted(set(re.findall(r'\\sourcecite\{([^{}]+)\}', body)))
        unknown = set(refs) - set(manifest['inputs'])
        assert not unknown, unknown
        srcs = [manifest['inputs'][key] for key in refs]
        for full in (False, True):
            suffix = '_FULL' if full else ''
            name = stem + suffix
            texpath = RUN / (name + '.tex')
            text = template
            if not full:
                text = text.replace(r'\begin{document}', r'\renewcommand{\sourceinfo}[1]{}\renewcommand{\sourcecite}[2]{}\renewcommand{\reviewflag}[1]{}' + '\n' + r'\begin{document}', 1)
            docbody = body
            if full:
                key = [r'\clearpage\section*{Source key}', r'\addcontentsline{toc}{section}{Source key}', r'\begin{description}']
                for sid in refs:
                    path = Path(manifest['inputs'][sid]['path']).name
                    key.append(rf'\item[{sid}] \path{{{path}}}')
                docbody += '\n' + '\n'.join(key + [r'\end{description}'])
            names = {'lecture': 'Lecture 1', 'tutorial': 'Class 1'}
            title = 'Econometrics 1: Week 1' + (f' --- {names[components[0]]}' if len(components) == 1 else '')
            for token, value in {'TITLE': title, 'MODULE': 'Econometrics 1', 'DATE': 'Autumn term 2026',
                                 'EDITION': 'Source and review edition' if full else 'Study edition', 'BODY': docbody}.items():
                text = text.replace(f'%%{token}%%', value)
            texpath.write_text(text)
            assets = set(re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^{}]+)\}', body))
            assets.update(re.findall(r'\\VerbatimInput(?:\[[^\]]*\])?\{([^{}]+)\}', body))
            assets = [file_record(RUN / asset, RUN) for asset in sorted(assets)]
            provenance = {'edition': 'full' if full else 'clean', 'components': components,
                          'source_inputs': srcs, 'body_inputs': [file_record(RUN / f'{k}.tex', RUN) for k in components],
                          'template': str(TEMPLATE), 'template_sha256': digest(TEMPLATE),
                          'renderer_sha256': digest(Path(__file__)), 'latex_sha256': digest(texpath), 'assets': assets,
                          'preferences': file_record(RUN / 'preferences-snapshot.json', RUN)}
            with (RUN / (name + '.build.txt')).open('w') as log:
                subprocess.run(['sh', str(REPO / 'scripts/build-pdf.sh'), str(texpath)], cwd=RUN,
                               stdout=log, stderr=subprocess.STDOUT, check=True)
            pdf = RUN / (name + '.pdf')
            provenance['pdf_sha256'] = digest(pdf)
            dump(RUN / (name + '.evidence.json'), provenance)
            outputs.append(pdf.name)
    dump(RUN / 'generation-report.json', {'week': 1, 'outputs': outputs, 'status': 'compiled; verification pending'})


if __name__ == '__main__':
    freeze() if sys.argv[1:] == ['--freeze'] else build()

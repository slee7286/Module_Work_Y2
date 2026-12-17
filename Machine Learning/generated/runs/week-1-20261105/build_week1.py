"""Rebuild the private, agent-authored Week 1 notes using module-knowledge."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess

import pymupdf

from module_knowledge.latex import combine_latex_notes, render_latex

RUN = Path(__file__).resolve().parent
MODULE = RUN.parents[2]
PROJECT = Path('/home/siheon/projects/module-knowledge')
SNAPSHOT = RUN / 'snapshot'
SOURCE_PATHS = [
    ('source/lectures/2026-10-05_01/lecture1-1.pdf', 'lecture_slides', 'lecture'),
    ('source/lectures/2026-10-05_01/lecture_transcript_1.txt', 'lecture_transcript', 'lecture'),
    ('source/lectures/2026-10-05_01/lecture_transcript_2.txt', 'lecture_transcript', 'lecture'),
    ('source/tutorials/2026-10-08_01/EFDS_ML_Week 0_ps0.pdf', 'tutorial_question', 'tutorial'),
    ('source/tutorials/2026-10-08_01/Tutorial 1, numpy cheatsheet, problem sheet 0.pdf', 'tutorial_handout', 'tutorial'),
    ('source/miscellaneous/cheatsheet(1).py', 'tutorial_code', 'tutorial'),
]


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def source_records():
    records = []
    for relative, role, kind in SOURCE_PATHS:
        path = SNAPSHOT / relative
        item = {'id': digest(path)[:20], 'path': relative, 'role': role, 'component': kind,
                'sha256': digest(path), 'bytes': path.stat().st_size, 'weeks': [1]}
        if path.suffix == '.pdf':
            with pymupdf.open(path) as document:
                item['pages'] = len(document)
                item['locator'] = f"PDF pp. 1--{len(document)}"
        else:
            item['lines'] = len(path.read_text(encoding='utf-8').splitlines())
            item['locator'] = f"lines 1--{item['lines']}"
        records.append(item)
    return records


def tutorial_original_pages(records):
    folder = RUN / 'tutorial'
    assets = []
    pages = []
    body = []
    for record in records:
        if record['component'] != 'tutorial' or 'pages' not in record:
            continue
        is_problem_set = record['role'] == 'tutorial_question'
        title = 'Original Problem Set 0: complete questions' if is_problem_set else 'Original Tutorial 1 polls: complete questions'
        prefix = 'PS0' if is_problem_set else 'Tutorial 1 poll'
        body.extend([r'\clearpage', r'\subsection{' + title + '}'])
        with pymupdf.open(SNAPSHOT / record['path']) as document:
            for index, page in enumerate(document):
                number = index + 1
                relative = Path('original-pages') / f"{record['id']}-p{number:02d}.png"
                destination = folder / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                if not destination.exists():
                    page.get_pixmap(matrix=pymupdf.Matrix(2.5, 2.5), alpha=False).save(destination)
                assets.append(relative.as_posix())
                pages.append({'source_id': record['id'], 'source_path': record['path'],
                              'page': number, 'asset': relative.as_posix(), 'sha256': digest(destination),
                              'label': prefix + ' — original question; not an official solution'})
                if index:
                    body.append(r'\clearpage')
                body.extend([
                    r'\paragraph{' + prefix + f', original PDF page {number}.' + '}',
                    r'\begin{center}',
                    r'\includegraphics[width=\linewidth,height=0.78\textheight,keepaspectratio]{\detokenize{' + str(destination) + '}}',
                    r'\end{center}',
                    r'\sourcecite{\detokenize{' + record['path'] + '}}{PDF p.' + str(number) + '}',
                ])
    assert len(pages) == 65, 'Expected 22 PS0 pages and 43 tutorial poll pages'
    return '\n'.join(body) + '\n', assets, pages


def manifest(kind, records, assets, title, date, flags, page_assets=None):
    sources = [record for record in records if record['component'] == kind]
    chapter = {'number': 1, 'title': title, 'date': date, 'body_file': 'assembled-body.tex',
               'sources': [{'path': record['path'], 'locator': record['locator']} for record in sources],
               'review_flags': flags}
    return {
        'module': 'Machine Learning', 'title': 'Machine Learning — Week 1 ' + kind.title(),
        'academic_year': '2026--27',
        'source_files': [{key: record[key] for key in ('id', 'path', 'role', 'sha256')} for record in sources],
        'lectures': [chapter] if kind == 'lecture' else [],
        'tutorials': [chapter] if kind == 'tutorial' else [],
        'assets': assets, 'original_page_assets': page_assets or [],
        'processing': {
            'mode': 'agent-authored source-grounded synthesis; existing module-knowledge LaTeX renderer',
            'local_ollama_used': False,
            'reason': 'Ollama unavailable; explicit user request to carry generation through to completion',
            'builder_sha256': digest(__file__),
            'official_solution_status': 'No separate official PS0 answer file supplied; worked practice answers are explicitly non-official',
        },
    }


def main():
    records = source_records()
    write_json(RUN / 'source-manifest.json', records)
    selected = {record['path'] for record in records}
    inventory = []
    for path in sorted((MODULE / 'source').rglob('*')):
        if path.is_file():
            relative = path.relative_to(MODULE).as_posix()
            inventory.append({'path': relative, 'status': 'selected' if relative in selected else 'excluded-from-week-1-lecture-and-tutorial',
                              'reason': 'Week 1 event; PS0 is explicitly used by Tutorial 1; NumPy cheatsheet supports the tutorial' if relative in selected else 'Later event, whole-midterm/exam material, or not needed for the first lecture/tutorial'})
    write_json(RUN / 'input-inventory.json', {'weeks': [1], 'sources': inventory,
        'selected_count': len(selected), 'scope_note': 'Tutorial 1 includes preparatory Problem Set 0, despite the Week 0 filename; Problem Set 1 belongs to Tutorial 2.'})
    appendix, tutorial_assets, original_pages = tutorial_original_pages(records)
    components = {'full': [], 'clean': []}
    compiled = []
    for kind, title, date in (
        ('lecture', 'Module introduction and the three paradigms of machine learning', '5 October 2026'),
        ('tutorial', 'Python, NumPy, probability and statistics refresher — Problem Set 0', '8 October 2026'),
    ):
        folder = RUN / kind
        source_body = folder / 'body.tex'
        if not source_body.is_file() or source_body.stat().st_size < 1000:
            raise RuntimeError(f'Missing substantive authored body: {source_body}')
        body = source_body.read_text(encoding='utf-8')
        # Authored fragments may carry literal path underscores. Protect only
        # bare citation paths; already-detokenized arguments stay unchanged.
        body = re.sub(r'\\sourcecite\{(source/[^{}]+)\}',
                      lambda match: r'\sourcecite{\detokenize{' + match.group(1) + '}}', body)
        # TeX does not normally break inline maths at list commas. Permit
        # breaks without altering values or the authored mathematical content.
        body = re.sub(r'\\\((.*?)\\\)',
                      lambda match: r'\(' + match.group(1).replace(',', r',\allowbreak ') + r'\)',
                      body, flags=re.DOTALL)
        if kind == 'tutorial':
            body += '\n' + appendix
            assets = tutorial_assets + [str(path.relative_to(folder)) for path in sorted((folder / 'figures').glob('*.png'))]
        else:
            assets = [str(path.relative_to(folder)) for path in sorted((folder / 'figures').glob('*.png'))]
        (folder / 'assembled-body.tex').write_text(body, encoding='utf-8')
        flags = ['Teaching date follows the uploaded dated event folder; no separate dated timetable was supplied.']
        if kind == 'tutorial':
            flags.append('No separate official PS0 solutions were supplied; derived practice answers are not an official answer key.')
        data = manifest(kind, records, assets, title, date, flags, original_pages if kind == 'tutorial' else None)
        write_json(folder / 'manifest.json', data)
        for edition in ('full', 'clean'):
            output = folder / f"Machine_Learning_Week_1_{kind.title()}{'_FULL' if edition == 'full' else ''}.tex"
            render_latex(data, output, source_root=folder, evidence_root=SNAPSHOT, include_sources=edition == 'full')
            components[edition].append(output)
    all_paths = []
    for edition in ('full', 'clean'):
        output = RUN / ('Machine_Learning_Week_1' + ('_FULL' if edition == 'full' else '') + '.tex')
        combine_latex_notes(components[edition], output, module='Machine Learning', academic_year='2026--27', include_sources=edition == 'full')
        all_paths.extend(components[edition] + [output])
    for tex in all_paths:
        rendered = tex.read_text(encoding='utf-8')
        rendered = rendered.replace(
            r'\newcommand{\sourcecite}[2]{{\footnotesize\textcolor{gray}{[#1, #2]}}}',
            r'\newcommand{\sourcecite}[2]{{\footnotesize\textcolor{gray}{[\expandafter\nolinkurl\expandafter{#1}, #2]}}}')
        tex.write_text(rendered, encoding='utf-8')
        result = subprocess.run(['sh', str(PROJECT / 'scripts/build-pdf.sh'), str(tex)], capture_output=True, text=True, timeout=240)
        log = tex.with_suffix('.build-output.txt')
        log.write_text(result.stdout + '\n' + result.stderr, encoding='utf-8')
        if result.returncode:
            raise RuntimeError(f'PDF build failed: {tex}; see {log}')
        with pymupdf.open(tex.with_suffix('.pdf')) as document:
            text = '\n'.join(page.get_text() for page in document)
            clean = not tex.stem.endswith('_FULL')
            problems = []
            if re.search(r'\b(?:u\d{6}|r\d+-\d{6})\b', text):
                problems.append('Internal item ID in PDF text')
            if '[unrendered' in text:
                problems.append('Unrendered placeholder')
            if clean and ('[REVIEW:' in text or 'source/lectures/' in text or 'source/tutorials/' in text):
                problems.append('Visible provenance/review marker in clean edition')
            if problems:
                raise RuntimeError(f'PDF validation failed: {tex}: {problems}')
            compiled.append({'pdf': str(tex.with_suffix('.pdf')), 'pages': len(document),
                             'edition': 'clean' if clean else 'full', 'status': 'compiled',
                             'latex_log': str(tex.with_suffix('.log')), 'build_output': str(log)})
            tex.with_suffix('.extracted.txt').write_text(text, encoding='utf-8')
    assert len(compiled) == 6
    report = {'module': 'Machine Learning', 'weeks': [1], 'output_root': str(RUN),
              'mode': 'agent-authored source-grounded notes, reproducible manifest rendering',
              'status': 'compiled-draft-requiring-source-review', 'sources': records,
              'source_count': len(records), 'preserved_tutorial_pages': len(original_pages),
              'compiled': compiled, 'pdf_count': len(compiled), 'pdf_pairs': 3,
              'official_solutions_available': False,
              'review_notes': ['Both lecture streams consolidated.', 'PS0 corresponds to the first tutorial.',
                               'Practice answers are not official.', 'Uploaded folder dates not independently confirmed by a timetable.']}
    write_json(RUN / 'generation-report.json', report)
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()

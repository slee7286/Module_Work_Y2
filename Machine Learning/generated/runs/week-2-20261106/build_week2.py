"""Build the agent-authored Week 2 notes from frozen evidence and preferences."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess
import unicodedata

import pymupdf

from module_knowledge.latex import combine_latex_notes, render_latex

RUN = Path(__file__).resolve().parent
MODULE = RUN.parents[2]
PROJECT = Path('/home/siheon/projects/module-knowledge')
SNAPSHOT = RUN / 'snapshot'
WEEK = 2
SOURCES = [
    ('source/lectures/2026-10-12_02/lecture2-1.pdf', 'lecture_slides', 'lecture'),
    ('source/lectures/2026-10-12_02/lecture2_sol.pdf', 'lecture_solution_slides', 'lecture'),
    ('source/lectures/2026-10-12_02/lecture_transcript_1.txt', 'lecture_transcript', 'lecture'),
    ('source/lectures/2026-10-12_02/lecture_transcript_2.txt', 'lecture_transcript', 'lecture'),
    ('source/tutorials/2026-10-15_02/PS1.pdf', 'tutorial_question', 'tutorial'),
    ('source/tutorials/2026-10-15_02/PS1_sol.pdf', 'tutorial_solution', 'tutorial'),
    ('source/tutorials/2026-10-15_02/Tutorial_w_c_12_10_26_problem_sheet_1.pdf', 'tutorial_handout', 'tutorial'),
]
APPENDICES = {
    'lecture_solution_slides': ('Supplied lecture slides with solutions: original reference', 'Supplied lecture solution slides'),
    'tutorial_question': ('Original Problem Set 1: complete questions', 'Original PS1 question sheet'),
    'tutorial_solution': ('Supplied Problem Set 1 solutions: original reference', 'Supplied PS1 solution sheet (2025 header)'),
    'tutorial_handout': ('Original Tutorial 2 polls: complete questions', 'Original tutorial poll (not an answer key)'),
}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def source_records():
    records = []
    for relative, role, component in SOURCES:
        path = SNAPSHOT / relative
        item = {'id': digest(path)[:20], 'path': relative, 'role': role,
                'component': component, 'sha256': digest(path), 'bytes': path.stat().st_size, 'weeks': [WEEK]}
        if path.suffix == '.pdf':
            with pymupdf.open(path) as doc:
                item['pages'] = len(doc)
                item['locator'] = f'physical PDF pp. 1--{len(doc)}'
        else:
            item['lines'] = len(path.read_text().splitlines())
            item['locator'] = f"lines 1--{item['lines']}"
        if digest(MODULE / relative) != item['sha256']:
            raise RuntimeError(f'Original source changed since snapshot: {relative}')
        records.append(item)
    return records


def original_appendix(kind, records):
    folder = RUN / kind
    body, pages, assets = [], [], []
    for record in records:
        if record['component'] != kind or record['role'] not in APPENDICES:
            continue
        title, label = APPENDICES[record['role']]
        body.extend([r'\clearpage', r'\subsection{' + title + '}'])
        with pymupdf.open(SNAPSHOT / record['path']) as doc:
            for index, page in enumerate(doc):
                number = index + 1
                asset = Path('original-pages') / f"{record['id']}-p{number:02d}.png"
                dest = folder / asset
                dest.parent.mkdir(parents=True, exist_ok=True)
                if not dest.exists():
                    page.get_pixmap(matrix=pymupdf.Matrix(2.5, 2.5), alpha=False).save(dest)
                pages.append({'source_id': record['id'], 'source_path': record['path'], 'source_role': record['role'],
                              'page': number, 'asset': asset.as_posix(), 'sha256': digest(dest), 'label': label})
                assets.append(asset.as_posix())
                if index:
                    body.append(r'\clearpage')
                body.extend([
                    r'\paragraph{' + label + f': original PDF page {number}.' + '}',
                    r'\begin{center}',
                    r'\includegraphics[width=\linewidth,height=0.78\textheight,keepaspectratio]{\detokenize{' + str(dest) + '}}',
                    r'\end{center}',
                    r'\sourcecite{\detokenize{' + record['path'] + '}}{physical PDF p.' + str(number) + '}',
                ])
    assert len(pages) == (62 if kind == 'lecture' else 15)
    return '\n'.join(body) + '\n', pages, assets


def main():
    records = source_records()
    save(RUN / 'source-manifest.json', records)
    preferences = json.loads((RUN / 'preferences-snapshot.json').read_text())
    selected = {item['path'] for item in records}
    inventory = []
    for path in sorted((MODULE / 'source').rglob('*')):
        if not path.is_file():
            continue
        relative = path.relative_to(MODULE).as_posix()
        chosen = relative in selected
        reason = 'Week 2: lecture plan identifies Supervised Learning I; PS1 explicitly says discussed in tutorials in week 2.' if chosen else 'Outside this single-week run; later-week generation requires fresh user permission.'
        if '/exams/' in relative or relative.endswith('midterm_study_guide.pdf'):
            reason = 'Whole-midterm resource spans later topics; deferred intact, not silently assigned to week 2. Not included in these weekly lecture/tutorial PDFs.'
        inventory.append({'path': relative, 'status': 'selected' if chosen else 'excluded-from-week-2', 'reason': reason})
    save(RUN / 'input-inventory.json', {'weeks': [2], 'selected_count': len(selected), 'sources': inventory,
         'mapping_basis': 'lecture2-1.pdf physical p.2 lecture plan; PS1.pdf physical p.1 explicitly week 2',
         'dates': 'Dated event folders; no independently verified timetable supplied',
         'cli_role_resolution': 'CLI preview misclassifies PS1_sol.pdf as a question. This run explicitly recognises the supplied solution sheet and records the 2025/2026 header mismatch.',
         'supplementary_scope': 'Whole-midterm guides and mocks deferred intact; no later-week notes generated.'})
    components = {'clean': [], 'full': []}
    manifests = {}
    for kind, title, date in [
        ('lecture', 'Supervised Learning I: loss, risk and optimal prediction', '12 October 2026'),
        ('tutorial', 'Mitchell, learning paradigms and loss functions — Problem Set 1', '15 October 2026'),
    ]:
        folder = RUN / kind
        body_file = folder / 'body.tex'
        if not body_file.is_file() or body_file.stat().st_size < 1000:
            raise RuntimeError(f'Missing substantive authored content: {body_file}')
        body = body_file.read_text()
        body = re.sub(r'\\sourcecite\{(source/[^{}]+)\}',
                      lambda m: r'\sourcecite{\detokenize{' + m.group(1) + '}}', body)
        body = re.sub(r'\\\((.*?)\\\)',
                      lambda m: r'\(' + m.group(1).replace(',', r',\allowbreak ') + r'\)', body, flags=re.DOTALL)
        appendix, pages, assets = original_appendix(kind, records)
        (folder / 'assembled-body.tex').write_text(body + '\n' + appendix)
        assets += [p.relative_to(folder).as_posix() for p in sorted((folder / 'figures').glob('*.png'))]
        relevant = [r for r in records if r['component'] == kind]
        flags = ['Teaching date follows the event folder; confirm against the course timetable if required.']
        if kind == 'tutorial':
            flags.append('The supplied PS1 solution sheet has an EFDS 2025 header; the question sheet says EFDS 2026. Verify edition alignment. Independently derived poll answers are not an official key.')
        chapter = {'number': 2, 'title': title, 'date': date, 'body_file': 'assembled-body.tex',
                   'sources': [{'path': r['path'], 'locator': r['locator']} for r in relevant], 'review_flags': flags}
        manifest = {'module': 'Machine Learning', 'title': f'Machine Learning — Week 2 {kind.title()}',
                    'academic_year': '2026--27', 'lectures': [chapter] if kind == 'lecture' else [],
                    'tutorials': [chapter] if kind == 'tutorial' else [],
                    'source_files': [{key: r[key] for key in ('id', 'path', 'role', 'sha256')} for r in relevant],
                    'assets': assets, 'original_page_assets': pages,
                    'processing': {'mode': 'Agent-authored, source-grounded synthesis with module-knowledge LaTeX rendering',
                                   'ollama_used': False, 'builder_sha256': digest(__file__),
                                   'preferences': preferences, 'preferences_sha256': digest(RUN / 'preferences-snapshot.json'),
                                   'scope': 'Week 2 only; further weeks require explicit user permission',
                                   'official_solution_status': 'Supplied lecture solution slides and PS1 solution sheet retained distinctly. PS1 solution header says 2025; current question sheet says 2026.'}}
        save(folder / 'manifest.json', manifest)
        manifests[kind] = manifest
        for edition in ('full', 'clean'):
            suffix = '_FULL' if edition == 'full' else ''
            tex = folder / f'Machine_Learning_Week_2_{kind.title()}{suffix}.tex'
            render_latex(manifest, tex, source_root=folder, evidence_root=SNAPSHOT, include_sources=edition == 'full')
            components[edition].append(tex)
    compiled = []
    for edition in ('full', 'clean'):
        suffix = '_FULL' if edition == 'full' else ''
        master = RUN / f'Machine_Learning_Week_2{suffix}.tex'
        combine_latex_notes(components[edition], master, module='Machine Learning', academic_year='2026--27', include_sources=edition == 'full')
        for tex in components[edition] + [master]:
            text = tex.read_text()
            text = text.replace(
                r'\newcommand{\sourcecite}[2]{{\footnotesize\textcolor{gray}{[#1, #2]}}}',
                r'\newcommand{\sourcecite}[2]{{\par\noindent\footnotesize\textcolor{gray}{[\expandafter\nolinkurl\expandafter{#1}, #2]}\par}}')
            tex.write_text(text)
            result = subprocess.run(['sh', str(PROJECT / 'scripts/build-pdf.sh'), str(tex)], capture_output=True, text=True, timeout=240)
            tex.with_suffix('.build-output.txt').write_text(result.stdout + '\n' + result.stderr)
            if result.returncode:
                raise RuntimeError(f'Build failed: {tex}; see build-output.txt')
            with pymupdf.open(tex.with_suffix('.pdf')) as doc:
                text = unicodedata.normalize('NFKC', '\n'.join(p.get_text() for p in doc))
                if edition == 'clean' and (re.search(r'\b(?:source|sources)/', text) or '[REVIEW:' in text):
                    raise RuntimeError(f'Provenance visible in clean edition: {tex}')
                if '[unrendered' in text or re.search(r'\b(?:u\d{6}|r\d+-\d{6})\b', text):
                    raise RuntimeError(f'Unrendered placeholder or internal token: {tex}')
                tex.with_suffix('.extracted.txt').write_text(text)
                log = tex.with_suffix('.log').read_text(errors='replace')
                compiled.append({'pdf': str(tex.with_suffix('.pdf')), 'pages': len(doc), 'edition': edition,
                                 'overfull_boxes': len(re.findall('Overfull', log)), 'status': 'compiled'})
    assert len(compiled) == 6
    report = {'module': 'Machine Learning', 'weeks': [2], 'output_root': str(RUN),
              'status': 'compiled-draft-pending-final-verification', 'sources': records,
              'source_count': len(records), 'compiled': compiled, 'pdf_count': 6, 'pdf_pairs': 3,
              'preserved_lecture_reference_pages': 62, 'preserved_tutorial_pages': 15,
              'official_solutions_supplied': True, 'official_solution_edition_mismatch': True,
              'later_weeks_started': [], 'next_week': 3, 'next_week_requires_user_permission': True}
    save(RUN / 'generation-report.json', report)
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()

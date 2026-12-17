"""Rebuild the Week 1 native-LaTeX revision without changing its prior version."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import re
import shutil

RUN = Path(__file__).resolve().parent
BASE = RUN.parent / 'week-1-20261105' / 'build_week1.py'
spec = importlib.util.spec_from_file_location('week1_original_builder', BASE)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)
builder.RUN = RUN
builder.MODULE = RUN.parents[2]
builder.SNAPSHOT = RUN / 'snapshot'
ORIGINAL_MANIFEST = builder.manifest
ORIGINAL_RENDER = builder.render_latex
ORIGINAL_COMBINE = builder.combine_latex_notes


def native_output(function, *args, **kwargs):
    result = function(*args, **kwargs)
    output = Path(args[1])
    text = output.read_text()
    # The legacy T1 font setup drops literal curly quotes in native text/code.
    # Tectonic's Unicode Latin Modern defaults preserve those source glyphs.
    for package in (r'\usepackage[T1]{fontenc}', r'\usepackage[utf8]{inputenc}', r'\usepackage{lmodern}'):
        text = text.replace(package, '')
    if r'\usepackage{fontspec}' not in text:
        text = text.replace(r'\usepackage[british]{babel}', r'\usepackage{fontspec}' + '\n' + r'\usepackage[british]{babel}')
    if r'\usepackage{upquote}' not in text:
        text = text.replace(r'\begin{document}', r'\usepackage{upquote}' + '\n' + r'\begin{document}')
    text = text.replace(
        r'\newcommand{\sourcecite}[2]{{\footnotesize\textcolor{gray}{[#1, #2]}}}',
        r'\newcommand{\sourcecite}[2]{{\par\noindent\footnotesize\textcolor{gray}{[\expandafter\nolinkurl\expandafter{#1}, #2]}\par}}')
    output.write_text(text)
    return result


def native_tutorial_pages(records):
    parts, pages, assets = [], [], []
    for folder_name, source_tail, page_count, title in [
        ('native-ps0', 'EFDS_ML_Week 0_ps0.pdf', 22, 'Problem Set 0: reconstructed original questions'),
        ('native-polls', 'Tutorial 1, numpy cheatsheet, problem sheet 0.pdf', 43,
         'Tutorial 1 polls: reconstructed original questions'),
    ]:
        folder = RUN / folder_name
        path = folder / 'body.tex'
        if not path.is_file():
            raise RuntimeError(f'Native transcription not yet complete: {path}')
        body = path.read_text(encoding='utf-8')
        # Genuine plots can remain graphics, but only declared figure assets,
        # never original page renders or screenshots of question/code text.
        pattern = r'\\includegraphics(?:\[[^\]]*\])?\{(?:\\detokenize\{([^{}]+)\}|([^{}]+))\}'
        paths = re.findall(pattern, body)
        for protected, bare in paths:
            value = protected or bare
            source = Path(value)
            if not source.is_absolute():
                source = RUN / source if source.parts[0] == folder_name else folder / source
            relative = source.resolve().relative_to(folder.resolve())
            if relative.parts[0] not in ('figures', 'assets'):
                raise ValueError(f'Native appendix references a non-figure image: {source}')
            destination = RUN / 'tutorial/figures' / (folder_name + '-' + source.name)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
            replacement = str(destination) if protected else r'\detokenize{' + str(destination) + '}'
            body = body.replace(value, replacement)
            assets.append(destination.relative_to(RUN / 'tutorial').as_posix())
        source = next(record for record in records if record['path'].endswith(source_tail))
        assert source['pages'] == page_count
        markers = re.findall(r'original PDF page\s+(\d+)\.', body)
        assert [int(value) for value in markers] == list(range(1, page_count + 1)), (folder_name, markers)
        parts.extend([r'\clearpage', r'\subsection{' + title + '}', body])
        for page in range(1, page_count + 1):
            pages.append({'source_id': source['id'], 'source_path': source['path'], 'page': page,
                          'representation': 'native-latex', 'native_body': str(path.relative_to(RUN)),
                          'native_body_sha256': builder.digest(path),
                          'label': 'Reconstructed original question page; not an official solution'})
    assert len(pages) == 65
    from practice_layout import paired_material
    return paired_material('\n'.join(parts) + '\n'), assets, pages


def manifest(*args, **kwargs):
    data = ORIGINAL_MANIFEST(*args, **kwargs)
    data['assets'] = list(dict.fromkeys(data['assets']))
    data['processing'].update({
        'revision': 'Native editable reproduction replaces full-page source screenshots.',
        'revision_builder_sha256': builder.digest(__file__),
        'base_builder': str(BASE), 'base_builder_sha256': builder.digest(BASE),
        'preferences': json.loads((RUN / 'preferences-snapshot.json').read_text()),
        'feedback_id': 'week-1-native-latex-reproduction',
        'reconstruction_status': 'Original .tex sources were not supplied; wording and formatting reconstructed from PDFs. Genuine embedded artwork is retained separately from native text, maths and code.',
    })
    return data


def main():
    builder.tutorial_original_pages = native_tutorial_pages
    builder.manifest = manifest
    builder.render_latex = lambda *args, **kwargs: native_output(ORIGINAL_RENDER, *args, **kwargs)
    builder.combine_latex_notes = lambda *args, **kwargs: native_output(ORIGINAL_COMBINE, *args, **kwargs)
    builder.main()
    path = RUN / 'generation-report.json'
    report = json.loads(path.read_text())
    report.update({'status': 'compiled-native-latex-revision-pending-final-verification',
                   'supersedes_for_reading': str(RUN.parent / 'week-1-20261106-native-latex'),
                   'original_version_preserved': True,
                   'native_original_ps0_pages': 22, 'native_original_poll_pages': 43,
                   'native_lecture_slide_panels': 5,
                   'full_page_source_screenshots': 0,
                   'feedback_id': 'week-1-native-latex-reproduction'})
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()

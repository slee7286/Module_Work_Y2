"""Rebuild slide panels as native LaTeX plus original embedded figure assets."""
from pathlib import Path
import hashlib
import json
import re

import pymupdf

from module_knowledge.latex import _escape_tex

RUN = Path(__file__).resolve().parent
OLD = RUN.parent / 'week-1-20261105'
SOURCE = 'source/lectures/2026-10-05_01/lecture1-1.pdf'
PAGES = {
    31: ('Example: Digit Recognition (MNIST dataset)', [190], [], '24 / 34'),
    33: ('Example: Digit Grouping without Labels', [203], ['Taken from (LeCun et al., 1989).'], '26 / 34'),
    34: ('Example: Image Reduction', [211, 213], [
        'The left image is a black-white version of a photograph of the Queen’s Tower',
        'taken by Chris Sampson Wikimedia Commons, CC BY-SA 2.0.',
        'The right image is a reduction of the left image to 13% of the file size.',
        'This makes storage and file sharing cheaper at the cost of some image quality.',
        'What could possibly go wrong?',
    ], '27 / 34'),
    37: ('Basic Orientation', [236], [], '29 / 34'),
    39: ('Artificial Intelligence: Turing Test “The Imitation Game”', [248], [
        'An illustration of the turing test in which player C tries to distinguish whether A or B is a human.',
        'Illustration by Juan Alberto Sánchez Margallo, CC BY 2.5',
    ], '31 / 34'),
}


def main():
    folder = RUN / 'lecture' / 'figures'
    folder.mkdir(parents=True, exist_ok=True)
    records, fragments = [], {}
    with pymupdf.open(RUN / 'snapshot' / SOURCE) as doc:
        for number, (title, xrefs, caption_lines, printed_label) in PAGES.items():
            page = doc[number - 1]
            images = page.get_images(full=True)
            paths = []
            assets = []
            for index, xref in enumerate(xrefs):
                entry = next(item for item in images if item[0] == xref)
                pix = pymupdf.Pixmap(doc, xref)
                if entry[1]:
                    pix = pymupdf.Pixmap(pix, pymupdf.Pixmap(doc, entry[1]))
                destination = folder / f'original-figure-p{number}-{index + 1}.png'
                pix.save(destination)
                paths.append(destination)
                assets.append({'asset': str(destination.relative_to(RUN)), 'source_image_xref': xref,
                               'width': pix.width, 'height': pix.height,
                               'sha256': hashlib.sha256(destination.read_bytes()).hexdigest(),
                               'method': 'Original embedded image extracted directly, including original transparency; not a screenshot or a rendered PDF page.'})
            breadcrumb = ('Introduction to Machine Learning — The Three Paradigms of ML'
                          if number < 37 else 'Introduction to Machine Learning — Relation to Adjacent Fields')
            lines = [r'\begin{figure}[H]', r'\centering', r'\begin{minipage}{0.96\linewidth}',
                     r'{\scriptsize\color{gray}' + _escape_tex(breadcrumb) + r'\par}',
                     r'\medskip', r'{\large\bfseries\color{blue!65!black}' + _escape_tex(title) + r'\par}',
                     r'\medskip', r'\begin{center}']
            for path in paths:
                width = '0.29' if len(paths) == 2 else '0.78'
                lines.append(r'\includegraphics[width=' + width + r'\linewidth,height=0.31\textheight,keepaspectratio]{\detokenize{' + str(path) + '}}')
                if len(paths) == 2 and path != paths[-1]:
                    lines.append(r'\hspace{0.01\linewidth}')
            lines.append(r'\end{center}')
            for text in caption_lines:
                lines.append(r'{\footnotesize ' + _escape_tex(text) + r'\par}')
            lines.extend([r'\smallskip', r'{\scriptsize\hfill ' + _escape_tex(printed_label) + r'\par}',
                          r'\end{minipage}', r'\par\smallskip',
                          r'\sourcecite{\detokenize{' + SOURCE + '}}{physical PDF p.' + str(number) + '}',
                          r'\end{figure}'])
            fragments[number] = '\n'.join(lines)
            records.append({'source': SOURCE, 'physical_page': number, 'title': title,
                            'method': 'Slide title, captions, attribution and layout recreated in editable LaTeX; only genuine embedded graphics remain images.',
                            'original_caption_lines': caption_lines, 'printed_slide_label': printed_label, 'assets': assets})
    original = (OLD / 'lecture/body.tex').read_text()
    replaced = []

    def replace(match):
        panel = match.group(0)
        marker = re.search(r'lecture1-p(31|33|34|37|39)\.png', panel)
        if not marker:
            return panel
        number = int(marker.group(1))
        replaced.append(number)
        return fragments[number]

    updated = re.sub(r'\\begin\{figure\}\[H\].*?\\end\{figure\}', replace, original, flags=re.DOTALL)
    assert sorted(replaced) == sorted(PAGES)
    assert not re.search(r'lecture1-p\d+\.png', updated)
    (RUN / 'lecture/body.tex').write_text(updated)
    (RUN / 'lecture/native-panel-manifest.json').write_text(json.dumps(records, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({'native_latex_slide_panels': len(records), 'original_embedded_figures': sum(len(r['assets']) for r in records)}, indent=2))


if __name__ == '__main__':
    main()

"""Verify native Week 1 material in all six final PDFs, not screenshot counts."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import unicodedata

import pymupdf

RUN = Path(__file__).resolve().parent
MARKER = re.compile(r'(Problem Set 0|Tutorial 1 poll), original PDF page\s+(\d+)\.')


def body_text(page):
    return '\n'.join(block[4] for block in page.get_text('blocks') if block[1] > 45 and block[3] < 785)


def clean(text):
    text = re.sub(r'\[source/.*?\]', '', text, flags=re.S)
    text = re.sub(r'Source:.*?physical PDF p\.\s*\d+\.', '', text, flags=re.S)
    text = re.sub(r'physical PDF p\.\s*\d+', '', text)
    text = re.sub(r'\d+\.\d+\s*Tutorial 1 polls: reconstructed original questions', '', text)
    text = unicodedata.normalize('NFKC', text)
    return re.sub(r'[^a-zA-Z0-9_]+', '', text)


def original_blocks(document):
    text = '\n'.join(body_text(page) for page in document)
    matches = list(MARKER.finditer(text))
    result = {}
    for index, match in enumerate(matches):
        key = (match[1], int(match[2]))
        assert key not in result, key
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        question_only = text[match.end():end].split('Worked practice answer', 1)[0]
        result[key] = clean(question_only)
    return result


def main():
    expected = {}
    for name, rel in [('Problem Set 0', 'native-ps0/validation.pdf'), ('Tutorial 1 poll', 'native-polls/verification.pdf')]:
        with pymupdf.open(RUN / rel) as doc:
            blocks = original_blocks(doc)
            assert len(blocks) == (22 if name == 'Problem Set 0' else 43)
            expected.update(blocks)
    report = json.loads((RUN / 'generation-report.json').read_text())
    panels = json.loads((RUN / 'lecture/native-panel-manifest.json').read_text())
    from PIL import Image
    def image_signature(path):
        with Image.open(path) as image:
            image = image.convert('RGB')
            return image.width, image.height, hashlib.sha256(image.tobytes()).hexdigest()
    lecture_images = {image_signature(RUN / asset['asset']) for panel in panels for asset in panel['assets']}
    poll_images = {image_signature(RUN / 'native-polls/assets/scatter-pair.png')}
    artifacts, failures = [], []
    for item in report['compiled']:
        path = Path(item['pdf'])
        log = path.with_suffix('.log').read_text(errors='replace')
        assert 'Overfull' not in log, path
        assert 'Missing character' not in log, path
        with pymupdf.open(path) as doc:
            blocks = original_blocks(doc)
            comparisons = []
            if 'Lecture' not in path.name:
                assert set(blocks) == set(expected), (path, len(blocks))
                for key, text in blocks.items():
                    target = expected[key]
                    equal = text == target
                    if not equal:
                        failures.append({'pdf': str(path), 'source_page': key, 'actual_length': len(text), 'expected_length': len(target),
                                         'actual_tail': text[-160:], 'expected_tail': target[-160:],
                                         'first_difference': next((i for i, (a,b) in enumerate(zip(text,target)) if a != b), min(len(text),len(target)))})
                    comparisons.append({'source': key[0], 'source_page': key[1], 'native_selectable_content_matches_standalone': equal})
            text = '\n'.join(page.get_text() for page in doc)
            if not path.stem.endswith('_FULL'):
                assert '[REVIEW:' not in text and 'source/tutorials/' not in text and 'source/lectures/' not in text, path
            assert 'not an official solution' in re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', text)).lower() or 'Lecture' in path.name, path
            # Only genuine figure assets may be embedded, never original page screenshots.
            embedded = set()
            for page in doc:
                for image in page.get_images():
                    pix = pymupdf.Pixmap(doc, image[0])
                    if pix.colorspace.n != 3:
                        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
                    embedded.add((pix.width, pix.height, hashlib.sha256(pix.samples).hexdigest()))
            allowed = lecture_images if 'Lecture' in path.name else poll_images if 'Tutorial' in path.name else lecture_images | poll_images
            assert embedded == allowed, (path, embedded - allowed, allowed - embedded)
            if 'Tutorial' not in path.name:
                flattened = clean(text)
                for panel in panels:
                    assert clean(panel['title']) in flattened, (path, panel['title'])
                    for caption in panel['original_caption_lines']:
                        assert clean(caption) in flattened, (path, caption)
            artifacts.append({'pdf': str(path), 'pages': len(doc), 'native_page_blocks_verified': len(blocks),
                              'unique_embedded_image_count': len(embedded), 'overfull_boxes': 0, 'missing_glyphs': 0,
                              'native_comparisons': comparisons})
    for kind in ('lecture', 'tutorial'):
        text = (RUN / kind / 'assembled-body.tex').read_text()
        assert 'original-pages/' not in text and 'slide-31.png' not in text and 'slide-33.png' not in text
    sources = json.loads((RUN / 'source-manifest.json').read_text())
    for item in sources:
        assert hashlib.sha256((RUN.parents[2] / item['path']).read_bytes()).hexdigest() == item['sha256'], item['path']
    result = {'status': 'passed' if not failures else 'failed', 'artifacts': artifacts, 'failures': failures,
              'source_files_unchanged': len(sources), 'native_ps0_pages': 22, 'native_poll_pages': 43,
              'native_lecture_panels': 5, 'original_tex_recovered': False,
              'visual_review': 'Pending final rendered-page inspection'}
    (RUN / 'native-final-verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'pdfs': len(artifacts), 'failures': failures}, indent=2))
    assert not failures


if __name__ == '__main__':
    main()

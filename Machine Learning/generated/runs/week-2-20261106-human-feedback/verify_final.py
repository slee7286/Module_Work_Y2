"""Verify Week 2 delivery from compiled PDFs, not only authoring reports."""
from pathlib import Path
import hashlib
import json
import re
import unicodedata

import pymupdf

ROOT = Path(__file__).resolve().parent
MODULE = ROOT.parents[2]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pixels(pix):
    if pix.alpha:
        pix = pymupdf.Pixmap(pix, 0)
    return pix.width, pix.height, pix.n, sha(pix.samples)


def main():
    generation = json.loads((ROOT / 'generation-report.json').read_text())
    expected = {}
    manifests = {}
    for kind in ('lecture', 'tutorial'):
        manifests[kind] = json.loads((ROOT / kind / 'manifest.json').read_text())
        expected[kind] = [pixels(pymupdf.Pixmap(str(ROOT / kind / page['asset'])))
                          for page in manifests[kind]['original_page_assets']]
    assert len(expected['lecture']) == 62 and len(expected['tutorial']) == 15
    for source in generation['sources']:
        assert sha((ROOT / 'snapshot' / source['path']).read_bytes()) == source['sha256']
        assert sha((MODULE / source['path']).read_bytes()) == source['sha256'], source['path']
    artifacts = []
    for artifact in generation['compiled']:
        path = Path(artifact['pdf'])
        with pymupdf.open(path) as doc:
            texts = [unicodedata.normalize('NFKC', page.get_text()) for page in doc]
            text = re.sub(r'\s+', ' ', '\n'.join(texts))
            assert doc.get_toc(), path
            assert 'Contents' in texts[1]
            assert len(doc) == artifact['pages']
            assert '12 October 2026' in text or '15 October 2026' in text
            assert 'Overfull' not in path.with_suffix('.log').read_text(errors='replace'), path
            assert '[unrendered' not in text
            assert not re.search(r'\b(?:u\d{6}|r\d+-\d{6})\b', text)
            if artifact['edition'] == 'clean':
                assert not re.search(r'\b(?:source|sources)/', text)
                assert '[REVIEW:' not in text
            else:
                assert 'source/' in text
            relative = path.relative_to(ROOT).as_posix()
            kinds = ['lecture'] if relative.startswith('lecture/') else ['tutorial'] if relative.startswith('tutorial/') else ['lecture', 'tutorial']
            required = [key for kind in kinds for key in expected[kind]]
            found, positions = [], []
            for page_index, page in enumerate(doc):
                if 'original PDF page' not in texts[page_index]:
                    continue
                images = page.get_images(full=True)
                assert len(images) == 1, (path, page_index + 1, len(images))
                found.append(pixels(pymupdf.Pixmap(doc, images[0][0])))
                positions.append(page_index + 1)
            assert found == required, f'Original-page pixel content/order mismatch: {path}'
            artifacts.append({'pdf': str(path), 'pages': len(doc), 'edition': artifact['edition'],
                              'original_pages_pixel_verified': len(found),
                              'original_page_physical_positions': positions,
                              'toc_entries': len(doc.get_toc()), 'overfull_boxes': 0,
                              'sha256': sha(path.read_bytes())})
    assert len(artifacts) == 6
    results = {}
    for kind in ('lecture', 'tutorial'):
        path = ROOT / kind / 'verification-results.json'
        data = json.loads(path.read_text())
        assert data.get('status') in ('passed', 'pass', 'ok'), (kind, data.get('status'))
        results[kind] = data
        assert (ROOT / kind / 'coverage.json').is_file()
        assert (ROOT / kind / 'review-gaps.json').is_file()
    report = {'status': 'passed', 'weeks': [2], 'source_files_unchanged': len(generation['sources']),
              'pdfs_verified': len(artifacts), 'pdf_pairs': 3, 'artifacts': artifacts,
              'preserved_lecture_reference_pages': 62, 'preserved_tutorial_pages': 15,
              'authored_checks': results,
              'visual_review': 'See pdf-review/ and the reviewed artifact handoff. Complete this field only after visual inspection.',
              'human_source_review_required': True, 'later_weeks_started': [],
              'next_week_requires_user_permission': True}
    (ROOT / 'final-verification.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({key: value for key, value in report.items() if key not in ('artifacts', 'authored_checks')}, indent=2))


if __name__ == '__main__':
    main()

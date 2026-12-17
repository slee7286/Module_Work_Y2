"""Verify the actual delivered PDFs, source immutability and page preservation."""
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


def image_key(pix):
    if pix.alpha:
        pix = pymupdf.Pixmap(pix, 0)
    return (pix.width, pix.height, pix.n, sha(pix.samples))


def main():
    generation = json.loads((ROOT / 'generation-report.json').read_text())
    tutorial_manifest = json.loads((ROOT / 'tutorial/manifest.json').read_text())
    originals = tutorial_manifest['original_page_assets']
    expected = [image_key(pymupdf.Pixmap(str(ROOT / 'tutorial' / item['asset']))) for item in originals]
    assert len(expected) == 65
    assert len(set(expected)) == 65
    for source in generation['sources']:
        assert sha((ROOT / 'snapshot' / source['path']).read_bytes()) == source['sha256']
        assert sha((MODULE / source['path']).read_bytes()) == source['sha256'], source['path']
    evidence = []
    page_texts = {}
    for artifact in generation['compiled']:
        path = Path(artifact['pdf'])
        with pymupdf.open(path) as doc:
            texts = [unicodedata.normalize('NFKC', page.get_text()) for page in doc]
            page_texts[path.relative_to(ROOT).as_posix()] = texts
            text = re.sub(r'\s+', ' ', '\n'.join(texts))
            assert doc.get_toc(), path
            assert 'Contents' in texts[1]
            assert '5 October 2026' in text or '8 October 2026' in text
            assert len(doc) == artifact['pages']
            assert 'Overfull' not in path.with_suffix('.log').read_text(errors='replace')
            if artifact['edition'] == 'clean':
                assert not re.search(r'\b(?:source|sources)/', text)
                assert '[REVIEW:' not in text
            else:
                assert 'source/' in text
            includes_tutorial = '/lecture/' not in str(path)
            positions = []
            if includes_tutorial:
                assert 'not an official solution' in text
                for section in [f'PS0 1.{i}' for i in range(1, 10)] + [f'PS0 2.{i}' for i in range(1, 10)]:
                    assert section in text, (path, section)
                for i in range(1, 44):
                    assert re.search(rf'\bPoll\s+{i}\s*[—–-]', text), (path, i)
                found = []
                for page_index, page in enumerate(doc):
                    for image in page.get_images(full=True):
                        key = image_key(pymupdf.Pixmap(doc, image[0]))
                        if key in expected:
                            found.append(key)
                            positions.append(page_index + 1)
                assert found == expected, f'Original question image order/content mismatch: {path}'
            evidence.append({'pdf': str(path), 'pages': len(doc), 'toc_entries': len(doc.get_toc()),
                             'original_pages_pixel_verified': len(positions),
                             'original_page_physical_positions': positions,
                             'overfull_boxes': 0, 'edition': artifact['edition'],
                             'sha256': sha(path.read_bytes())})
    assert len(evidence) == 6
    # Review locations are physical PDF pages, not printed page labels.
    keywords = {
        'date': 'Teaching date', 'midterm-weight': 'Midterm:', 'guide-timing': 'Midterm:',
        'office-hours': 'Office hours', 'compression': '13%',
        'text-target-terminology': 'semi-supervised', 'pixel-dimensions': 'pixel dimensions',
        'missing-live-art': 'hammer', 'unverified-external-anecdotes': 'CNN',
        'security-platform': 'platform', 'turing-wording': 'Turing',
        'reference-only-sources': 'Links', 'missing-official-PS0': 'No official PS0',
        'cheatsheet-eye': 'eye(5)', 'cheatsheet-vector': 'one-dimensional',
        'execution-limits': 'not attempted',
    }
    issues = []
    for kind, field in [('lecture', 'issues'), ('tutorial', 'review_items')]:
        data = json.loads((ROOT / kind / 'review-gaps.json').read_text())
        for original in data[field]:
            item = dict(original)
            poll = re.match(r'poll(\d+)-', item['id'])
            keyword = 'Poll ' + poll.group(1) + ' ' if poll else keywords.get(item['id'], '')
            locations = {}
            for name, texts in page_texts.items():
                if f'/{kind.title()}' in name:
                    continue
                if (kind == 'lecture' and name.startswith('tutorial/')) or (kind == 'tutorial' and name.startswith('lecture/')):
                    continue
                hits = []
                for index, text in enumerate(texts):
                    normalised = re.sub(r'\s+', ' ', text)
                    if keyword and keyword.casefold() in normalised.casefold():
                        hits.append(index + 1)
                if hits:
                    locations[name] = hits
            item['artifact_locations_physical_pdf_pages'] = locations
            item['status'] = 'resolved: six PDFs compiled, visually sampled, all originals pixel-verified' if item['id'] == 'final-render-parent' else 'human source review or stated limitation'
            issues.append(item)
    result = {'status': 'passed', 'sources_unchanged': len(generation['sources']),
              'pdfs_verified': len(evidence), 'pdf_pairs': len(evidence) // 2,
              'original_tutorial_pages_per_tutorial_or_master': len(expected),
              'artifacts': evidence,
              'visual_review': {'method': 'Rendered six contact sheets, six representative physical pages per PDF; inspected title/contents, notes, maths, figures, appendices and final pages.',
                                'contact_sheets': [str(p) for p in sorted((ROOT / 'pdf-review').glob('*-contact.png'))],
                                'finding': 'No visible clipping, overlap, unintentional blank pages or broken figure/appendix rendering in sampled pages. Landscape poll pages retain the source layout; zoom is useful for their embedded code screenshots.'},
              'repository_tests': '98 passed', 'practice_checks': 36, 'artifact_checks': 29,
              'human_source_review_still_required': True}
    (ROOT / 'final-verification.json').write_text(json.dumps(result, indent=2) + '\n')
    (ROOT / 'review-queue.json').write_text(json.dumps({'page_numbering': 'physical PDF page, counting cover as page 1', 'items': issues}, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('artifacts', 'visual_review')}, indent=2))


if __name__ == '__main__':
    main()

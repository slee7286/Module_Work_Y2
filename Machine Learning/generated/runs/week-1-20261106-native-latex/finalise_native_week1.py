"""Record final native-revision review evidence without altering the original run."""
from pathlib import Path
import json
import re
import pymupdf

RUN = Path(__file__).resolve().parent
OLD = RUN.parent / 'week-1-20261105'


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')


def main():
    path = RUN / 'native-final-verification.json'
    verification = json.loads(path.read_text())
    assert verification['status'] == 'passed'
    markers = re.compile(r'(Problem Set 0|Tutorial 1 poll), original PDF page\s+(\d+)\.')
    page_map = []
    flags = []
    for artifact in verification['artifacts']:
        pdf = Path(artifact['pdf'])
        with pymupdf.open(pdf) as doc:
            for i, page in enumerate(doc):
                text = page.get_text()
                for match in markers.finditer(text):
                    page_map.append({'pdf': str(pdf.relative_to(RUN)), 'physical_pdf_page': i + 1,
                                     'source_kind': match[1], 'original_source_page': int(match[2])})
                for match in re.finditer(r'\[REVIEW:\s*(.*?)\]', text, re.S):
                    flags.append({'pdf': str(pdf.relative_to(RUN)), 'physical_pdf_page': i + 1,
                                  'review_text': re.sub(r'\s+', ' ', match[1])})
    assert len(page_map) == 65 * 4
    queue = {'page_numbering': 'Physical PDF pages; cover = 1', 'current_review_flags': flags,
             'native_original_page_locations': page_map,
             'source_issues': {
                 'lecture': json.loads((OLD / 'lecture/review-gaps.json').read_text()),
                 'tutorial': json.loads((OLD / 'tutorial/review-gaps.json').read_text()),
                 'native_ps0': json.loads((RUN / 'native-ps0/review-gaps.json').read_text()),
                 'native_polls': json.loads((RUN / 'native-polls/review-gaps.json').read_text()),
             },
             'baseline_coverage_ledgers': [str(OLD / 'lecture/coverage.json'), str(OLD / 'tutorial/coverage.json')],
             'note': 'Baseline coverage/source issues are retained as historical evidence, not stale physical PDF-page mappings. Use current_review_flags and native_original_page_locations for this revised run.'}
    save(RUN / 'review-queue.json', queue)
    verification['visual_review'] = {
        'status': 'completed for representative final rendered pages in all six PDFs',
        'artifacts': [str(p) for p in sorted((RUN / 'pdf-review').glob('*-contact.png'))],
        'detail': 'Inspected covers, contents, all five reconstructed lecture figure panels, native PS0 questions/code/table and poll options/plots/final diagnostic context; enlarged PS0 p.15 checked for source curly quotes and fraction glyphs. No observed clipping/overlap. All 65 native appendix blocks independently matched final selectable content in all four relevant PDFs.'}
    verification['full_page_source_screenshots_embedded'] = 0
    verification['original_version_preserved'] = str(OLD)
    save(path, verification)
    report_path = RUN / 'generation-report.json'
    report = json.loads(report_path.read_text())
    report.update({'status': 'completed-verified-native-latex-revision-requiring-human-source-review',
                   'verification': str(path), 'review_queue': str(RUN / 'review-queue.json')})
    save(report_path, report)
    history_path = Path('/home/siheon/projects/OneDrive/note-feedback/edits.json')
    history = json.loads(history_path.read_text())
    entry = next(x for x in history['entries'] if x['id'] == 'week-1-native-latex-reproduction')
    entry['status'] = 'applied'
    if not any(x['action'] == 'native_revision_verified' for x in entry['events']):
        entry['events'].append({'action': 'native_revision_verified',
                                'detail': 'Six revised PDFs compiled, with no overfull boxes or missing glyphs. Reconstructed all 22 PS0 pages, 43 poll pages and five lecture panels. Final selectable native appendix content matched standalone reconstructions across both tutorial and master editions; all embedded images match only the six original lecture graphics and one cropped scatterplot asset. Final rendered samples inspected. Original run and source files preserved; reconstructed source rather than recovered original TeX. Existing factual conflicts and missing-official-answer labels remain explicit.',
                                'artifacts': [str(report_path), str(path), str(RUN / 'review-queue.json')]})
    save(history_path, history)
    print(json.dumps({'status': report['status'], 'pdf_count': len(report['compiled']),
                      'native_source_page_mappings': len(page_map), 'current_review_flag_locations': len(flags),
                      'history_status': entry['status']}, indent=2))


if __name__ == '__main__':
    main()

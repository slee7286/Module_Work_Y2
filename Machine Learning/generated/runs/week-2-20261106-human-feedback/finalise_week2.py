"""Map Week 2 review issues and close this week's verified permission-gated run."""
from pathlib import Path
import json
import re
import unicodedata

import pymupdf

RUN = Path(__file__).resolve().parent
MODULE = RUN.parents[2]


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')


def normalise(text):
    text = unicodedata.normalize('NFKC', text).casefold()
    return re.sub(r'[^a-z0-9]+', '', text)


def main():
    verification_path = RUN / 'final-verification.json'
    verification = json.loads(verification_path.read_text())
    assert verification['status'] == 'passed'
    assert len(verification['artifacts']) == 6
    documents = {}
    for artifact in verification['artifacts']:
        with pymupdf.open(artifact['pdf']) as doc:
            documents[Path(artifact['pdf']).relative_to(RUN).as_posix()] = [normalise(page.get_text()) for page in doc]
    issues = []
    for kind, field in [('lecture', 'issues'), ('tutorial', 'entries')]:
        path = RUN / kind / 'review-gaps.json'
        data = json.loads(path.read_text())
        for entry in data[field]:
            query = entry.get('output_quote') or entry.get('body_locator', '')
            fallback = entry.get('output_heading', '')
            mapping = {}
            for name, texts in documents.items():
                if name.startswith('tutorial/' if kind == 'lecture' else 'lecture/'):
                    continue
                needle = normalise(query)
                hits = [i + 1 for i, text in enumerate(texts) if needle and needle in text]
                if not hits and fallback:
                    needle = normalise(fallback)
                    hits = [i + 1 for i, text in enumerate(texts) if needle in text]
                if hits:
                    mapping[name] = hits
            entry['output_pdf_physical_pages'] = mapping
            entry['output_page_mapping'] = 'Physical PDF pages, cover counted as page 1; quote/heading matched in final rendered PDF text.'
            issues.append({'component': kind, **entry})
        save(path, data)
    save(RUN / 'review-queue.json', {'page_numbering': 'Physical PDF page; cover = 1', 'issues': issues})
    verification['visual_review'] = {
        'status': 'sampled visual inspection completed',
        'method': 'Six actual compiled PDFs; six rendered representative pages each, including covers, contents, authored maths/code, source appendices and final pages.',
        'contact_sheets': [str(p) for p in sorted((RUN / 'pdf-review').glob('*-contact.png'))],
        'finding': 'No visible clipping or overlap in sampled authored pages. Heading-only Notes pages are intentional original source pages, not missing rendered content. Clipped supplied official chatbot code remains an explicitly recorded source limitation.',
    }
    verification['repository_tests'] = '104 passed'
    verification['lecture_checks_passed'] = 29
    verification['tutorial_checks_passed'] = 92
    save(verification_path, verification)
    report_path = RUN / 'generation-report.json'
    report = json.loads(report_path.read_text())
    report['status'] = 'completed-verified-draft-requiring-human-source-review'
    report['final_verification'] = str(verification_path)
    report['review_queue'] = str(RUN / 'review-queue.json')
    report['next_week_requires_user_permission'] = True
    save(report_path, report)
    campaign_path = MODULE / 'generated/week-2-to-5-campaign-20261106.json'
    campaign = json.loads(campaign_path.read_text())
    campaign['weeks']['2'].update({'status': 'completed_verified', 'run': str(RUN), 'verification': str(verification_path)})
    campaign['current_authorised_week'] = None
    campaign['next_permission_question'] = 'May I generate week 3 now?'
    assert all(campaign['weeks'][str(n)]['status'] == 'awaiting_permission' for n in (3, 4, 5))
    save(campaign_path, campaign)
    history_path = Path('/home/siheon/projects/OneDrive/note-feedback/edits.json')
    history = json.loads(history_path.read_text())
    entry = next(item for item in history['entries'] if item['id'] == 'week-2-to-5-permission-gates')
    if not any(event['action'] == 'week_2_completed_verified' for event in entry['events']):
        entry['events'].append({'action': 'week_2_completed_verified',
                                'detail': 'Week 2 finished: six PDFs built, no overfull boxes, representative rendered pages inspected, 62 lecture-reference and 15 tutorial source pages pixel-verified in both editions/masters; 29 lecture and 92 tutorial checks passed. Weeks 3-5 remain unstarted and require fresh permission.',
                                'artifacts': [str(report_path), str(verification_path), str(campaign_path)]})
    save(history_path, history)
    print(json.dumps({'week_2': campaign['weeks']['2']['status'], 'later_weeks': {n: campaign['weeks'][n]['status'] for n in ('3', '4', '5')},
                      'pdf_count': len(report['compiled']), 'review_issue_count': len(issues),
                      'unmapped_issue_ids': [x['id'] for x in issues if not x['output_pdf_physical_pages']]}, indent=2))


if __name__ == '__main__':
    main()

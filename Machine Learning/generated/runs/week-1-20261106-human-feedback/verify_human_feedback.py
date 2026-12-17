"""Acceptance checks for all distinct human requests, using the final PDFs."""
from pathlib import Path
import hashlib
import json
import re
import unicodedata
import pymupdf

RUN = Path(__file__).resolve().parent
REPO = Path('/home/siheon/projects/module-knowledge')


def text(path):
    with pymupdf.open(path) as doc:
        return unicodedata.normalize('NFKC', ' '.join(' '.join(page.get_text() for page in doc).split()))


def main():
    clean_path = RUN / 'lecture/Machine_Learning_Week_1_Lecture.pdf'
    full_path = RUN / 'lecture/Machine_Learning_Week_1_Lecture_FULL.pdf'
    clean, full = text(clean_path), text(full_path)
    checks = {}
    checks['principle_not_incidental_visuals'] = all(s not in clean for s in ['Prompt-refinement example', 'High-stakes verification examples']) and all(s in clean for s in ['AI can produce plausible but misleading answers', 'Use your intelligence to guide AI', 'do due diligence'])
    labels = {'A child:': 'not explicitly programmed', 'Command-type military tactics:': 'explicitly programmed', 'Mission-type tactics:': 'not explicitly programmed', 'ELIZA (Weizenbaum, 1966):': 'explicitly programmed', 'ChatGPT:': 'not explicitly programmed'}
    checks['every_example_explicitly_classified'] = all(expected in clean.split(start, 1)[1][:90] for start, expected in labels.items())
    provenance = ['The second transcript identifies this as Problem Set 1, problem 4.', 'The first delivery’s tentative', 'the actual training systems are not documented in the supplied files', 'No further formal definition of deep learning is developed in this lecture']
    checks['nonessential_provenance_full_only'] = all(s not in clean and s in full for s in provenance)
    checks['lecturer_business_term'] = 'Business reasoning — enshittification' in clean
    checks['direct_reinforcement_learning_explanation'] = 'The aim is optimal dynamic decision-making; getting better at a game is one example.' in clean and 'The slide describes getting better at a game' not in clean
    for path in (clean_path, full_path):
        found = []
        with pymupdf.open(path) as doc:
            for i, page in enumerate(doc):
                matches = page.search_for('Tower compression example')
                if matches:
                    images = page.get_image_info()
                    found.append({'physical_page': i + 1, 'image_count_above_text': sum(image['bbox'][3] < matches[0].y0 for image in images)})
        checks[f'original_photos_above_explanation:{path.name}'] = len(found) == 1 and found[0]['image_count_above_text'] >= 2
    ledger = json.loads((RUN / 'practice-pairing.json').read_text())
    markers = {'PS0': lambda n: rf'Problem Set 0, original PDF page {n}\\.', 'Tutorial 1 poll': lambda n: rf'Tutorial 1 poll, original PDF page {n}\\.'}
    for component in ('tutorial', ''):
        for suffix in ('', '_FULL'):
            stem = 'Machine_Learning_Week_1' + ('_Tutorial' if component else '') + suffix
            path = RUN / component / (stem + '.pdf')
            s = text(path)
            # Build exact expected Q/A order, allowing a multi-page question before one answer.
            sequence = []
            for pair in ledger['pairs']:
                positions = []
                prefix = 'Problem Set 0' if pair['source'] == 'PS0' else 'Tutorial 1 poll'
                for n in pair['source_pages']:
                    needle = f'{prefix}, original PDF page {n}.'
                    assert s.count(needle) == 1, (path, needle)
                    positions.append(s.index(needle))
                after = s.index('Worked practice answer', positions[-1])
                sequence.extend(positions + [after])
            checks[f'61_complete_question_answer_pairs:{path.name}'] = len(ledger['pairs']) == 61 and sequence == sorted(set(sequence))
            checks[f'original_question_order:{path.name}'] = all(s.index(f'Problem Set 0, original PDF page {n}.') < s.index(f'Problem Set 0, original PDF page {n+1}.') for n in range(1, 22))
    current = (REPO / 'Human Suggested Changes.txt').read_bytes()
    checks['feedback_not_changed_again_during_build'] = current == (RUN / 'feedback-updated.txt').read_bytes()
    checks['all_native_final_pdf_checks_passed'] = json.loads((RUN / 'native-final-verification.json').read_text())['status'] == 'passed'
    failures = [name for name, passed in checks.items() if not passed]
    result = {'status': 'passed' if not failures else 'failed', 'feedback_entries': 10, 'distinct_requests': 9,
              'feedback_sha256': hashlib.sha256(current).hexdigest(), 'checks': checks, 'failures': failures}
    (RUN / 'human-feedback-verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
    assert not failures


if __name__ == '__main__':
    main()

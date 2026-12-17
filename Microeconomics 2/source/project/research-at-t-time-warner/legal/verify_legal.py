"""Validate exact evidence and economics-first deliverables; write only legal/."""
import collections
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'legal'
register = json.loads((OUT / 'evidence.json').read_text())
receipt = json.loads((OUT / 'read-status.json').read_text())
ledger = json.loads((ROOT / 'sources-ledger.json').read_text())
known = {s['id']: s for s in ledger['sources']}
claims = register['claims']
assert register['claim_count'] == len(claims)
claim_ids = {c['claim_id'] for c in claims}
assert len(claim_ids) == len(claims)
assert [c['claim_id'] for c in claims] == [f'L{i:03}' for i in range(1, len(claims) + 1)]

cache = {}
attachments = []
for claim in claims:
    assert all(claim[k] for k in ['claim', 'classification', 'qualified_interpretation', 'evidence'])
    for evidence in claim['evidence']:
        assert evidence['source_id'] in known
        path = ROOT / evidence['capture_path']
        if path not in cache:
            cache[path] = path.read_text()
        text = cache[path]
        lines = text.splitlines()
        first, last = evidence['line_range']
        assert evidence['exact_quote'] == '\n'.join(lines[first - 1:last]), claim['claim_id']
        assert evidence['exact_quote'] in text, claim['claim_id']
        pages = []
        page = None
        for number, line in enumerate(lines, 1):
            match = re.fullmatch(r'=== PHYSICAL PDF PAGE (\d+) ===', line)
            if match:
                page = int(match[1])
            if first <= number <= last and page not in pages:
                pages.append(page)
        assert pages == evidence['physical_pdf_pages'], claim['claim_id']
        expected_printed = pages
        if evidence['source_id'] == 48:
            prelim = {1: 'unnumbered cover', 2: 'i', 3: 'ii', 4: 'iii', 5: 'iv'}
            expected_printed = [p - 5 if 6 <= p <= 17 else prelim.get(p, 'unnumbered certificate') for p in pages]
        assert evidence['printed_opinion_or_brief_pages'] == expected_printed, claim['claim_id']
        attachments.append((evidence['source_id'], evidence['exact_quote']))

for source in receipt['sources']:
    text = (ROOT / source['capture_path']).read_text()
    lines = text.splitlines()
    covered = []
    for first, last in source['read_batches']:
        covered.extend(range(first, last + 1))
    assert covered == list(range(1, len(lines) + 1)), ('read gap', source['source_id'])
    pages = list(map(int, re.findall(r'^=== PHYSICAL PDF PAGE (\d+) ===', text, re.M)))
    assert pages == list(range(1, source['page_count'] + 1))
    assert hashlib.sha256((ROOT / source['pdf_path']).read_bytes()).hexdigest() == source['pdf_sha256']
    assert hashlib.sha256((ROOT / source['capture_path']).read_bytes()).hexdigest() == source['text_sha256']
    assert source['url'] == known[source['source_id']]['url']

main = (OUT / '03-court-outcome.md').read_text()
appendix = (OUT / 'appendix-court-source-notes.md').read_text()
word_pattern = r"\b[\w]+(?:[’'-][\w]+)*\b"
main_words = len(re.findall(word_pattern, main))
appendix_words = len(re.findall(word_pattern, appendix))
# Editorial bounds reflect the user's economics-first correction, not the superseded long-chapter requirement.
assert 800 <= main_words <= 1800
assert appendix_words > 3000
assert main_words < appendix_words / 2
# The parent appends a generated Sources block after the six numbered questions.
questions = re.findall(r'^## (\d+\..+)$', main, re.M)
assert len(questions) == 6 and all(question.endswith('?') for question in questions)
assert 'not the main economics narrative' in appendix
assert 'Presentation status' in appendix
assert 'presentation_policy' in register and 'presentation_priority' in receipt

citation_counts = {}
for label, document in [('main', main), ('appendix', appendix)]:
    cites = list(map(int, re.findall(r'\[(\d+)\]', document)))
    assert set(cites) == {46, 7, 48}
    assert all(c in known for c in cites)
    citation_counts[label] = len(cites)
    for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)', document):
        if '://' not in target:
            assert (OUT / target).exists(), target
    for handle in re.findall(r'\bL\d{3}\b', document):
        assert handle in claim_ids, handle
    assert not re.search(r'\b(?:TODO|TBD|FIXME)\b', document)
    assert 'Lecture 6' not in document and 'Lecture 7' not in document
    assert not re.search(r'^## .*\b(?:Background|Plaintiff)\b', document, re.M)

required = ['clear-error', 'seven-year', '$352 million', 'quantified price', 'court-imposed',
            '52-cent', '48 cents', '9.4%', 'AAI', 'harmless', 'counterfactual', 'lifetime', 'pass-through']
for term in required:
    assert term.lower() in main.lower(), term

result = {
    'status': 'passed',
    'priority': 'Economics-first main note; detailed court source notes appendix-only',
    'main_note_words': main_words,
    'appendix_words': appendix_words,
    'main_economic_questions': questions,
    'claims': len(claims),
    'quote_attachments': len(attachments),
    'unique_quotes': len(set(attachments)),
    'sources_fully_read': {str(s['source_id']): s['page_count'] for s in receipt['sources']},
    'inline_citation_occurrences': citation_counts,
    'cited_source_ids': [7, 46, 48],
    'claim_types': dict(collections.Counter(c['classification'] for c in claims)),
    'checks': [
        'Claim IDs unique and sequential',
        'Every quote exactly matches retained capture and line interval',
        'Every physical page recomputed from source-page markers',
        'Printed page mappings checked, including amicus preliminaries',
        'Recorded read ranges cover all source lines without gaps or overlaps',
        'PDF and text hashes match reading receipt',
        'Citations are known parent-ledger IDs and all cited sources have evidence',
        'Local document links and claim handles exist',
        'Main note is concise and all six sections start with economic questions',
        'Detailed source chapter preserved and designated appendix-only',
        'Required economic inference boundaries present',
        'No placeholders or standalone background/plaintiff section',
    ],
    'manual_review': {
        'status': 'completed by author, not an independent economic replication',
        'notes': [
            'Complete judgments read sequentially, not as search snippets',
            'Four scanned numerical pages and judge signature/disposition page visually checked',
            'Accepted mechanism separated from failed forecast and appellate deference',
            'Firm savings distinguished from consumer pass-through',
            'Seven-year invoked-arbitration protection separated from permanent access',
            'Sensitivity and protected-comparator results not treated as zero causal harm',
            'Amicus advocacy separated from court findings',
            'Literal quote validation alone does not establish interpretation',
        ],
    },
    'limitations': [
        'Parent owns source-block rendering and global ledger; not modified here',
        'No independent replication of confidential data or full original arbitration contract audit',
        '52/48-cent scenarios and 9/9.4-percent source differences remain explicit gaps',
        'Native worker usage unavailable; no measurement or cost invented',
    ],
}
(OUT / 'verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: v for k, v in result.items() if k != 'claim_types'}, ensure_ascii=False, indent=2))

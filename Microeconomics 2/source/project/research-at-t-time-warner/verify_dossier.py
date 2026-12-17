"""Final deterministic integrity checks for the economics research dossier.

This does not claim to prove economic identification or replicate empirical work.
It reads retained captures, verifies evidence slices and citations, and writes
explicit coverage/verification receipts. No network, no supplied teaching code.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import re
import subprocess
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
HELPER = Path('/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py')
checks = []
def check(name, condition):
    if not condition:
        raise AssertionError(name)
    checks.append(name)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def before_sources(text):
    return re.split(r'^## Sources\s*$', text, maxsplit=1, flags=re.M)[0].rstrip()

ledger = json.loads((ROOT / 'sources-ledger.json').read_text())
byid = {s['id']: s for s in ledger['sources']}
check('Unique source IDs', len(byid) == len(ledger['sources']))
manifest = json.loads((ROOT / 'dossier-manifest.json').read_text())
for artifact in manifest['artifacts']:
    check('Final artifact hash ' + artifact['path'], sha(ROOT / artifact['path']) == artifact['sha256'])

module = json.loads((ROOT / 'module/read-coverage.json').read_text())
planning_revisions = []
for item in module['inputs']:
    path = Path(item['path'])
    if item['id'] == 'research_plan':
        # Progress checkboxes and the user's economics-priority clarification are
        # deliberate post-reading revisions, not a changed teaching dependency.
        planning_revisions.append({'path': str(path), 'read_version_sha256': item['sha256'],
                                   'current_sha256': sha(path),
                                   'note': 'Mutable parent-owned plan; not an immutable course source.'})
        check('Current plan retains scope and economics priority',
              all(term in path.read_text() for term in ['Lecture 6 & 7', 'central research is economics']))
        continue
    check('Unchanged assigned input ' + item['id'], sha(path) == item['sha256'])
    lines = path.read_text().splitlines() if path.suffix.lower() not in ['.pdf'] else None
    if lines is not None:
        check('Assigned input line count ' + item['id'], len(lines) == item['line_count'])
    intervals = item['full_read_ranges']
    covered = set()
    for a, b in intervals:
        covered.update(range(a, b + 1))
    check('Complete recorded assigned-input coverage ' + item['id'], covered == set(range(1, item['line_count'] + 1)))

cache = {}
external = json.loads((ROOT / 'combined-evidence.json').read_text())
check('Combined external claim count', external['claim_count'] == len(external['claims']) == 213)
check('Unique external claim IDs', len({c['id'] for c in external['claims']}) == len(external['claims']))
quote_pairs = set()
for c in external['claims']:
    for q in c['evidence']:
        path = Path(q['capture'])
        text = cache.setdefault(str(path), path.read_text())
        a, b = q['line_range']
        check('Exact quote slice ' + c['id'], q['exact_quote'] == '\n'.join(text.splitlines()[a-1:b]))
        check('Known evidence source ' + c['id'], q['source_id'] in byid)
        check('Evidence physical pages ' + c['id'], bool(q['physical_pdf_pages']) and all(isinstance(x, int) for x in q['physical_pdf_pages']))
        quote_pairs.add((q['source_id'], q['exact_quote']))

chapter = json.loads((ROOT / 'module/chapter-claim-register.json').read_text())
chapter_text = Path(chapter['source_path']).read_text()
chapter_lines = chapter_text.splitlines()
chapter_passages = 0
for c in chapter['claims']:
    for passage in c['chapter_locators']:
        a, b = passage['markdown_lines']
        check('Exact chapter passage ' + c['id'], passage['exact_source_text'] == '\n'.join(chapter_lines[a-1:b]))
        chapter_passages += 1
review = json.loads((ROOT / 'chapter-claim-review.json').read_text())
check('All70chapter claims have bounded dispositions', len(review['claims']) == 70 and {c['id'] for c in review['claims']} == {c['id'] for c in chapter['claims']})
check('All97chapter passages preserved', chapter_passages == 97)
check('All51restored endnotes preserved', chapter['endnote_count'] == 51 and len(chapter['endnote_index']) == 51)

# Original full/partial readings are combined without upgrading one worker's partial read.
coverage = {}
econ_coverage = json.loads((ROOT / 'economics/read-coverage.json').read_text())
mapping = manifest['source_mapping']
for s in econ_coverage['sources']:
    sid = mapping[s['source_id']] if s['source_id'].startswith('E') else int(s['source_id'])
    check('Unchanged economic capture ' + str(sid), sha(Path(s['path'])) == s['sha256'])
    coverage[sid] = {'source_id': sid, 'url': byid[sid]['url'], 'status': s['status'], 'records': [s]}
for s in json.loads((ROOT / 'legal/read-status.json').read_text())['sources']:
    sid = s['source_id']
    check('Unchanged court/amicus capture ' + str(sid), sha(ROOT / s['capture_path']) == s['text_sha256'])
    if sid not in coverage:
        coverage[sid] = {'source_id': sid, 'url': byid[sid]['url'], 'records': []}
    coverage[sid]['status'] = 'full sequential body read'
    coverage[sid]['records'].append(s)
coverage[55] = {'source_id': 55, 'url': byid[55]['url'], 'status': 'targeted partial original-report passages; not full192pages',
                'records': json.loads((ROOT / 'integration-receipt.json').read_text())['primary_supplement_claims']}
coverage[56] = {'source_id': 56, 'url': byid[56]['url'], 'status': 'full native module body read by module worker',
                'records': [x for x in module['inputs'] if x['path'].endswith('/body.tex')]}

attempts = json.loads((ROOT / 'capture-register-parent.json').read_text())['captures']
normal = lambda u: u.split('#')[0].rstrip('/')
parent_queries = json.loads((ROOT / 'query-register-parent.json').read_text())['queries']
worker_queries = json.loads((ROOT / 'economics/query-log.json').read_text())
worker_dispositions = json.loads((ROOT / 'economics/query-dispositions.json').read_text())
entries = []
for i, query in enumerate(parent_queries, 1):
    for url in query['returned_urls']:
        same = [c for c in attempts if normal(c.get('url', '')) == normal(url)]
        sids = [sid for sid, source in byid.items() if normal(source['url']) == normal(url)]
        if any(sid in coverage for sid in sids):
            status = '; '.join(coverage[sid]['status'] for sid in sids if sid in coverage)
        elif same:
            status = 'capture attempted; not used as fully read substantive evidence; consult attempt diagnostics'
        else:
            status = 'discovery/metadata lead only; body not opened or no matching capture receipt; not substantive evidence'
        entries.append({'query': query['query'], 'owner': 'parent', 'url': url, 'disposition': status,
                        'matching_attempts': same, 'source_ids': sids})
for entry in worker_dispositions['entries']:
    entries.append(dict(entry, owner='economics'))
query_count = len({x['query'] for x in parent_queries + worker_queries})
check('Bounded query coverage', query_count == 20 and query_count <= 30)
check('Every returned URL entry has a disposition', len(entries) == 96 and all(e['disposition'] for e in entries))
coverage_receipt = {'recorded_at': datetime.now(timezone.utc).isoformat(), 'distinct_queries': query_count,
                    'parent_queries': len(parent_queries), 'economics_queries': len(worker_queries),
                    'returned_url_entries': len(entries), 'unique_result_urls': len({e['url'] for e in entries}),
                    'source_read_status': list(coverage.values()), 'query_result_dispositions': entries,
                    'parent_capture_attempt_records': attempts,
                    'limits': 'Metadata, download, excerpt, full read, and causal replication are different. No claim of exhaustive literature search.'}
(ROOT / 'research-coverage.json').write_text(json.dumps(coverage_receipt, indent=2, ensure_ascii=False) + '\n')

citation_results = []
paths = [ROOT / a['path'] for a in manifest['artifacts'] if a['path'].endswith('.md')]
for path in paths:
    text = path.read_text()
    check('No leaked worker citation namespace ' + path.name, not re.search(r'\[E\d+\]', text))
    check('One generated Sources block ' + path.name, len(re.findall(r'^## Sources\s*$', text, re.M)) == (0 if path.name in ['chapter-claim-review.md', 'README.md'] else 1))
    # Literal retained-source excerpts contain links relative to their original
    # document, not links authored for the dossier. Fences keep them literal.
    link_text = re.sub(r'^(`{3,}|~{3,})[^\n]*\n.*?^\1[ \t]*$', '', text, flags=re.M | re.S)
    for dest in re.findall(r'\]\(([^)]+)\)', link_text):
        parts = urlsplit(dest)
        if parts.scheme in ['https', 'http', 'mailto'] or dest.startswith('#'):
            continue
        if parts.scheme == 'file':
            target = Path(unquote(parts.path))
        else:
            target = ROOT / unquote(dest.split('#')[0])
        check('Local link ' + path.name + ' → ' + dest, target.exists())
    citation_path = path
    citation_scope = 'complete authored document'
    if path.name == 'APPENDIX-EVIDENCE-EXCERPTS.md':
        # Footnotes/page brackets inside exact source text are not authored
        # citations. Check their literal integrity above; check index citations
        # on an explicitly saved, fenced-excerpt-free projection.
        projection = ROOT / '.verification' / 'evidence-index-citation-scope.md'
        projection.parent.mkdir(exist_ok=True)
        projection.write_text(link_text)
        citation_path = projection
        citation_scope = 'authored evidence index; exact fenced source quotations excluded, verified separately'
    result = subprocess.run(['python3', str(HELPER), '--ledger', str(ROOT / 'sources-ledger.json'),
                             'verify', str(citation_path), '--evidence'], capture_output=True, text=True)
    check('Evidence-backed citation verification ' + path.name, result.returncode == 0)
    citation_results.append({'path': path.name, 'scope': citation_scope, 'exit_code': result.returncode,
                             'report': result.stdout + result.stderr})

combined = before_sources((ROOT / 'AT-T-TIME-WARNER-RESEARCH-DOSSIER.md').read_text())
for i in range(1, len(manifest['chapters_in_reading_copy']) + 1):
    check('Combined reading-copy navigation anchor ' + str(i),
          f'](#part-{i})' in combined and f'<a id="part-{i}"></a>' in combined)
for name in manifest['chapters_in_reading_copy']:
    chapter_body = before_sources((ROOT / name).read_text())
    shifted = re.sub(r'^(#{1,5}) ', r'#\1 ', chapter_body, flags=re.M)
    check('Complete authored chapter in reading copy ' + name, shifted in combined)

for name in ['02-defendants-economic-case.md', '04-retrospective-evidence.md', '05-critical-evaluation.md']:
    text = (ROOT / name).read_text()
    check('Calculation output linked ' + name, 'calculation-results.json' in text)
check('Supplementary methods boundary', all(x in combined for x in ['supplementary', 'Nash bargaining', 'difference-in-differences']))
check('48/52cent discrepancy explicit', all(x in combined for x in ['48-cent', '52-cent']))
check('Lifetime-value units explicit', 'lifetime values' in combined)
check('Firm-consumer distinction explicit', '$352 million' in combined and 'not consumers' in combined)
check('Original report contract-awareness correction included', 'never recognised existing contracts' in combined)
check('No study replication claimed', 'not causally replicated' in combined)
calc = json.loads((ROOT / 'economics/calculation-results.json').read_text())
check('28original arithmetic assertions passed', calc['status'] == 'PASS' and calc['check_count'] == len(calc['checks']) == 28)
for i in [1, 2]:
    check('Original figure unchanged ' + str(i), (ROOT / 'assets' / f'chapter-figure-{i}.png').read_bytes() == (ROOT.parent / 'Chapter 5 - readable assets' / f'figure-{i}.png').read_bytes())

review_path = ROOT / 'review/independent-economics-review.json'
review_status = {'status': 'pending; separate independent review not yet consumed'}
if review_path.exists():
    report = json.loads(review_path.read_text())
    check('Initial independent review passed without blocking findings',
          report['passed'] is True and report['blocking_findings'] == [])
    for name in report['scope']:
        check('Initial independently reviewed chapter unchanged ' + name,
              sha(ROOT / name) == report['sha256'][name])
    check('Independent numerical probe contains47passing assertions',
          len(report['independent_calculation_probe']['checks']) == 47 and
          all(c['passed'] for c in report['independent_calculation_probe']['checks']))
    archived = ROOT / 'review/economics-evidence-before-locator-fix.json'
    check('Pre-fix evidence matches independent-review snapshot',
          sha(archived) == report['sha256']['economics/evidence.json'])
    before = json.loads(archived.read_text())
    after = json.loads((ROOT / 'economics/evidence.json').read_text())
    changes = []
    for old, new in zip(before['claims'], after['claims']):
        for field in old.keys() | new.keys():
            if old.get(field) != new.get(field):
                changes.append((new['claim_id'], field, old.get(field), new.get(field)))
    check('Only two independently identified locator fields changed',
          changes == [('ECON-C056', 'printed_page_locator', [23], [22]),
                      ('ECON-C057', 'printed_page_locator', [26], [25])])
    review_status = {'status': 'worker review passed; metadata correction and parent synthesis follow-up pending',
                     'path': str(review_path), 'scope': report['scope'], 'overall_complete': False,
                     'independent_arithmetic_assertions': 47, 'correction_delta': changes}
    follow_path = ROOT / 'review/parent-synthesis-review.json'
    if follow_path.exists():
        follow = json.loads(follow_path.read_text())
        check('Parent-synthesis follow-up passed without blocking findings',
              follow['passed'] is True and follow['blocking_findings'] == [])
        # The follow-up reviewer records its hash schema; parent adds the final
        # checked match/disposition receipt without rewriting the review.
        disposition_path = ROOT / 'review/final-review-disposition.json'
        if disposition_path.exists():
            disposition = json.loads(disposition_path.read_text())
            for name, expected in disposition['followup_reviewed_hashes'].items():
                check('Final follow-up reviewed artifact unchanged ' + name, sha(ROOT / name) == expected)
            check('Final review disposition has no unresolved findings',
                  disposition['unresolved_findings'] == [])
            review_status.update(status='both scoped reviews passed; correction closed; reviewed hashes verified',
                                 overall_complete=True, followup=str(follow_path), disposition=str(disposition_path),
                                 limits=disposition['review_limits'])

result = {'recorded_at': datetime.now(timezone.utc).isoformat(), 'status': 'PASS',
          'mutable_planning_revisions': planning_revisions,
          'mechanical_check_count': len(checks), 'checks': checks,
          'external_analysis_claims': len(external['claims']),
          'external_quote_attachments': sum(len(c['evidence']) for c in external['claims']),
          'unique_source_quote_pairs': len(quote_pairs),
          'chapter_assertions_reviewed': len(review['claims']), 'chapter_exact_passages': chapter_passages,
          'course_anchors': module['concept_map_anchor_count'],
          'original_arithmetic_checks': calc['check_count'],
          'reading_copy_words_excluding_sources': len(combined.split()),
          'query_count': query_count, 'citation_results': citation_results,
          'independent_review': review_status,
          'limits': ['Mechanical integrity does not prove every prose implication or empirical identification.',
                     'Original confidential models, survey data, full arbitration offer and case-specific causal outcomes not replicated.',
                     'Partial sources stay partial; original OCR artefacts retained in exact quotation fields.',
                     'Independent review scope/disposition recorded separately; not inferred from this PASS.']}
(ROOT / 'final-verification.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
print(json.dumps({k: v for k, v in result.items() if k not in ['checks', 'citation_results', 'independent_review']}, indent=2))

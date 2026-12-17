"""Verify the later-aftermath supplement without modifying reviewed research."""
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
from urllib.parse import unquote, urlsplit
import argparse
import hashlib
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--draft', action='store_true')
args = parser.parse_args()
checks = []

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def check(name, ok):
    checks.append({'name': name, 'passed': bool(ok)})
    if not ok:
        raise AssertionError(name)

text = (ROOT/'LATER-ECONOMIC-AFTERMATH.md').read_text()
ledger = json.loads((ROOT/'sources-ledger.json').read_text())['sources']
check('Unique source identifiers', len(ledger) == len({s['id'] for s in ledger}))
check('Unique source URLs', len(ledger) == len({s['url'] for s in ledger}))
sources = {s['id']: s for s in ledger}
claims = json.loads((ROOT/'evidence.json').read_text())['claims']
check('Unique evidence identifiers', len(claims) == len({q['id'] for q in claims}))
for q in claims:
    path = ROOT/q['capture']
    body = path.read_text()
    check('Exact capture hash '+q['id'], sha(path) == q['capture_sha256'])
    check('Exact quote slice '+q['id'], body[q['char_start']:q['char_end']] == q['exact_quote'])
    check('LF locator '+q['id'], body[:q['char_start']].count('\n')+1 == q['lf_line_start'])
    check('Evidence source exists '+q['id'], q['source_id'] in sources)
    quoted = [' '.join(x['text'].split()) for x in sources[q['source_id']].get('quotes', [])]
    check('Citation ledger retains selected quote '+q['id'], ' '.join(q['exact_quote'].split()) in quoted)

for q in json.loads((ROOT/'reused-primary-evidence.json').read_text()):
    check('Reused primary passage remains exact', q['exact_quote'] in (ROOT/q['capture']).read_text())

studies = json.loads((ROOT/'later-studies/evidence.json').read_text())
mapping = json.loads((ROOT/'later-study-integration.json').read_text())['source_id_map']
for q in studies['excerpts']:
    body = Path(q['source_text_path']).read_text()
    lines = body.splitlines(keepends=True)
    exact = ''.join(lines[q['line_start']-1:q['line_end']]).rstrip('\n')
    check('Later-study exact line slice '+q['excerpt_id'], exact == q['quote'])
    sid = mapping[str(q['source_id'])]
    attached = [' '.join(x['text'].split()) for x in sources[sid].get('quotes', [])]
    check('Later-study source remap and quote '+q['excerpt_id'], ' '.join(q['quote'].split()) in attached)
for s in studies['sources']:
    check('Later-study raw capture hash '+s['stem'], sha(Path(s['raw_path'])) == s['sha256'])
check('Bounded later-study query/source counts', len(studies['queries']) == 8 and len(studies['sources']) == 12)
worker_verification = json.loads((ROOT/'later-studies/verification.json').read_text())
check('Later-study verification passed', worker_verification['status'] == 'PASS')

for dest in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)', text):
    url = urlsplit(dest)
    if url.scheme or not url.path:
        continue
    check('Local document link '+dest, (ROOT/unquote(url.path)).resolve().exists())

baseline = json.loads((ROOT/'original-baseline.json').read_text())
for entry in baseline['original_artifacts']:
    check('Original dossier unchanged '+entry['path'], sha(ROOT.parent/entry['path']) == entry['sha256'])
for name, expected in baseline['extra_preserved'].items():
    check('Preserved follow-up/navigation/source file '+name, sha(ROOT.parent/name) == expected)

calc = json.loads((ROOT/'calculation-results.json').read_text())
for q in calc['checks']:
    old, new = Decimal(q['old']), Decimal(q['new'])
    check('Menu difference '+q['comparison'], new-old == Decimal(q['nominal_usd_change']))
    check('Menu rate '+q['comparison'], (new/old-1)*100 == Decimal(q['nominal_percent_change']))
    check('Menu inference qualification '+q['comparison'], q['causal_effect'] is False and q['quality_adjusted'] is False)

code_root = ROOT
for name in ['fetch.py', 'build_evidence.py', 'verify_extension.py']:
    compile((code_root/name).read_text(), name, 'exec')
check('Authoring and verification helper syntax', True)
helper = '/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py'
p = subprocess.run(['python3', helper, '--ledger', str(ROOT/'sources-ledger.json'), 'verify', str(ROOT/'LATER-ECONOMIC-AFTERMATH.md'), '--evidence'], capture_output=True, text=True)
check('Citation identities/source list/retained evidence gate', p.returncode == 0)

pending = 'will be integrated here before final delivery' in text
if not args.draft:
    check('Later-study research integrated', not pending)
    review = json.loads((ROOT/'review/independent-review.json').read_text())
    check('Independent review passed', review['passed'] is True and not review['blocking_findings'])
    for name, expected in review['reviewed_hashes'].items():
        check('Reviewed input unchanged '+name, sha(ROOT/name) == expected)

queries = json.loads((ROOT/'parent-query-register.json').read_text())
fetches = [json.loads(x) for x in (ROOT/'fetch-register.jsonl').read_text().splitlines()]
result = {'recorded_at': datetime.now(timezone.utc).isoformat(),
          'status': 'DRAFT — independent final review outstanding' if args.draft else 'PASS',
          'document_sha256': sha(ROOT/'LATER-ECONOMIC-AFTERMATH.md'),
          'words_excluding_sources': len(text.split('## Sources')[0].split()),
          'checks': checks, 'check_count': len(checks),
          'exact_parent_passages': len(claims), 'exact_later_study_passages': len(studies['excerpts']), 'parent_query_count': len(queries),
          'parent_fetch_attempt_count': len(fetches), 'parent_captured_count': sum(x['status']=='captured' for x in fetches),
          'citation_gate_output': p.stdout+p.stderr,
          'limits': ['Integrity and source-presence tests do not establish causal identification.',
                     'Annual reports are partially read; source dates differ by question.',
                     'Original confidential-data, contract and welfare-estimation gaps remain.',
                     'Draft mode intentionally does not grant independent semantic acceptance.']}
(ROOT/('draft-verification.json' if args.draft else 'verification-report.json')).write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n')
print(json.dumps({k:result[k] for k in ['status','words_excluding_sources','check_count','exact_parent_passages','parent_query_count','parent_fetch_attempt_count','parent_captured_count']}, indent=2))

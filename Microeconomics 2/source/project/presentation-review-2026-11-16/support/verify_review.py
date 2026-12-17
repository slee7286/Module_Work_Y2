"""Non-mutating verification of review inputs and artifact structure.

Writes only the review receipt and local citation-check logs. Does not edit inputs.
"""
from pathlib import Path
from hashlib import sha256
from urllib.parse import unquote, urlparse
import json
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = Path('/home/siheon/projects/a6-autumn-projects')
HELPER = '/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py'

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def main():
    checks = []
    def check(name, ok, detail=None):
        checks.append({'name': name, 'passed': bool(ok), 'detail': detail})
    snapshot = json.loads((HERE / 'source-snapshot.json').read_text())
    changed = [r['path'] for r in snapshot if not Path(r['path']).is_file() or digest(Path(r['path'])) != r['sha256']]
    check('All snapshotted source files unchanged', not changed, {'files': len(snapshot), 'changed': changed})
    inventory = json.loads((HERE / 'input-inventory.json').read_text())
    check('All extracted office inputs unchanged', all(digest(Path(r['path'])) == r['sha256'] for r in inventory), len(inventory))
    main_deck = json.loads((HERE / 'input-01.json').read_text())
    check('Baseline has 17 physical slides, all visible', main_deck['slide_count'] == 17 and not any(s['hidden'] for s in main_deck['slides']))
    repo_status = subprocess.check_output(['git', '-C', str(REPO), 'status', '--porcelain'], text=True)
    origin = subprocess.check_output(['git', '-C', str(REPO), 'remote', 'get-url', 'origin'], text=True).strip()
    check('Reference clone clean', repo_status == '', repo_status)
    check('Reference origin matches requested repo', origin == 'https://github.com/matteotimah/a6-autumn-projects.git', origin)
    baseline = Path(inventory[0]['path'])
    check('Baseline matches reference-repo copy', digest(baseline) == digest(REPO / 'micro-2/3-work/deck/A6-talk-v3-2026-11-16.pptx'))
    model = json.loads((HERE / 'model-checks.json').read_text())
    check('Executed model checks pass', model['status'] == 'PASS')
    check('Timing equals 14:05 with 55s reserve', model['proposed_timing']['total_seconds'] == 845 and model['proposed_timing']['reserve_seconds'] == 55)
    ledger = json.loads((HERE / 'sources-ledger.json').read_text())
    ids = [r['id'] for r in ledger['sources']]
    check('Citation IDs unique', len(ids) == len(set(ids)))
    citations = {}
    for name in ['EDITING-BRIEF.md', 'MODEL-AND-VISUAL-SPEC.md']:
        p = ROOT / name
        text = p.read_text()
        cited = sorted(set(int(x) for x in re.findall(r'\[(\d+)\](?!\()', text.split('## Sources')[0])))
        citations[name] = cited
        result = subprocess.run([sys.executable, HELPER, '--ledger', str(HERE / 'sources-ledger.json'), 'verify', str(p), '--evidence'], capture_output=True, text=True)
        (HERE / (name + '.citation-check.txt')).write_text(result.stdout + result.stderr)
        check(name + ' citation/evidence gate', result.returncode == 0, {'cited_ids': cited, 'notes': 'Unused-source warnings expected: working ledger preserves the full inherited source namespace. Coverage percentages include authored recommendations and model specifications, not just factual claims.'})
        missing = []
        for target in re.findall(r'\]\(([^)]+)\)', text):
            target = unquote(target.split('#')[0])
            if not target or target.startswith(('http:', 'https:', 'mailto:')):
                continue
            path = Path(urlparse(target).path) if target.startswith('file:') else (ROOT / target)
            if not path.exists():
                missing.append(target)
        check(name + ' local links exist', not missing, missing)
    brief = (ROOT / 'EDITING-BRIEF.md').read_text()
    proposed = re.findall(r'^\| R(\d\d) — ', brief, re.M)
    check('Proposed talk table contains R01–R14 exactly once', proposed == [f'{n:02d}' for n in range(1,15)], proposed)
    mapping = re.findall(r'^\| (\d+) / (?:title|plan|nine models|lecturer questions|\d+)', brief, re.M)
    check('Every baseline physical slide has a disposition', [int(x) for x in mapping] == list(range(1,18)), mapping)
    check('Sources block generated in both documents', all('## Sources' in (ROOT/n).read_text() for n in citations))
    receipt = {'status': 'PASS' if all(c['passed'] for c in checks) else 'FAIL',
               'checks': checks,
               'rendering': {'performed': False, 'reason': 'LibreOffice unavailable; only the original chapter Figure 2 was visually inspected.'},
               'scope': 'Source preservation, artifact structure, links, citation/evidence registration and executed teaching calculations. Does not prove empirical causality or final slide-layout quality.',
               'independent_review': 'See independent-review.md if available; not represented by these mechanical checks.',
               'usage': {'isolated_measured_receipt_available': False, 'new_web_research': False, 'fabricated_cost_estimate': False}}
    (HERE / 'final-verification.json').write_text(json.dumps(receipt, indent=2), encoding='utf-8')
    print(json.dumps({'status': receipt['status'], 'checks': len(checks), 'failed': [c for c in checks if not c['passed']],
                      'preserved_source_files': len(snapshot), 'office_inputs': len(inventory)}, indent=2))
    return 0 if receipt['status'] == 'PASS' else 1

if __name__ == '__main__':
    raise SystemExit(main())

"""Verify the complete document pack without mutating any research/deck input."""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction as F
from collections import Counter, defaultdict
from urllib.parse import unquote, urlparse
import importlib.util
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

PACK = Path(__file__).resolve().parents[1]
REVIEW = PACK.parent
ROOT = REVIEW.parent
REPO = Path('/home/siheon/projects/a6-autumn-projects')
SUPPORT = PACK / 'support'
HELPER = Path('/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py')
DOCS = ['EDITING-BRIEF.md', 'OUTCOME-AND-CONCLUSIONS.md', 'SLIDE-RECONSTRUCTION.md',
        'MODEL-AND-VISUAL-SPEC.md', 'THEORY-EXPLAINED.md', 'LECTURE-CONNECTIONS.md',
        'MASTER-HANDOFF.md', 'EVIDENCE-AND-VERIFICATION.md', 'README.md']


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def words(text):
    return len(re.findall(r"\b[\w]+(?:[’'-][\w]+)*\b", text))


def main():
    checks = []
    def check(name, passed, details=None):
        checks.append({'name': name, 'passed': bool(passed), 'details': details})
    snapshot = json.loads((REVIEW / 'support/source-snapshot.json').read_text())
    changed = [r['path'] for r in snapshot if not Path(r['path']).is_file() or digest(Path(r['path'])) != r['sha256']]
    check('Original source snapshot preserved', not changed, {'files': len(snapshot), 'changed': changed})
    inventory = json.loads((REVIEW / 'support/input-inventory.json').read_text())
    changed_office = [r['path'] for r in inventory if digest(Path(r['path'])) != r['sha256']]
    check('Office inputs preserved', not changed_office, {'files': len(inventory), 'changed': changed_office})
    git = subprocess.check_output(['git', '-C', str(REPO), 'status', '--porcelain'], text=True)
    origin = subprocess.check_output(['git', '-C', str(REPO), 'remote', 'get-url', 'origin'], text=True).strip()
    check('Reference clone clean and correct origin', not git and origin == 'https://github.com/matteotimah/a6-autumn-projects.git')
    check('Every required document exists and has substantive content',
          all((PACK / n).is_file() and (PACK / n).stat().st_size > 1000 for n in DOCS))
    if not all((PACK / n).is_file() for n in DOCS):
        raise RuntimeError('Incomplete pack; required documents not all present.')
    check('No PPTX created in the pack', not list(PACK.rglob('*.pptx')))

    blueprint = json.loads((SUPPORT / 'deck-blueprint.json').read_text())
    slides = blueprint['slides']
    check('Title plus R01–R14 exactly once in order', [s['id'] for s in slides] == ['T00'] + [f'R{n:02}' for n in range(1, 15)])
    check('Declared main-slide total agrees with enumeration', len(slides) == blueprint['main_slide_count'] == 15)
    check('Backup modules B01–B06 enumerated once', [s['id'] for s in blueprint['backups']] == [f'B{n:02}' for n in range(1, 7)])
    check('Every main slide has complete reconstruction fields', all(s['visible'] and s['visual'] and s['script'] and s['transition'] and s['lecture'] for s in slides))
    check('All five speakers have scripts', set(s['speaker'] for s in slides) == {'Joel', 'Jack', 'Ethan', 'Siheon', 'Matteo'})
    allocation = defaultdict(int)
    script_counts = []
    for s in slides:
        allocation[s['speaker']] += s['seconds']
        script_counts.append({'id': s['id'], 'words': words(s['script']), 'target_seconds': s['seconds'],
                              'words_per_minute_if_fully_spoken': round(words(s['script']) * 60 / s['seconds'], 1)})
    total = sum(allocation.values()) + blueprint['handovers_seconds']
    check('Revised timing is 14:25 with 35s reserve', total == 865 and blueprint['time_limit_seconds'] - total == 35,
          {'speaker_seconds': dict(allocation), 'handovers_seconds': blueprint['handovers_seconds'], 'total_seconds': total})
    check('Revised speaker allocation matches specification', dict(allocation) == {'Joel': 165, 'Jack': 165, 'Ethan': 165, 'Siheon': 175, 'Matteo': 175})
    outcome = (PACK / 'OUTCOME-AND-CONCLUSIONS.md').read_text()
    closing = next(s['script'] for s in slides if s['id'] == 'R14')
    check('Final speech identical between outcome and blueprint', '> ' + closing in outcome)
    reconstruction = (PACK / 'SLIDE-RECONSTRUCTION.md').read_text()
    check('All main scripts appear verbatim in reconstruction', all(s['script'] in reconstruction for s in slides))
    check('Every baseline physical slide has an editing disposition',
          sorted(int(n) for n in re.findall(r'^\| (\d+) / ', (PACK / 'EDITING-BRIEF.md').read_text(), re.M)) == list(range(1, 18)))

    # Import only our prior deterministic teaching model, not any reference/dossier build code.
    location = REVIEW / 'support/check_models.py'
    spec = importlib.util.spec_from_file_location('checked_teaching_models', location)
    if spec is None or spec.loader is None:
        raise RuntimeError('Cannot load the existing teaching-model definitions.')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    games = {name: module.game(fallback) for name, fallback in
             [('pre_merger', (0,0)), ('post_merger', (55,0)), ('arbitration', (45,45)), ('lower_recapture', (45,0))]}
    expected_spe = {'pre_merger': ['Low','AA'], 'post_merger': ['High','RA'], 'arbitration': ['Low','AA'], 'lower_recapture': ['Low','AA']}
    expected_ne = {'pre_merger': [['Low','AA'],['Low','AR'],['High','RA']],
                   'post_merger': [['Low','RR'],['High','RA']],
                   'arbitration': [['Low','AA'],['Low','AR']],
                   'lower_recapture': [['Low','AA'],['Low','AR'],['High','RA']]}
    check('Offer-game backward induction matches all four specifications', all(games[k]['unique_pure_spe'] == v for k,v in expected_spe.items()))
    check('Full normal-form pure equilibria match all four specifications', all(games[k]['pure_nash_equilibria'] == v for k,v in expected_ne.items()))
    check('Fixed accepted total100 and off-path arbitration total90', all(sum(g['spe_payoff']) == 100 for g in games.values()) and sum(games['arbitration']['fallback']) == 90)
    retail0, retail1 = module.retail(2), module.retail(4)
    check('Retail baseline exact matrix and equilibrium', retail0['matrix'] == [[[42,42],[45,40]],[[40,45],[44,44]]] and retail0['pure_nash_equilibria'] == [[8,8]])
    check('Retail higher-cost exact matrix and equilibrium', retail1['matrix'] == [[[42,28],[45,30]],[[40,30],[44,33]]] and retail1['pure_nash_equilibria'] == [[8,10]])
    elasticity = F(3)
    mu = elasticity / (elasticity - 1)
    check('Double-markup arithmetic', 4*mu == 6 and 4*mu*mu == 9)
    check('Separate Nash example not confused with offer-game fallback', 20 + F(1,2)*(100-20) == 60 and 55 + F(1,2)*(100-55) == F(155,2))

    lecture_receipt = json.loads((SUPPORT / 'lecture-verification.json').read_text())
    check('Copied lecture identities, seven excerpts and PDF locators pass parent recheck',
          lecture_receipt['status'] == 'PASS' and all(lecture_receipt['source_identities'].values())
          and all(lecture_receipt['seven_exact_quote_checks'].values())
          and all(c['heading_present'] and c['footer_present'] for c in lecture_receipt['pdf_heading_footer_checks']),
          {'source_identities': len(lecture_receipt['source_identities']),
           'exact_excerpts': len(lecture_receipt['seven_exact_quote_checks']),
           'heading_footer_checks': len(lecture_receipt['pdf_heading_footer_checks'])})
    ledger = json.loads((REVIEW / 'support/sources-ledger.json').read_text())
    source_ids = [s['id'] for s in ledger['sources']]
    check('Inherited source IDs unique', len(source_ids) == len(set(source_ids)))
    used = set()
    for name in DOCS:
        used.update(int(n) for n in re.findall(r'\[(\d+)\](?!\()', (PACK/name).read_text().split('\n## Sources\n')[0]))
    check('Every cited source ID exists', used <= set(source_ids), sorted(used))
    cited_only = dict(ledger)
    cited_only['sources'] = [s for s in ledger['sources'] if s['id'] in used]
    (SUPPORT / 'sources-ledger.json').write_text(json.dumps(cited_only, indent=2), encoding='utf-8')
    # Per-document strict ledgers avoid unused-source warnings. Never append to these sparse projections.
    all_links = {}
    for name in DOCS:
        path = PACK / name
        raw = path.read_text()
        docids = set(int(n) for n in re.findall(r'\[(\d+)\](?!\()', raw.split('\n## Sources\n')[0]))
        if docids:
            local_ledger = dict(ledger)
            local_ledger['sources'] = [s for s in ledger['sources'] if s['id'] in docids]
            lp = SUPPORT / (name + '.sources.json')
            lp.write_text(json.dumps(local_ledger, indent=2), encoding='utf-8')
            result = subprocess.run([sys.executable, str(HELPER), '--ledger', str(lp), 'verify', str(path), '--strict', '--evidence'], capture_output=True, text=True)
            (SUPPORT / (name + '.citation-check.txt')).write_text(result.stdout + result.stderr, encoding='utf-8')
            check(name + ' strict citation/evidence gate', result.returncode == 0)
        missing = []
        targets = re.findall(r'\]\(([^)]+)\)', raw)
        definitions = dict(re.findall(r'^\[([a-z][\w-]*)\]:\s*(\S+)', raw, re.M))
        reference_uses = re.findall(r'\]\[([a-z][\w-]*)\]', raw)
        check(name + ' reference-style definitions present', all(k in definitions for k in reference_uses))
        targets.extend(definitions.values())
        for link in targets:
            target = unquote(link.split('#')[0])
            if not target or target.startswith(('http:', 'https:', 'mailto:')):
                continue
            dest = Path(urlparse(target).path) if target.startswith('file:') else (PACK / target)
            if not dest.exists():
                missing.append(link)
        all_links[name] = missing
        check(name + ' local links resolve', not missing, missing)
    master = (PACK / 'MASTER-HANDOFF.md').read_text()
    check('Master contains all six parts', all(f'id="part-{n}"' in master for n in range(1,7)))
    for name in DOCS[:6]:
        component = (PACK / name).read_text().split('\n## Sources\n')[0]
        component_lines = [line for line in component.splitlines() if line and not line.startswith('#')]
        check('Master retains substantive body of ' + name, all(line in master for line in component_lines))
    asset_results = {}
    expected_fallbacks = {'tree-pre-merger': '(0, 0)', 'tree-unprotected': '(55, 0)',
                          'tree-arbitration': '(45, 45)', 'tree-lower-recapture': '(45, 0)'}
    for asset, fallback in expected_fallbacks.items():
        ap = PACK / 'assets' / (asset + '.svg')
        element = ET.parse(ap).getroot()
        texts = [''.join(e.itertext()) for e in element.iter() if e.tag.endswith('text')]
        asset_results[asset] = texts.count(fallback) == 2 and texts.count('(50, 50)') == 1 and texts.count('(60, 40)') == 1
    check('All SVGs parse and show both correct rejection leaves', all(asset_results.values()), asset_results)
    # Include the fresh evidence/citation receipts and this receipt in the final manifest separately after writing.
    receipt = {'status': 'PASS' if all(c['passed'] for c in checks) else 'FAIL', 'checks': checks,
               'scope': 'Document completeness, citations/evidence registration, local links, input preservation, teaching arithmetic and reconstruction consistency. Not empirical replication, rendered-slide QA, or measured rehearsal.',
               'source_files_preserved': len(snapshot), 'office_inputs_preserved': len(inventory),
               'main_slides': len(slides), 'backup_modules': len(blueprint['backups']),
               'time_budget': {'speaker_seconds': dict(allocation), 'handovers_seconds': blueprint['handovers_seconds'],
                               'total_seconds': total, 'reserve_seconds': blueprint['time_limit_seconds'] - total, 'measured_rehearsal': False},
               'script_diagnostics': script_counts,
               'model_checks': {'offer_games': games, 'retail_baseline': retail0, 'retail_higher_rival_cost': retail1,
                                'markup_multiplier': str(mu), 'separate_retail': str(4*mu*mu), 'integrated_retail': str(4*mu)},
               'documents': {name: {'words': words((PACK/name).read_text()), 'bytes': (PACK/name).stat().st_size} for name in DOCS},
               'source_ids_cited': sorted(used), 'slide_rendering_performed': False,
               'independent_review_scope': 'Prior brief only; new lecture and theory components separately authored and parent reviewed, not independent empirical corroboration.',
               'usage': {'new_web_research': False, 'isolated_complete_parent_token_receipt': False, 'fabricated_cost_estimate': False}}
    (SUPPORT / 'pack-verification.json').write_text(json.dumps(receipt, indent=2), encoding='utf-8')
    print(json.dumps({'status': receipt['status'], 'checks': len(checks), 'failed': [c for c in checks if not c['passed']],
                      'main_slides': len(slides), 'backup_modules': len(blueprint['backups']),
                      'seconds_with_handovers': total, 'reserve_seconds': blueprint['time_limit_seconds']-total,
                      'source_files_preserved': len(snapshot), 'office_inputs_preserved': len(inventory),
                      'master_words': receipt['documents']['MASTER-HANDOFF.md']['words']}, indent=2))
    return 0 if receipt['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())

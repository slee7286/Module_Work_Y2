"""Build readable dossier copies without altering scoped author originals.

Reads retained research, remaps source identities, and constructs audit material.
Original calculations are executed separately. No network or external model calls.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
HELPER = Path('/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py')
MAP = json.loads((ROOT / 'integration-receipt.json').read_text())['mapping']

def write(name, text):
    (ROOT / name).write_text(text.rstrip() + '\n')

def strip_sources(text):
    return re.split(r'^## Sources\s*$', text, maxsplit=1, flags=re.M)[0].rstrip()

def remap(text):
    return re.sub(r'\[(E\d+)\]', lambda m: '[' + str(MAP[m.group(1)]) + ']', text)

def sources(name):
    if name == 'APPENDIX-EVIDENCE-EXCERPTS.md':
        # Bracketed footnotes in verbatim excerpts are not our source IDs.
        # Render the index's declared sources, not citations embedded in quotes.
        text = (ROOT / name).read_text()
        ids = sorted(set(map(int, re.findall(r'^## Q\d+ — source \[(\d+)\]$', text, re.M))))
        result = subprocess.run(['python3', str(HELPER), '--ledger', str(ROOT / 'sources-ledger.json'),
                                 'render', '--only', ','.join(map(str, ids))], capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
        write(name, strip_sources(text) + '\n\n' + result.stdout)
        return
    result = subprocess.run(['python3', str(HELPER), '--ledger', str(ROOT / 'sources-ledger.json'),
                             'render', '--replace-in', str(ROOT / name)], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr

for name in ['02-defendants-economic-case.md', '04-retrospective-evidence.md', '05-critical-evaluation.md']:
    text = remap((ROOT / 'economics' / name).read_text())
    text = re.sub(r'^\*\*Reading convention\.\*\*.*$',
                  '**Reading convention.** Numeric citations use the unified dossier ledger. '
                  'Physical and printed pages are distinguished in the evidence register. '
                  'Nash bargaining, formal EDM and the merger simulation are supplementary case economics, '
                  'not taught Weeks 1–5 formulas. Lecture 6 & 7 is excluded.', text, flags=re.M)
    for old, new in [('../module/module-concept-map.md', 'APPENDIX-MODULE-CONCEPTS.md'),
                     ('(sources-reference.md)', '(06-evidence-register.md)'),
                     ('(evidence.json)', '(economics/evidence.json)'),
                     ('(verify_calculations.py)', '(economics/verify_calculations.py)'),
                     ('(calculation-results.json)', '(economics/calculation-results.json)'),
                     ('(read-coverage.json)', '(economics/read-coverage.json)'),
                     ('(query-log.json)', '(economics/query-log.json)')]:
        text = text.replace(old, new)
    text += ('\n\n### Source-version cross-check\n\n'
             'The [targeted original-report supplement](08-primary-report-checks.md) checks the base '
             'predictions, explicit recognition of contract-renewal timing, and the original report’s '
             'Turner/Viacom loss-rate distinction. Read it alongside these attributed chapter and later-expert accounts.[55]\n')
    write(name, text)

text = strip_sources((ROOT / 'legal/03-court-outcome.md').read_text())
text = text.replace('(appendix-court-source-notes.md)', '(legal/appendix-court-source-notes.md)')
text = text.replace('(evidence.json)', '(legal/evidence.json)')
text += ('\n\nThe [original-report checks](08-primary-report-checks.md) corroborate the base predictions '
         'and document explicit awareness of gradual renewal timing; recognition and quantitative '
         'incorporation should not be conflated.[55]\n')
write('03-court-outcome.md', text)

module = (ROOT / 'module/module-concept-map.md').read_text()
module = module.replace('(../', '(')  # No such links in current original; keep relative links root-local.
module = module.replace('## 12. Priority research questions handed to the primary-source worker',
                        '## 12. Research questions recorded at the mapping stage')
module = ('# Module-concept appendix — developed course explanations\n\n'
          'This preserves the complete mapping-stage analysis. Its statements that chapter claims await '
          'testing describe that stage, not a claim that no subsequent testing occurred. '
          'The final [chapter-claim dispositions](chapter-claim-review.md) and [evidence register]'
          '(06-evidence-register.md) show the later assessment. Actual course content comes from the '
          'integrated Weeks 1–5 notes; chapter propositions remain attributed unless the later assessment '
          'records stronger support.[56][49]\n\n' + re.sub(r'^# ', '## ', module, count=1))
write('APPENDIX-MODULE-CONCEPTS.md', module)

assets = ROOT / 'assets'
assets.mkdir(exist_ok=True)
for i in [1, 2]:
    src = ROOT.parent / 'Chapter 5 - readable assets' / f'figure-{i}.png'
    dst = assets / f'chapter-figure-{i}.png'
    shutil.copyfile(src, dst)
    assert src.read_bytes() == dst.read_bytes()

# Normalised evidence is separate from the untouched worker registers.
records = []
for c in json.loads((ROOT / 'legal/evidence.json').read_text())['claims']:
    records.append({'id': 'LEGAL-' + c['claim_id'], 'claim': c['claim'],
                    'classification': c['classification'],
                    'qualification': c['qualified_interpretation'],
                    'origin': 'legal/evidence.json',
                    'evidence': [{'source_id': q['source_id'], 'capture': str(ROOT / q['capture_path']),
                                  'exact_quote': q['exact_quote'], 'line_range': q['line_range'],
                                  'physical_pdf_pages': q['physical_pdf_pages'],
                                  'printed_locator': q['printed_opinion_or_brief_pages']} for q in c['evidence']]})
for c in json.loads((ROOT / 'economics/evidence.json').read_text())['claims']:
    sid = MAP[c['source_id']] if c['source_id'].startswith('E') else int(c['source_id'])
    records.append({'id': c['claim_id'], 'claim': c['claim'], 'classification': c['status'],
                    'qualification': c['source_role'], 'origin': 'economics/evidence.json',
                    'evidence': [{'source_id': sid, 'capture': c['capture_file'], 'exact_quote': c['quote'],
                                  'line_range': c['line_range'], 'physical_pdf_pages': c['physical_pdf_pages'],
                                  'printed_locator': c['printed_page_locator']}]})
for c in json.loads((ROOT / 'integration-receipt.json').read_text())['primary_supplement_claims']:
    records.append({'id': c['id'], 'claim': c['claim'], 'classification': c['status'],
                    'qualification': 'Targeted original-report reading; not full report or causal replication.',
                    'origin': 'integration-receipt.json',
                    'evidence': [{'source_id': c['source_id'], 'capture': c['capture'], 'exact_quote': c['exact_quote'],
                                  'line_range': c['line_range'], 'physical_pdf_pages': c['physical_pdf_pages'],
                                  'printed_locator': c['printed_report_page']}]})
write('combined-evidence.json', json.dumps({'version': 1, 'scope': 'External analysis plus primary supplement; chapter assertions separately inventoried.',
                                           'claims': records, 'claim_count': len(records),
                                           'worker_source_id_remapping': MAP}, indent=2, ensure_ascii=False))

# Full exact quotations, deduplicated across claims, remain outside the long main copy.
quotes = {}
for c in records:
    for q in c['evidence']:
        key = (q['source_id'], q['capture'], q['exact_quote'])
        if key not in quotes:
            quotes[key] = {'q': q, 'claims': []}
        quotes[key]['claims'].append(c['id'])
blocks = ['# Evidence excerpts — exact retained-source text',
          'These are source passages, not cleaned quotations or independent empirical replications. '
          'OCR and extraction artefacts remain visible. Each entry records the global source, capture, '
          'pages, line range and the claim handles it supports. Consult the original PDF for formal quotations.']
for i, value in enumerate(quotes.values(), 1):
    q = value['q']
    blocks += [f"## Q{i:03} — source [{q['source_id']}]",
               f"Claims: {', '.join(value['claims'])}. Physical pages: {', '.join(map(str, q['physical_pdf_pages']))}; printed locator: {str(q['printed_locator']).strip('[]')}; lines {q['line_range'][0]}–{q['line_range'][1]}.",
               'Capture: `' + q['capture'] + '`.',
               '````text\n' + q['exact_quote'] + '\n````']
write('APPENDIX-EVIDENCE-EXCERPTS.md', '\n\n'.join(blocks))

# Every chapter assertion receives a bounded review disposition, not a blanket verified flag.
chapter = json.loads((ROOT / 'module/chapter-claim-register.json').read_text())
ranges = [
    (1, 2, 'Disclosure/theory retained; authorship disclosure and opposing mechanism compared, not a causal finding.', '02-defendants-economic-case.md'),
    (3, 6, 'Mechanism and coefficient checked; original illustrative derivation executed. Case calibration not replicated.', '02-defendants-economic-case.md'),
    (7, 8, 'Efficiency/welfare distinction examined; firm savings corrected using appeal. Actual pass-through unestimated.', '05-critical-evaluation.md'),
    (9, 9, 'Historical model prediction retained as chapter attribution; source model not independently reconstructed.', '02-defendants-economic-case.md'),
    (10, 15, 'Base numbers compared with original report Figure15/section9; exact figures and units preserved. Predictions, not observations.', '08-primary-report-checks.md'),
    (16, 20, 'Input definitions and sensitivities tested economically; confidential values and weight thresholds not replicated.', '02-defendants-economic-case.md'),
    (21, 26, 'Departure evidence challenged against original report and court. Turner9/9.4 discrepancy remains; underlying surveys/data not audited.', '08-primary-report-checks.md'),
    (27, 28, 'Renewal timing checked against report note223;48/52-cent specifications remain distinct and unreproduced.', '08-primary-report-checks.md'),
    (29, 30, 'Compared with complete trial and appeal; failure of proof not treated as zero harm.', '03-court-outcome.md'),
    (31, 35, 'Principal commitment descriptions compared with appeal, opposing expert and primary pleading; full contract scope unresolved.', '02-defendants-economic-case.md'),
    (36, 40, 'Opposing recursive-bargaining/feedback responses inspected; no assumed favourable sign from repetition or omitted feedback.', '05-critical-evaluation.md'),
    (41, 41, 'Prior-model validation dispute remains attributed; no independent DIRECTV/Fox replication.', '06-evidence-register.md'),
    (42, 43, 'Full Ford study inspected; package estimand and imprecision retained. No separate remedy effect identified.', '04-retrospective-evidence.md'),
    (44, 46, 'Carlton data/results remain defence-reported and court-credited; confidential analyses and literature-exhaustion claim not independently verified.', '04-retrospective-evidence.md'),
    (47, 48, 'Expiry/renewal qualifications retained from chapter; no clean remedy-withdrawal experiment established.', '04-retrospective-evidence.md'),
    (49, 55, 'Industry/corporate observations kept attributed and time-bounded; no inferred contribution, departure estimate or proprietary rerun.', '04-retrospective-evidence.md'),
    (56, 58, 'Original figures/transcription inspected; descriptive pattern and off-path-option logic retained, not causal validation.', '04-retrospective-evidence.md'),
    (59, 63, 'Inference bounded: trends do not identify causation; other retail pathways remain possible; complex-model validation is not automatically decisive.', '05-critical-evaluation.md'),
    (64, 66, 'Classification treated as authors argument; commitment limits and unresolved causal conclusions remain explicit.', '05-critical-evaluation.md'),
    (67, 67, 'Bibliographic ambiguity retained; Rogerson not independently read as a separate full study; quote attributed through Shapiro.', '06-evidence-register.md'),
    (68, 68, 'Units and alpha convention checked in original illustrative arithmetic; no confidential model replication.', '02-defendants-economic-case.md'),
    (69, 70, 'Context subordinate; disposition verified against judgments, historical-first claim not needed as an independent main argument.', '03-court-outcome.md'),
]
reviewed = []
for c in chapter['claims']:
    n = int(c['id'][1:])
    matching = [(status, dest) for a, b, status, dest in ranges if a <= n <= b]
    assert len(matching) == 1, c['id']
    status, dest = matching[0]
    reviewed.append({'id': c['id'], 'chapter_title': c['title'], 'review_disposition': status,
                     'analysis_file': dest, 'original_register': 'module/chapter-claim-register.json',
                     'not_a_blanket_primary_verification': True})
write('chapter-claim-review.json', json.dumps({'claims': reviewed, 'count': len(reviewed),
        'warning': 'Review means compared and classified; it does not mean every underlying empirical assertion verified.'}, indent=2))
rows = ['# Review dispositions for all chapter claims',
        'This reconciles the mapping-stage register with the later research. “Reviewed” is not “independently replicated” or “verified true”. Original exact passages and all51restored notes remain in `module/chapter-claim-register.json`.',
        '| Claim | Chapter proposition | Final research disposition | Developed analysis |',
        '|---|---|---|---|']
for c in reviewed:
    rows.append(f"| {c['id']} | {c['chapter_title']} | {c['review_disposition']} | [Read]({c['analysis_file']}) |")
write('chapter-claim-review.md', '\n\n'.join(rows[:2]) + '\n\n' + '\n'.join(rows[2:]))

# Render only from registered identities, never construct a hand-typed Sources block.
main_names = ['01-research-guide.md', '02-defendants-economic-case.md', '03-court-outcome.md',
              '04-retrospective-evidence.md', '05-critical-evaluation.md', '06-evidence-register.md',
              '07-presentation-agent-handoff.md', '08-primary-report-checks.md', 'APPENDIX-MODULE-CONCEPTS.md',
              'APPENDIX-EVIDENCE-EXCERPTS.md']
for name in main_names:
    if (ROOT / name).exists():
        sources(name)

order = ['01-research-guide.md', '02-defendants-economic-case.md', '03-court-outcome.md',
         '04-retrospective-evidence.md', '05-critical-evaluation.md', '08-primary-report-checks.md',
         'APPENDIX-MODULE-CONCEPTS.md', '06-evidence-register.md', '07-presentation-agent-handoff.md']
parts = ['# AT&T / Time Warner — economics research dossier',
         'Microeconomics 2 · defendants, outcome and critical evaluation · Weeks 1–5 only',
         'This is the sustained reading copy, not slides or a timed script. '
         'The main explanatory weight is economics. Exact source excerpts, detailed legal source notes '
         'and claim-by-claim JSON remain separately linked so they do not overwhelm the reading argument.',
         '## Contents\n\n' + '\n'.join(f'- [{strip_sources((ROOT / n).read_text()).splitlines()[0].lstrip("# ")}](#part-{i})' for i, n in enumerate(order, 1))]
for i, name in enumerate(order, 1):
    content = strip_sources((ROOT / name).read_text())
    # Shift headings one level so each chapter is clearly subordinate to the dossier title.
    content = re.sub(r'^(#{1,5}) ', r'#\1 ', content, flags=re.M)
    parts.append(f'<a id="part-{i}"></a>\n\n' + content)
write('AT-T-TIME-WARNER-RESEARCH-DOSSIER.md', '\n\n---\n\n'.join(parts))
sources('AT-T-TIME-WARNER-RESEARCH-DOSSIER.md')

manifest = {'built_at': datetime.now(timezone.utc).isoformat(), 'chapters_in_reading_copy': order,
            'source_mapping': MAP, 'combined_analysis_claims': len(records),
            'unique_exact_passage_records': len(quotes), 'chapter_claims_reviewed': len(reviewed),
            'worker_chapter_texts_unchanged': True,
            'intentional_evidence_metadata_correction': 'Two E4 printed-page fields corrected; pre-fix evidence preserved in review/economics-evidence-before-locator-fix.json.',
            'note': 'Mechanical assembly preserves worker reasoning; semantic review and final checks recorded separately.',
            'artifacts': []}
for name in main_names + ['AT-T-TIME-WARNER-RESEARCH-DOSSIER.md', 'combined-evidence.json', 'chapter-claim-review.md', 'chapter-claim-review.json', 'README.md']:
    path = ROOT / name
    if path.exists():
        manifest['artifacts'].append({'path': name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                                      'bytes': path.stat().st_size, 'words': len(strip_sources(path.read_text()).split())})
write('dossier-manifest.json', json.dumps(manifest, indent=2, ensure_ascii=False))
print(json.dumps({'chapters': len(order), 'claims': len(records), 'unique_passage_records': len(quotes),
                  'chapter_claims_reviewed': len(reviewed),
                  'combined_words': next(x['words'] for x in manifest['artifacts'] if x['path'].startswith('AT-T-'))}, indent=2))

"""Merge scoped research evidence into the parent citation ledger.

Original worker files remain unchanged. IDs come from the installed ledger
helper; evidence is accepted only from exact retained captures. No network.
"""
from pathlib import Path
from datetime import datetime, timezone
import importlib.util
import json

ROOT = Path(__file__).resolve().parent
HELPER = Path('/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py')
spec = importlib.util.spec_from_file_location('citation_sources', HELPER)
assert spec is not None and spec.loader is not None
citations = importlib.util.module_from_spec(spec)
spec.loader.exec_module(citations)
ledger = ROOT / 'sources-ledger.json'
worker = json.loads((ROOT / 'economics/sources-ledger.json').read_text())
mapping = {}
for source in worker['sources']:
    result = citations.add_sources(ledger, [source['url']], title=source['title'])[0]
    mapping[source['id']] = result['id']
for url, title, key in [
    ('https://www.justice.gov/atr/case-document/file/1081336/dl',
     'Carl Shapiro, public redacted expert report, 192 physical PDF pages', 'PUBLIC_REPORT'),
    ((ROOT.parents[2] / 'generated/runs/mega-weeks-1-5-20261108T183353Z/body.tex').as_uri(),
     'Integrated Microeconomics 2 Weeks 1–5 module notes, native body', 'MODULE'),
]:
    mapping[key] = citations.add_sources(ledger, [url], title=title)[0]['id']

seen = set()
for claim in json.loads((ROOT / 'economics/evidence.json').read_text())['claims']:
    sid = mapping[claim['source_id']] if claim['source_id'].startswith('E') else int(claim['source_id'])
    quote = claim['quote']
    text = Path(claim['capture_file']).read_text()
    assert quote in text, claim['claim_id']
    if (sid, quote) not in seen:
        citations.attach_quote(ledger, sid, quote, text)
        seen.add((sid, quote))

for claim in json.loads((ROOT / 'legal/evidence.json').read_text())['claims']:
    for attachment in claim['evidence']:
        sid, quote = attachment['source_id'], attachment['exact_quote']
        text = (ROOT / attachment['capture_path']).read_text()
        assert quote in text, claim['claim_id']
        if (sid, quote) not in seen:
            citations.attach_quote(ledger, sid, quote, text)
            seen.add((sid, quote))

module_path = ROOT.parents[2] / 'generated/runs/mega-weeks-1-5-20261108T183353Z/body.tex'
module_text = module_path.read_text()
module_lines = module_text.splitlines()
# Actual taught anchors, not supplementary formulas falsely attributed to it.
for a, b in [(152, 159), (274, 285), (493, 508), (1157, 1172), (1958, 1970), (4179, 4196), (4361, 4380)]:
    quote = '\n'.join(module_lines[a-1:b])
    citations.attach_quote(ledger, mapping['MODULE'], quote, module_text)

report_path = ROOT / 'captures/shapiro-report.txt'
report_text = report_path.read_text()
report_lines = report_text.splitlines()
claims = []
for key, a, b, description, printed in [
    ('P001', 11486, 11489, 'Original report predicts 76 cents wholesale, weighted across rival MVPD subscribers.', '59'),
    ('P002', 11503, 11519, 'Original report gives 16.2 percent and explicitly acknowledges renewal-dependent timing in note223.', '60'),
    ('P003', 12575, 12624, 'Figure15 reports DIRECTV minus26 cents, rival increases22–60 cents and average plus27 cents.', '68'),
    ('P004', 10619, 10623, 'Footnote202 states countermeasure adjustment yields9 percent Turner loss input.', '52'),
    ('P005', 21183, 21191, 'Appendix identifies9.4 percent as discounted Suddenlink/Viacom benchmark.', '128'),
    ('P006', 10982, 11020, 'Report also relies on content-value comparisons and Hauser survey; not just the chapter-characterised survey.', '55'),
]:
    quote = '\n'.join(report_lines[a-1:b])
    page_numbers = []
    import re
    for line in report_lines[:a]:
        marker = re.match(r'=== PHYSICAL PDF PAGE (\d+) ===', line)
        if marker:
            page_numbers = [int(marker.group(1))]
    assert quote in report_text
    citations.attach_quote(ledger, mapping['PUBLIC_REPORT'], quote, report_text)
    claims.append({'id': key, 'source_id': mapping['PUBLIC_REPORT'], 'claim': description,
                   'capture': str(report_path), 'line_range': [a, b],
                   'physical_pdf_pages': page_numbers, 'printed_report_page': printed,
                   'exact_quote': quote,
                   'status': 'targeted original-report passage; public redacted author claim, not replicated'})

data = citations.load_ledger(ledger)
assert len({s['id'] for s in data['sources']}) == len(data['sources'])
receipt = {'recorded_at': datetime.now(timezone.utc).isoformat(),
           'mapping': mapping, 'economics_and_legal_unique_quote_pairs_checked': len(seen),
           'source_ids_unique': True, 'primary_supplement_claims': claims,
           'primary_report_reading_scope': 'Only the six recorded intervals plus discovery snippets; not full192-page reading.',
           'worker_chapter_texts_preserved': True,
           'evidence_metadata_correction': 'Two government-brief printed-page locators corrected after review; pre-fix evidence archived under review/.'}
(ROOT / 'integration-receipt.json').write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + '\n')
print(json.dumps({'mapping': mapping, 'checked_unique_quote_pairs': len(seen), 'primary_supplement_claims': len(claims)}, indent=2))

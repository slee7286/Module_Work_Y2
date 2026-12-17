"""Extract exact, locatable passages for the later-aftermath supplement."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('aftermath_fetch', ROOT / 'fetch.py')
assert spec is not None and spec.loader is not None
fetch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetch)
records = [json.loads(x) for x in (ROOT / 'fetch-register.jsonl').read_text().splitlines()]
by_name = {x['name']: x for x in records if x['status'] == 'captured'}

# The selectors locate excerpts; the excerpt text is always sliced, never retyped.
SPECS = [
 ('A01', 'warner-discovery-close-2022', 'Today Discovery, Inc.', 0, 1, 'Completed WarnerMedia/Discovery transaction on the release date'),
 ('A02', 'warner-discovery-close-2022', 'Under terms of the agreement', 0, 1, 'Consideration includes cash/debt retention and shareholder equity; not a simple resale-price loss'),
 ('A03', 'warner-discovery-close-2022', 'With the close of this transaction, we expect', 0, 1, 'Management rationale for refocusing on connectivity; expectations, not verified causal gains'),
 ('A04', 'directv-prnews-close-2025', 'DALLAS, July 2, 2025', 0, 4, 'AT&T completed sale of all remaining 70% DIRECTV interest'),
 ('A05', 'att-annual-2021', 'WARNERMEDIA SEGMENT\n', 0, 21, '2021 filing comparable 2019–2021 segment revenue, programming expense and operating income; USD millions'),
 ('A06', 'att-annual-2021', '$7,723 in 2021', 2, 6, 'WarnerMedia DTC subscription revenue includes intercompany growth and should not be equated to external household receipts'),
 ('A07', 'att-annual-2021', 'WarnerMedia segment operating income margin was', 2, 8, 'WarnerMedia operating margins and DTC direct costs; pandemic and launch context'),
 ('A08', 'att-annual-2021', 'On July 31, 2021', 0, 9, 'Effective accounting date of DIRECTV separation and equity-method investment'),
 ('A09', 'att-annual-2021', 'is jointly governed by a board', 0, 18, '2021 DIRECTV joint governance and AT&T retained economic stake'),
 ('A10', 'att-annual-2019', 'Deliver on merger plan;', 0, 3, 'Management-reported $700m synergies; not a causal audit or consumer saving'),
 ('A11', 'att-annual-2019', 'The WarnerMedia segment does not include results', 0, 5, 'Acquisition-period non-comparability and June 2018 acquisition date'),
 ('A12', 'hbo-max-launch-2020', 'LOS ANGELES, CA', 0, 3, 'Realised HBO Max launch and launch price; marketing quality adjectives are not independent welfare evidence'),
 ('A13', 'hbo-max-launch-2020', 'Existing HBO NOW direct-billed', 0, 3, 'Launch access through own and rival distributors, conditional on existing subscriptions'),
 ('A14', 'max-launch-2023', 'Max Ad-Lite |', 0, 7, '2023 price/feature menu and transitional feature guarantee'),
 ('A15', 'hbo-max-current-us-pricing', 'Basic with Ads -', 0, 10, 'Current captured US menu, tax exclusion and sport inclusion; not a historical transaction-price series'),
 ('A16', 'hbo-max-current-us-pricing', 'Basic with Ads\nStream on', 0, 16, 'Current differentiated plan quality and download limits'),
 ('A17', 'hbo-amazon-return-2022', 'NEW YORK, Dec. 6, 2022', 0, 3, 'Restored Prime Video Channels availability, price and upcoming expanded offer'),
 ('A18', 'wbd-charter-renewal-2024', 'This transformational agreement now provides', 0, 1, 'Max/Discovery+ included in eligible Spectrum bundle, attributed company announcement'),
 ('A19', 'wbd-charter-renewal-2024', 'This long-term agreement favorably extends', 0, 2, 'Renewed linear carriage and undisclosed financial terms'),
 ('A20', 'wbd-annual-2024', '2024 Impairment Analysis', 0, 6, 'Identified impairment triggers include advertising and rights-renewal uncertainty'),
 ('A21', 'wbd-annual-2024', 'The carrying value of the Networks reporting unit exceeded', 0, 4, '2024 $9.1bn pre-tax non-cash impairment; not a consumer loss'),
 ('A22', 'wbd-annual-2025', 'Consolidated Results of Operations – 2025 vs. 2024', 0, 29, '2025/2024 consolidated financial table; wider company than AT&T WarnerMedia'),
 ('A23', 'wbd-annual-2025', 'Total Streaming subscribers', 3, 8, '2025/2024 domestic, international and global subscriber counts'),
 ('A24', 'wbd-annual-2025', 'Adjusted EBITDA - Streaming segment', 0, 7, 'Streaming adjusted EBITDA and GAAP operating loss are different measures'),
 ('A25', 'wbd-annual-2025', 'Domestic ARPU', 3, 12, 'Domestic/global ARPU decreases and management explanation; not retail list-price changes'),
 ('A26', 'wbd-annual-2025', 'Global Linear Networks Segment\n', 0, 23, '2025/2024 linear-network revenue and adjusted EBITDA'),
 ('A27', 'wbd-annual-2025', 'Distribution revenue decreased 8% in 2025', 0, 7, 'Subscriber declines coexist with higher contractual affiliate rates; not Turner-only evidence'),
 ('A28', 'wbd-annual-2025', 'In June 2025, the Company announced', 0, 18, 'Proposed separation and abandoned Netflix transaction; not completed separate companies'),
 ('A29', 'wbd-annual-2025', 'PSKY Merger\n', 0, 19, '2026 agreement and explicit no-separation closing condition; not evidence of closing by itself'),
 ('A30', 'wbd-q2-2026', 'Q2 2026 Highlights', 0, 19, 'Latest retrieved quarter: consolidated results and changing content rights'),
 ('A31', 'wbd-q2-2026', 'Streaming revenues increased 10%', 0, 15, 'Q2 streaming improvement, changing content mix and adjusted EBITDA'),
 ('A32', 'wbd-q2-2026', 'Global Linear Networks revenues decreased 17%', 0, 16, 'Q2 linear decline and rates, NBA and content mix changes'),
 ('A33', 'wbd-q2-2026', 'Free cash flow(3)(*) decreased to', 1, 5, 'Higher net content investment can reduce cash flow; lower FCF is not proof of lower content investment'),
 ('A34', 'skydance-close-morningstar', 'LOS ANGELES and NEW YORK, Oct. 6, 2026 /PRNewswire/', 0, 2, 'Issuer release syndicated by Morningstar records completed October 2026 takeover'),
 ('A35', 'skydance-close-morningstar', 'At the same time, consumers can expect', 0, 4, 'Future integration and synergy promises are not realised welfare evidence'),
 ('A36', 'wbd-annual-2025', 'WBD’s Streaming segment includes our streaming services', 0, 5, 'Streaming subscriber scope includes HBO, discovery+ and premium sports; not a pure US HBO Max count'),
 ('A37', 'wbd-annual-2025', 'The Company defines Streaming Average Revenue Per User', 0, 10, 'ARPU includes subscription plus net advertising revenue; not a household monthly bill'),
]

def extract(text, needle, before, after):
    match = re.search(re.escape(needle), text, flags=re.I)
    if not match:
        raise AssertionError('Selector not found: ' + needle)
    positions = [0] + [m.end() for m in re.finditer('\n', text)]
    line = text[:match.start()].count('\n')
    first = max(0, line-before)
    last = min(len(positions)-1, line+after)
    start = positions[first]
    end = positions[last] if last > first else len(text)
    return start, end, text[start:end].rstrip()

evidence = []
for cid, name, selector, before, after, interpretation in SPECS:
    rec = by_name[name]
    path = ROOT / rec['text_path']
    text = path.read_text()
    start, end, quote = extract(text, selector, before, after)
    assert quote and quote in text
    row = {'id': cid, 'source_id': rec['source_id'], 'capture': rec['text_path'], 'what_it_supports': interpretation,
           'exact_quote': quote, 'char_start': start, 'char_end': start+len(quote),
           'lf_line_start': text[:start].count('\n')+1, 'lf_line_end': text[:start+len(quote)].count('\n')+1,
           'physical_pdf_pages': list(range(text[:start].count('\f')+1, text[:start+len(quote)].count('\f')+2)) if rec['raw_path'].endswith('.pdf') else None,
           'capture_sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
    evidence.append(row)
    p = subprocess.run(['python3', fetch.HELPER, '--ledger', str(ROOT/'sources-ledger.json'), 'quote', str(rec['source_id']), '--text', quote, '--from', str(path)], capture_output=True, text=True)
    assert p.returncode == 0, (cid, p.stderr)

out = {'recorded_at': datetime.now(timezone.utc).isoformat(), 'line_convention': 'One-based LF-delimited text lines; form feeds are PDF page separators, not additional lines.', 'claims': evidence}
(ROOT/'evidence.json').write_text(json.dumps(out, indent=2, ensure_ascii=False)+'\n')
print(json.dumps({'exact_passages':len(evidence), 'cited_sources':len(set(x['source_id'] for x in evidence))}))

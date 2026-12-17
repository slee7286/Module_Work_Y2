"""Regression: physical and printed government-brief pages are distinct.
Run the evidence generator first so this checks regeneration, not a hand edit.
"""
from pathlib import Path
import json
import runpy

ROOT = Path(__file__).resolve().parent.parent
runpy.run_path(str(ROOT / 'economics/build_evidence.py'))
data = json.loads((ROOT / 'economics/evidence.json').read_text())
claims = {c['claim_id']: c for c in data['claims']}
for key, physical, printed in [('ECON-C056', 23, 22), ('ECON-C057', 26, 25)]:
    claim = claims[key]
    assert claim['physical_pdf_pages'] == [physical], key
    assert claim['printed_page_locator'] == [printed], (key, claim['printed_page_locator'], printed)
    lines = Path(claim['capture_file']).read_text().splitlines()
    marker = lines.index(f'=== PHYSICAL PDF PAGE {physical} ===')
    assert lines[marker + 1].strip() == str(printed), key
print('PASS: two regenerated government-brief printed-page locators independently match page headers.')

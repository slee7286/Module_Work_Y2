"""Crop genuine chart/diagram artwork, never slide text or whole slides."""
from pathlib import Path
import hashlib
import json
import pymupdf

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
SOURCE = 'source/lectures/2026-10-05_01/Lecture 1.pdf'
PDF = ROOT / 'snapshot' / SOURCE
specs = [
    ('rental-series', 30, [235, 60, 423, 190], 'Rental time series motivates equilibrium identification; no invented data values.'),
    ('rental-equilibrium', 31, [234, 43, 449, 219], 'Original fixed-stock market equilibrium.'),
    ('rental-pandemic', 33, [234, 43, 449, 219], 'Original first demand shift with initial and new rents.'),
    ('rental-mortgages', 34, [234, 43, 449, 219], 'Original compounded demand shift.'),
]
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
records = []
with pymupdf.open(PDF) as doc:
    for name, page, box, purpose in specs:
        path = OUT / 'figures' / (name + '.png')
        doc[page - 1].get_pixmap(matrix=pymupdf.Matrix(3, 3), clip=pymupdf.Rect(box), alpha=False).save(path)
        records.append(dict(id='micro2-w01-fig-' + name, asset=str(path.relative_to(ROOT)), sha256=sha(path), source=SOURCE, source_sha256=sha(PDF), physical_page=page, crop_pdf_points=box, source_page_pdf_points=list(doc[page - 1].rect), scale=3, purpose=purpose, kind='genuine-original-artwork-crop', placed_before_dependent_explanation=True))
(OUT / 'figures.json').write_text(json.dumps({'figures': records, 'omissions': [{'physical_pages': [6, 9], 'reason': 'Decorative logos/coupon pictures; economic principles retained as native prose.'}, {'physical_pages': [23, 24], 'reason': 'Incidental map demonstration; both route-finding and engineering model categories explained natively.'}, {'physical_page': 32, 'reason': 'Intermediate animation state duplicated in final demand-shift diagram on p. 33.'}]}, indent=2) + '\n')
print(json.dumps({'figures_created': len(records), 'assets': [x['asset'] for x in records]}))

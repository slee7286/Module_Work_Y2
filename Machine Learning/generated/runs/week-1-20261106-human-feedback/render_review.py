from pathlib import Path
import json
import pymupdf

RUN = Path(__file__).resolve().parent
out = RUN / 'pdf-review'
out.mkdir(exist_ok=True)
manifest = []
for item in json.loads((RUN / 'native-final-verification.json').read_text())['artifacts']:
    p = Path(item['pdf'])
    doc = pymupdf.open(p)
    selected = {0, 1, len(doc) // 2, len(doc) - 1}
    for needle in ['Use your intelligence', 'Tower compression example', 'Problem Set 0, original PDF page 3.', 'Tutorial 1 poll, original PDF page 1.']:
        hits = [i for i, page in enumerate(doc) if needle in page.get_text()]
        if hits:
            selected.add(hits[0])
    selected = sorted(selected)
    contact = pymupdf.open()
    sheet = contact.new_page(width=900, height=424 * ((len(selected) + 2) // 3))
    for k, index in enumerate(selected):
        pix = doc[index].get_pixmap(matrix=pymupdf.Matrix(0.5, 0.5))
        x, y = (k % 3) * 300, (k // 3) * 424
        sheet.insert_image(pymupdf.Rect(x, y, x + 300, y + 424), stream=pix.tobytes('png'))
        sheet.insert_text((x + 3, y + 12), str(index + 1), fontsize=10, color=(1, 0, 0))
    target = out / (p.stem + '-contact.png')
    sheet.get_pixmap().save(target)
    manifest.append({'pdf': str(p), 'sampled_physical_pages': [i + 1 for i in selected], 'contact': str(target)})
    if 'Lecture' in p.name:
        doc[-1].get_pixmap(matrix=pymupdf.Matrix(1.25, 1.25)).save(out / (p.stem + '-last.png'))
(out / 'visual-sampling.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps({'pdfs_sampled': len(manifest), 'page_counts': {Path(item['pdf']).name: item['pages'] for item in json.loads((RUN / 'native-final-verification.json').read_text())['artifacts']}}, indent=2))

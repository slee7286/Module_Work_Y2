"""Read-only OOXML inventory and text extraction for the presentation review."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json
import posixpath
import subprocess
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path('/home/siheon/projects/OneDrive/Microeconomics 2/source/project')
REPO = Path('/home/siheon/projects/a6-autumn-projects')
OUT = Path(__file__).resolve().parent
NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
      'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def rels(z, name):
    rp = posixpath.join(posixpath.dirname(name), '_rels', posixpath.basename(name) + '.rels')
    if rp not in z.namelist():
        return {}
    return {e.attrib['Id']: posixpath.normpath(posixpath.join(posixpath.dirname(name), e.attrib['Target'])).lstrip('/')
            for e in ET.fromstring(z.read(rp)) if e.attrib.get('TargetMode') != 'External'}

def paragraphs(node, prefix='a'):
    return [''.join(p.itertext()).strip() if prefix == 'w' else ''.join(t.text or '' for t in p.findall('.//a:t', NS))
            for p in node.findall('.//' + prefix + ':p', NS)]

def extract(p):
    with zipfile.ZipFile(p) as z:
        if p.suffix == '.docx':
            node = ET.fromstring(z.read('word/document.xml'))
            text = [''.join(t.text or '' for t in e.findall('.//w:t', NS)) for e in node.findall('.//w:p', NS)]
            return {'type': 'docx', 'paragraphs': text, 'media': [n for n in z.namelist() if n.startswith('word/media/')]}
        pres = ET.fromstring(z.read('ppt/presentation.xml'))
        links = rels(z, 'ppt/presentation.xml')
        slides = []
        for i, entry in enumerate(pres.findall('p:sldIdLst/p:sldId', NS), 1):
            name = links[entry.attrib['{' + NS['r'] + '}id']]
            node = ET.fromstring(z.read(name))
            sr = rels(z, name)
            note = next((v for v in sr.values() if '/notesSlides/' in v), None)
            fonts = [int(n.attrib['sz']) / 100 for n in node.findall('.//a:rPr', NS) if 'sz' in n.attrib]
            slides.append({'physical_slide': i, 'xml': name, 'hidden': node.attrib.get('show') == '0',
                           'paragraphs': paragraphs(node),
                           'notes': paragraphs(ET.fromstring(z.read(note))) if note else [],
                           'explicit_font_sizes_pt': dict(Counter(fonts)),
                           'pictures': len(node.findall('.//p:pic', NS)),
                           'tables': len(node.findall('.//a:tbl', NS))})
        return {'type': 'pptx', 'slide_count': len(slides), 'slides': slides}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    inputs = sorted(p for p in (ROOT / 'Group Work').rglob('*')
                    if p.suffix.lower() in {'.pptx', '.docx'} and 'Lecture Notes' not in p.parts)
    inputs += sorted((REPO / 'micro-2/3-work/notes').rglob('*.pptx'))
    inputs += sorted((REPO / 'micro-2/3-work/notes').glob('*.docx'))
    records = []
    for i, p in enumerate(inputs, 1):
        data = extract(p)
        target = OUT / f'input-{i:02d}.json'
        target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
        md = []
        if data['type'] == 'pptx':
            for slide in data['slides']:
                md += [f"## Physical slide {slide['physical_slide']}", *slide['paragraphs'], '### Speaker notes', *slide['notes'], '']
        else:
            md = data['paragraphs']
        (OUT / f'input-{i:02d}.md').write_text('\n'.join(md), encoding='utf-8')
        records.append({'id': f'input-{i:02d}', 'path': str(p), 'bytes': p.stat().st_size,
                        'sha256': digest(p), 'extracted': target.name,
                        'slide_count': data.get('slide_count')})
    # Snapshot all existing research and subgroup files, excluding lecture build debris.
    watched = sorted(p for p in ROOT.rglob('*') if p.is_file() and OUT.parent not in p.parents
                     and 'Lecture Notes' not in p.parts)
    snapshot = [{'path': str(p), 'bytes': p.stat().st_size, 'sha256': digest(p)} for p in watched]
    (OUT / 'source-snapshot.json').write_text(json.dumps(snapshot, indent=2), encoding='utf-8')
    (OUT / 'input-inventory.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
    ledger = ROOT / 'research-at-t-time-warner/sources-ledger.json'
    (OUT / 'sources-ledger.json').write_bytes(ledger.read_bytes())
    baseline = ROOT / 'Group Work/A6-talk-v3-2026-11-16.pptx'
    reference = REPO / 'micro-2/3-work/deck/A6-talk-v3-2026-11-16.pptx'
    receipt = {'office_inputs': len(records), 'source_files_snapshotted': len(snapshot),
               'baseline_equals_repo_deck': digest(baseline) == digest(reference),
               'repo_commit': subprocess.check_output(['git', '-C', str(REPO), 'rev-parse', 'HEAD'], text=True).strip(),
               'repo_status': subprocess.check_output(['git', '-C', str(REPO), 'status', '--porcelain'], text=True),
               'rendering': 'Not performed: LibreOffice not available; review is content/structure, not a rendered layout audit.'}
    (OUT / 'extraction-receipt.json').write_text(json.dumps(receipt, indent=2), encoding='utf-8')
    print(json.dumps(receipt, indent=2))
    print(json.dumps([{'id': r['id'], 'path': r['path'], 'slides': r['slide_count']} for r in records], ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()

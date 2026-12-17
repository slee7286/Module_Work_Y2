"""Fetch public source bodies, retaining HTTP receipts and page boundaries.
All output is confined to this script's economics directory. No model APIs.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json, datetime, hashlib
import urllib.request, urllib.error, subprocess

ROOT = Path(__file__).resolve().parent
CAP = ROOT / 'captures'
CAP.mkdir(exist_ok=True)
SOURCES = [
    ('E2', 'ford-doj', 'https://www.justice.gov/atr/page/file/1046221/dl?inline='),
    ('E3', 'crawford-et-al', 'https://web.stanford.edu/~ayurukog/ECTA14031.pdf'),
]

def fetch(item):
    sid, name, url = item
    request = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
    try:
        response = urllib.request.urlopen(request, timeout=90)
    except urllib.error.HTTPError as error:
        response = error
    body = response.read()
    receipt = dict(source_id=sid, url=url, resolved_url=response.url,
                   http_status=response.code,
                   retrieved_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   content_type=response.headers.get('content-type'), bytes=len(body))
    if body.startswith(b'%PDF'):
        path = CAP / (name + '.pdf')
        path.write_bytes(body)
        raw = subprocess.check_output(['pdftotext','-layout',str(path),'-']).decode()
        split = raw.split('\f')
        if not split[-1].strip(): split.pop()
        pages = [f'=== PHYSICAL PDF PAGE {i+1} ===\n' + p for i,p in enumerate(split)]
        text = '\n\n'.join(pages)
        (CAP / (name + '.txt')).write_text(text)
        receipt.update(capture_file=str(path.relative_to(ROOT)),text_file=f'captures/{name}.txt',
                       pages=len(pages),characters=len(text),sha256=hashlib.sha256(body).hexdigest(),
                       status='body retrieved; pending inspection')
    else:
        (CAP / (name + '.html')).write_bytes(body)
        receipt.update(capture_file=f'captures/{name}.html', status='not PDF; inspect before citation')
    return receipt

if __name__ == '__main__':
    results = list(ThreadPoolExecutor(2).map(fetch, SOURCES))
    (ROOT / 'fetch-receipt.json').write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2))

"""Retain public research pages with stable local citations; no model calls."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime, timezone
import urllib.request
import urllib.error
import subprocess
import hashlib
import json
import gzip
import re
import shutil
import argparse

ROOT = Path(__file__).resolve().parent
HELPER = '/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py'

class TextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0
    def handle_starttag(self, tag, attrs):
        if tag in {'script', 'style', 'noscript', 'svg'}:
            self.skip += 1
        if not self.skip and tag in {'p', 'div', 'br', 'li', 'h1', 'h2', 'h3', 'h4', 'tr', 'td', 'section'}:
            self.parts.append('\n')
    def handle_endtag(self, tag):
        if tag in {'script', 'style', 'noscript', 'svg'} and self.skip:
            self.skip -= 1
        if not self.skip and tag in {'p', 'div', 'li', 'h1', 'h2', 'h3', 'h4', 'tr', 'section'}:
            self.parts.append('\n')
    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)
    def text(self):
        lines = [re.sub(r'[\t \r\f\v]+', ' ', x).strip() for x in ''.join(self.parts).splitlines()]
        return '\n'.join(x for x in lines if x) + '\n'

def register(url, title):
    p = subprocess.run(['python3', HELPER, '--ledger', str(ROOT / 'sources-ledger.json'), 'add', url, '--title', title], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr)
    ledger = json.loads((ROOT / 'sources-ledger.json').read_text())
    matches = [s['id'] for s in ledger['sources'] if s['url'] == url or s['url'].rstrip('/') == url.rstrip('/')]
    return matches[0] if matches else None

def fetch(entry):
    (ROOT / 'captures').mkdir(exist_ok=True)
    name, url = entry['name'], entry['url']
    sid = register(url, entry.get('title', name))
    rec = {'name': name, 'url': url, 'source_id': sid, 'accessed': datetime.now(timezone.utc).isoformat(), 'read_status': 'not yet read'}
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36', 'Accept-Encoding': 'gzip'})
        with urllib.request.urlopen(req, timeout=55) as res:
            body = res.read()
            if res.headers.get('Content-Encoding') == 'gzip':
                body = gzip.decompress(body)
            rec.update(status=res.status, final_url=res.url, content_type=res.headers.get('Content-Type', ''))
        pdf = body.startswith(b'%PDF')
        raw = ROOT / 'captures' / (name + ('.pdf' if pdf else '.html'))
        raw.write_bytes(body)
        txt = ROOT / 'captures' / (name + '.txt')
        if pdf:
            if not shutil.which('pdftotext'):
                raise RuntimeError('pdftotext unavailable')
            p = subprocess.run(['pdftotext', '-layout', str(raw), str(txt)], capture_output=True, text=True)
            if p.returncode:
                raise RuntimeError(p.stderr)
        else:
            parser = TextParser()
            parser.feed(body.decode('utf-8', errors='replace'))
            txt.write_text(parser.text())
        text = txt.read_text()
        rec.update(raw_path=str(raw.relative_to(ROOT)), text_path=str(txt.relative_to(ROOT)), raw_sha256=hashlib.sha256(body).hexdigest(), text_sha256=hashlib.sha256(text.encode()).hexdigest(), characters=len(text), status='captured')
        if len(text) < 400 or re.search(r'^(Access Denied|Just a moment|Forbidden)', text[:200], re.I):
            rec['status'] = 'possible block or shell; inspect before use'
    except Exception as e:
        rec.update(status='failed', error=type(e).__name__ + ': ' + str(e))
    with (ROOT / 'fetch-register.jsonl').open('a') as f:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    return rec

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('list_file')
    args = parser.parse_args()
    for e in json.loads(Path(args.list_file).read_text()):
        print(json.dumps(fetch(e), ensure_ascii=False), flush=True)

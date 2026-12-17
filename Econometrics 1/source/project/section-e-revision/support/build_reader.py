"""Create the review PDF and self-contained Section E rehearsal content."""
from base64 import b64encode
from html import escape as h
from io import BytesIO
from pathlib import Path
from urllib.parse import quote
import pymupdf
from PIL import Image, ImageDraw
from section_e import SLIDES, SHORT
from build_decks import INTEGRATED, STANDALONE, OUT

SUP = Path(__file__).resolve().parent
REVIEW = OUT / 'Section E - Review.pdf'

HTML = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Section E · Econometrics I rehearsal</title>
<style>
:root{--ink:#102d53;--blue:#164cb5;--muted:#42607e;--rule:#d1dfed;--paper:#f1f6fb;--ice:#e8f1fc}
*{box-sizing:border-box}html{scroll-padding-top:1rem}body{margin:0;background:var(--paper);color:var(--ink);font:1rem/1.58 system-ui,sans-serif}main,.bar{max-width:72rem;margin:auto;padding:0 clamp(1rem,4vw,3rem)}header{background:var(--ink);color:#fff;border-top:5px solid #608be8}header .bar{padding-block:clamp(1.45rem,4vw,3rem)}h1,h2,h3{line-height:1.16;margin-top:0}h1{font:600 clamp(2.2rem,5vw,3.9rem)/1.03 Georgia,serif;margin:.3rem 0 .9rem}h2{font:600 clamp(1.58rem,3vw,2.2rem)/1.12 Georgia,serif}h3{margin:1.5rem 0 .45rem}p{margin:.45rem 0 .95rem}header p{max-width:64ch;color:#d9e9fa}a{color:var(--blue);text-underline-offset:.18em}header a{color:#e8f1fc}button,summary,a{touch-action:manipulation}a:focus-visible,summary:focus-visible{outline:3px solid #7b65bb;outline-offset:3px}.eyebrow,.tag{font-size:.78rem;font-weight:750;letter-spacing:.06em}.lead{font-weight:650}nav,.jump{display:flex;gap:.5rem 1.1rem;flex-wrap:wrap}nav{margin-top:1.25rem}main{padding-block:1.1rem 2rem}section{padding:clamp(1rem,3vw,2rem);background:white;border:1px solid var(--rule);border-radius:.65rem;margin:1rem 0 1.35rem}section p{max-width:80ch}.equation,.callout{background:var(--ice);border-left:3px solid var(--blue);padding:.7rem .9rem;margin:.8rem 0;font-variant-numeric:tabular-nums}.table{max-width:100%;overflow:auto}table{border-collapse:collapse;width:100%;text-align:left}th,td{vertical-align:top;padding:.6rem;border:1px solid var(--rule)}thead{background:var(--ice)}article{padding-top:1.15rem;margin-top:1.35rem;border-top:1px solid var(--rule);display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:1.25rem}article h3{margin:.28rem 0 .55rem}.tag,.sources{color:var(--muted)}.sources{font-size:.88rem}.preview{display:block;width:100%;height:auto;border:1px solid var(--rule)}details{margin-top:.65rem}summary{color:var(--blue);font-weight:700;cursor:pointer;padding:.35rem 0}details article{margin-top:.75rem}.files{font-size:.93rem}footer{color:var(--muted);font-size:.9rem}
@media(max-width:740px){article{grid-template-columns:1fr}.table table{min-width:38rem}}
@media print{header{color:#000;background:#fff;border:0}header p,header a{color:#102d53}main,.bar{padding:0}article{break-inside:avoid}body{background:#fff}}
</style></head><body>
<header><div class="bar"><div class="eyebrow">ECONOMETRICS I · GROUP A6</div><h1>Section E rehearsal</h1>
<p>What the Aegean study establishes, where its causal argument stops, and how first-arrival ports could share reception capacity with Greece and its EU partners.</p>
<nav aria-label="Contents"><a href="#script">Two-minute script</a><a href="#slides">Slide-by-slide</a><a href="#methods">Methods</a><a href="#policy">Policy</a></nav></div></header>
<main><section id="script"><h2>Short rehearsal script</h2>
<p class="lead">Approximate two-minute cut · @WORDS@ words. The PowerPoint notes keep the group draft’s 2:45 block (8:10–10:55).</p>
<p>Start after the coastal-shock example on physical slide 43. The shorter route uses the same visible slides; advance quickly through the counterfactual, pre-trends and IV recap. Rehearse the click timing with the group.</p>
@SHORT@<p class="files">@LINKS@</p></section>
<section id="slides"><h2>Slide-by-slide rehearsal</h2><p>Numbers are physical positions in the full PowerPoint. The core route skips slides 50 and 55.</p>
<div class="jump" aria-label="Jump to physical slide">@JUMPS@</div>@CORE@
<details id="backups"><summary>Show the 2 hidden backup slides</summary>@BACKUP@</details></section>
@PRIMER@
<footer>Built from Metrics Draft Pres. V7_Merit_Aid_DiD informed the structure only: interpretation, internal validity, external validity and policymaker questions. Its estimates and programme are not evidence about Greece.</footer></main></body></html>'''


def preview(pg, width=1000):
    scale = width / pg.rect.width
    p = pg.get_pixmap(matrix=pymupdf.Matrix(scale,scale), alpha=False)
    return Image.frombytes('RGB',(p.width,p.height),p.samples)


def render():
    fmt=lambda t:f'{t//60}:{t%60:02d}'
    t, core, backup = 490, [], []
    with pymupdf.open(SUP / (INTEGRATED.stem + '.pdf')) as d, pymupdf.open() as review:
        assert len(d)==62
        review.insert_pdf(d,from_page=44,to_page=54)
        review.set_metadata({'title':'Section E · Limitations and policy recommendation · Review (includes hidden backups)'})
        review.save(REVIEW, garbage=4, deflate=True)
        sheet = Image.new('RGB', (1560,1264), '#E9E9E9')
        draw = ImageDraw.Draw(sheet)
        for n,num,title,k,layout,bits,take,seconds,script,sources,detail in SLIDES:
            im = preview(d[n-1]); sm = im.resize((512,288),Image.Resampling.LANCZOS)
            x,y = 4+(n-45)%3*520, (n-45)//3*316
            sheet.paste(sm,(x,y+18)); draw.text((x,y+3),str(n),fill='black')
            buf=BytesIO(); im.save(buf,format='PNG',optimize=True)
            label = f'Slide {n} · {fmt(t)}–{fmt(t+seconds)}' if seconds else f'Hidden slide {n}'
            spoken = 'Say' if seconds else 'If asked'
            art = (f'<article id="s{n}"><img class="preview" src="data:image/png;base64,{b64encode(buf.getvalue()).decode()}" '
                   f'width="{im.width}" height="{im.height}" alt="Slide {n}: {h(title)}. {h(take)}">'
                   f'<div><div class="tag">{label}</div><h3>{h(title)}</h3><p><b>{spoken}:</b> <span class="spoken">{h(script)}</span></p>'
                   f'<details><summary>Preparation and exact sources</summary><p>{h(detail)}</p><p class="sources">{h(sources)}</p></details></div></article>')
            (core if seconds else backup).append(art)
            t += seconds
        sheet.save(SUP/'revised-contact.png')
    links = ' · '.join(f'<a href="{quote(p.name)}">{text}</a>' for p,text in ((INTEGRATED,'Full revised PowerPoint'), (STANDALONE,'Section E PowerPoint'), (REVIEW,'Section E review PDF')))
    values = {'WORDS':str(len(SHORT.split())), 'SHORT':'\n'.join(f'<p>{h(p)}</p>' for p in SHORT.split('\n\n')),
              'LINKS':links,'CORE':'\n'.join(core),'BACKUP':'\n'.join(backup),
              'JUMPS':' '.join(f'<a href="#s{row[0]}">{row[0]}</a>' for row in SLIDES if row[-4]),
              'PRIMER':(SUP/'primer.html').read_text()}
    page=HTML
    for k,value in values.items():
        page=page.replace(f'@{k}@',value)
    (OUT/'index.html').write_text(page)
    print(f'Review PDF and HTML built from 11 actual renders: {len(core)} core, {len(backup)} hidden.')


if __name__ == '__main__':
    render()

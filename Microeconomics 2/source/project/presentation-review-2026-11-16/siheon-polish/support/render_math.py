"""Compile actual LaTeX locally, then export high-resolution PNG and vector SVG."""
from pathlib import Path
from math import ceil
import json,subprocess
import fitz
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';ASSETS=HERE/'assets';ASSETS.mkdir(exist_ok=True)
KATEX=HERE.parent/'main-handoff/support/webdeps/node_modules/katex'
eqs=json.loads((SUP/'equations.json').read_text())
script="const fs=require('fs'),k=require(process.argv[1]);let x=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(Object.fromEntries(Object.entries(x).map(([id,tex])=>[id,k.renderToString(tex,{displayMode:true,throwOnError:true,strict:'error',trust:false,output:'htmlAndMathml'})]))));"
r=subprocess.run(['node','-e',script,str(KATEX)],input=json.dumps(eqs),capture_output=True,text=True,check=True);compiled=json.loads(r.stdout)
css=(KATEX/'dist/katex.min.css').as_uri();assets=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    context=browser.new_context(viewport={'width':2400,'height':700},device_scale_factor=4,offline=True)
    page=context.new_page()
    for key,math in compiled.items():
        html='<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="'+css+'"><style>html,body{padding:0;margin:0;background:transparent;width:max-content;}#math{display:inline-block;padding:9px 12px;color:#14283B;font-size:72px;white-space:nowrap;}.katex{font-size:1em}.katex-display{margin:0;text-align:left}</style></head><body><div id="math">'+math+'</div></body></html>'
        h=ASSETS/(key+'.html');h.write_text(html)
        page.goto(h.as_uri(),wait_until='networkidle');page.evaluate('document.fonts.ready')
        assert page.locator('.katex-error').count()==0
        box=page.locator('#math').bounding_box();width=ceil(box['width'])+2;height=ceil(box['height'])+2
        page.set_viewport_size({'width':width,'height':height})
        page.locator('#math').screenshot(path=str(ASSETS/(key+'.png')),omit_background=True)
        pdf=page.pdf(width=f'{width}px',height=f'{height}px',margin={'top':'0','right':'0','bottom':'0','left':'0'},print_background=False,page_ranges='1')
        (ASSETS/(key+'.pdf')).write_bytes(pdf)
        with fitz.open(stream=pdf,filetype='pdf') as doc:
            assert len(doc)==1
            (ASSETS/(key+'.svg')).write_text(doc[0].get_svg_image(text_as_path=True))
        assets.append({'key':key,'latex':eqs[key],'png':str(ASSETS/(key+'.png')),'svg':str(ASSETS/(key+'.svg')),'css_width':width,'css_height':height,'device_scale_factor':4,'font_errors':page.locator('.katex-error').count()})
    browser.close()
(SUP/'math-assets.json').write_text(json.dumps(assets,indent=2))
print(json.dumps({'compiled_latex_expressions':len(assets),'errors':sum(a['font_errors'] for a in assets),'offline':True,'outputs':'4x transparent PNG plus vector SVG and source LaTeX'},indent=2))

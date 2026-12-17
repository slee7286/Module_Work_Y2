from pathlib import Path
from playwright.sync_api import sync_playwright
import os, json
base=Path(__file__).resolve().parent
html=(base/'Machine_Learning_Python.html').as_uri()
with sync_playwright() as pw:
    shell=next(Path.home().glob('.cache/ms-playwright/chromium_headless_shell-1255/**/chrome-headless-shell'))
    browser=pw.chromium.launch(executable_path=str(shell),args=['--no-sandbox'])
    page=browser.new_page(offline=True,viewport={'width':1260,'height':975})
    net=[];errs=[]
    page.on('request',lambda r:net.append(r.url[:100]) if r.url.startswith('http') else None)
    page.on('pageerror',lambda e:errs.append(str(e)[:120]))
    page.goto(html,wait_until='load')
    def snap(f):page.screenshot(path=str(Path(os.environ['TMPDIR'])/('mlnb-'+f+'.png')))
    snap('home')
    for i in range(1,13):
        page.locator(f'a[href="#w{i}"]').first.click()
        assert page.url.endswith(f'#w{i}')
        assert abs(page.locator(f'[id="w{i}"]').bounding_box()['y'])<70
        if i==12:snap('exam')
    blocks=page.locator('details')
    assert blocks.count()==len(json.loads((base/'listings.json').read_text()))
    assert page.locator('details pre:visible').count()==0
    blocks.first.locator('summary').click()
    assert blocks.first.locator('pre').is_visible()
    blocks.first.evaluate('(d) => d.scrollIntoView()');snap('ref')
    blocks.first.locator('summary').click()
    imgs=page.locator('img')
    assert imgs.evaluate_all('a=>a.every(x=>x.complete && x.naturalWidth>0)')
    for identifier, label in [('ml-ps3-grid','grid'),('ml-ps4-compare','gd'),('ml-tower-demo','fig')]:
        image=page.locator(f'[id="cell-id={identifier}"] img')
        image.evaluate('(e)=>e.scrollIntoView({block:"center"})');snap(label)
    blocks.evaluate_all('a=>a.forEach(e=>e.open=true)')
    assert page.locator('details pre:visible').count()==blocks.count()
    stats={'figures':imgs.count(),'listings':blocks.count(),'scripts':net,'errors':errs}
    for w in (1260,390,320):
        page.set_viewport_size({'width':w,'height':950})
        stats[w]=page.evaluate('()=>[innerWidth,document.documentElement.scrollWidth]')
        if w==390:page.evaluate('()=>scrollTo(0,0)');snap('mobile')
    print(stats)
    assert not net and not errs
    assert all(stats[w][0]==stats[w][1] for w in (1260,390,320))
    browser.close()

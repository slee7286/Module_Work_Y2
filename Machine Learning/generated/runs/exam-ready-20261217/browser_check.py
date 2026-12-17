from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,os,json,re
root=Path(__file__).parent; base=root.parents[3];modules=['Corporate Finance and Capital Markets','Econometrics 1','Machine Learning','Microeconomics 2'];dirs=[base/m/'generated'for m in modules];live='live' in sys.argv
if not live: dirs=[d/'runs'/root.name/'release' for d in dirs]
start=(base if live else root)/'Finals.html'
with sync_playwright()as pw:
    exe=next(Path.home().glob('.cache/ms-playwright/chromium_headless_shell-1255/**/chrome-headless-shell'))
    b=pw.chromium.launch(executable_path=str(exe),headless=True)
    ctx=b.new_context(offline=True,viewport={'width':1260,'height':940})
    page=ctx.new_page();net=[];errors=[];test=[]
    page.on('request',lambda req:net.append(req.url) if req.url.startswith('http') else None);page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_default_timeout(5500)
    def go(p):page.goto(p.as_uri(),wait_until='load')
    def widths(tag):
        for w in [1260,390,320]:
            page.set_viewport_size({'width':w,'height':940});width=page.evaluate('document.documentElement.scrollWidth');assert width<=w,(tag,w,width)
        page.set_viewport_size({'width':1260,'height':940})
    go(start);widths('start');assert page.locator('.card').count()==4
    page.screenshot(path=str(Path(os.environ['TMPDIR'])/'exam-home.png'))
    for i,d in enumerate(dirs):
        if live:
            go(start);page.get_by_text('Open module',exact=True).nth(i).click();page.wait_for_url((d/'index.html').as_uri())
        else:go(d/'index.html')
        widths(i);page.locator('#expand').click();widths(i)
        assert page.locator('main details[open]').count()==page.locator('main details').count()
        page.locator('#query').fill(['rights','Mundlak','Bandits','moral hazard'][i]);found=page.locator('main details:visible').count();assert found>0
        if i==2:page.screenshot(path=str(Path(os.environ['TMPDIR'])/'exam-ml-index.png'))
        page.locator('#query').fill('xyznoresultxyz');assert not page.locator('main details:visible').count()
        page.locator('#query').fill('');assert not page.locator('main details[open]').count()
        test.append(dict(module=modules[i],hits=found,chapters=page.locator('main details').count(),links=page.locator('a').count()))
    go(dirs[1]/'Econometrics_1_R.html');widths('R');assert page.locator('img').count()==8
    assert page.evaluate('Array.from(document.images).every(im=>im.complete && im.naturalWidth>0 && im.src.startsWith("data:"))')
    assert page.evaluate('Array.from(document.querySelectorAll(\'a[href^="#"]\')).every(a=>document.getElementById(decodeURIComponent(a.hash.slice(1))))')
    body=page.locator('body').inner_text();assert all(k in body for k in ['4.671','7.9E-07','0.0758','0.02405','Mundlak','0.212','Lecture 7'])
    go(dirs[2]/'Machine_Learning_Python.html');widths('ipynb');assert page.locator('details').count()==171
    for j in range(1,13):
        page.locator(f'a[href="#w{j}"]').first.click();page.wait_for_url(re.compile(f'#w{j}$'));assert abs(page.locator(f'[id="w{j}"]').bounding_box()['y'])<70
    assert not page.locator('details pre:visible').count();page.screenshot(path=str(Path(os.environ['TMPDIR'])/'exam-ml-section.png'))
    page.locator('details summary').first.click();assert page.locator('details pre:visible').count()==1
    page.evaluate('document.querySelectorAll("details").forEach(d=>d.open=true)');assert page.locator('details pre:visible').count()==171
    assert page.evaluate('Array.from(document.images).every(im=>im.complete && im.naturalWidth>0 && im.alt)');widths('open-notebook')
    assert not net and not errors,(net[:2],errors[:2]);b.close();print(test);print('All widths, offline scripts, companion images, outputs, links and toggles passed')
    (root/('browser-live.json'if live else 'browser-stage.json')).write_text(json.dumps(test,indent=2))
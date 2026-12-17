from pathlib import Path
import sys,json,os,hashlib
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
folder=root/sys.argv[1]
pagefile=(root.parents[1] if '--local' in sys.argv else folder)/'index.html'
report=json.loads((root.parent/'contents-20261216/book02/verification.json').read_text())['editions']
stem='Corporate_Finance_and_Capital_Markets_Complete'
with sync_playwright() as pw:
    chrome=next(Path.home().glob('.cache/ms-playwright/chromium_headless_shell-1255/**/chrome-headless-shell'))
    browser=pw.chromium.launch(executable_path=str(chrome));p=browser.new_page(offline=True,viewport={'width':1230,'height':950})
    issues=[];p.on('pageerror',lambda x:issues.append(str(x)));p.on('request',lambda x:issues.append(x.url) if not x.url.startswith('file:') else None)
    p.goto(pagefile.as_uri());search=p.get_by_role('searchbox');assert search.count()==1
    links=p.locator('a').evaluate_all('els=>els.map(a=>a.getAttribute("href"))')
    assert [x for x in links if x.startswith('DV_Press_')]==['DV_Press_Section_13.xlsx','DV_Press_Section_13.pdf','DV_Press_Section_13_FULL.pdf']
    assert p.locator('aside a').count()==3
    for link in p.locator('aside a').all():
        assert link.is_visible() and (pagefile.parent/link.get_attribute('href')).is_file()
    with p.expect_download() as pending:
        p.locator('aside a').first.click()
    dl=pending.value
    assert dl.suggested_filename=='DV_Press_Section_13.xlsx' and dl.path().read_bytes()==(pagefile.parent/dl.suggested_filename).read_bytes()
    assert len(links)==8+2*len(report['study']['outline'])
    assert p.locator('article summary > span:first-child,article li > span:first-child').all_text_contents()==[t for d,t,page in report['study']['outline']]
    for label,tag in [('study',''),('_FULL','_FULL')]:
        assert [l for l in links if l.startswith(stem+tag+'.pdf#')]==[stem+tag+'.pdf#page='+str(page) for d,t,page in report[label]['outline']]
    assert p.locator('article').count()==34
    assert p.locator('article details[open]').count()==0
    p.locator('article summary').first.click();assert p.locator('article details[open]').count()==1
    p.locator('article summary').first.focus();p.keyboard.press('Enter');assert not p.locator('article details[open]').count()
    for w in [1230,390,320]:
        p.set_viewport_size({'width':w,'height':920});search.fill('');p.evaluate('window.scrollTo(0,0)')
        assert p.evaluate('document.documentElement.scrollWidth')==w
        if w==1230:p.screenshot(path=str(Path(os.environ['TMPDIR'])/'cf-web-home.png'))
        p.get_by_role('button',name='Expand all').click();assert p.locator('article details[open]').count()==34
        assert p.evaluate('document.documentElement.scrollWidth')==w
        p.get_by_role('button',name='Collapse all').click()
        for query,target in [('dv press','Discount rate, terminal value'),('terminal value','Discount rate, terminal value'),('HP 17bII+','set the period'),('TCE','ex-rights price'),('CAPM','CAPM')]:
            search.fill(query);assert p.get_by_text(target,exact=False).first.is_visible(),(query,target)
            assert p.evaluate('document.documentElement.scrollWidth')==w
            if query=='dv press' and w in [1230,320]:p.screenshot(path=str(Path(os.environ['TMPDIR'])/f'cf-web-{w}.png'))
        search.fill('zzzz_not_a_topic');assert p.locator('article:visible').count()==0 and p.get_by_text('No matches',exact=False).is_visible()
        search.fill('');assert p.locator('article:visible').count()==34 and p.locator('article details[open]').count()==0
    browser.close();assert not issues,issues
result=dict(index_sha256=hashlib.sha256(pagefile.read_bytes()).hexdigest(),links=len(links),widths=[1230,390,320],chapters=34,external_requests=issues)
print(result)
if '--local' not in sys.argv:(folder/'browser.json').write_text(json.dumps(result,indent=2)+'\n')
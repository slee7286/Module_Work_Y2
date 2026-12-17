"""Build a portable, offline group reading edition; source presentation is read-only."""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction as F
from html import escape as esc
from typing import Any
import base64,json,re,subprocess
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';ROOT=HERE.parent
inv=json.loads((SUP/'deck-inventory.json').read_text());SOURCE=Path(inv['source'])
assert sha256(SOURCE.read_bytes()).hexdigest()==inv['source_sha256']
assert all(c['pass'] for c in inv['checks'])
notes=json.loads((SUP/'slide-notes.json').read_text());review=json.loads((SUP/'review-points.json').read_text())
assert len(notes)==inv['total']==43 and len({r['id'] for r in review})==len(review)
for r in review:
    assert all(1<=n<=43 for n in r['slides'])
    assert r['quote'] in '\n'.join(inv['rows'][r['quote_slide']-1]['text']),(r['id'],'not a source quote')

def uri(p,mime):return 'data:'+mime+';base64,'+base64.b64encode(Path(p).read_bytes()).decode()
def section(n):
    if n==1:return 'Cover'
    if n<=5:return 'Case and mechanism'
    if n<=14:return 'The government’s theory'
    if n<=24:return 'The two defences'
    if n<=30:return 'Hidden technical backup'
    if n<=37:return 'Calibration and outcomes'
    return 'Assessment and limitations'

def matrix(headers,rows,classes=None):
    body=''
    for i,(label,cells) in enumerate(rows):
        body+='<tr><th scope="row">'+esc(label)+'</th>'
        for j,cell in enumerate(cells):
            cls=(classes or {}).get((i,j),'');tag='<span class="cell-tag">'+('SPE' if cls=='spe' else 'Nash equilibrium')+'</span>' if cls else ''
            body+=f'<td class="{cls}">{esc(cell)}{tag}</td>'
        body+='</tr>'
    return '<div class="matrix-wrap"><table class="matrix"><thead><tr>'+''.join('<th scope="col">'+esc(h)+'</th>' for h in headers)+'</tr></thead><tbody>'+body+'</tbody></table></div>'

plans=['AA','AR','RA','RR'];offers=[];calculations:dict[str,Any]={'bargaining':[],'retail':[],'fee':[],'thresholds':[]}
regimes=[('before','Before merger',(0,0),'A zero fallback makes both offers acceptable.'),('strong','Unprotected merger',(20,0),'The stronger blackout fallback makes rejecting Low credible.'),('weak','Weaker recapture',(5,0),'A lower blackout payoff restores acceptance of both offers.'),('arbitration','Costly arbitration',(5,85),'Continued carriage replaces blackout; the rival has a positive outside option. Gross (10, 90) minus costs (5, 5) gives (5, 85).')]
accepted=[(10,90),(30,70)]
def solve(fallback):
    cells=[[accepted[i] if p[i]=='A' else fallback for p in plans] for i in range(2)]
    ne=[(i,j) for i in range(2) for j in range(4) if cells[i][j][0]==max(cells[i][k][0] for k in range(4)) and cells[i][j][1]==max(cells[k][j][1] for k in range(2))]
    credible=[j for j,p in enumerate(plans) if all((accepted[i][0]>=fallback[0] if p[i]=='A' else fallback[0]>=accepted[i][0]) for i in range(2))]
    spe=[(i,j) for i,j in ne if j in credible]
    return cells,ne,spe
for key,title,fallback,meaning in regimes:
    cells,ne,spe=solve(fallback);expected=('High','RA') if key=='strong' else ('Low','AA')
    assert len(spe)==1 and (['Low','High'][spe[0][0]],plans[spe[0][1]])==expected
    record={'key':key,'fallback':fallback,'cells':cells,'nash':[[['Low','High'][i],plans[j]] for i,j in ne],'spe':[[['Low','High'][i],plans[j]] for i,j in spe]};calculations['bargaining'].append(record)
    classes={(i,j):'spe' for i,j in spe};table=matrix(['Rival / Turner',*plans],[(label,[str(c) for c in cells[i]]) for i,label in enumerate(['Low','High'])],classes)
    ne_text=', '.join('('+['Low','High'][i]+', '+plans[j]+')' for i,j in ne)
    offers.append({'key':key,'title':title,'html':f'<h4>{esc(title)}</h4><p>{esc(meaning)}</p><p class="units">Rejection continuation: {esc(str(fallback))}. Cell order: Turner-side owner, rival distributor.</p>'+table+f'<div class="result"><p><strong>Unique SPE: ({expected[0]}, {expected[1]})</strong> → {cells[spe[0][0]][spe[0][1]]}.</p></div><p class="caption">All pure-strategy normal-form Nash equilibria: {esc(ne_text)}. Only the highlighted cell also has optimal responses in both subgames.</p>'})
assert [len(r['nash']) for r in calculations['bargaining']]==[3,2,3,2]
for b in [0,5,9,10,11,20,29,30,31,35]:
    cells,ne,spe=solve((b,0));calculations['thresholds'].append({'b':b,'spe':spe})
    if b<10:assert spe==[(0,0)]
    if 10<b<30:assert spe==[(1,2)]
    if b>30:assert all(plans[j]=='RR' for i,j in spe)
retail=[]
for cost in [2,4]:
    cells=[]
    for a in [8,10]:
        row=[]
        for b in [8,10]:row.append(((a-2)*(13-a+F(b,4)),(b-cost)*(13-b+F(a,4))))
        cells.append(row)
    ne=[(i,j) for i in range(2) for j in range(2) if cells[i][j][0]==max(cells[k][j][0] for k in range(2)) and cells[i][j][1]==max(cells[i][k][1] for k in range(2))]
    assert ne==([(0,0)] if cost==2 else [(0,1)])
    integers=[[[int(x) for x in c] for c in row] for row in cells];calculations['retail'].append({'cost_b':cost,'cells':integers,'nash':ne})
    table=matrix(['A / B','B price 8','B price 10'],[(f'A price {p}',[str(tuple(int(x) for x in c)) for c in cells[i]]) for i,p in enumerate([8,10])],{x:'ne' for x in ne})
    equilibrium=([8,10][ne[0][0]],[8,10][ne[0][1]])
    retail.append({'key':str(cost),'title':f'B cost {cost}','html':f'<h4>A’s unit cost is two; B’s is {cost}.</h4>'+table+f'<div class="result">Unique price equilibrium: <strong>{equilibrium}</strong>. Payoffs are ordered (A profit, B profit).</div>'})
fee=[]
for key,title,a,m,L,d in [('baseline','Baseline',F(1,2),F(12),F(8,100),F(1,4)),('weight','Weight 50% → 70%',F(7,10),F(12),F(8,100),F(1,4)),('margin','Half the contribution',F(1,2),F(6),F(8,100),F(1,4)),('departures','Half the departures',F(1,2),F(12),F(4,100),F(1,4)),('diversion','Half the diversion',F(1,2),F(12),F(8,100),F(1,8))]:
    N=1000;leavers=N*L;recapture=leavers*d;total=recapture*m;dw=(1-a)*m*L*d
    r={'key':key,'alpha':str(a),'m':str(m),'L':str(L),'d':str(d),'departures':float(leavers),'recaptured':float(recapture),'contribution':float(total),'fee':float(dw)};calculations['fee'].append(r)
    tex=rf'\begin{{aligned}}\Delta w&=(1-{float(a):g})\times{float(m):g}\\&\quad\times{float(L):g}\times{float(d):g}\\&=\${float(dw):g}.\end{{aligned}}'
    fee.append({'key':key,'title':title,'html':f'<h4>{esc(title)} · hypothetical monthly example</h4><p>Start with one thousand rival subscribers. {float(leavers):g} leave; {float(recapture):g} choose DIRECTV; their monthly contribution totals ${float(total):g}. The fee increment is spread over all one thousand rival subscribers.</p>\\['+tex+'\\]'+f'<div class="result"><strong>${float(dw):g} per rival subscriber per month.</strong> Assumed contribution per recaptured customer: ${float(m):g}; departures: {float(L*100):g}%; DIRECTV diversion among leavers: {float(d*100):g}%; Turner weight: {float(a*100):g}%.</div>'})
assert [r['fee'] for r in calculations['fee']]==[.12,.072,.06,.06,.06]
assert (1-F(7,10))/(1-F(1,2))==F(3,5)
programming=(F(15286,13949)-1)*100;income=(F(7239,10498)-1)*100
assert f'{float(programming):+.1f}%'=='+9.6%' and f'{float(income):+.1f}%'=='-31.0%'
calculations['financial']={'programming_change_percent':float(programming),'operating_income_change_percent':float(income)}
calculations['nash_example']={'before':[50,50],'after':[60,40]};assert 20+F(1,2)*(100-20)==60
(SUP/'model-verification.json').write_text(json.dumps(calculations,indent=2))

figures=[
('50% / 71%','Assumed Turner bargaining weight versus the chapter’s threshold for net consumer benefits, holding its other assumptions fixed.','Neither is an empirically identified replacement weight.','chapter'),
('9%','Adjusted Turner subscriber-loss input in the original public Shapiro report.','Not interchangeable with the historical 9.4-percent calculation.','public'),
('9.4% / 4.8%','Historical Suddenlink–Viacom benchmark and a trend-corrected comparison.','Not observed Turner departures. The chapter/report specification discrepancy remains bounded, not fully resolved.','public'),
('10% / 20%','Outside-pay-TV allocation assumptions discussed in the defence comparison.','Not the conditional fraction of leavers choosing DIRECTV.','chapter'),
('$1,324 / $821','Reported customer lifetime values.','Not monthly contribution and not a ready-to-use monthly fee calibration.','district'),
('70% / 0.60','Illustrative weight change: fifty to seventy percent; the fee increment becomes sixty percent of baseline.','Forty percent lower, not sixty percent lower; separate from the seventy-one-percent threshold.','models'),
('+$0.76 / +16.2%','Original-report predicted Turner fee increase per rival MVPD subscriber per month.','A wholesale forecast, not a realised household bill increase; do not mix with a later rebuttal specification.','public'),
('+$0.22 to +$0.60','Original-report predicted rival retail-price changes per subscriber per month.','Not an amount to add to the industry average or a realised price series.','public'),
('−$0.26 / +$0.27','Original-report predicted DIRECTV reduction and overall net average increase, respectively, per subscriber per month.','Different populations; the net average already includes efficiencies.','public'),
('−$0.48 / −$0.52','Chapter-reported defence forecast versus trial testimony’s fifty-two-cent benefit.','Different reported specifications, not an arithmetic error to silently repair or an output of the teaching tree.','chapter'),
('+$10 / $14.99','DIRECTV Now monthly increase on existing base packages in April 2019; HBO Max monthly launch price in May 2020.','One is a change, the other a level. Neither identifies the merger’s causal effect.','retail,launch'),
('$352m / $700m','Trial-model annual AT&T cost saving versus management-reported 2019 synergies.','Not comparable additive consumer savings. Pass-through is not automatic.','court,synergies'),
('$13.949bn → $15.286bn','WarnerMedia programming direct costs, 2019 versus 2021, from one filing’s comparable series: +9.6%.','Spending is not a consumer benefit or an identified merger effect.','financial'),
('$10.498bn → $7.239bn','WarnerMedia operating income over the same period: −31.0%.','Lower profit does not prove consumer benefit or merger harm.','financial'),
('April 2022','WarnerMedia combined with Discovery; the original integrated ownership did not persist.','A business transaction, not a welfare verdict.','separation'),
('48.1% / about 17%','Share of TV households without pay TV in 2021 versus 2015, as the chapter reports.','Not conditional DIRECTV diversion, a causal merger effect or a measured post-expiry fee forecast.','chapter'),
('Seven years / about 1,000','Duration and approximate distributor scope of Turner’s arbitration offer.','Not indefinite protection; coverage, invocation and excluded products matter.','court'),
('(5, 85)','Current teaching arbitration continuation: gross (10, 90) minus assumed costs (5, 5).','Not an observed award, a costless equal split or a confidential expert estimate.','models')]
figure_html=''.join('<tr><td>'+esc(a)+'</td><td data-label="Measure">'+esc(b)+'</td><td data-label="Limit">'+esc(c)+(' '.join(f' <a href="#source-{part}">Source{str(i+1) if "," in s else ""}</a>' for i,part in enumerate(s.split(','))) if s!='models' else ' <a href="#models">Calculation</a>')+'</td></tr>' for a,b,c,s in figures)
sources=[
('court','D.C. Circuit opinion, 26 February 2019','https://media.cadc.uscourts.gov/opinions/docs/2019/02/18-5214.pdf','Primary legal source. Retained opinion pp.19–24 on the general theory, specific evidence and arbitration; p.33 distinguishes AT&T’s $352m saving from consumer savings. The legal ruling does not identify a causal welfare effect.'),
('chapter','Carlton, Giozov, Israel and Shampine (2023), assigned Chapter 5','','Chapter 5 of Kwoka, Valletti and White (eds), Antitrust Economics at a Time of Upheaval. Sections IV.C–V, footnote 19, technical appendix and original Figure 2. The authors worked for AT&T in the case; Carlton testified. The assignment copy is not rehosted here. Treat its retrospective interpretations as attributed evidence.'),
('public','Carl Shapiro, public redacted expert report','https://www.justice.gov/atr/case-document/file/1081336/dl','Original report, not a later rebuttal specification. Retained physical PDF pp.58, 66, 74 and 134 (printed pp.52, 60, 68 and 128) support the departure-rate distinction and original wholesale/retail forecasts. Selected passages were checked, not the confidential model or every underlying dataset.'),
('retail','DIRECTV Now price announcement, March 2019','https://variety.com/2019/digital/news/att-directv-now-price-hikes-plus-max-hbo-bundles-1203162278','Contemporaneous reporting of the ten-dollar monthly increase on existing base packages, effective April 2019. Describes a price event; does not attribute its causal size to the merger.'),
('financial','AT&T 2021 annual report','https://investors.att.com/~/media/Files/A/ATT-IR-V2/financial-reports/annual-reports/2021/complete-2021-annual-report.pdf','WarnerMedia segment table: the 2021 and 2019 comparative columns give programming direct costs 15,286 and 13,949, and operating income 7,239 and 10,498, in millions of dollars. The reader calculates the 2019–2021 percentage changes.'),
('synergies','AT&T 2019 annual report','https://investors.att.com/~/media/Files/A/ATT-IR-V2/financial-reports/annual-reports/2019/complete-2019-annual-report.pdf','Management reports seven hundred million dollars in synergies. This broader management measure is not the trial-model annual AT&T saving or an independently verified consumer benefit.'),
('launch','HBO Max launch announcement, 27 May 2020','https://press.wbd.com/us/media-release/hbo-max-launches-today','Primary product announcement: $14.99/month at launch; qualifying existing HBO subscribers obtained access at no additional cost, including through named rival providers. Eligibility is not universal.'),
('separation','Discovery and AT&T close WarnerMedia transaction, April 2022','https://www.wbd.com/discovery-and-att-close-warnermedia-transaction','Primary transaction announcement. Establishes the separation event, not its causal welfare consequences.'),
('district','District court opinion, 12 June 2018 (public copy)','https://www.uschamber.com/assets/documents/Memorandum20Opinion20-20United20States20v.20AT26T20Inc.2028USDC20-20District20of20Columbia29.pdf','Retained primary court text, printed p.142, calls the disputed 2016 and 2017 values customer lifetime values and reports $1,324 versus $821. This checks the measure and source; it does not establish that the original expert simulation made a units error. The simplified monthly expression needs matching horizons.')]
source_html=''.join(f'<li id="source-{key}"><strong>'+ (f'<a href="{esc(url,quote=True)}" target="_blank" rel="noopener noreferrer">{esc(title)}</a>' if url else esc(title))+f'</strong><p>{esc(desc)}</p></li>' for key,title,url,desc in sources)

def buttons(items):return ''.join(f'<button type="button" data-value="{x["key"]}" aria-pressed="false">{esc(x["title"])}</button>' for x in items)
guide=(SUP/'guide.html').read_text().replace('OFFER_BUTTONS',buttons(offers)).replace('RETAIL_BUTTONS',buttons(retail)).replace('FEE_BUTTONS',buttons(fee)).replace('FIGURE_ROWS',figure_html).replace('SOURCE_ROWS',source_html)
review_html=''
for r in review:
    review_html+=f'<article class="review-card" id="{r["id"]}"><h3>{esc(r["title"])}</h3><p class="locators">Source file slides '+', '.join(str(n) for n in r['slides'])+f'</p><blockquote>{esc(r["quote"])}</blockquote><p>{esc(r["concern"])}</p><p><strong>Suggested clarification.</strong> {esc(r["suggestion"])}</p><p class="locators">{esc(r["evidence"])}</p><div class="actions">'+''.join(f'<button type="button" data-jump="{n}">File {n}</button>' for n in r['slides'])+f'</div><label><input type="checkbox" data-reviewed="{r["id"]}"> Reviewed on this device</label></article>'

# Every source slide is represented, including the six hidden backups.
ratio=r'\begin{aligned}\frac{\Delta w_{\mathrm{new}}}{\Delta w_{\mathrm{base}}}&=\frac{1-\alpha_{\mathrm{new}}}{1-\alpha_{\mathrm{base}}}\\&\quad\times\frac{m_{\mathrm{new}}}{m_{\mathrm{base}}}\\&\quad\times\frac{L_{\mathrm{new}}}{L_{\mathrm{base}}}\frac{d_{\mathrm{new}}}{d_{\mathrm{base}}}\end{aligned}'
slides=[]
for row,note in zip(inv['rows'],notes):
    s={k:v for k,v in row.items() if k not in ['notes','image']};s['image']=uri(row['image'],'image/webp');s['message']=note['message'];s['section']=section(row['physical'])
    s['transcription']=''.join('<p class="source-line">'+esc(t)+'</p>' for t in row['text'])
    eqs=list(row['equations'])
    if row['physical'] in [13,16,25]:eqs=[r'\Delta w=(1-\alpha)\,m\,L\,d']
    if row['physical']==11:eqs=[r'\begin{aligned}q_i&=13-p_i+0.25p_j,\\\pi_i&=(p_i-w_i)q_i,\\p_i,p_j&\in\{8,10\}.\end{aligned}']
    if row['physical']==9:eqs=[r'\begin{aligned}\max_x\;&(x-b)^\alpha(S-x)^{1-\alpha},\\x^*&=b+\alpha(S-b).\end{aligned}']
    if eqs:
        s['transcription']+='<div class="source-equations"><p class="caption">Equations — typeset reading view, with line breaks adapted:</p>'+''.join('\\['+(ratio if t.startswith('\\frac{\\Delta w_{\\mathrm{new}}}{\\Delta w_{\\mathrm{base}}}=\\frac{1-') else t)+'\\]' for t in eqs)+'</div>'
    slides.append(s)

# Strict local KaTeX; no CDN or runtime math dependency.
pattern=re.compile(r'\\\[(.*?)\\\]|\\\((.*?)\\\)',re.S);requests=[]
parts=[guide,review_html,*[x['html'] for x in offers+retail+fee],*[x['transcription'] for x in slides]]
for part in parts:
    requests.extend((m.group(1) or m.group(2),m.group(1) is not None) for m in pattern.finditer(part))
requests=list(dict.fromkeys(requests));KATEX=ROOT/'main-handoff/support/webdeps/node_modules/katex'
node="const fs=require('fs'),k=require(process.argv[1]);const a=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(a.map(([latex,displayMode])=>k.renderToString(latex,{displayMode,throwOnError:true,strict:'error',trust:false,output:'htmlAndMathml'}))));"
r=subprocess.run(['node','-e',node,str(KATEX)],input=json.dumps(requests),capture_output=True,text=True,check=True);compiled=dict(zip(requests,json.loads(r.stdout)))
def mathify(part):
    def sub(m):
        tex=m.group(1) or m.group(2);display=m.group(1) is not None
        return '<'+('div class="eq"' if display else 'span class="inline-math"')+' data-tex="'+esc(tex,quote=True)+'">'+compiled[(tex,display)]+('</div>' if display else '</span>')
    return pattern.sub(sub,part)
guide=mathify(guide);review_html=mathify(review_html)
for x in offers+retail+fee:x['html']=mathify(x['html'])
for s in slides:s['transcription']=mathify(s['transcription'])
css=(KATEX/'dist/katex.min.css').read_text();font_count=0
def face(m):
    global font_count
    f=re.search(r'url\((fonts/[^)]+\.woff2)\)',m[0]);assert f
    font_count+=1;data=uri(KATEX/'dist'/f[1],'font/woff2')
    return re.sub(r'src:[^;}]+;?',f'src:url("{data}") format("woff2");',m[0])
css=re.sub(r'@font-face\{[^}]+\}',face,css);assert not re.search(r'url\([\"\']?(?!data:)[a-zA-Z./]',css)
css+='\n/* KaTeX is MIT licensed, copyright Khan Academy and contributors. Fonts and equations are embedded for offline use. */\n'+(SUP/'reader.css').read_text()
data={'version':inv['source_sha256'][:16],'filename':SOURCE.name,'visible':inv['visible'],'hidden':inv['hidden'],'slides':slides,'review':review,'offers':offers,'retail':retail,'fee':fee}
serialized=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
first=slides[0]
page='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="Team A6’s current AT&T / Time Warner presentation, with the actual slides, economic models, source distinctions and group review points."><title>AT&amp;T / Time Warner — A6 group presentation</title><style>'''+css+'''</style></head><body><a class="skip" href="#slides">Skip to slides</a><header class="topbar"><div class="wrap"><span class="wordmark">A6 / MICROECONOMICS 2</span><nav aria-label="Reading guide"><a href="#slides">Slides</a><a href="#argument">Argument</a><a href="#models">Models</a><a class="optional" href="#figures">Figures</a><a class="optional" href="#sources">Sources</a></nav><button type="button" id="reviewToggle" aria-expanded="false" aria-controls="reviewPanel">Review points <span class="badge" id="reviewCount">'''+str(len(review))+'''</span></button></div></header><main class="wrap"><section class="hero"><p class="eyebrow">Team A6 · Group reading &amp; discussion edition</p><h1>AT&amp;T / Time Warner</h1><p class="lead">How integration changes incentives—and why inputs, arbitration and pass-through decide the result.</p><p class="filename">Source of truth: '''+esc(SOURCE.name)+'''</p><div class="actions"><a class="button primary" id="downloadPptx" download="'''+esc(SOURCE.name)+'''" href="'''+uri(SOURCE,'application/vnd.openxmlformats-officedocument.presentationml.presentation')+'''">Download original PowerPoint</a><a class="button" id="downloadPdf" download="'''+esc(SOURCE.stem+'.pdf')+'''" href="'''+uri(inv['main_pdf'],'application/pdf')+'''">Download presentation PDF</a></div><div class="scope"><span><strong>37</strong> presentation slides</span><span><strong>6</strong> hidden backups</span><span>No speaker notes in source</span></div><p class="caption" style="margin:17px 0 0">The actual deck is reproduced below. Reading notes and suggested clarifications are separate; no source slide has been edited.</p></section>
<aside id="reviewPanel" class="review-panel" hidden aria-labelledby="reviewHeading"><p class="eyebrow">For group discussion—not silent corrections</p><h2 id="reviewHeading">Source wording worth checking.</h2><p>The slide previews preserve the supplied presentation, including its inconsistencies. These points identify where a label, unit or inference needs qualification. Checking a box records only that you reviewed it on this device—not that the source was fixed or the group approved a change.</p><div class="review-tools"><label><input type="checkbox" id="backups"> Include the six hidden backups in the viewer</label><button type="button" id="resetReview">Reset local review marks</button></div>'''+review_html+'''</aside>
<section id="slides" class="section"><div class="section-intro"><p class="eyebrow">The supplied presentation</p><h2>Read the slides in their current order.</h2><p>The viewer starts with the actual thirty-seven-slide show. Hidden backups remain available through Review points. References to “file slide” always mean its original position in the PowerPoint, including the cover and backups.</p></div><div class="viewer-toolbar"><button type="button" id="prevSlide" aria-label="Previous slide">← Previous</button><span id="position" role="status" aria-live="polite">Presentation 1 of 37 · File slide 1</span><button type="button" id="nextSlide" aria-label="Next slide">Next →</button><select id="slideSelect" aria-label="Choose a file slide"></select><button type="button" id="fullScreen">Fullscreen</button><button type="button" id="zoomSlide">Zoom</button></div><div id="stage" class="stage" tabindex="0" role="region" aria-label="Slide viewer. When focused, use left and right arrow keys to navigate."><img id="slideImage" src="'''+first['image']+'''" alt="File slide 1: AT&T / Time Warner" width="2000" height="1125"></div><p class="caption" id="slideCaption" style="margin:12px 0">Preview from the supplied file. Keyboard arrows work when the slide viewer is focused.</p><p id="noMatches" hidden>No slides match that search. Clear the search to restore the show.</p><div id="slideInfo"><div class="slide-summary"><div><p class="section-label" id="slideSection">Cover</p><h3 id="slideTitle">AT&amp;T / Time Warner</h3></div><div class="message"><p class="section-label">Reading note · not in the source file</p><p id="slideMessage"></p></div></div><div class="selected-flags" id="selectedFlags" hidden><span id="selectedFlagsText"></span><button type="button" id="selectedFlagsButton">See the review points</button></div><a id="saveSlide" class="caption" href="'''+first['image']+'''" download="A6-file-slide-01.webp">Save this full-resolution preview</a></div><div class="browse"><label for="slideSearch">Find a slide</label><input id="slideSearch" type="search" placeholder="Search titles, slide text or reading notes…" autocomplete="off"></div><p class="caption" id="searchCount">37 presentation slides</p><ul class="thumbs" id="thumbnails" aria-label="Slide thumbnails"></ul><details id="transcriptDetails" class="transcript"><summary>Source text and typeset equation view</summary><p class="caption" style="margin-top:16px">Searchable transcription from this file, in source shape order. It is not a speaker script. The slide image preserves the actual layout; equations below provide a separate LaTeX reading view.</p><div class="transcript-body" id="transcription"></div></details><noscript><p>JavaScript is needed for slide navigation and model switches. The reading guide and embedded PowerPoint/PDF downloads remain available without it.</p></noscript></section>'''+guide+'''</main><footer><div class="wrap">Prepared for the A6 group from the named source file. Earlier presentation readers remain archived on disk; they are not the current slide map. No claim is made to reproduce confidential expert calculations, verify an actual PowerPoint-machine rehearsal, or identify a causal welfare effect.</div></footer><dialog id="zoomDialog" aria-labelledby="zoomLabel"><div class="zoom-tools"><span class="caption" id="zoomLabel">Full-resolution preview · scroll to pan</span><button type="button" id="closeZoom">Close zoom</button></div><div class="zoom-area"><img id="zoomImage" alt=""></div></dialog><script type="application/json" id="editionData">'''+serialized+'''</script><script>'''+(SUP/'reader.js').read_text()+'''</script></body></html>'''
from siheon_script import add_script
page=add_script(page,data,SUP,ROOT)
page=page.replace('</head>','<!-- Embedded KaTeX licence:\n'+(KATEX/'LICENSE').read_text().replace('--','—')+'\n--></head>')
(HERE/'index.html').write_text(page)
(SUP/'build-receipt.json').write_text(json.dumps({'staged_html':str(HERE/'index.html'),'source':str(SOURCE),'source_sha256':inv['source_sha256'],'total':43,'visible':37,'hidden':6,'review_points':len(review),'unique_latex_expressions':len(requests),'embedded_fonts':font_count,'bytes':len(page.encode()),'self_contained':True},indent=2))
print(json.dumps({'staged_html':str(HERE/'index.html'),'bytes':len(page.encode()),'source_slides':len(slides),'review_points':len(review),'latex_expressions':len(requests),'embedded_fonts':font_count},indent=2))

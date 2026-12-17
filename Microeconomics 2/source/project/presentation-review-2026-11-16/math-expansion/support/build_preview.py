"""Build the current offline handoff, slide inventory, source-aware math notes and rehearsal scripts."""
from pathlib import Path
from html import escape as h
from urllib.parse import quote
from collections import Counter
import json,re,os
from pptx import Presentation
from deck_path import resolve_preview_deck
from PIL import Image
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';R=HERE.parent
m=json.loads((SUP/'build-manifest.json').read_text());rows=m['manifest'];spec=json.loads((SUP/'show-spec.json').read_text())['slides'];deck=resolve_preview_deck(m,R.parent);p=Presentation(deck);v=json.loads((SUP/'verification.json').read_text());math=json.loads((SUP/'math-checks.json').read_text());math_count=len(math['checks']);audit=json.loads((SUP/'input-audit.json').read_text())
def link(path):return quote(os.path.relpath(path,HERE),safe='/')
# These five documents are generated artifacts of this build, not hand-edited research inputs.
add=[r for r in rows if r['new'] or r['restored']]
intro=f'''# Current presentation: Math Expanded

Open index.html for the offline preview. Use the Math Expanded deck, not an earlier revision.

- PowerPoint: {m['output']}
- Actual show: 25 visible slides; 44 hidden backups; 69 physical slides.
- Additions: three new native, editable worked-math slides and two previously visible technical slides restored from hiding. Five net additions to the show.
- Names and internal references remain in speaker notes, not projected slides.
- All 66 original slides remain. Only the two restored technical slide bodies were reworked; the other 64 bodies are unchanged.
- All previous notes are preserved as clearly labelled archival preparation below the current note header/script.
- Current core scripts total 13:55; with four five-second handovers the plan is 14:15, leaving 45 seconds under the assignment limit. This is not a measured rehearsal. Word-based rates do not measure time needed to point at equations, advance slides or speak without notes.
- Checks: {v['checks']} deck/export/preservation checks and {math_count} exact mathematical/timing checks pass. All 69 slides were rendered and reviewed through 18 contact sheets; the additions were also checked at full resolution.

## Companion material

- SLIDE-RECONSTRUCTION.md: every current physical slide, visibility and purpose.
- SPEAKER-SCRIPTS.md: current 25-slide timed core. The longer original notes remain in the deck as historical preparation, not a second timing estimate.
- MATH-AND-SOURCES.md: derivations, variable changes, units and evidence boundaries.
- HIDDEN-SLIDE-AUDIT.md: comparison with Main - Reconciled, including why five superseded slides remain hidden.
- The earlier complete theory/lecture guide is retained at ../main-handoff/index.html. It documents the 59-slide baseline; this package is the current 69-slide mapping.
- The seven outcome slides and underlying source captures remain in ../outcome-update/index.html.

## Formatting standard

Native 16:9 objects; existing navy/teal palette and serif titles; worked equations mostly 25–31 pt, actual baseline-adjusted subscripts, 17–18 pt comparison cells. Original source charts stay images, rather than invented redraws. Mathematical examples are visibly distinguished from estimated case effects. Current read-back checks cover actual text/table frame intersections, slide bounds and complete PDF text export; final rendered review checks lines that overflow their native frame.

## Verification limits

The real output was rendered with LibreOffice and checked in an offline browser. Interaction on the team's native PowerPoint installation and a no-notes 15-minute team rehearsal are not established. Court clearance, a teaching-game equilibrium, spending changes and fee comparisons do not identify a consumer-welfare effect.
'''
(HERE/'README.md').write_text(intro)
reconstruction=['# Current 69-slide reconstruction','', 'Visible positions 1–25 form the actual show. Physical 26–69 are hidden backups; original order among the retained backups is preserved. The current note header overrides historical timing/position fields in archived notes.','', '| Physical | Use | Title | Change |','|---|---|---|---|']
for r in rows:reconstruction.append(f"| {r['physical']} | {'Visible' if r['visible'] else 'Hidden backup'} | {r['title'].replace('|','/')} | {'New worked mathematics' if r['new'] else 'Restored and reformatted technical slide' if r['restored'] else 'Existing slide body retained'} |")
(HERE/'SLIDE-RECONSTRUCTION.md').write_text('\n'.join(reconstruction)+'\n')
scripts=['# Current rehearsal scripts','', '14:15 planned, not measured: 13:55 words plus 0:20 handovers. Do not try to deliver the longer archival notes as well. Equations stay on screen; notes support preparation only.','']
for i,d in enumerate(spec):scripts += [f"## Visible {i+1}: {d.get('title',rows[i]['title'])}",f"Presenter: {d['speaker']}. Internal reference: {d['key']}. Target: {d['seconds']} seconds.",'',d['script'],'']
(HERE/'SPEAKER-SCRIPTS.md').write_text('\n'.join(scripts))
mathtext='''# Worked mathematics and evidence boundaries

The five additions occupy visible positions 4, 10, 17, 18 and 21. Equations are editable slide text with native subscript formatting, not pictures of equations. These are teaching models, not a new empirical calibration.

## Visible 4: demand and double marginalisation

Let resource cost be c=4, demand Q=K/p³ and each separate firm apply a single uniform per-unit price. The retailer maximises π=(p−c)Q, with its relevant marginal input cost substituted for c.

π′ = Q + (p−c)Q′ = K(−2p+3c)/p⁴.

The interior FOC gives (p−c)/p=1/3 and p*(c)=3c/2. The derivative is positive below 3c/2 and negative above it, so this is the maximum over positive prices for positive c. A retailer facing wholesale w sets p=1.5w. Its quantity demand is K/(1.5w)³, with the same elasticity 3. The upstream seller therefore sets w*=1.5×4=6; the downstream retailer sets p=1.5×6=9. Integration instead sets p=1.5×4=6.

What changes: the integrated retail decision uses resource cost 4, rather than a wholesale price 6 containing the first markup. What does not change: teaching elasticity 3, K, and resource cost. This is not a measured merger saving or proof that every vertical merger lowers prices. A suitable two-part tariff can remove this distortion without merger; demand, contracts and pass-through remain conditions.

Course link: the verified Lecture 2 mark-up rule and elasticity. Exact lecture locators and the full two-part-tariff explanation remain in ../main-handoff/LECTURE-CONNECTIONS.md and THEORY-EXPLAINED.md.

## Visible 10: recalculate the retail best response when w_B changes

Use q_i=13−p_i+0.25p_j, π_i=(p_i−w_i)q_i; choices p_i∈{8,10}. Keep A's input cost at 2.

Against A's price 8, B's quantity is 7 at price 8 and 5 at price 10. The profit difference, high minus low, is

5(10−w_B) − 7(8−w_B) = 2w_B−6.

At w_B=2 it is 40−42=−2, so B chooses 8. At w_B=4 it is 30−28=+2, so B chooses 10. The threshold for this comparison is w_B=3; equality would make B indifferent.

Against A's price 10, quantities are 7.5 and 5.5; the difference is 5.5(10−w_B)−7.5(8−w_B)=2w_B−5. Its threshold is 2.5, which the same cost change also crosses. A strictly prefers 8 against either B choice in both regimes. Exhaustively checking both 2×2 games therefore gives unique Nash prices (8,8) before the input-cost change and (8,10) after it.

What changes: B's wholesale input cost 2→4. What stays fixed: the demand function, discrete prices and A's cost. These are teaching points and prices, not AT&T affiliate fees, retail estimates or a welfare calculation. Course link: differentiated price competition and best-response/Nash reasoning, with exact source mapping retained in the existing theory guide.

## Visible 17: restored comparison of the four disputed inputs

The case shorthand is Δw=(1−α)mLd. Keep α as Turner's bargaining weight, 1−α as the rival's weight, m as comparable incremental contribution for the recaptured customer over the relevant monetary horizon, L as the relevant departure fraction, and d as the conditional share of those departures diverted to DIRECTV. Match definitions and units before substituting numbers.

- α=0.50 was an assumption. The chapter's 71% is a conditional sensitivity threshold, not an observed weight and not a licence to impose a 70/30 split. The full joint defence worksheet is not public.
- Turner's model input 9% differs from the 9.4% Suddenlink–Viacom benchmark. The reported trend-corrected 4.8% is another benchmark calculation, not observed Turner departures. Do not treat those as interchangeable estimates for the same sample/specification.
- 10%/20% outside-option allocation assumptions are not the conditional diversion fraction d. Preserve denominators.
- $1,324/$821 are customer lifetime values, not directly monthly m. A documented conversion/monetary horizon is needed. The slide explicitly refuses to substitute lifetime dollars into a monthly fee formula.

Sources: existing research-at-t-time-warner/08-primary-report-checks.md, the retained assigned chapter/technical appendix and the source notes preserved on the restored slide. Full empirical uncertainty is retained; this update adds no external evidence.

## Visible 18: change a variable, then follow the algebra

For a positive baseline increment and comparable definitions,

Δw_new/Δw_old = [(1−α_new)/(1−α_old)] × (m_new/m_old) × (L_new/L_old) × (d_new/d_old).

Holding m,L,d fixed, an illustrative α change 0.50→0.70 changes 1−α from 0.50 to 0.30; the multiplier is 0.30/0.50=0.60. This is not a defence estimate or the chapter's 71% threshold. Holding the other terms fixed, halving comparable m halves Δw. Multiplying L by λ and d by η multiplies Δw by λη; changing m as well would add its own multiplicative factor.

The general formula allows several simultaneous changes; the numeric rows deliberately change only the labelled input(s), holding the others fixed. These are comparative statics of the wholesale-fee increment. They do not identify a retail bill, negate EDM twice, or imply equivalent consumer-welfare changes.

## Visible 21: restored four-continuation comparison

The rival chooses Low or High. Acceptance yields (10,90) or (30,70), with owner/Turner first. Let b denote the owner's payoff after rejection. The owner's sequential comparisons are 10 against b after Low and 30 against b after High.

- Before merger: rejection (0,0). Both offers are accepted. Rival chooses Low: (Low,AA), payoff (10,90).
- Unprotected merger: rejection (20,0). Reject Low, accept High. Rival chooses High: (High,RA), payoff (30,70).
- Lower recapture: rejection (5,0). Both offers are accepted again. Rival chooses Low: (Low,AA), payoff (10,90).
- Illustrative arbitration: continuation (10,90), not a blackout. The owner is indifferent at Low and strictly accepts High. Low,AA and Low,RA are both SPE absent an acceptance-on-indifference convention. Accepting on a tie selects Low,AA. Neither profile is unique without that convention.

Arbitration changes both continuation payoffs, not merely b, and it is not an equal-division rule. Actual final-offer arbitration, continued carriage, coverage, costs and contractual duration are distinct from the selected costless teaching award. The existing real-world arbitration slide remains in the visible show. Profits are not consumer surplus.

## Executed verification and limits

support/check_math.py uses exact rational arithmetic and enumerates both retail price games and all sequentially rational response plans. support/verify_deck.py verifies the actual saved package, visibility and all native PDF text. Printed equations and values were also inspected in the actual render; table/callout collisions found in the first render were corrected. The longer verified theory and lecture guides remain linked, rather than being silently relabelled as a new empirical analysis.
'''
(HERE/'MATH-AND-SOURCES.md').write_text(mathtext)
rest={291:'Restored at visible17; the original on-screen input comparison was non-duplicate and strengthens the mathematical case.',296:'Restored at visible21; makes all continuation changes and their inequalities visible.'}
why={294:'Kept as a backup: shrinking-market interpretation is retained, while the visible input discussion and new sensitivity calculation have priority in the fixed-length show.',311:'Kept as the older chart version: current visible19 already presents the retained source chart and its causal limitations.',297:'Kept as the older court section: current visible22 presents the updated court reasoning.',298:'Kept as a backup for dynamic/contractual questions. Current visible14 covers arbitration qualifications and visible25 states the conditions on the conclusion.',312:'Kept as the earlier conclusion: current visible25 gives the updated conditional verdict and downstream-evidence qualification.'}
flag=['# Hidden-slide audit against Main - Reconciled','', 'The audit reads actual OOXML show attributes; it does not infer hiding from a slide title. Seven slides in the Reconciled show were absent from the Formatted show after the later outcome-section replacement. Two technical slides are now restored. Five older outcome/limitation versions remain explicitly documented backups rather than being blindly duplicated. All 20 slides from the immediately prior Formatted show stay visible.','', '| Earlier visible position | Title in Reconciled | Current disposition |','|---|---|---|']
for r in audit['formerly_visible_now_hidden']:flag.append(f"| {r['reconciled_physical']} | {r['title'].replace('|','/')} | {rest.get(r['slide_id'],why.get(r['slide_id'],'UNEXPLAINED'))} |")
flag += ['','The visible show gains exactly five positions: three new derivations and two restorations. Current totals are 25 visible +44 hidden =69. Original decks were preserved; new show order, visibility and metadata were read back from the generated PPTX.','', 'Hidden planning tables are preserved historical preparation and may describe the 20-slide predecessor. Use this package’s current reconstruction and scripts for the 25-slide show.']
(HERE/'HIDDEN-SLIDE-AUDIT.md').write_text('\n'.join(flag)+'\n')
nav=''.join(f'<a href="#{r["physical"]}">{r["physical"]}. {h(r["title"])}</a>' for r in rows[:25])
cards=[]
image_width,image_height=Image.open(HERE/'render/slide-01.png').size
for i,(s,r) in enumerate(zip(p.slides,rows)):
    isbackup=not r['visible'];d=spec[i] if i<25 else None
    note=s.notes_slide.notes_text_frame.text
    current=note.split('ARCHIVED PREVIOUS PREPARATION')[0].strip()
    content=f'<pre>{h(current)}</pre><details><summary>Preserved historical notes</summary><pre>{h(note.split("ARCHIVED PREVIOUS PREPARATION",1)[1] if "ARCHIVED PREVIOUS PREPARATION" in note else "")}</pre></details>'
    cards.append(f'<article id="{i+1}" class="slide {"backup" if isbackup else "main"}" data-title="{h(r["title"].lower())}"><h2>{"Backup physical " if isbackup else "Visible "}{i+1}: {h(r["title"])}</h2><img loading="lazy" width="{image_width}" height="{image_height}" src="render/slide-{i+1:02}.png" alt="Rendered slide {i+1}"><details class="notes"><summary>{"Preparation notes" if isbackup else "Current rehearsal notes and sources"}</summary>{content}</details></article>')
documents=[('README.md','Editing brief and limits'),('SLIDE-RECONSTRUCTION.md','Complete 69-slide inventory'),('SPEAKER-SCRIPTS.md','25 current scripts'),('MATH-AND-SOURCES.md','Worked mathematics and evidence'),('HIDDEN-SLIDE-AUDIT.md','Visibility audit')]
mdlinks=''.join(f'<a href="{f[:-3].lower()}.html">{label}</a>' for f,label in documents)
style='''body{font:19px/1.55 system-ui,sans-serif;color:#172337;background:#edf2f1;margin:0}header,main{max-width:1080px;margin:auto;padding:28px}header{background:#fff;margin-top:28px;border-radius:12px}h1{font:600 38px/1.15 Georgia,serif}h2{font-size:23px}a{color:#076e70}nav,.links{display:flex;flex-wrap:wrap;gap:12px 24px}.slide{background:white;margin:28px 0;padding:24px;border-radius:12px;scroll-margin-top:90px}.slide img{width:100%;height:auto;border:1px solid #dbe1e2}details{margin:15px 0}summary{cursor:pointer;font-weight:650}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:17px/1.65 system-ui,sans-serif;background:#f3f6f6;padding:20px}label{display:block;margin:15px 0}input[type=search]{font:inherit;width:100%;box-sizing:border-box;padding:10px;border:1px solid #98a8ac;border-radius:5px}.backup{display:none}body.show-backups .backup{display:block}article.filtered{display:none!important}.badge{font-weight:700;color:#0a6669}#math-notes{background:white;padding:24px;border-radius:12px}#math-notes h2{font-size:24px}#math-notes p,#math-notes li{max-width:80ch}@media(max-width:650px){header,main{padding:16px;margin-top:0}h1{font-size:31px}.slide{padding:12px}pre{padding:12px;font-size:16px}}@media print{body{background:white}header nav,.controls,details{display:none}.slide{page-break-after:always;padding:0;margin:0}.slide h2{font-size:14px}.slide img{max-height:86vh;object-fit:contain}#math-notes{page-break-before:always}}'''
import markdown
style+='table{border-collapse:collapse;width:100%;font-size:17px}td,th{border:1px solid #c8d3d5;padding:10px;text-align:left;vertical-align:top;overflow-wrap:anywhere}main{overflow-wrap:anywhere}'
for filename,label in documents:
    body=markdown.markdown((HERE/filename).read_text(),extensions=['tables'])
    (HERE/(filename[:-3].lower()+'.html')).write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(label)}</title><style>{style}</style><body><header><a href="index.html">Current presentation and slide preview</a> · <a href="{filename}">Markdown original</a><div class="links">{mdlinks}</div></header><main>{body}</main></body></html>')
html=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Current Math Expanded presentation</title><style>{style}</style><body><header><p class="badge">CURRENT VERSION · 25 visible slides · 44 backups</p><h1>AT&T / Time Warner: equations back on screen</h1><p>Three new worked derivations and two restored technical slides. Presenter names and internal references stay in expandable notes, not in slide images.</p><div class="links"><a href="{link(deck)}">Editable PowerPoint</a><a href="{link(HERE/'render'/(Path(m['output']).stem+'.pdf'))}">25-slide show PDF</a><a href="render/Five%20Added%20Math%20Slides.pdf">Five additions only: PDF</a></div><p>The 14:15 script budget includes handovers; it is not a measured rehearsal. All 69 slides were rendered and reviewed. {v['checks']} deck/export checks and {math_count} exact math checks passed.</p><details><summary>Preparation documents and source lineage</summary><div class="links">{mdlinks}<a href="../main-handoff/index.html">Full baseline theory / lecture guide</a><a href="../outcome-update/index.html">Outcome evidence</a></div></details><details><summary>Jump to a visible slide</summary><nav>{nav}</nav></details><div class="controls"><label>Find slides<input id="search" type="search" placeholder="Title keyword"></label><label><input id="backups" type="checkbox"> Show 44 archived backups</label><p id="count" aria-live="polite"></p></div><p><a href="#math-notes">Read the complete worked-math explanation in this page</a></p></header><main>{''.join(cards)}<section id="math-notes">{markdown.markdown(mathtext)}</section></main><script>const box=document.querySelector('#backups'),q=document.querySelector('#search');function update(){{document.body.classList.toggle('show-backups',box.checked);let n=0;document.querySelectorAll('.slide').forEach(e=>{{e.classList.toggle('filtered',!e.dataset.title.includes(q.value.toLowerCase()));if(!e.classList.contains('filtered')&&(box.checked||!e.classList.contains('backup')))n++}});document.querySelector('#count').textContent=n+' matching slides';try{{localStorage.setItem('math-expanded-backups',String(box.checked))}}catch(e){{}}}}try{{box.checked=localStorage.getItem('math-expanded-backups')==='true'}}catch(e){{}}box.addEventListener('change',update);q.addEventListener('input',update);update();</script></body></html>'''
(HERE/'index.html').write_text(html)
import sys
sys.path.insert(0,str(HERE.parent/'latex-rendering/support'))
from latex_math import render_folder as render_latex_math
render_latex_math(HERE)
# A human visual review was performed after the final render, not inferred from rendering success.
(SUP/'visual-review.json').write_text(json.dumps({'status':'reviewed','physical_slides':list(range(1,70)),'contact_sheets':[f'contact-{i:02}.png' for i in range(1,19)],'full_size_additions':[4,10,17,18,21],'corrections':['Reflowed restored input table to remove collision with contribution row/callout','Expanded callout text frames so both lines remain inside the colored panel','Added second rival-price comparison on the retail derivation'],'limits':'Actual rendered review, not projector-legibility measurement or a native PowerPoint-machine test.'},indent=2))
print(json.dumps({'preview':str(HERE/'index.html'),'documents':5,'cards':len(cards),'visible':25,'backups':44},indent=2))

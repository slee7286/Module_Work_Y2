"""Build Main-specific companions from inspected local inputs; never edit the deck."""
from pathlib import Path
from hashlib import sha256
from itertools import product
import json
import re
import shutil
from pptx import Presentation

PACK = Path(__file__).resolve().parents[1]
REVIEW = PACK.parent
ROOT = REVIEW.parent
OLD = REVIEW/'complete-pack'
MAIN = REVIEW/'reconciliation-main'
SPEC = json.loads((MAIN/'main-blueprint.json').read_text())
MANIFEST = json.loads((MAIN/'build-manifest.json').read_text())
DECK = Path(MANIFEST['output'])
PRS = Presentation(DECK)
(PACK/'assets').mkdir(parents=True, exist_ok=True)
(PACK/'support').mkdir(exist_ok=True)

def write(name, text):
    (PACK/name).write_text(text.strip()+'\n', encoding='utf-8')

def section(text, start, end):
    return text.split(start,1)[1].split(end,1)[0]

def sources(text):
    return '\n## Sources\n'+text.split('\n## Sources\n',1)[1]

def table(headers, rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']+['| '+' | '.join(str(x).replace('\n',' / ') for x in r)+' |' for r in rows])

def clock(t):
    return f'{t//60}:{t%60:02}'

BANNER = '> Current Main-based edition. Authority: the delivered Main - Reconciled.pptx and its read-back, not the earlier 15-slide proposal. 20 visible slides, 39 hidden backups, 59 total. Planned 14:15 including handovers; not measured rehearsal.\n\n'
LINKS = '[PowerPoint](../../Group%20Work/A6%20Comprehensive%20Development%20Deck%20-%20Main%20-%20Reconciled.pptx) · [20-slide PDF](../reconciliation-main/render/A6%20Comprehensive%20Development%20Deck%20-%20Main%20-%20Reconciled.pdf)'
for f in ['main-blueprint.json','build-manifest.json','verification.json','inputs.json']:
    shutil.copy2(MAIN/f, PACK/'support'/('deck-verification.json' if f=='verification.json' else f))
shutil.copy2(OLD/'support/lecture-verification.json',PACK/'support/lecture-verification.json')
shutil.copy2(ROOT/'research-at-t-time-warner/assets/chapter-figure-2.png',PACK/'assets/chapter-figure-2.png')
for image in (MAIN/'render/pages').glob('slide-*.png'):
    shutil.copy2(image,PACK/'assets'/image.name)
# Snapshot originals and historical companions: the new pack is a separately named edition.
paths = [DECK, ROOT/SPEC['base']] + list(OLD.glob('*.md'))
snapshot = {str(p):sha256(p.read_bytes()).hexdigest() for p in paths}
(PACK/'support/preservation.json').write_text(json.dumps(snapshot,indent=2))

running = 0
rows=[]
for i,d in enumerate(SPEC['main'],1):
    rows.append([i,d['id'],d['speaker'],clock(d['seconds']),d['title']])
    running += d['seconds']
schedule = table(['Physical','ID','Speaker','Budget','Purpose'],rows)

old = (OLD/'EDITING-BRIEF.md').read_text()
brief = '# Editing brief — reconciled Main edition\n\n'+BANNER+'''## 1. Status and authority

The presentation already exists. This pack documents and explains the actual Main-based output; it is not permission to overwrite the input or a proposal for a different 15-slide presentation. The base was `A6 Comprehensive Development Deck - Main.pptx` (Draft 11 on its title). All 55 original slides were retained, selected main slides were corrected and reordered, and four slides were added. The timed show has 20 visible slides; 39 development/source slides are genuinely hidden.

'''+LINKS+'''

The current slide identifiers are T01 and M01–M19 for the visible show, B01–B39 for hidden development. Physical position is recorded separately. The complete reconstruction below reads visible text, table cells, notes and hidden flags from the delivered file. Earlier review, v4 and Draft 5 packs are historical, not competing current instructions.

## 2. What to retain from the group

'''+section(old,'## 2. What to keep from the subgroup\n','## 3.').replace("The baseline labels Siheon's script as Matteo's draft; proposed scripts in this pack are not represented as approved by Siheon.","The current deck assigns the court result to Matteo and the calibration/evidence analysis to Siheon. Scripts are proposed, not represented as team-approved.").replace("Joel's and Jack's sections are interfaces, not an invitation to overwrite their work. Coordinate the common players, proposer, payoff order and retail matrix with them before implementation.","Main's expanded Joel introduction and Jack's two separate retail matrices are retained. Team agreement is still needed before treating proposed speech as final.")+'''## 3. The complete argument

'''+section(old,'## 3. The argument the whole presentation must deliver\n','## 4.')+'''## 4. Non-negotiable corrections

'''+section(old,'## 4. Non-negotiable factual and modelling corrections\n','## 5.').replace('| Equal arbitration split | Only our assumed continuation and restricted offer menu generate 50/50. Baseball arbitration does not mandate it. |','| Arbitration continuation | Assumed costless (10,90); accepting Low is a tie. Low,AA is selected by acceptance-on-a-tie; Low,RA is also subgame-perfect without selection. No equal-split theorem. |')+'''## 5. Actual visible running order

'''+schedule+'''

Speech budgets sum to 13:55. Four five-second handovers give 14:15, leaving 45 seconds below 15 minutes. Joel has 2:55 including the title; Jack, Ethan, Siheon and Matteo each have 2:45. These are planning allowances. The supplied scripts are dense in places and must be rehearsed without notes; fitting the arithmetic is not proof of delivery time. No talk content or timings were changed merely to make the documentation fit.

## 6. Disposition and reconstruction

[RECONCILIATION.md](RECONCILIATION.md) records the destination of every original Main slide. [SLIDE-RECONSTRUCTION.md](SLIDE-RECONSTRUCTION.md) gives exact current visible copy, every table, slide images, the proposed scripts, source IDs, transitions and lecture anchors for all 20 main slides. It also inventories all 39 hidden slides and preserves their full read-back. [SPEAKER-SCRIPTS.md](SPEAKER-SCRIPTS.md) is the same main speech as the deck notes and blueprint.

The active numerical contract is Low (10,90), High (30,70), with rejection values (0,0), (20,0), (5,0) or assumed arbitration (10,90). The older alternative grid retained at physical slide 49 / B29 is explicitly archived; it is not the game used in these explanations.

## 7. Visual and wording rules

'''+section(old,'## 7. Visual and wording rules\n','## 8.').replace('The new PPTX will still require actual rendering; specified coordinates and font sizes are not proof that there are no collisions.','The delivered PPTX was previously rendered and inspected. This documentation update does not claim a fresh native PowerPoint-machine test.').replace('Main text should generally be at least 24pt, with larger payoff labels and readable matrix entries.','For future edits, aim for main text of at least 24pt, with larger payoff labels and readable matrix entries; do not imply every retained source object already meets this target.')+'''## 8. Where the requested economic detail lives

- Players, timing, complete strategies and pre-merger backward induction: M04; model specification and theory §§2–3.
- Why a rival chooses the higher offer: M05; solve Turner's continuations before the rival's offer.
- Retail competition and double marginalisation: M06–M07 and M02, respectively. They are different games and units.
- Four wholesale factors and source versions: M08 and M13; full definitions and limits in the model/theory companions.
- Smaller recapture versus a different institution: M09–M10 versus M11–M12. Do not relabel the alternative-input forecast an arbitration estimate.
- Industry mechanisms and evidence: M14–M15. Conditional substitution is not measured from aggregate cord-cutting.
- Court result and consumer inference: M17, with setup in M01. Matteo retains ownership of this result.
- Fixed-total comparison and conditional stance: M16 and M19. Producer profit points do not measure welfare.
- Contract usability, benchmark, coverage and duration; repeated interaction and contracting alternatives: M18–M19 and the detailed outcome companion.

## 9. Approval and remaining checks

The presentation and companion pack are developed outputs, not a claim of group approval. Rehearse the whole talk aloud without notes, measure handovers, and test on the actual presentation machine. If it overruns, shorten secondary examples rather than deleting the distinction between a legal outcome, descriptive evidence and consumer welfare. Preserve factual units and attributed specifications in any cuts.

Source identity and link checks do not replicate confidential expert simulations. Neither clearance nor the early fee chart supplies an identified consumer benefit. The source record still lacks complete operative arbitration terms, independent confidential-input replication and a quality-adjusted causal consumer retrospective.

## 10. Reading route

Start with [outcome and conclusions](OUTCOME-AND-CONCLUSIONS.md); then use the [reconstruction](SLIDE-RECONSTRUCTION.md), [model/visual contract](MODEL-AND-VISUAL-SPEC.md), [complete theory](THEORY-EXPLAINED.md) and [lecture connections](LECTURE-CONNECTIONS.md). [MASTER-HANDOFF.md](MASTER-HANDOFF.md) includes all substantive chapters in full, not just links.
'''+sources(old)
write('EDITING-BRIEF.md',brief)

old=(OLD/'OUTCOME-AND-CONCLUSIONS.md').read_text()
out=old.split('## 2. What is currently missing',1)[0]
out=out.replace('# Outcome and conclusions: the argument the ending needs to make','# Outcome and conclusions — reconciled Main edition\n\n'+BANNER)
out+='''## 2. How the Main-based ending is organised

The ending is not the previous six-slot proposal. Siheon explains four disputed inputs (M13, 60s), the shrinking-market mechanism (M14, 55s) and the actual affiliate-revenue figure (M15, 50s). Matteo then separates the four game regimes (M16, 35s), states the court result and its limits (M17, 50s), addresses dynamic/scope/contracting questions (M18, 40s), and gives the conditional group conclusion (M19, 40s). Earlier M09–M12 already distinguished weaker recapture from a contractual arbitration option.

The listener must not infer that a forecast reversal proves replacement inputs true, that the chart identifies savings, or that protection guarantees a particular fee. The explanatory tests below provide the detail behind the concise slides; not every paragraph belongs in the timed speech.

'''
out+='## 3.'+section(old,'## 3.','## 8. Proposed replacement ending')
out=out.replace('that the actual disagreement payoff was 55, that the real low-offer threshold was 50','that the actual disagreement payoff was 20, that the real low-offer threshold was 10')
out=out.replace('Arbitration restores 50/50','Arbitration restores the illustrative low-fee allocation')
out=out.replace('Our illustration deliberately shows agreement in both cases.','The selected acceptance-on-a-tie equilibrium shows agreement in both cases; without selection, Low,RA reaches the assumed arbitration continuation at identical payoffs.')
out=out.replace('Keep the detailed episode for questions rather than making it the penultimate main-slide story.','M18 retains one concise HBO/DISH scope warning. Keep the detailed episode for questions rather than treating it as a test of the protected Turner mechanism.')
out=out.replace('Our teaching continuation of (45,45) is assumed.','Our teaching continuation of (10,90) is assumed and costless. Low acceptance gives Turner 10 as well, so acceptance-on-a-tie selects Low,AA; without that selection Low,RA also leads to arbitration at the same payoffs. This is not an equal split.')
out+='''## 8. Main-based closing sequence and timing

'''+table(['Slide','Speaker','Budget','Explanatory job'],[[d['id'],d['speaker'],clock(d['seconds']),d['title']] for d in SPEC['main'] if d['id'] in ['M13','M14','M15','M16','M17','M18','M19']])+'''

These are part of the 20-slide show, not additional slides. The entire talk budget is 14:15 including 20 seconds of handovers, leaving 45 seconds. It remains unmeasured. The [reconstruction](SLIDE-RECONSTRUCTION.md) preserves exact proposed speech rather than replacing it with a new outline.

## 9. Exact proposed final speech — M19, Matteo, 40 seconds

> '''+SPEC['main'][-1]['script']+'\n\n## 10.'+section(old,'## 10.','## Sources')
out=out.replace('**Why 50/50?** Our menu and continuation values imply it; real final-offer arbitration does not require it.','**Why the low-fee allocation (10,90)?** Our restricted menu and assumed costless continuation imply it; acceptance-on-a-tie selects settlement rather than arbitration. Real final-offer arbitration guarantees neither these payoffs nor equal profits.')
out+=sources(old)
write('OUTCOME-AND-CONCLUSIONS.md',out)

# Solve finite games from scratch and expose all normal-form equilibria.
strategies=['AA','AR','RA','RR']; offers=[(10,90),(30,70)]
models={}
for key,fall in [('pre-merger',(0,0)),('unprotected',(20,0)),('lower-recapture',(5,0)),('arbitration',(10,90))]:
    cells=[[offers[i] if st[i]=='A' else fall for st in strategies] for i in range(2)]
    ne=[];spe=[]
    for i,j in product(range(2),range(4)):
        if all(cells[i][j][0]>=cells[i][k][0] for k in range(4)) and all(cells[i][j][1]>=cells[k][j][1] for k in range(2)):
            name=('Low' if i==0 else 'High')+','+strategies[j];ne.append(name)
            if all((offers[k][0] if strategies[j][k]=='A' else fall[0])>=max(offers[k][0],fall[0]) for k in range(2)):spe.append(name)
    models[key]={'fallback':fall,'table':cells,'ne':ne,'spe':spe}
(PACK/'support/model-checks.json').write_text(json.dumps(models,indent=2))
model='''# Model and visual specifications — Main-based contract

'''+BANNER+'''## 1. Authority and units

These are specifications for understanding and maintaining the delivered deck, not a demand to rebuild it. All numerical games are teaching illustrations, not AT&T empirical profits or calibrated price forecasts. The deck retains Main's native editable diagrams and tables; the original Figure 2 is an image because underlying observations were not recovered. Read [the reconstruction](SLIDE-RECONSTRUCTION.md) for the actual current geometry and copy, with images of every slide.

## 2. One sequential offer game, four continuations

Editable diagram assets: [pre-merger](assets/tree-pre-merger.svg), [unprotected](assets/tree-unprotected.svg), [lower recapture](assets/tree-lower-recapture.svg), [arbitration](assets/tree-arbitration.svg). The HTML edition also displays all four diagrams inline.

The rival distributor chooses Low or High; the Turner-side owner observes that choice and accepts or rejects. Payoff order is always (Turner-side owner, rival), although the rival moves first. Before integration the first objective is Turner's relevant profit; afterwards it includes the merged owner's net recapture contribution. DIRECTV is inside that objective, not a third strategic player. The net continuation must account for relevant lost licensing/advertising and incremental distribution profit, not gross recaptured revenue.

Accepted Low is (10,90); accepted High is (30,70). These accepted allocations stay fixed. The only regime change is what follows rejection:

'''+table(['Regime / slide','Rejection','Turner after Low / High','Selected result'],[
['Pre-merger / M04','(0,0)','Accept / Accept','Low,AA → (10,90)'],
['Integrated, unprotected / M05','(20,0)','Reject / Accept','High,RA → (30,70)'],
['Weaker recapture / M09','(5,0)','Accept / Accept','Low,AA → (10,90)'],
['Assumed costless arbitration / M12','(10,90)','Indifferent / Accept','Low,AA selected by accepting ties; Low,RA also SPE without selection']])+'''

AA means Accept after Low and Accept after High; AR means Accept then Reject; RA means Reject then Accept; RR means Reject both. Backward induction requires optimal replies at both observed-offer nodes, not just the node reached. Then the rival compares its own payoff from each offer under that complete response plan. In M05, a rejected Low gives the rival zero while accepted High gives 70. The blackout need never occur on the equilibrium path.

The arbitration example has a real indifference: accepting Low gives Turner 10, and rejecting into arbitration gives 10. If we select acceptance on a tie, Low,AA is the selected SPE. Without the selection, Low,RA is also SPE. It leads to arbitration, not negotiated acceptance, though both outcomes pay (10,90) in this intentionally costless example. Do not call the equilibrium uniquely strict, or say the right works off-path in every equilibrium.

## 3. Complete contingent-strategy normal forms

Every cell has the same Turner-first order. The following tables and equilibrium sets are freshly recomputed in [model-checks.json](support/model-checks.json). Normal-form Nash equilibrium can rely on an irrational off-path response; subgame perfection rules that out. The arbitration indifference is retained, not patched away.

'''
for key,m in models.items():
    model+=f'### {key.replace("-"," ").title()}\n\n'+table(['Rival offer / Turner plan']+strategies,[[label]+[str(tuple(v)) for v in row] for label,row in zip(['Low','High'],m['table'])])+f'\n\nPure Nash profiles: {"; ".join(m["ne"])}. Pure subgame-perfect profiles: {"; ".join(m["spe"])}.\n\n'
model+='''## 4. Thresholds, richer offers and arbitration costs

With blackout payoff (a,0), a < 10 implies strict acceptance of both offers and Low. For 10 < a < 30, Turner rejects Low and accepts High, so the rival chooses High. For a > 30, Turner rejects both. At a = 10 or a = 30, explicitly solve the ties. These are thresholds of this finite classroom menu, not estimated Turner values.

For general arbitration continuation (a,b), Turner compares a with 10 and 30; the rival's fallback b matters if rejection is anticipated. If a is strictly below 10, both available offers are accepted and Low is optimal because 90 exceeds 70. At a = 10, rejection of Low is also optimal; whether the rival still chooses Low depends on comparing b with 70. Our assumed b = 90 produces the second SPE. Award changes, costs and delay can alter these comparisons. If costs lower Turner's continuation below 10, Low becomes strictly acceptable, but that does not prove a costlier process improves welfare.

An unrestricted offer menu generally gives different allocations: a rival able to offer any split of 100 would try to leave Turner at its participation threshold, subject to tie handling. It does not voluntarily select our Low allocation merely because it exists. Neither this restricted ultimatum game nor final-offer arbitration implies equal bargaining weights.

## 5. Nash bargaining is a different model

A weighted Nash bargain allocates gains above disagreement. With agreement total S, fallbacks d_T and d_R, and upstream weight alpha, the supplier receives d_T + alpha(S − d_T − d_R), provided the feasible surplus is positive and the standard transferable-payoff assumptions apply. The rival receives the remainder. This is not a backward-induction result for the two-offer tree.

For a separate equal-weight example S = 100, zero fallbacks give (50,50), and a supplier fallback 20 with rival fallback zero gives (60,40). Those numbers are supplementary Nash-bargaining arithmetic, not active tree allocations. The active tree with the same fallback selects (30,70), not (60,40). Label the protocol; never infer a measured Turner bargaining weight from either toy.

## 6. Retail competition — two separate Main slides, M06 and M07

Players A and B simultaneously select prices from {8,10}. Payoff order is (A retail profit,B retail profit). Demand is q_A = 13 − p_A + 0.25p_B, and symmetrically for B. Profit is (price − own marginal cost) × own quantity. A's cost remains 2; only B's cost changes from 2 to 4. These are invented units, unrelated to the offer-game profit points.

Before the cost increase:

| A price / B price | B = 8 | B = 10 |
|---|---|---|
| A = 8 | (42,42), equilibrium | (45,40) |
| A = 10 | (40,45) | (44,44) |

After only B's cost increases:

| A price / B price | B = 8 | B = 10 |
|---|---|---|
| A = 8 | (42,28) | (45,30), equilibrium |
| A = 10 | (40,30) | (44,33) |

A prefers 8 against either B price in both games. Initially B also prefers 8. Afterwards B prefers 10 because 30 > 28 against A = 8 and 33 > 30 against A = 10. The pure Nash equilibrium changes from (8,8) to (8,10). Check unilateral deviations holding the other player's price fixed; do not move along a diagonal as though both deviate together. Lower wholesale pressure need not reverse exactly this arbitrary cost change; no actual arbitration pass-through estimate is supplied.

## 7. Double marginalisation — M02

Demand Q = K / p³ has absolute elasticity 3. Interior monopoly pricing with constant marginal cost c yields p = [3/(3−1)]c = 1.5c. In the successive-monopoly example, real upstream cost 4 leads to wholesale fee 6, then downstream retail price 9. The upstream wholesale optimum also uses elasticity 3 because the downstream's optimal price is proportional to w; derived demand remains proportional to w raised to minus three. Joint profit maximisation sets retail price 6 from resource cost 4. Real production cost does not vanish.

Assumptions: constant-elasticity demand; successive monopolies; constant upstream marginal resource cost; no additional downstream marginal cost; linear per-unit wholesale pricing; no offsetting strategic response in this isolated calculation. A suitable fixed transfer plus variable charge at marginal resource cost can remove the marginal distortion without integration in this restrictive setting. Participation, information, heterogeneous buyers and linked clauses can prevent direct application. That is the merger-specificity question, not proof that real contracts already solved it. The numerical 9→6 saving is not an estimated AT&T consumer benefit.

## 8. Fee expression and source-specific forecasts — M08, M10, M13–M14

Δw_i = (1 − α) m L̄ d_i.

| Object | Meaning | Definition / units warning |
|---|---|---|
| Δw_i | Merger-induced wholesale increment | Dollars per rival subscriber per month in the source; not the whole carriage fee or retail bill |
| α | Upstream bargaining weight | Its complement enters this increment; not measured 70%, DIRECTV share or a tree profit share |
| m | DIRECTV incremental contribution | Monetary/time horizon must match the appendix; trial $1,324/$821 are lifetime values, not monthly m |
| L̄ | Discounted-equivalent departure loss | Preserve the chapter's construction and denominator; do not insert generic churn or an unmatched outage rate |
| d_i | DIRECTV fraction among relevant departures | Conditional diversion, not an aggregate outside-pay-TV household share |

A lower m, L̄ or d reduces this channel holding other terms fixed. Changing α changes bargaining transmission, not physical switching. A higher upstream weight can raise its baseline allocation yet lower the incremental effect of a fallback improvement in this convention. The empirical disputes concern input validity, not just arithmetic. The original report distinguishes adjusted Turner 9% from Suddenlink/Viacom 9.4%; defence 4.8% is a corrected benchmark, not observed post-merger Turner switching. The 71% threshold is conditional, not an estimated 70/30 split. Outside-option 10%/20% assumptions are not d or observed blackout-leaver shares.

Original report: +$0.76 per rival subscriber per month is wholesale; +$0.27 per subscriber per month is average retail relative to no merger. Main also displays rival retail pressure +$0.22 to +$0.60 and DIRECTV retail −$0.26; keep affected groups distinct. Chapter defence −$0.48 and trial testimony −$0.52 are separate reported retail specifications. They are neither observed savings nor estimates of the arbitration effect. EDM was already included in the net forecast; do not subtract it again. $352 million was AT&T's saving, not automatic consumer savings.

The retained sources do not supply a complete independent worksheet reproducing the joint defence scenario. Rejection values 20 and 5 are not calibrated from these dollar forecasts. Relevant contracts, MFNs, retail-price/subscriber feedback and horizon can change the bargain; a richer model has no preordained favourable sign. The original report explicitly recognised staggered renewals in note 223. Critique quantitative implementation rather than claiming it ignored contracts altogether.

## 9. Actual arbitration versus the collapsed continuation — M11–M12

Draw the process before substituting a payoff: negotiation → eligible invocation → continued carriage and separate final proposals → binding choice of one proposal, with payment true-up under the court summary. Baseball-style final-offer arbitration selects one submitted offer; it does not average them or split profits. The initial Low/High classroom choices are not the two parties' final proposals inside arbitration.

The historical irrevocable offer covered Turner programming and about a thousand distributors for seven years, not HBO or perpetual protection. DOJ did not accept an agreed remedy; the contractual offer nonetheless stood. The full operative contract, implementation and current successor rights were not recovered. A historical seven-year description alone establishes neither a universal precise expiry date nor later harm.

Tests: accessible and binding invocation; costs/delay that do not hollow out the right; a meaningful benchmark; coverage of relevant content/non-price terms and renewals; credible continued carriage. These are questions and failure conditions, not findings that defects occurred. A credible right can affect settlements without a hearing, just as a credible withdrawal threat can affect fees without a blackout.

## 10. Visual maintenance and readable assets

Keep Main's 16:9 canvas, blue/teal economic diagrams and native editable objects. Use the same tree geometry in M04, M05, M09 and M12: rival root, Low/High branches, separate observed-offer Turner nodes, Accept/Reject leaves. No information set joins the response nodes. Mark best responses at both nodes and separately outline the selected offer/path. Put payoff order and illustrative-unit labels next to the numbers; arbitration must visibly disclose the tie.

The HTML edition supplies supplemental editable SVGs, not replacements for the PowerPoint shapes:

- [Pre-merger tree](assets/tree-pre-merger.svg)
- [Unprotected tree](assets/tree-unprotected.svg)
- [Lower-recapture tree](assets/tree-lower-recapture.svg)
- [Arbitration tree](assets/tree-arbitration.svg)

Retail matrices retain separate slides and (A,B) order. The markup chain keeps resource cost visible. Source chart captions must remain outside the figure rather than obscuring axes. Do not reconstruct numerical data by eye.

![Original chapter Figure 2](assets/chapter-figure-2.png)

M15 uses Affiliate Revenue Index (2014=100), years 2014–2020, Turner and other basic cable (excluding NBCU). Turner rises through 2019 then falls in 2020. It is not a household bill, a constant-quality fee for every contract or a causal treatment coefficient. The vertical boundary does not supply a precise closing-date observation. Preserve source, axes, markers, years and aspect ratio; do not append unlike WBD revenues or streaming list prices.

M16 compares four continuations and their selected allocations. Accepted totals are 100 by construction; real consumer welfare also involves retail quantities/prices, quality, costs and the no-merger counterfactual. M17 reports litigation, not a welfare theorem. M18–M19 retain usable protection, duration, efficiency and pass-through as substantive conditions rather than fine print.

## 11. Maintenance checks and limits

### Layout contract and actual object geometry

The delivered slide canvas is 13.333 × 7.5 inches (16:9). Preserve Main's white background, dark blue text, teal mechanism emphasis and repeated native diagram positions. Use actual slide images as the appearance reference, not the earlier proposed generic layout. The [complete shape-geometry read-back](support/deck-readback.json) records each shape's name, kind, left/top coordinates, width and height in inches, text or table payload where relevant, and the slide's physical position and hidden flag. This is a reproducible maintenance specification rather than guessed replacement coordinates.

For the companion SVGs the viewBox is 1080 × 530: root at (540,110); Turner nodes at (255,215) and (825,215); payoff-box centres x = 140,370,710,940 at y = 384. Change only rejection labels and optimal branches across regimes. There is no information set joining the observed-offer response nodes. Labels distinguish best responses at both nodes from the chosen initial offer. The arbitration caption makes the tie and second SPE explicit. These SVG coordinates are a browser companion, not a claim that the original PowerPoint uses that pixel grid.

After any future model edit, recompute both normal forms and subgame-perfect profiles, including ties; update every tree, matrix, summary, script and companion. Read back actual notes and hidden flags, render every affected slide, and test source-image legibility. Model arithmetic, prior LibreOffice inspection and the HTML browser checks are different scopes. None replaces team approval, no-notes rehearsal or testing on the presentation machine.

Source routes: [evidence and verification](EVIDENCE-AND-VERIFICATION.md), [full theory](THEORY-EXPLAINED.md), [lecture connections](LECTURE-CONNECTIONS.md), and the retained [primary-report checks](../../research-at-t-time-warner/08-primary-report-checks.md).
'''
write('MODEL-AND-VISUAL-SPEC.md',model)

course={
'T01':'Purpose and provenance; no separate lecture-derived model.',
'M01':'§§7.1, 8.1: vertical structure versus a direct loss of a horizontal competitor.',
'M02':'§§2.2–2.2.1 markups; §3.3.1 two-part-tariff contracting challenge. Formal EDM is a case extension.',
'M03':'§§2.2.1, 8.1: firm demand, differentiation and strategic dependence.',
'M04':'§§11.1–11.1.1: backward induction and complete contingent strategies.',
'M05':'§1.5.2 opportunity cost and §11.1 credible continuation. Nash bargaining is separate supplementary machinery.',
'M06':'§§8.1, 8.6–8.7: mutual best responses with rival price held fixed.',
'M07':'§§8.1, 8.6–8.7: re-solve best responses after a cost change; illustrative pass-through.',
'M08':'§§1.4, 2.2.1: demand and pricing; the four-factor fee expression is case machinery.',
'M09':'§§1.5.2, 11.1: lower continuation payoff and threshold comparisons.',
'M10':'§1.2: model conditionality and sensitivity, not identification of true inputs.',
'M11':'§11.1: institutions change available continuations. Real final-offer arbitration is a case extension.',
'M12':'§11.1.1: weak versus strict optimality, tie selection and subgame perfection.',
'M13':'§§1.4, 1.5.2, 7.7.2: contribution, switching experiment and measurement.',
'M14':'§§1.4, 2.2.1: alternatives and forward-looking contribution; conditional not aggregate-share identification.',
'M15':'§§5.1–5.6; tutorial §5.10.6: counterfactuals and controls; formal DiD is supplementary.',
'M16':'§§1.6, 2.3: producer payoffs are not consumer or total welfare.',
'M17':'§§1.2, 7.1: a legal proof result is not a causal effect estimate.',
'M18':'§§12.1–12.7 repeated interaction; §3.3.1 contracting. Formal Note 4 reputation remains non-assessed.',
'M19':'§§1.2, 2.3, 5.2: conditional judgment, welfare and what evidence could reverse it.'}
recon='# Exact slide reconstruction — delivered Main-based deck\n\n'+BANNER+LINKS+'''\n\nThis is read-back of the actual delivered file, not the earlier proposed copy. Shape text and table cells below are preserved in package order; the slide image shows their visual order. Native text may include repeated labels, folios and source captions. Complete PPTX notes are retained in [deck-readback.json](support/deck-readback.json). The proposed speech is matched to the authoritative blueprint and checked against the notes. Lecture locators are developed in the lecture companion.\n\n## Running order\n\n'''+schedule+'\n\n'
readback=[]
for i,(slide,entry) in enumerate(zip(PRS.slides,MANIFEST['manifest']),1):
    blocks=[]
    geometry=[]
    for shape in slide.shapes:
        geometry.append({'name':shape.name,'kind':str(shape.shape_type),'left_inches':round(shape.left/914400,4),'top_inches':round(shape.top/914400,4),'width_inches':round(shape.width/914400,4),'height_inches':round(shape.height/914400,4)})
        if shape.has_text_frame and shape.text.strip():blocks.append({'kind':'text','text':shape.text})
        if shape.has_table:blocks.append({'kind':'table','rows':[[c.text for c in row.cells] for row in shape.table.rows]})
    notes=slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ''
    readback.append({'physical':i,**entry,'hidden':slide._element.get('show')=='0','blocks':blocks,'shape_geometry':geometry,'notes':notes})
    ident=entry['id']
    if i<=20:
        d=SPEC['main'][i-1]
        recon+=f'## {ident} — physical {i}: {d["title"]}\n\nSpeaker: {d["speaker"]}. Budget: {d["seconds"]} seconds. Original Main slide: {entry["base_slide"] or "new addition"}.\n\n![{ident} actual rendered slide](assets/slide-{i:02}.png)\n\n### Exact visible text and tables\n\n'
    else:
        if i==21:recon+='## Hidden development and source slides — complete inventory\n\nThese 39 slides are not in the 14:15 talk. Retained historical illustrations are labelled as such, not adopted as active theory.\n\n'
        recon+=f'### {ident} — physical {i}, original Main {entry["base_slide"] or "new addition"}\n\n![{ident} hidden slide](assets/slide-{i:02}.png)\n\n'
    for block in blocks:
        if block['kind']=='text':recon+='> '+block['text'].replace('\n','\n> ')+'\n\n'
        else:
            rs=block['rows'];recon+=table(rs[0],rs[1:])+'\n\n'
    if i<=20:
        d=SPEC['main'][i-1]
        nxt=SPEC['main'][i]['title'] if i<20 else 'End of talk; questions use hidden backups.'
        recon+=f'### Proposed speech — exact deck script\n\n{d["script"]}\n\n### Transition, course and sources\n\nNext: {nxt}\n\nCourse connection: {course[ident]} See [verified lecture detail](LECTURE-CONNECTIONS.md). Source IDs: '+', '.join(f'[{x}]' for x in d['references'])+'. Their registered source titles and URLs are in [the source ledger](support/sources-ledger.json).\n\n'
    else:recon+='<details><summary>Full retained preparation/source notes</summary>\n\n'+notes+'\n\n</details>\n\n'
write('SLIDE-RECONSTRUCTION.md',recon)
(PACK/'support/deck-readback.json').write_text(json.dumps(readback,ensure_ascii=False,indent=2))
shutil.copy2(REVIEW/'support/sources-ledger.json',PACK/'support/sources-ledger.json')
write('SPEAKER-SCRIPTS.md','# Speaker scripts — Main-based exact edition\n\n'+BANNER+'These scripts are identical to the authoritative Main blueprint and contained in the delivered PPTX notes. Proposed preparation material, not permission to use notes in the assessed talk.\n\n'+'\n\n'.join(f'## {d["id"]} — {d["speaker"]} — {d["seconds"]} seconds\n\n{d["title"]}\n\n{d["script"]}' for d in SPEC['main']))
rec=(MAIN/'RECONCILIATION.md').read_text().replace('`render/A6 Comprehensive Development Deck - Main - Reconciled.pdf`','[Main-show PDF](../reconciliation-main/render/A6%20Comprehensive%20Development%20Deck%20-%20Main%20-%20Reconciled.pdf)')
rec=rec.replace('Earlier detailed theory documents remain reference material; their old payoff illustrations do not override this deck’s common grid.','The reconciled theory, lecture, model and outcome companions in this folder now explain the same active game and slide order. Earlier packs outside this folder remain historical.')
rec=rec.replace('`main-blueprint.json`','`support/main-blueprint.json`').replace('`verification.json`','`support/deck-verification.json`')
write('RECONCILIATION.md',rec)
old=(OLD/'EVIDENCE-AND-VERIFICATION.md').read_text()
evidence='# Evidence, provenance and verification — Main edition\n\n'+BANNER+'''## 1. Delivered scope

This folder is the reconciled multi-document companion to the already delivered Main-based PowerPoint. It includes a full-text combined master, individual Markdown chapters and offline HTML editions. The reconstruction is extracted from the actual current package, including all 59 slides and notes, not from the superseded proposal. This documentation task does not rewrite the PPTX, source research, lecture notes or reference repository.

## 2. Source layers and their roles

'''+section(old,'## 2. Source layers and their roles\n','## 3.')+'## 3.'+section(old,'## 3.','## 4.')+'''## 4. Original figure and inference limits

The original chapter Figure 2 is reused without numeric reconstruction. It shows the Affiliate Revenue Index (2014=100), years 2014–2020; Turner rises through 2019 then declines in 2020, while the other-basic-cable comparator rises. The comparator excludes NBCU. No annual numeric data table, exact percentage fall or causal merger effect is inferred from the picture. The protected transaction, existing contracts, composition and relevant no-merger path must remain separate.

## 5. Verification receipts and their distinct scopes

- [Current pack and browser verification](support/site-verification.json): current Markdown/HTML inventory, full master inclusion, links/fragments/assets, actual deck read-back, exact scripts, planned timing, source preservation and active model consistency; real offline Chromium desktop/mobile tests, search, navigation, image/math loading and print behaviour. Its status, not a claim in this prose, determines whether these gates passed. Automated browser checks are separate from human screenshot review.
- [Prior delivered-deck verification](support/deck-verification.json): 51 recorded checks on 20 visible / 39 hidden slides, native objects, exact models and actual PDFs. It records previous LibreOffice rendering and visual inspection of all 59 slides. It is not relabelled a fresh native PowerPoint run.
- [Lecture verification](support/lecture-verification.json): copied-source identities, seven exact excerpts and 102 selected heading/footer checks. Rechecked during this documentation reconciliation with the existing locator verifier; this establishes identity/navigation, not new full-corpus reading.
- [Model recomputation](support/model-checks.json): the active 10/90–30/70 finite offer game, including arbitration indifference and all pure normal-form and subgame-perfect profiles. Retail and markup calculations are checked by the pack verifier.
- [Preservation snapshot](support/preservation.json): byte identities captured before this documentation build for the output deck, Main input and earlier substantive Markdown. These internal verification identities are not economic evidence.

Script word counts and implied speaking rates are diagnostics, not a timed no-notes rehearsal. Main speech budgets sum to 835 seconds, plus 20 seconds handovers: 855 seconds / 14:15. Joel has 175 seconds including the title; the other speakers 165 each. Team approval, rehearsal and testing on the actual presentation machine remain open.

## 6. Review independence and remaining empirical limits

The earlier initial editing brief received an independent economic review, not every new document here. The theory/lecture reconciliation is a separately authored workstream integrated into this pack; that is not independent corroboration of the case. No confidential expert simulation, household dataset or licensed affiliate-contract dataset is replicated.

Full operative arbitration terms/implementation, independent confidential input replication, relevant contract-renewal exposure and a quality-adjusted causal consumer retrospective remain gaps. The 2022 published text is retained, but its Comcast regressions are not an AT&T treatment estimate and defence-author overlap is not independent confirmation. Later ownership changes do not automatically provide an unprotected version of the original transaction.

No new external research or dossier/reference rebuild is used. Source registration and functioning links are not proofs of sentence-level truth. The load-bearing claim table above and developed theory/outcome discussion state the substantive routes and inference boundaries.
'''+sources(old)
write('EVIDENCE-AND-VERIFICATION.md',evidence)
print(json.dumps({'status':'generated-parent-components','main':len(SPEC['main']),'readback':len(readback),'speech_seconds':running,'total_seconds':running+SPEC['handover_seconds'],'models':{k:v['spe'] for k,v in models.items()}},indent=2))

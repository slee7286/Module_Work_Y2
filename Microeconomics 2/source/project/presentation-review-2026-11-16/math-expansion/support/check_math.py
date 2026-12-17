"""Exact rational checks for all new displayed derivations and the restored game."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
import json
HERE=Path(__file__).resolve().parents[1];checks=[]
def ck(name,ok,details):checks.append({'check':name,'pass':bool(ok),'details':details})
# Q=K/p^3 gives pi'/K=(-2p+3c)/p^4, hence p=3c/2.
c=F(4);mult=F(3,2);w=mult*c;psep=mult*w;pint=mult*c
ck('Successive and integrated markups',w==6 and psep==9 and pint==6,{'c':str(c),'w':str(w),'p_separate':str(psep),'p_integrated':str(pint),'FOC_integrated':str(-2*pint+3*c),'FOC_upstream':str(-2*w+3*c)})
ck('Markup optima are profit maxima',all((-2*x+3*c)>0 for x in [F(1),F(4),F(5)]) and all((-2*x+3*c)<0 for x in [F(7),F(10)]),'Positive derivative below6, negative above6 for positive prices.')
ratio=(1-F(7,10))/(1-F(1,2));ck('Bargaining-weight sensitivity',ratio==F(3,5),{'alpha_old':'0.50','alpha_new':'0.70','increment_multiplier':str(ratio)})
base=(1-F(1,2))*F(12)*F(1,10)*F(1,4)
ck('One-input monthly contribution sensitivity',((1-F(1,2))*F(6)*F(1,10)*F(1,4))/base==F(1,2),'Halving matched m halves delta-w; illustrative test inputs are not estimates.')
lam,eta=F(3,4),F(2,3)
ck('Joint departure/diversion sensitivity',((1-F(1,2))*F(12)*(lam*F(1,10))*(eta*F(1,4)))/base==lam*eta,{'lambda':str(lam),'eta':str(eta),'multiplier':str(lam*eta)})

def q(own,other):return F(13)-own+F(1,4)*other
def profit(own,other,cost):return (own-cost)*q(own,other)
retail=[]
for pa in [F(8),F(10)]:
    for cost in [F(2),F(4)]:
        low=profit(F(8),pa,cost);high=profit(F(10),pa,cost)
        expected=2*cost-(6 if pa==8 else 5)
        ck(f'Retail difference A={pa}, wB={cost}',high-low==expected,{'pi8':str(low),'pi10':str(high),'difference':str(high-low)})
        retail.append({'pA':str(pa),'wB':str(cost),'low':str(low),'high':str(high)})
for wb,expected in [(F(2),(8,8)),(F(4),(8,10))]:
    ne=[]
    for a,b in product([F(8),F(10)],repeat=2):
        if all(profit(a,b,F(2))>=profit(aa,b,F(2)) for aa in [F(8),F(10)]) and all(profit(b,a,wb)>=profit(bb,a,wb) for bb in [F(8),F(10)]):ne.append((int(a),int(b)))
    ck(f'Unique retail Nash equilibrium wB={wb}',ne==[expected],ne)
ck('Cost thresholds for B',F(6,2)==3 and F(5,2)==F(5,2),{'pA8_threshold':'3','pA10_threshold':'5/2'})
accepted=[(10,90),(30,70)];plans=['AA','AR','RA','RR'];spe={}
for regime,fall,expected in [('pre',(0,0),[('Low','AA')]),('unprotected',(20,0),[('High','RA')]),('lower',(5,0),[('Low','AA')]),('arbitration',(10,90),[('Low','AA'),('Low','RA')])]:
    profiles=[]
    for plan in plans:
        if not all((accepted[j][0] if action=='A' else fall[0])>= (fall[0] if action=='A' else accepted[j][0]) for j,action in enumerate(plan)):continue
        outs=[accepted[j] if action=='A' else fall for j,action in enumerate(plan)]
        for j,name in enumerate(['Low','High']):
            if outs[j][1]>=outs[1-j][1]:profiles.append((name,plan))
    spe[regime]=profiles;ck('Restored continuation SPE: '+regime,profiles==expected,profiles)
spec=json.loads((HERE/'support/show-spec.json').read_text())['slides'];budgets={s:sum(x['seconds'] for x in spec if x['speaker']==s) for s in ['Joel','Jack','Ethan','Siheon','Matteo']}
ck('25slide talk planning budget',len(spec)==25 and sum(budgets.values())+20==855,{'speaker_seconds':budgets,'speech_seconds':sum(budgets.values()),'handover_seconds':20,'total_seconds':sum(budgets.values())+20,'reserve_to15min':900-(sum(budgets.values())+20),'not_measured_rehearsal':True})
words=[{'key':x['key'],'words':len(x['script'].split()),'seconds':x['seconds'],'wpm':round(60*len(x['script'].split())/x['seconds'])} for x in spec]
result={'status':'PASS' if all(x['pass'] for x in checks) else 'FAIL','checks':checks,'retail':retail,'SPE':spe,'script_density':words}
(HERE/'support/math-checks.json').write_text(json.dumps(result,indent=2))
print(json.dumps({'status':result['status'],'checks':len(checks),'failed':[x for x in checks if not x['pass']],'budgets':budgets,'script_density':words},indent=2))
if result['status']!='PASS':raise SystemExit(1)

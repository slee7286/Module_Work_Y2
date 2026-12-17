#!/usr/bin/env python3
"""Independent authored checks; no teaching code executed. Run with project .venv Python."""
import json, hashlib
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'dependencies'))
import sympy as s
import math
HERE=Path(__file__).resolve().parent
checks=[]
def check(name, condition, detail):
    ok=bool(condition)
    checks.append({'id':name,'passed':ok,'detail':str(detail)})
    if not ok: raise AssertionError(name+': '+str(detail))
def eq(name,a,b): check(name,s.simplify(a-b)==0,s.simplify(a))
y,z,d,c,delta=s.symbols('y z d c delta', positive=True)
P=(d/(y+z))**(1/delta); pi=P*y-c*y
mr=s.diff(pi,y)
eq('cournot-foc',mr,P*(1-y/(delta*(y+z)))-c)
a=s.symbols('a',positive=True); Q=y+z
p=Q**(-a)
eq('cournot-concavity',s.diff(p*y-c*y,y,2),-a*p/Q*(2-(a+1)*y/Q))
eq('reaction-slope',-s.diff(s.diff(p*y-c*y,y),z)/s.diff(p*y-c*y,y,2),((a+1)*y/Q-1)/(2-(a+1)*y/Q))
# All tested profits are independently evaluated from P(Y)y-cy.
for N in [1,2,3,5,20,100]:
 for de in [F(3,2),F(2),F(3),F(6)]:
  price=de*N/(de*N-1); total=float(price)**(-float(de)); own=total/N
  foc=float(price)*(1-1/(float(de)*N))-1
  base=(float(price)-1)*own
  deviations=[0,own*.2,own*.9,own*1.1,own*2,own*8]
  prof=lambda q: ((q+(N-1)*own)**(-1/float(de))-1)*q if q+(N-1)*own>0 else 0
  check(f'cournot-global-grid-N{N}-d{de}',abs(foc)<1e-12 and all(prof(q)<=base+1e-10 for q in deviations),{'p':float(price),'q':own,'profit':base})
N=s.symbols('N',positive=True)
price=N*delta*c/(N*delta-1)
profit=(price-c)*d*price**(-delta)/N
# Log derivative avoids conditional symbolic power cancellation.
logprofit=s.log(d)+(1-delta)*s.log(c)+(delta-1)*s.log(N*delta-1)-(delta+1)*s.log(N)-delta*s.log(delta)
eq('profit-log-derivative',s.diff(logprofit,N),(delta+1-2*delta*N)/(N*(N*delta-1)))
for de in [1.1,1.5,2,3,8]:
 vals=[((n*de/(n*de-1))-1)*(n*de/(n*de-1))**(-de)/n for n in range(1,101)]
 check('profit-monotone-'+str(de),all(x>y for x,y in zip(vals,vals[1:])),{'N1':vals[0],'N100':vals[-1]})
pm=delta*c/(delta-1)
eq('cartel-deviation',pm*(1-1/(N*delta))-c,pm/delta*(1-1/N))
# Exact oil arithmetic: millions of barrels and millions of pounds.
pc=F(120); yc=(pc/100)**(-3); qi=yc/2; piC=(pc-100)*qi
pm=F(150); ym=(pm/100)**(-3); piM=(pm-100)*ym
check('oil-exact',yc==F(125,216) and qi==F(125,432) and piC==F(625,108) and ym==F(8,27) and piM==F(400,27) and piM/(2*piC)-1==F(7,25),{'YC':str(yc),'qBP':str(qi),'piBP':str(piC),'YM':str(ym),'piM':str(piM),'gain_pct':float((piM/(2*piC)-1)*100)})
pa=F(1199,10); under=(pa-100)*(pa/100)**(-3)
check('bertrand-undercut-numeric',under>piC,{'matching':float(piC),'at119point9':float(under)})
ca,cb=s.symbols('ca cb',positive=True)
sa=(delta*cb-(delta-1)*ca)/(ca+cb); sb=1-sa
ps=delta*(ca+cb)/(2*delta-1)
eq('asym-A-foc',ps*(1-sa/delta),ca);eq('asym-B-foc',ps*(1-sb/delta),cb)
eq('asym-share-dcb',s.diff(sa,cb),(2*delta-1)*ca/(ca+cb)**2)
ca=F(1);cb=F(4,3);de=F(3);price=de*(ca+cb)/(2*de-1);sa=(de*cb-(de-1)*ca)/(ca+cb);total=price**(-3)
check('note3-exact',sa==F(6,7) and price==F(7,5) and sa*total==F(750,2401) and (1-sa)*total==F(125,2401),{'Y':float(total),'yA':float(sa*total),'yB':float((1-sa)*total),'piA':float((price-ca)*sa*total),'piB':float((price-cb)*(1-sa)*total)})
check('note3-profits',(price-ca)*sa*total==F(300,2401) and (price-cb)*(1-sa)*total==F(25,7203),'exact fractions')
# Independent numerical corner test; high-cost rival cannot profitably enter.
for cb in [F(3,2),F(2),F(5)]:
 pm=F(3,2);q=float(pm)**(-3)
 entry=[((q+t)**(-1/3)-float(cb))*t for t in [0,.001,.01,.1,1,3]]
 check('asym-corner-'+str(cb),max(entry)<=1e-12,entry)
p=s.symbols('p',positive=True);g=(p-c)*d*p**(-delta)
eq('bertrand-full-profit-derivative',s.diff(g,p),d*p**(-delta-1)*(delta*c-(delta-1)*p))
# Exhaustive finite candidate deviation search is illustrative, not proof of continuous uniqueness.
prices=[50,90,99,100,100.01,110,119.9,120,150,200]
def bprofit(pa,pb):return (pa-100)*(pa/100)**(-3)*(1 if pa<pb else .5 if pa==pb else 0)
for pa in prices:
 for pb in prices:
  devs=set(prices+[max(1,min(pa,pb)-.001),(100+max(pa,pb))/2])
  iseq=all(bprofit(x,pb)<=bprofit(pa,pb)+1e-9 for x in devs) and all(bprofit(x,pa)<=bprofit(pb,pa)+1e-9 for x in devs)
  check(f'bertrand-candidate-{pa}-{pb}',iseq==(pa==pb==100),{'equilibrium_in_deviation_test':iseq})
# Enumerate normal-form entry game for pi_A=3,F=1,pi_M=8.
U={('Out','War'):(0,8),('Out','Acc'):(0,8),('Enter','War'):(-1,0),('Enter','Acc'):(2,3)}
NE=[]
for i in ['Out','Enter']:
 for j in ['War','Acc']:
  if all(U[(i,j)][0]>=U[(ii,j)][0] for ii in ['Out','Enter']) and all(U[(i,j)][1]>=U[(i,jj)][1] for jj in ['War','Acc']): NE.append([i,j])
check('entry-Nash',NE==[['Out','War'],['Enter','Acc']],NE)
check('entry-SPE',U[('Enter','Acc')][1]>U[('Enter','War')][1] and U[('Enter','Acc')][0]>0,'Enter,Acc by backward induction')
# Chain-store recursion explicitly compares continuation values.
cont=0
for stages in range(1,21):
 acc=1+cont;war=-1+cont
 check('chain-stage-'+str(stages),acc>war and 1>0,{'acc':acc,'war':war})
 cont=acc
check('chain-20-total',cont==20,cont)
th,x,yy=s.symbols('theta x y',real=True)
posterior=th/(th+(1-th)*x)
eq('reputation-posterior',posterior.subs(x,th/(1-th)),s.Rational(1,2))
eq('reputation-entry',(-th+(1-th)*(1-2*x)).subs(x,th/(1-th)),1-4*th)
eq('weak-indifference',(-1+yy+5*(1-yy)).subs(yy,s.Rational(1,2)),s.Integer(2))
for th in [F(1,100),F(1,10),F(1,5),F(1,4)]:
 x=th/(1-th);y=F(1,2);phi=th/(th+(1-th)*x)
 check('reputation-rationality-'+str(th),0<x<1 and phi==F(1,2) and -th+(1-th)*(1-2*x)>=0 and -1+y+5*(1-y)==2 and 7-3*y>3,{'x':str(x),'phi':str(phi),'first_entry':str(1-4*th)})
check('invalid-algebraic-extension',1-4*F(3,10)<0,'theta=.3 violates first-entry condition though x=3/7 is feasible')
eq('survey-base-elasticity',s.Rational(4-5,5)/s.Rational(1,10),s.Integer(-2))
# Native plot values, including the asymmetric hump and normalised profit curve.
for n in range(1,9):
    de=F(3);pplot=de*n/(de*n-1);piprofit=(pplot-1)*pplot**(-3)/n
    check('plot-normalised-profit-'+str(n),piprofit/F(4,27)==F((3*n-1)**2,4*n**4),str(piprofit))
theta=s.symbols('theta',real=True)
eq('reputation-monotone-derivative',s.diff(theta/(1-theta),theta),1/(1-theta)**2)
eq('reputation-convexity',s.diff(theta/(1-theta),theta,2),2/(1-theta)**3)
# Coverage integrity is not a semantic completeness proof.
ledger=json.loads((HERE/'coverage-ledger.json').read_text())
for name,expected in [('Lecture 4.pdf',81),('Note 3.pdf',3),('Note 4.pdf',4)]:
 pages=[z['page'] for z in ledger['pages'] if z['source']==name]
 check('coverage-'+name,sorted(pages)==list(range(1,expected+1)) and len(set(pages))==expected,len(pages))
for stream,total in [(1,2169),(2,1987)]:
 rows=[z for z in ledger['transcripts'] if z['stream']==stream];covered=[i for z in rows for i in range(z['start'],z['end']+1)]
 check('transcript-partition-'+str(stream),covered==list(range(1,total+1)),{'lines':len(covered),'ranges':len(rows)})
report={'status':'passed','checks':checks,'count':len(checks),'body_sha256':hashlib.sha256((HERE/'body.tex').read_bytes()).hexdigest(),'limitations':['Numerical deviation grids supplement, not replace, analytic equilibrium proofs.','All checks are independently authored; supplied teaching code was not executed.','Coverage partition validates accounting, not semantic entailment.','No equilibrium for priors above 1/4 is inferred from Note 4.']}
(HERE/'verification-results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'status':report['status'],'checks':len(checks),'undercut119point9':float(under),'oil_gain_percent':28,'covered_pages':len(ledger['pages'])}))

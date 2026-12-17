"""Recalculate selected figures from the supplied inputs without relying on answers."""
from assemble import r,save,L,P,os,sys
from math import isclose
from fractions import Fraction as F
import json
checks={}
def check(label,value,expect,tol=.0001):
 assert abs(value-expect)<tol,(label,value,expect)
 checks[label]=float(value)
def npv(seq,rate):return sum(c/(1+rate)**i for i,c in enumerate(seq))
def irr(seq):
 a,b=0,1; assert npv(seq,a)>0>npv(seq,b)
 for _ in range(100):
  x=(a+b)/2
  if npv(seq,x)>0:a=x
  else:b=x
 return x
check('Bond price',npv([0]+[80]*5+[1080],.06),1098.3465)
check('HP CFLO',npv([-500,100,200,200,200,300],.10),229.3404)
check('HP IRR example',irr([-500,400,600,-900,500])*100,14.202)
A=[-108000,43400,33200,44800];B=[-8300,5800,3630,4860];C=[-2000,500,880,1450]
wealth=1000+sum(max(0,f/1.08-i) for i,f in [(643,727),(357,411),(335,360),(426,453)])
check('Wealth ($000)',wealth,1053.7037);check('date 1 consumption',wealth*.72*1.08,819.36)
for i,flows,target in zip('ABCX',[A,B,C,[x-y for x,y in zip(A,B)]],[6.0529345,34.65333,16.36005,3.63303]):check('review IRR '+i,100*irr(flows),target)
check('forward rate',1.06**4/1.05**2-1,.1451038)
for rate,price in [(1.02**4-1,2371.094692),(.0824,2372.934375)]:
 dividends=[21.5]
 for g in [1.25]*7+[1.12]*8:dividends.append(dividends[-1]*g)
 dividends[-1]+=dividends[-1]*1.03/(rate-.03)
 check('PMZ '+str(rate),npv(dividends,rate),price)
h=1.025;dep=(3000-832*h**4)/4;cf=[-3000];real=[-3000]
for t in range(1,5):
 op=(2100*(1.02*h)**(t-2)-1100*(h**t)*1.03**(t-2))*.65 if t>1 else 0
 cf.append(op+dep*.35+[-320,0,0,1152][t-1]*h**t)
 opreal=(2100/h**2*1.02**(t-2)-1100*1.03**(t-2))*.65 if t>1 else 0
 real.append(opreal+dep*.35/h**t+[-320,0,0,1152][t-1])
check('ROF nominal',npv(cf,.07),-166.31125);check('ROF real',npv(real,1.07/h-1),-166.31125)
check('Orange',455*24/16,682.5);check('Pear',455*37/16,1052.1875)
q=[F(5,6),-F(11,6),1]
for tag,weights,val in [('cost',[1,1,1],0),('beta',[2,8,13],0),('gain (cents)',[6,12,22],5)]:check(tag,sum(a*b for a,b in zip(q,weights)),val)
check('put state-price method',.9*5*(25-15/.9)/18,25/12);check('replication cost',-5*15/18+25*9/36,25/12)
sys.path.insert(0,str(P(os.environ['TMPDIR'])/'cf-pylibs'));import xlrd
s=xlrd.open_workbook(str(r/'snapshot'/L['s073']['path'])).sheet_by_index(0);v=lambda row:s.cell_value(row-1,4)
wacc=v(157)*(1-v(151))*v(162)+(1-v(157))*v(160);check('DV Press WACC',wacc,v(165));check('DCF equity per share',(v(175)+v(177)-v(147))/1600,v(183));check('DCF per share to 4dp',v(183),66.3024)
save(r/'numerical-checks.json',checks);print(len(checks),'independent numerical checks passed')

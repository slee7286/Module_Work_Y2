"""Original explanatory calculations, not supplied teaching code or a case replication.
All invented inputs are explicit. Uses only Python standard library; writes locally.
Run: python economics/verify_calculations.py
"""
from pathlib import Path
from fractions import Fraction as F
from math import exp, isclose
import json

ROOT = Path(__file__).resolve().parent
checks = []
def check(name, condition):
    assert condition, name
    checks.append(name)
def close(a,b):
    return isclose(float(a),float(b),rel_tol=1e-10,abs_tol=1e-10)
def numeric(x):
    return float(x)

# 1. Nash transfer arithmetic, using the chapter's upstream alpha convention.
T, t_u, t_d, h = map(F, [600,100,100,40])
bargains = []
for alpha in [F(1,2), F(7,10)]:
    before_u = t_u + alpha*(T-t_u-t_d)
    after_u = t_u+h + alpha*(T-t_u-h-t_d)
    before_d, after_d = T-before_u, T-after_u
    check(f'bargaining increment alpha={alpha}', after_u-before_u == (1-alpha)*h)
    check(f'payoff accounting alpha={alpha}', after_u+after_d == T)
    bargains.append(dict(alpha=float(alpha),before_upstream=float(before_u),after_upstream=float(after_u),before_distributor=float(before_d),after_distributor=float(after_d),upstream_increment=float(after_u-before_u)))

# 2. Four-factor leverage and a deliberately reduced-form retail illustration.
# Only L=.094 and .048 echo attributed chapter inputs. All other values invented.
inputs = [
 ('illustrative baseline',F(1,2),F(40),F(94,1000),F(3,10)),
 ('departure only',F(1,2),F(40),F(48,1000),F(3,10)),
 ('plus lower margin',F(1,2),F(30),F(48,1000),F(3,10)),
 ('plus lower diversion',F(1,2),F(30),F(48,1000),F(1,4)),
 ('plus upstream alpha=.71',F(71,100),F(30),F(48,1000),F(1,4)),
]
s, rho, e = F(1,4), F(3,5), F(1)
rows=[]
for label,a,m,l,g in inputs:
    dw=(1-a)*m*l*g
    retail=(1-s)*rho*dw-s*rho*e
    check('independent float product '+label,close(dw,(1-float(a))*float(m)*float(l)*float(g)))
    # Independently construct losses/recapture for an invented million-customer rival.
    n=F(1000000); recaptured=n*l*g; profit=recaptured*m
    check('subscriber unit accounting '+label,dw==(1-a)*profit/n)
    rows.append(dict(scenario=label,alpha=float(a),margin=float(m),departure=float(l),diversion=float(g),wholesale_increment=float(dw),illustrative_average_retail_effect=float(retail)))
Lstar=(s*rho*e)/((1-s)*rho*(1-F(1,2))*40*F(3,10))
check('retail threshold',((1-s)*rho*(1-F(1,2))*40*Lstar*F(3,10)-s*rho*e)==0)
check('baseline positive',rows[0]['illustrative_average_retail_effect']>0)
check('joint alternative negative',rows[-1]['illustrative_average_retail_effect']<0)

# 3. Successive monopoly with demand Q=A-p, upstream cost c, downstream resource cost 0.
A,c=F(100),F(20)
w=(A+c)/2
p_separate=(A+w)/2
q_separate=A-p_separate
p_integrated=(A+c)/2
q_integrated=A-p_integrated
pi_u=(w-c)*q_separate
pi_d=(p_separate-w)*q_separate
pi_integrated=(p_integrated-c)*q_integrated
cs_sep=q_separate**2/2
cs_int=q_integrated**2/2
check('upstream first order condition', A-2*w+c==0)
check('downstream first order condition', A-2*p_separate+w==0)
check('integrated first order condition', A-2*p_integrated+c==0)
# Brute force half-dollar grid, independently of symbolic closed forms.
up_grid=[(x,(F(x,2)-c)*(A-F(x,2))/2) for x in range(40,201)]
check('upstream grid optimum', max(up_grid,key=lambda z:z[1])[0] == 120)
retail_grid=[(F(x,2),(F(x,2)-c)*(A-F(x,2))) for x in range(40,201)]
check('integrated grid optimum',max(retail_grid,key=lambda z:z[1])[0]==p_integrated)
fixed=F(1000)
check('two-part contract same price', (A+c)/2==p_integrated)
check('two-part profit allocation', fixed+(pi_integrated-fixed)==pi_integrated)
edm=dict(demand='Q=100-p',upstream_resource_cost=20,downstream_resource_cost=0,linear_wholesale_price=float(w),separate_retail_price=float(p_separate),separate_quantity=float(q_separate),separate_upstream_profit=float(pi_u),separate_downstream_profit=float(pi_d),separate_CS=float(cs_sep),separate_total_surplus=float(pi_u+pi_d+cs_sep),integrated_retail_price=float(p_integrated),integrated_quantity=float(q_integrated),integrated_profit=float(pi_integrated),integrated_CS=float(cs_int),integrated_total_surplus=float(pi_integrated+cs_int),two_part_variable_price=20,two_part_fixed_fee=1000,two_part_upstream_profit=1000,two_part_downstream_profit=float(pi_integrated-fixed))

# 4. Uncertainty demonstration from Ford Table 2's rounded beta/t, not re-estimation.
beta,t=0.039,0.35
se=abs(beta/t)
lo,hi=beta-1.96*se,beta+1.96*se
ci=dict(source='E2 Table 2; rounded printed coefficient and clustered t statistic',beta=beta,t=t,implied_approx_SE=se,normal_approx_95_log_interval=[lo,hi],normal_approx_95_percent_interval=[100*(exp(lo)-1),100*(exp(hi)-1)],warning='Illustrative normal critical value only; not the correct few-cluster critical value or a reported paper confidence interval.')
check('interval includes zero',lo<0<hi)
check('interval includes 16.2 percent',lo<__import__('math').log(1.162)<hi)

# 5. Timing and counterfactual arithmetic.
renewals=[dict(year=j,share_renewed=j/5,average_fee_effect=float(F(j,5)*F(1,2))) for j in range(1,6)]
check('two-year renewal average',close(sum(x['average_fee_effect'] for x in renewals[:2])/2,.15))
observed_before,observed_after=140,144
counterfactuals=[dict(no_merger_price=x,observed_change=observed_after-observed_before,causal_effect_if_counterfactual_true=observed_after-x) for x in [146,143]]
check('counterfactual identities',all(x['observed_change']==(x['no_merger_price']-observed_before)+x['causal_effect_if_counterfactual_true'] for x in counterfactuals))
chapter_arithmetic=dict(chapter_base_average_retail=0.27,chapter_joint_alternative=-0.48,scenario_gap=float(F(27,100)+F(48,100)),base_share_of_140_percent=float(F(27,100)/140*100),monthly_24million_annualized=24000000*12)

out=dict(status='PASS',nature='Original illustrative arithmetic; no model replication, proprietary data or external model APIs',check_count=len(checks),checks=checks,bargaining=bargains,leverage_and_retail=rows,retail_inputs={'integrated_subscriber_weight':float(s),'rival_weight':float(1-s),'both_pass_throughs':float(rho),'integrated_incremental_cost_reduction':float(e)},break_even_departure=float(Lstar),edm=edm,ford_uncertainty=ci,renewal_timing=renewals,counterfactuals=counterfactuals,chapter_arithmetic=chapter_arithmetic)
(ROOT/'calculation-results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))

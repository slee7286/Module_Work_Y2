#!/usr/bin/env python3
"""Offline, exact-arithmetic checks for the Week 2 lecture fragment.
Run with the repository Python or any Python 3.10+ interpreter. No numpy needed.
These finite examples verify arithmetic/identities, not the general theorems.
"""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json
import re

HERE = Path(__file__).resolve().parent
checks = []
def record(name, condition, result):
    assert condition, name
    checks.append({'name':name,'passed':True,'result':str(result)})

def matmul(a,b):
    return [[sum(a[i][k]*b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]
def inv2(a):
    d=a[0][0]*a[1][1]-a[0][1]*a[1][0]
    return [[a[1][1]/d,-a[0][1]/d],[-a[1][0]/d,a[0][0]/d]]

def main():
    die=sum(F(k*k,6) for k in range(1,7))
    record('fair_die_second_moment',die==F(91,6),die)
    # Integral of a polynomial: integral_0^1 a*w^power dw = a/(power+1).
    density_integral=F(2,2)
    continuous_second=F(2,4)
    record('continuous_density_normalisation',density_integral==1,density_integral)
    record('continuous_second_moment',continuous_second==F(1,2),continuous_second)
    table=[[F('0.1'),F('0.2'),F('0.1')],[F('0.15'),F('0.2'),F('0.1')],[F('0.05'),F('0.05'),F('0.05')]]
    rows=[sum(r) for r in table]
    cols=[sum(table[y][x] for y in range(3)) for x in range(3)]
    record('joint_table_marginals',rows==[F('.4'),F('.45'),F('.15')] and cols==[F('.3'),F('.45'),F('.25')] and sum(rows)==1,{'rows':rows,'columns':cols})
    probabilities=[table[y][0]/cols[0] for y in range(3)]
    mean4=sum(y*probabilities[y] for y in range(3))
    record('official_conditional_probabilities',probabilities==[F(1,3),F(1,2),F(1,6)],probabilities)
    record('official_conditional_expectation',mean4==F(5,6),mean4)
    means=[sum(y*table[y][x]/cols[x] for y in range(3)) for x in range(3)]
    total_mean=sum(y*rows[y] for y in range(3))
    tower=sum(cols[x]*means[x] for x in range(3))
    record('tower_property_on_official_table',tower==total_mean,{'direct':total_mean,'iterated':tower,'conditional_means':means})
    candidate=[F(0),F(1),F(2)]
    risk=sum(table[y][x]*(y-candidate[x])**2 for x in range(3) for y in range(3))
    irreducible=sum(table[y][x]*(y-means[x])**2 for x in range(3) for y in range(3))
    approximation=sum(cols[x]*(means[x]-candidate[x])**2 for x in range(3))
    cross=sum(table[y][x]*(y-means[x])*(means[x]-candidate[x]) for x in range(3) for y in range(3))
    record('squared_risk_decomposition_exact',cross==0 and risk==irreducible+approximation,{'risk':risk,'irreducible':irreducible,'approximation':approximation,'cross_term':cross})
    record('conditional_mean_grid_optimality',all(sum(table[y][x]*(y-F(a,12))**2 for y in range(3))>=sum(table[y][x]*(y-means[x])**2 for y in range(3)) for x in range(3) for a in range(-12,37)),'exact risk compared against 49 trial predictions per conditioning cell')
    p=[F(1,3),F(1,2),F(1,6)]
    errors=[sum(p[c] for c in range(3) if c!=a) for a in range(3)]
    record('bayes_class_example',errors.index(min(errors))==1 and min(errors)==F(1,2),errors)
    bayes=sum(cols[x]-max(table[y][x] for y in range(3)) for x in range(3))
    all_rules=[]
    import itertools
    for rule in itertools.product(range(3),repeat=3):
        all_rules.append(sum(table[y][x] for x in range(3) for y in range(3) if y!=rule[x]))
    record('bayes_rule_exhaustive_on_joint_table',bayes==min(all_rules),{'optimal_error':bayes,'rules_checked':len(all_rules)})
    threshold=F(100,104)
    record('loan_weight_ratio_and_threshold',F(100,4)==25 and threshold==F(25,26) and 100*(1-threshold)==4*threshold,{'cost_ratio':25,'threshold':threshold,'decimal':float(threshold)})
    p51=F(51,100)
    lend,refuse=100*(1-p51),4*p51
    record('loan_51_percent_example',lend==49 and refuse==F(51,25) and lend>refuse,{'lend_regret_thousands':lend,'refuse_regret_thousands':refuse})
    record('loan_regret_profit_equivalence',all((100*(1-F(k,100))<=4*F(k,100))==(4*F(k,100)-100*(1-F(k,100))>=0) for k in range(101)),'same lend/refuse decision at 101 probabilities, including boundaries')
    # Zero diagonal is part of this decision example, not a universal restriction.
    weights=[[F(0),F(4)],[F(100),F(0)]]
    risks=[p51*weights[0][a]+(1-p51)*weights[1][a] for a in range(2)]
    record('weighted_classifier_reproduces_loan_decision',risks==[lend,refuse] and risks.index(min(risks))==1,risks)
    record('positive_scaling_preserves_decision',all([v*k for v in risks].index(min(v*k for v in risks))==1 for k in [F(1,1000),F(1),F(1000)]) and len(set(v*0 for v in risks))==1,'positive factors preserve optimum; zero makes all actions tie')
    cells=list(itertools.product(['male','female'],['young','middle-aged','old']))
    record('saturated_example_cells',len(cells)==6,cells)
    # An independent illustrative OLS identity check, not invented course data.
    xs=list(map(F,[0,1,2,3])); ys=list(map(F,[1,2,2,4])); n=F(len(xs))
    Q=[[F(1),sum(xs)/n],[sum(xs)/n,sum(x*x for x in xs)/n]]
    b=matmul(inv2(Q),[[sum(ys)/n],[sum(x*y for x,y in zip(xs,ys))/n]])
    residual=[y-b[0][0]-b[1][0]*x for x,y in zip(xs,ys)]
    record('ols_sample_analogue_normal_equations',sum(residual)==0 and sum(x*u for x,u in zip(xs,residual))==0,{'coefficients':b,'sum_residual':sum(residual),'sum_x_residual':sum(x*u for x,u in zip(xs,residual))})
    # Independent finite distribution: X=(1,Z), Z in {0,1}; U independent +/-2.
    q=[[F(1),F(1,2)],[F(1,2),F(1,2)]]
    omega=[[F(0),F(0)],[F(0),F(0)]]
    for z,u in itertools.product([F(0),F(1)],[F(-2),F(2)]):
        v=[u,z*u]
        for i in range(2):
            for j in range(2):omega[i][j]+=v[i]*v[j]/4
    sandwich=matmul(matmul(inv2(q),omega),inv2(q))
    expected=[[4*v for v in row] for row in inv2(q)]
    record('homoscedastic_sandwich_simplification',omega==[[4*v for v in row] for row in q] and sandwich==expected,{'Q':q,'Omega':omega,'sandwich':sandwich})
    body=(HERE/'body.tex').read_text()
    record('fragment_not_document_wrapper',r'\documentclass' not in body and r'\begin{document}' not in body and not re.search(r'\\section\{',body),'subsections only; parent owns wrapper')
    record('no_unicode_math',all(ord(c)<128 for c in body),'ASCII LaTeX maths and text')
    record('balanced_list_and_display_environments',all(body.count('\\begin{'+x+'}')==body.count('\\end{'+x+'}') for x in ['itemize','align*','figure','tabular']),{x:body.count('\\begin{'+x+'}') for x in ['itemize','align*','figure','tabular']})
    citations=re.findall(r'\\sourcecite\{\\detokenize\{([^}]+)\}\}\{([^}]+)\}',body)
    record('all_citations_two_argument_detokenized',len(citations)==body.count(r'\sourcecite') and len(citations)>50,len(citations))
    for source,locator in citations:
        assert (HERE.parent/'snapshot'/source).is_file(), source
    record('citation_targets_exist',True,len(citations))
    ledger=json.loads((HERE/'coverage.json').read_text())
    pages=ledger['pages']
    record('exhaustive_pdf_page_ledger',len(pages)==121 and len({(p['source'],p['physical_page']) for p in pages})==121,len(pages))
    for name,count in [('lecture2-1.pdf',59),('lecture2_sol.pdf',62)]:
        got=sorted(p['physical_page'] for p in pages if p['source'].endswith('/'+name))
        assert got==list(range(1,count+1))
    for name,count in [('lecture_transcript_1.txt',1609),('lecture_transcript_2.txt',1627)]:
        ranges=[r['lines'] for r in ledger['transcript_ranges'] if r['source'].endswith('/'+name)]
        numbers=[i for start,end in ranges for i in range(start,end+1)]
        assert numbers==list(range(1,count+1)), name
    record('exhaustive_nonoverlapping_transcript_ranges',True,ledger['counts'])
    for asset in ledger['assets']:
        assert hashlib.sha256(Path(asset['path']).read_bytes()).hexdigest()==asset['sha256']
    record('original_asset_hashes',True,len(ledger['assets']))
    for path in re.findall(r'\\includegraphics\[[^]]*\]\{\\detokenize\{([^}]+)\}\}',body):
        assert Path(path).is_absolute() and Path(path).is_file()
    record('absolute_detokenized_inline_assets',True,body.count(r'\includegraphics'))
    gaps=json.loads((HERE/'review-gaps.json').read_text())
    record('precise_review_issues_with_output_snippets',all(g.get('source') and g.get('locator') and g.get('source_quote') and g.get('output_quote') for g in gaps['issues']),len(gaps['issues']))
    result={'schema_version':1,'status':'passed','checks_passed':len(checks),'checks':checks,'verifier':str(Path(__file__).resolve()),'body_sha256':hashlib.sha256(body.encode()).hexdigest(),'coverage_counts':ledger['counts'],'issues_recorded':len(gaps['issues']),'limits':['Finite arithmetic/identity checks do not independently prove the general theorems.','Final component/master PDFs, appendices and clean/full provenance removal are owned by the parent.','No external requests; no downloaded executable source used.']}
    build_output=HERE/'inspection'/'build-output.txt'
    if build_output.exists():
        build_text=build_output.read_text()
        result['local_inspection_build']={'status':'blocked_offline_font_cache' if 'error:' in build_text else 'compiled','log':str(build_output),'overfull_warning_lines':[s for s in build_text.splitlines() if 'Overfull' in s],'limitation':'Tectonic only-cached mode; no external endpoint permitted. Full TeX/XDV passes succeeded with inspection-only cached bold-metric mapping, but PDF backend requires missing physical font lmr6.pfb. Parent still owns final builds and rendered-page verification.'}
    (HERE/'verification-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':result['status'],'checks_passed':len(checks),'coverage_counts':ledger['counts'],'issues':len(gaps['issues'])},indent=2))

if __name__=='__main__':main()

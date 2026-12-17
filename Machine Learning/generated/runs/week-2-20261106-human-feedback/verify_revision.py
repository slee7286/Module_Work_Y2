"""Targeted checks for the nine actionable Week 2 feedback entries."""
from pathlib import Path
import json
import re
import hashlib
import math
from fractions import Fraction
import pymupdf

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / 'week-2-20261106'


def main():
    body = (ROOT / 'lecture/body.tex').read_text()
    checks = {
        'direct_label_error_qualification': 'This is not a claim that arbitrary label errors are harmless' not in body and 'Recovering a latent, correctly measured outcome needs additional assumptions.' in body,
        'complete_linear_function_class': all(s in body for s in [r'\mathcal X=\{1\}\times\mathbb R', r'h:\mathcal X\to\mathcal Y', r"h(X)=X'\beta=\beta_0+X_1\beta_1", r'\beta\in\mathbb R^2']),
        'exact_inference_section_title': r'\subsection{The Three Steps of Statistical Inference}' in body,
        'regression_objective_and_function_definition': r'\min_{f:\mathbb R^d\to\mathbb R}' in body and r'R(f)=\mathbb E[(Y-f(X))^2]' in body and 'Here $f$ is the prediction rule' in body,
        'classification_problem_before_solution': r'\min_{f:\mathbb R^d\to\mathbb R}\mathbb P[Y\ne f(X)]' in body and body.index(r'\min_{f:\mathbb R^d\to\mathbb R}\mathbb P[Y\ne f(X)]') < body.index(r'f^*(x)=\operatorname*{arg\,max}'),
        'consistent_law_name': not re.search(r'tower[ -]property',body,re.I) and 'Law of Iterated Expectations' in body,
        'plain_language_bayes_recap': 'At a given feature value $x$, predicting the most probable class' in body,
        'saturated_model_explained': all(s in body for s in [r'D_j(x)=\mathbf1_{\{x=x_j\}}',r'\sum_{j=1}^{K}\beta_jD_j(x)',r'\widehat\beta_j=\frac{1}{n_j}', 'Supplementary example']),
        'nonteaching_reference_section_omitted': 'Source limits and further reading mentioned in the lecture' not in body,
        'saturated_cell_mean_numerically_checked': Fraction(2+4,2)==3,
        'bayes_conditional_error_checked': 1-max(Fraction(1,3),Fraction(1,2),Fraction(1,6))==Fraction(1,2),
        'squared_loss_decomposition_checked': all(math.isclose(sum((y-f)**2 for y in [2,4])/2,1+(3-f)**2) for f in [-1,0,2,3,4,10]),
    }
    if (ROOT / 'revision-build.json').exists():
        build=json.loads((ROOT/'revision-build.json').read_text())
        for artifact in build['compiled']:
            p=Path(artifact['pdf']);log=p.with_suffix('.log').read_text(errors='replace')
            checks[f'no_overflow_or_missing_glyph:{p.name}']='Overfull' not in log and 'Missing character:' not in log
            with pymupdf.open(p) as doc:
                text=' '.join(' '.join(page.get_text() for page in doc).split())
                if 'Tutorial' not in p.name:
                    checks[f'new_content_in_pdf:{p.name}']=all(s in text for s in ['The Three Steps of Statistical Inference','prediction rule','Supplementary example'])
                if artifact['edition']=='clean':checks[f'clean_provenance_hidden:{p.name}']='[REVIEW:' not in text and 'source/' not in text
        for suffix in ('','_FULL'):
            name=f'Machine_Learning_Week_2_Tutorial{suffix}.pdf'
            checks[f'tutorial_body_unchanged:{name}']=(ROOT/'tutorial/body.tex').read_bytes()==(OLD/'tutorial/body.tex').read_bytes()
            with pymupdf.open(ROOT/'tutorial'/name) as doc:
                selectable=' '.join(' '.join(page.get_text() for page in doc).split())
                checks[f'curly_apostrophes_preserved:{name}']='I’m just code' in selectable and 'I don’t understand.' in selectable
        checks['six_outputs_recompiled_for_necessary_font_repair']=build['recompiled_pdf_count']==6 and build['reused_pdf_count']==0 and build['tutorial_rendering_repaired']
        checks['feedback_unchanged_during_revision']=(ROOT/'feedback-snapshot.txt').read_bytes()==Path('/home/siheon/projects/module-knowledge/Human Suggested Changes.txt').read_bytes()
    failures=[name for name,ok in checks.items() if not ok]
    result={'status':'failed' if failures else 'passed','checks':checks,'failures':failures}
    (ROOT/'revision-verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':result['status'],'checks':len(checks),'failures':failures},indent=2))
    assert not failures


if __name__=='__main__':main()

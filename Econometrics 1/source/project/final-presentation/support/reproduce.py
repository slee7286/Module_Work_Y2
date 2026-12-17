"""Independent Python check; not A6's separately assessed R script."""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import re, json
import numpy as np
import pandas as pd

here = Path(__file__).resolve().parent
archive = here.parent.parent / 'dataverse_files.zip'
with ZipFile(archive) as z:
    raw = pd.concat([
        pd.read_stata(BytesIO(z.read(name)), convert_categoricals=False).assign(election=e)
        # The README interchanges the 2015 files; the internal year codes and
        # PreprocessingMuni.do's post flag establish the actual order.
        for e, name in enumerate(('AllTown2012a.dta','AllTown2012b.dta','AllTown2015a.dta','AllTown2015b.dta'))
    ], ignore_index=True)
    code = z.read('PreprocessingMuni.do').decode('utf-8')
treated_ids = set(map(int, re.findall(r'replace treatment=1 if muni==(\d+) & year==2016', code)))
assert len(treated_ids) == 12
assert raw.groupby('election').year.unique().map(list).tolist() == [[2012],[2013],[2015],[2016]]
raw['municipality'] = raw.municipality.str.encode('latin1').str.decode('utf-8')
names = sorted(set(raw.municipality) - {''})
assert len(names) == 95 and names[46] == 'Λέσβου' and names[47] == 'Λήμνου', names[46:48]
m = raw.groupby(['municipality','election'], as_index=False)[['gd','valid']].sum()
assert (m.valid > 0).all()
m['share'] = 100.0*m.gd/m.valid
m['exposed'] = m.municipality.isin({names[i-1] for i in treated_ids})
fig = m.groupby(['exposed','election']).share.agg(['mean','sem','count']).reset_index()
assert sorted(fig['count'].unique()) == [12,84]
m = m[m.municipality != ''].copy()
m['d'] = (m.exposed & (m.election == 3)).astype(float)
assert m.shape[0] == 380 and m.groupby('municipality').size().eq(4).all()
# Dummy-variable OLS, then the cluster sandwich. Report the Stata xtreg-fe
# finite-sample factor separately from the factor that debits explicit unit dummies.
X = np.column_stack([np.ones(len(m)), m.d, pd.get_dummies(m.election,drop_first=True),pd.get_dummies(m.municipality,drop_first=True)]).astype(float)
y = m.share.to_numpy()
coef = np.linalg.lstsq(X,y,rcond=None)[0]
res = y-X@coef
scores = pd.DataFrame(X * res[:,None]).groupby(m.municipality.to_numpy()).sum().to_numpy()
loading = np.linalg.solve(X.T@X,np.eye(X.shape[1])[:,1])
base = float(np.sum((scores@loading)**2)); G=95; N=380; k=5
stats={
    'beta':float(coef[1]), 'se_cr0':base**.5,
    'se_cluster_xtreg_style':(base*G/(G-1)*(N-1)/(N-k))**.5,
    'se_cluster_full_dummy_df':(base*G/(G-1)*(N-1)/(N-X.shape[1]))**.5,
    'observations':N, 'clusters':G,
}
means = m.groupby(['exposed','election']).share.mean().unstack()
for k, row in [('exposed',means.loc[True]),('comparison',means.loc[False])]:
    stats[k] = {'pre':row.iloc[:3].mean(), 'post':row.iloc[3], 'change':row.iloc[3]-row.iloc[:3].mean()}
assert abs(stats['exposed']['change']-stats['comparison']['change']-stats['beta']) < 1e-10
assert round(stats['beta'],3)==2.079
stats['counterfactual'] = stats['exposed']['pre'] + stats['comparison']['change']
stats['graph'] = fig.to_dict(orient='records')
stats['paper_interval_normal'] = [2.079-1.96*.351,2.079+1.96*.351]
(here/'numeric-checks.json').write_text(json.dumps(stats,indent=2))
print(json.dumps({k:v for k,v in stats.items() if k!='graph'},indent=2)); print(fig.to_string(index=False))

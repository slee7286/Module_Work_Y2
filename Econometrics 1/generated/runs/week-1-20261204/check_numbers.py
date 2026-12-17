"""Independently reproduce the Week 1 calculations without executing supplied R."""
import gzip
import json
import math
from pathlib import Path

import rdata

root = Path(__file__).resolve().parent
p = root / 'snapshot/data/PakistanMicrofinance.RData'
duplicate = root / 'snapshot/data_duplicate/PakistanMicrofinance'
assert gzip.decompress(p.read_bytes()) == duplicate.read_bytes()
d = rdata.read_rda(p)['PakistanTeachingData']
x = d.LogBusinessAssets_MeanZero
y = d.LogBusinessRevenue_MeanZero
n = len(x)
xx = math.fsum(x * x)
beta = math.fsum(x * y) / xx
residuals = y - beta * x
se = math.sqrt(math.fsum(residuals**2) / ((n - 1) * xx))
assert (n, round(beta, 4), round(se, 4)) == (650, 0.2172, 0.0199)
assert abs(math.fsum(residuals * x)) < 1e-10
results = {'n': n, 'slope': beta, 'homoskedastic_se_no_intercept': se,
           'normal_95_ci': [beta - 1.96 * se, beta + 1.96 * se],
           'code_execution': 'Not performed; Python independent calculation from the supplied RData.'}
for k, b, s in [('A', .210, .020), ('B', .290, .090)]:
    results[k] = {'normal_95_ci': [b - 1.96 * s, b + 1.96 * s],
                  'normal_two_sided_p': math.erfc(abs(b / s) / math.sqrt(2)),
                  'exact_fitted_percent_for_10_percent_more_assets': 100 * math.expm1(b * math.log1p(.10))}
(root / 'numeric-checks.json').write_text(json.dumps(results, indent=2) + '\n')

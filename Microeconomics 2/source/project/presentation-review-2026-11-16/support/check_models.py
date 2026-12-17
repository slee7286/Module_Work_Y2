"""Verify the teaching examples proposed in the editing brief, not case estimates."""
from pathlib import Path
from fractions import Fraction as F
import itertools
import json

OUT = Path(__file__).resolve().parent
PLANS = list(itertools.product('AR', repeat=2))
AGREEMENTS = [(50, 50), (60, 40)]

def game(fallback):
    def payoff(row, plan):
        return AGREEMENTS[row] if plan[row] == 'A' else fallback
    pure_ne = []
    for row in (0, 1):
        for plan in PLANS:
            value = payoff(row, plan)
            rival_best = value[1] >= max(payoff(other, plan)[1] for other in (0, 1))
            supplier_best = value[0] >= max(payoff(row, other)[0] for other in PLANS)
            if rival_best and supplier_best:
                pure_ne.append(['Low' if row == 0 else 'High', ''.join(plan)])
    responses = ['A' if a[0] > fallback[0] else 'R' for a in AGREEMENTS]
    assert all(a[0] != fallback[0] for a in AGREEMENTS), 'This contract uses strict choices.'
    best = max((0, 1), key=lambda r: payoff(r, responses)[1])
    return {'fallback': fallback, 'complete_matrix': [[payoff(r, p) for p in PLANS] for r in (0, 1)],
            'pure_nash_equilibria': pure_ne,
            'unique_pure_spe': ['Low' if best == 0 else 'High', ''.join(responses)],
            'spe_payoff': payoff(best, responses)}

def retail(cost_b):
    prices = [8, 10]
    matrix = []
    for pa in prices:
        row = []
        for pb in prices:
            qa = F(13) - pa + F(1, 4) * pb
            qb = F(13) - pb + F(1, 4) * pa
            row.append([int((pa - 2) * qa), int((pb - cost_b) * qb)])
        matrix.append(row)
    ne = []
    for i, j in itertools.product(range(2), repeat=2):
        a, b = matrix[i][j]
        if a >= max(matrix[k][j][0] for k in range(2)) and b >= max(matrix[i][k][1] for k in range(2)):
            ne.append([prices[i], prices[j]])
    return {'costs': [2, cost_b], 'prices': prices, 'matrix': matrix, 'pure_nash_equilibria': ne}

def main():
    games = {name: game(fallback) for name, fallback in
             [('pre_merger', (0, 0)), ('post_merger', (55, 0)),
              ('arbitration', (45, 45)), ('lower_recapture', (45, 0))]}
    assert games['pre_merger']['unique_pure_spe'] == ['Low', 'AA']
    assert games['post_merger']['unique_pure_spe'] == ['High', 'RA']
    assert games['arbitration']['unique_pure_spe'] == ['Low', 'AA']
    assert games['lower_recapture']['unique_pure_spe'] == ['Low', 'AA']
    assert all(sum(g['spe_payoff']) == 100 for g in games.values())
    assert sum(games['arbitration']['fallback']) == 90
    base, raised = retail(2), retail(4)
    assert base['matrix'] == [[[42,42],[45,40]],[[40,45],[44,44]]]
    assert raised['matrix'] == [[[42,28],[45,30]],[[40,30],[44,33]]]
    assert base['pure_nash_equilibria'] == [[8,8]]
    assert raised['pure_nash_equilibria'] == [[8,10]]
    mu = F(3,2)
    assert 4 * mu == 6 and 4 * mu * mu == 9
    # A separate Nash-bargaining illustration does not use the tree's fallback 55.
    assert F(1,2) * 100 == 50
    assert 20 + F(1,2) * (100 - 20) == 60
    # Revised time budget: 5 speaker blocks of 165s + 20s handovers.
    assert 5 * 165 + 20 == 845
    result = {'status': 'PASS', 'scope': 'Invented teaching games and arithmetic only; no confidential simulation replicated.',
              'offer_games': games, 'retail_baseline': base, 'retail_higher_rival_cost': raised,
              'double_markup': {'resource_cost': 4, 'elasticity': 3, 'markup_multiplier': 1.5,
                                'wholesale': 6, 'separate_retail': 9, 'integrated_retail': 6},
              'nash_bargaining_separate_example': {'total': 100, 'alpha': 0.5, 'pre_fallback': [0,0],
                                                  'post_fallback': [20,0], 'pre_allocation': [50,50], 'post_allocation': [60,40]},
              'proposed_timing': {'speaker_seconds': 165, 'speaker_count': 5, 'handovers_seconds': 20,
                                  'total_seconds': 845, 'reserve_seconds': 55},
              'limits': ['The discrete game does not imply a continuous fee equals 50.',
                         'The retail matrix excludes Turner profit and the integrated own-cost change.',
                         'Fixed agreement profit is an assumption, not a measured welfare result.']}
    (OUT / 'model-checks.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()

"""Supplementary implementation; not official or transcribed code.
Requires NumPy. Distances rounded to 12 decimal places use
original row order for ties; vote/weight ties use the smallest
label. Only this authored code runs.
"""
import numpy as np

def distance(a, b, p=2):
    if p < 1:
        raise ValueError('p must be at least one')
    v = np.abs(np.asarray(a) - np.asarray(b))
    return np.max(v, axis=-1) if p == np.inf else (
        np.sum(v ** p, axis=-1) ** (1 / p))

def classify(X, y, queries, k, p=2, weighted=False):
    X, y = np.asarray(X), np.asarray(y)
    if not 1 <= k <= len(y):
        raise ValueError('invalid neighbour count')
    predictions, confidence = [], []
    for q in np.atleast_2d(queries):
        ds = distance(X, q, p)
        ids = sorted(range(len(y)),
                     key=lambda i: (round(float(ds[i]), 12), i))[:k]
        dd, yy = ds[ids], y[ids]
        if weighted and np.any(dd <= 1e-12):
            yy = yy[dd <= 1e-12]
            weights = np.ones(len(yy))
        else:
            weights = 1 / dd if weighted else np.ones(k)
        labels = np.unique(yy)
        totals = [float(weights[yy == c].sum()) for c in labels]
        predictions.append(labels[np.argmax(totals)])
        confidence.append(float(weights[yy == 1].sum() / weights.sum()))
    return np.array(predictions), np.array(confidence)

def boundary(t):
    return 1 / 3 + np.sin(3 * np.pi * t) / 4 + t / 4

def probabilities(X, alpha):
    if not 0 <= alpha <= .5:
        raise ValueError('alpha outside question domain')
    return np.where(X[:, 1] < boundary(X[:, 0]) - alpha, 1., alpha)

def sample_labels(X, alpha, uniforms):
    return (np.asarray(uniforms) < probabilities(X, alpha)).astype(int)

def cv_error(X, y, k, seed=0, p=2, weighted=False):
    # Authored implementation: five equally sized validation sets for n=100.
    indices = np.random.default_rng(seed).permutation(len(y))
    folds = np.array_split(indices, 5)
    errors = []
    for val in folds:
        train = np.setdiff1d(np.arange(len(y)), val)
        pred, _ = classify(X[train], y[train], X[val], k, p, weighted)
        errors.append(float(np.mean(pred != y[val])))
    return float(np.mean(errors))

def count_neighbours(n, p, rng):
    X = rng.uniform(0, 1, (n, p))
    return int(np.count_nonzero(np.max(abs(X - .5), axis=1) <= .3))

def average_neighbours(n, p, S, rng):
    counts = [count_neighbours(n, p, rng) for _ in range(S)]
    return float(np.mean(counts)), counts

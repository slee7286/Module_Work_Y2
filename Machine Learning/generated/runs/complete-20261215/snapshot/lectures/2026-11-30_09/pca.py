import numpy as np


def pca_svd(X):
    """PCA via the SVD, in the notation of lecture 9.

    X is an n x d_x data matrix (rows are observations, columns are features).
    The columns are demeaned first, and the SVD of the demeaned matrix is
    X - mean = U Sigma V'.

    Returns
        meanX        : column means (length d_x)
        comps        : principal components v_1, v_2, ... as ROWS (this is V')
        Svals        : singular values Sigma_{1,1} >= Sigma_{2,2} >= ...
        scores       : scores x_i'v_j, i.e. (X - mean) V = U Sigma
        X_recon_full : mean + U Sigma V', which equals X (up to rounding)
    """
    X = np.asarray(X, dtype=float)
    meanX = X.mean(axis=0)
    U, Svals, Vt = np.linalg.svd(X - meanX, full_matrices=False)
    scores = U * Svals
    X_recon_full = meanX + scores @ Vt
    return meanX, Vt, Svals, scores, X_recon_full


def pca_reconstruct(meanX, comps, scores, d_z):
    """Rebuild the data from the first d_z principal components: the column
    means plus the best rank-d_z approximation of the demeaned data."""
    return meanX + scores[:, :d_z] @ comps[:d_z, :]

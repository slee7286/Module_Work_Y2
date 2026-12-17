import numpy as np
import matplotlib.pyplot as plt
from pca import pca_svd

n = 500
mean_true = np.array([1.0, -0.5])
cov = np.array([[8.0, 0.4],
                [0.4, 1.0]])
np.random.seed(0)
X = np.random.multivariate_normal(mean_true, cov, size=n)

# run svd
meanX, comps, Svals, scores, X_recon_full = pca_svd(X)

# principal components
pc1 = comps[0]
pc2 = comps[1]

plt.figure(figsize=(6,6))

# plot the Gaussian cloud using transparency so that it is visible where the data bunches.
plt.scatter(X[:,0], X[:,1], s=10, alpha=0.6, label="Data")

# add the mean
plt.scatter(meanX[0], meanX[1], color="red", marker="x", s=80, label="Mean")

# scale principal components for visibility (the 3 is arbitrary and just makes the plot look nicer).
scale1 = 3*np.sqrt(Svals[0]**2 / (n-1))   # std along PC1
scale2 = 3*np.sqrt(Svals[1]**2 / (n-1))   # std along PC2

# PC1
plt.arrow(meanX[0], meanX[1],
           pc1[0]*scale1, pc1[1]*scale1,
           width=0.02, color="green", label="$v_1$ (PC1)")

# PC2
plt.arrow(meanX[0], meanX[1],
           pc2[0]*scale2, pc2[1]*scale2,
           width=0.02, color="purple", label="$v_2$ (PC2)")

plt.xlabel("$x_1$")
plt.ylabel("$x_2$")
plt.title("PCA on Correlated Gaussian Cloud")
plt.grid(True)
plt.axis("equal")
plt.legend()
plt.savefig("Gaussian.png", dpi=100, bbox_inches="tight")
plt.show()
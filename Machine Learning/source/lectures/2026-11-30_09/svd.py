import numpy as np
import matplotlib.pyplot as plt

# an example matrix
M = np.array([[2, 1],
              [1, 3]])

# compute SVD: A = U Σ V^T
U, S, Vt = np.linalg.svd(M)
Sigma = np.diag(S)

# create indexed points on the unit circle
num_points = 12
theta = np.linspace(0, 2*np.pi, num_points, endpoint=False)
x = np.vstack((np.cos(theta), np.sin(theta)))

# apply SVD step by step
r = Vt @ x         # rotation (input space)
s = Sigma @ r      # stretching
t = U @ s          # rotation (output space)

# function to plot points
def plot_indexed_points(data, title):
    plt.figure()
    plt.scatter(data[0], data[1])

    for i in range(data.shape[1]):
        plt.text(data[0, i] + 0.05,
                 data[1, i] + 0.05,
                 str(i),
                 fontsize=10)

    plt.axhline(0)
    plt.axvline(0)
    plt.gca().set_aspect("equal", adjustable="box")
    plt.title(title)
    plt.show()

# create plots
plot_indexed_points(step0, "Original unit circle (indexed)")
plot_indexed_points(step1, "After applying Vᵀ (rotation)")
plot_indexed_points(step2, "After applying Σ (stretching)")
plot_indexed_points(step3, "After applying U (final rotation)")

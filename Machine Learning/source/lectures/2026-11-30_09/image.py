import numpy as np
import matplotlib.pyplot as plt
from matplotlib.image import imread
from pca import pca_svd, pca_reconstruct

img_path = "queen_bw.png"
img = imread(img_path)

# If it’s RGB(A), convert to grayscale.
if img.ndim == 3:
    # This is a standard luminance conversion for grayscale. I'm not expecting you to remember these numbers. You can always just search for them online.
    img_gray = 0.299*img[:,:,0] + 0.587*img[:,:,1] + 0.114*img[:,:,2]
else:
    img_gray = img  # already 2D

# show the grayscale image
plt.figure(figsize=(6,8))
plt.imshow(img_gray, cmap='gray')
plt.title("Queen's Tower")
plt.axis('off')
plt.show()

# PCA: rows of the image are observations, columns are features (d_x = number of columns).
# pca_svd demeans the columns and computes the SVD of the demeaned image.
meanX, comps, Svals, scores, _ = pca_svd(img_gray)
print("image size (n x d_x):", img_gray.shape)

# plot the reconstruction from the first d_z principal components for a couple of values of d_z.
d_z_values = [1, 5, 20, 50, 100, 200]
plt.figure(figsize=(12, 8))

plt.subplot(2, 4, 1)
plt.imshow(img_gray, cmap='gray', vmin=0, vmax=1)
plt.title("Original")
plt.axis("off")

for i, d_z in enumerate(d_z_values, start=2):
    plt.subplot(2, 4, i)
    recon = pca_reconstruct(meanX, comps, scores, d_z)
    plt.imshow(np.clip(recon, 0, 1), cmap='gray', vmin=0, vmax=1)
    plt.title(f"$d_z$ = {d_z}")
    plt.axis("off")

plt.tight_layout()
plt.savefig("queen_pca.png", dpi=150, bbox_inches="tight")
plt.show()

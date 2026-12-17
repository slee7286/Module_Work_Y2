import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns  # for colorblind palette
palette = sns.color_palette(["#0072B2", "#E69F00"])

D = [2, 5]  # the 2 values for d (dimension)
n = 5       # the number of observations
S = 10000   # the number of draws for the simulation


def Monte_Carlo(d, n, mu):
    draws = np.random.normal(mu, 1, (n, d))
    # compute estimators
    avg   = np.mean(draws, axis=0)
    JS    = max(1 - (d - 2) / (n*sum(avg**2)), 0)*avg
    return avg, JS


n_grid = 100
Mu = np.linspace(-3, 3, n_grid)  # grid of true means
avg_err = [0.0] * len(Mu)
JS_err  = [0.0] * len(Mu)
avg_std = [0.0] * len(Mu)
JS_std  = [0.0] * len(Mu)

for d in D:
    for m in range(n_grid):
        estimates = np.array([Monte_Carlo(d, n, Mu[m]) for _ in range(S)])
        # compute average errors
        avg_err[m] = np.mean(np.sum((estimates[:, 0]-Mu[m])**2, axis=1))
        JS_err[m]  = np.mean(np.sum((estimates[:, 1]-Mu[m])**2, axis=1))
        # compute standard deviations
        avg_std[m] = np.std(estimates[:, 0])
        JS_std[m]  = np.std(estimates[:, 1])

    plt.plot(Mu, avg_err, color = palette[0], label = "Average")
    plt.plot(Mu, JS_err, color = palette[1], label = "Weird Estimator", linestyle='--')
    plt.fill_between(Mu, np.array(avg_err) - 1.96*np.array(avg_std)/np.sqrt(S), np.array(avg_err) + 1.96*np.array(avg_std)/np.sqrt(S), color=palette[0], alpha=0.1)
    plt.fill_between(Mu, np.array(JS_err) -  1.96*np.array(JS_std)/np.sqrt(S), np.array(JS_err) + 1.96*np.array(JS_std)/np.sqrt(S), color=palette[1], alpha=0.1)
    plt.title("Monte Carlo Study of Two Estimators")
    plt.xlabel(r'True Mean $\mu$')
    plt.ylabel("Estimated Mean-Squared Error")
    plt.legend()
    plt.show()

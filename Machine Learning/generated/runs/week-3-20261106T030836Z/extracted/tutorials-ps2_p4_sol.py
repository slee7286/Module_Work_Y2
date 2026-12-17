1: import numpy as np
2: import matplotlib.pyplot as plt
3: import seaborn as sns  # for colorblind palette
4: palette = sns.color_palette(["#0072B2", "#E69F00"])
5: 
6: D = [2, 5]  # the 2 values for d (dimension)
7: n = 5       # the number of observations
8: S = 10000   # the number of draws for the simulation
9: 
10: 
11: def Monte_Carlo(d, n, mu):
12:     draws = np.random.normal(mu, 1, (n, d))
13:     # compute estimators
14:     avg   = np.mean(draws, axis=0)
15:     JS    = max(1 - (d - 2) / (n*sum(avg**2)), 0)*avg
16:     return avg, JS
17: 
18: 
19: n_grid = 100
20: Mu = np.linspace(-3, 3, n_grid)  # grid of true means
21: avg_err = [0.0] * len(Mu)
22: JS_err  = [0.0] * len(Mu)
23: avg_std = [0.0] * len(Mu)
24: JS_std  = [0.0] * len(Mu)
25: 
26: for d in D:
27:     for m in range(n_grid):
28:         estimates = np.array([Monte_Carlo(d, n, Mu[m]) for _ in range(S)])
29:         # compute average errors
30:         avg_err[m] = np.mean(np.sum((estimates[:, 0]-Mu[m])**2, axis=1))
31:         JS_err[m]  = np.mean(np.sum((estimates[:, 1]-Mu[m])**2, axis=1))
32:         # compute standard deviations
33:         avg_std[m] = np.std(estimates[:, 0])
34:         JS_std[m]  = np.std(estimates[:, 1])
35: 
36:     plt.plot(Mu, avg_err, color = palette[0], label = "Average")
37:     plt.plot(Mu, JS_err, color = palette[1], label = "Weird Estimator", linestyle='--')
38:     plt.fill_between(Mu, np.array(avg_err) - 1.96*np.array(avg_std)/np.sqrt(S), np.array(avg_err) + 1.96*np.array(avg_std)/np.sqrt(S), color=palette[0], alpha=0.1)
39:     plt.fill_between(Mu, np.array(JS_err) -  1.96*np.array(JS_std)/np.sqrt(S), np.array(JS_err) + 1.96*np.array(JS_std)/np.sqrt(S), color=palette[1], alpha=0.1)
40:     plt.title("Monte Carlo Study of Two Estimators")
41:     plt.xlabel(r'True Mean $\mu$')
42:     plt.ylabel("Estimated Mean-Squared Error")
43:     plt.legend()
44:     plt.show()

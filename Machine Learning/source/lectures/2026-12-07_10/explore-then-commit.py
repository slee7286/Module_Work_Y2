import numpy as np
import matplotlib.pyplot as plt
from statistics import NormalDist  # NormalDist().cdf(x) is R's pnorm(x)

mu_1 = 1
mu_2 = 0
Delta_2 = mu_1 - mu_2
sigma_1 = 3
sigma_2 = 3

T = 100
S_vec = np.arange(1, 51, 1)  # 1, 2, ..., 50


def probability_choosing_wrong_model(S, mu_1, mu_2, sigma_1, sigma_2):
    return 1 - NormalDist().cdf(np.sqrt(S) * (mu_1 - mu_2) / np.sqrt(sigma_1**2 + sigma_2**2))


# probability_choosing_wrong_model(1, 1, 0, 1, 1)
# (np.random.randn(100000) < np.random.randn(100000) - 1).sum() / 100000

# NormalDist().cdf works on one number at a time, so we loop over S
probability_wrong = np.zeros(50)
for i in range(50):
    probability_wrong[i] = probability_choosing_wrong_model(S_vec[i], mu_1, mu_2, sigma_1, sigma_2)

exploration_regret = Delta_2 * S_vec
exploitation_regret = Delta_2 * (T - 2 * S_vec) * probability_wrong

plt.plot(S_vec, exploration_regret + exploitation_regret, color="black", label="Total Regret")
plt.plot(S_vec, exploitation_regret, color="blue", label="Exploit. Regret")
plt.plot(S_vec, exploration_regret, color="red", label="Explorat. Regret")
plt.xlabel("Number of Exploration Trials S")
plt.ylabel("Regret")
plt.legend(frameon=False)
# plt.title("Exploration/Exploitation Trade-off Explore-Then-Commit")
plt.show()

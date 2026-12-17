# UCB vs ETC: Figure 7.1 in "Bandit Algorithms" (Lattimore and Szepesvari),
# plus the asymptotically optimal UCB from Chapter 8.
# Two arms with normally distributed rewards (standard deviation 1):
# arm 1 has mean 0 and arm 2 has mean -Delta, so arm 1 is the better arm.
import numpy as np
import matplotlib.pyplot as plt
from statistics import NormalDist  # NormalDist().cdf(x) is R's pnorm(x)

T = 1000      # number of periods
runs = 5000   # number of simulated runs per Delta (for UCB)
Delta_vec = np.linspace(0.02, 1, 50)
rng = np.random.default_rng(seed=42)


# --- ETC: exact expected regret, as in explore-then-commit.py ---
def probability_choosing_wrong_model(S, mu_1, mu_2, sigma_1, sigma_2):
    return 1 - NormalDist().cdf(np.sqrt(S) * (mu_1 - mu_2) / np.sqrt(sigma_1**2 + sigma_2**2))


def etc_regret(m, Delta):
    # explore each arm m times, then play the arm with the higher average
    p_wrong = probability_choosing_wrong_model(m, 0, -Delta, 1, 1)
    return Delta * m + Delta * (T - 2 * m) * p_wrong


# --- UCB: simulated expected regret ---
def ucb_regret(Delta, chapter):
    # Each array has one entry per run.
    # Play each arm once.
    pulls_1 = np.ones(runs)
    pulls_2 = np.ones(runs)
    sum_1 = 0 + rng.normal(0, 1, size=runs)
    sum_2 = -Delta + rng.normal(0, 1, size=runs)

    for t in range(3, T + 1):
        if chapter == 7:
            log_term = np.log(T**2)                    # delta = 1/T^2
        else:
            log_term = np.log(1 + t * np.log(t)**2)    # Chapter 8: f(t) = 1 + t log(t)^2

        # upper confidence bounds
        bound_1 = sum_1 / pulls_1 + np.sqrt(2 * log_term / pulls_1)
        bound_2 = sum_2 / pulls_2 + np.sqrt(2 * log_term / pulls_2)

        # play the arm with the higher bound and observe its reward
        play_2 = bound_2 > bound_1
        reward = np.where(play_2, -Delta, 0) + rng.normal(0, 1, size=runs)

        pulls_1 = pulls_1 + np.where(play_2, 0, 1)
        pulls_2 = pulls_2 + np.where(play_2, 1, 0)
        sum_1 = sum_1 + np.where(play_2, 0, reward)
        sum_2 = sum_2 + np.where(play_2, reward, 0)

    # regret = Delta * (number of times the worse arm was played)
    return Delta * pulls_2.mean()


# --- compute the regret for each Delta ---
etc_25 = np.zeros(50)
etc_50 = np.zeros(50)
etc_75 = np.zeros(50)
etc_100 = np.zeros(50)
etc_optimal = np.zeros(50)
ucb = np.zeros(50)
ucb_chapter_8 = np.zeros(50)

for i in range(50):
    Delta = Delta_vec[i]
    etc_25[i] = etc_regret(25, Delta)
    etc_50[i] = etc_regret(50, Delta)
    etc_75[i] = etc_regret(75, Delta)
    etc_100[i] = etc_regret(100, Delta)
    # optimal m: try every m from 1 to T/2 and keep the lowest regret
    etc_optimal[i] = np.min([etc_regret(m, Delta) for m in range(1, T // 2 + 1)])
    ucb[i] = ucb_regret(Delta, chapter=7)
    ucb_chapter_8[i] = ucb_regret(Delta, chapter=8)

# --- plot ---
plt.rcParams["lines.linewidth"] = 2.5   # thicker lines, easier to see on a slide
plt.figure(figsize=(7, 3.9))
plt.plot(Delta_vec, etc_25, color="tab:blue", label="ETC ($m = 25$)")
plt.plot(Delta_vec, etc_50, color="tab:green", label="ETC ($m = 50$)")
plt.plot(Delta_vec, etc_75, color="orange", label="ETC ($m = 75$)")
plt.plot(Delta_vec, etc_100, color="tab:red", label="ETC ($m = 100$)")
plt.plot(Delta_vec, etc_optimal, color="gray", label="ETC (optimal $m$)")
plt.plot(Delta_vec, ucb, color="black", label="UCB ($\\delta = 1/T^2$)")
plt.plot(Delta_vec, ucb_chapter_8, color="purple", label="UCB (asympt. optimal)")
plt.xlabel("$\\Delta$")
plt.ylabel("Expected regret")
plt.legend(loc="center left", bbox_to_anchor=(1, 0.5))
plt.tight_layout()
plt.savefig("ucb_vs_etc.png", dpi=300)   # the figure on the slide
plt.show()

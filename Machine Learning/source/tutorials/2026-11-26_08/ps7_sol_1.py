import time
import matplotlib.pyplot as plt

# Naive recursive Fibonacci (exponential time)
def Fibonacci1(n):
    if n <= 1:
        return n
    return Fibonacci1(n - 1) + Fibonacci1(n - 2)

# Efficient iterative Fibonacci (linear time)
def Fibonacci2(n):
    if n <= 1:
        return n
    a, b = 0, 1   # fixed line
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b

# Verify values
assert Fibonacci1(10) == 55
assert Fibonacci2(10) == 55

# Runtime experiment
ns = list(range(1, 41))
times1 = []
times2 = []

for n in ns:
    start = time.time()
    Fibonacci1(n)
    times1.append(time.time() - start)

    start = time.time()
    Fibonacci2(n)
    times2.append(time.time() - start)

# Plot runtimes
plt.figure()
plt.plot(ns, times1, label="Fibonacci1 (naive recursive)")
plt.plot(ns, times2, label="Fibonacci2 (iterative)")
plt.xlabel("n")
plt.ylabel("Runtime (seconds)")
plt.legend()
plt.title("Runtime Comparison")
plt.grid(True)

# Plot ratio
ratio = [t1 / t2 if t2 > 0 else float('inf') for t1, t2 in zip(times1, times2)]

plt.figure()
plt.plot(ns, ratio)
plt.xlabel("n")
plt.ylabel("Runtime Ratio: Fibonacci1 / Fibonacci2")
plt.title("Runtime Ratio")
plt.grid(True)

plt.show()


"""
==========================
Answers – Problem 1
==========================

4. Which function is faster?

Fibonacci2 (the iterative version) is dramatically faster than Fibonacci1.
Fibonacci1 uses a naive recursive algorithm that recomputes the same Fibonacci
values many times, leading to exponential runtime. Fibonacci2, on the other hand,
computes each Fibonacci number exactly once using simple iteration, giving a
linear-time algorithm.

---

5. Why is Fibonacci2 faster?

Because Fibonacci1 repeatedly expands the recursion tree. To compute F(n),
it recursively computes F(n–1) and F(n–2), but then computing F(n–1) again
recursively computes F(n–2) and F(n–3), and so on. This causes an explosion
in redundant computations.

Fibonacci2 avoids all redundant work by keeping track of the previous two
values and updating them iteratively. This requires constant work per step
and no repeated evaluations.

---

6. How many additions are performed?

• Fibonacci2 (iterative):  
  It performs exactly (n – 1) additions for n ≥ 1.  
  Each loop iteration performs one addition a + b, and the loop runs from 2 to n.

• Fibonacci1 (naive recursive):  
  The number of additions equals the number of internal nodes in the Fibonacci
  recursion tree. This turns out to be F(n+1) – 1 additions, which grows
  exponentially with n. Explicitly, Fibonacci1 performs Θ(φ^n) additions,
  where φ ≈ 1.618 is the golden ratio.

So Fibonacci1 requires exponential work, while Fibonacci2 requires linear work.

---

7. Analogy to backpropagation in neural networks:

Fibonacci1 is like computing gradients using forward expansion with massive
redundant computation—every subproblem (like computing F(k)) gets recomputed
many times. This mirrors trying to compute gradients by repeatedly applying
the chain rule without storing intermediate values.

Fibonacci2 is like backpropagation:  
• It stores intermediate results,  
• Reuses them efficiently,  
• Performs only the minimum number of operations.

Backpropagation is essentially **dynamic programming applied to gradient
computation**, just as Fibonacci2 is dynamic programming applied to the
Fibonacci sequence. Both avoid exponential blow-up by reusing previously
computed quantities instead of recomputing them.

==========================
End of Answers
==========================
"""
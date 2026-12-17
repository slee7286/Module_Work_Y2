"""Build the tutorial fragment and explicit coverage ledger; own study answers."""
from pathlib import Path
import json
import re
HERE=Path(__file__).resolve().parent
PS='source/tutorials/2026-10-08_01/EFDS_ML_Week 0_ps0.pdf'
POLL='source/tutorials/2026-10-08_01/Tutorial 1, numpy cheatsheet, problem sheet 0.pdf'
CHEAT='source/miscellaneous/cheatsheet(1).py'
body=r'''
\subsection{How to use these practice notes}
\begin{itemize}
\item Tutorial 1, 8 October 2026: PS0 is the preparatory refresher, not PS1.
  \begin{itemize}
  \item Try the preserved question first. The original PS0 appendix contains all 22 physical PDF pages; the original tutorial/poll appendix contains all 43 pages, including code screenshots, options and figures. Locators below refer to those physical source pages, not the assembled note's page numbers.
  \item Every answer below is a \textbf{Worked practice answer --- not an official solution}. No official PS0 solution file was supplied. All poll scores are zero: they are response displays, not an answer key.
  \item GenAI is permitted for course practice but not the final exam; PS0 recommends trying the task before comparing answers and checking generated reasoning. @@PS:1@@
  \end{itemize}
\item The companion \texttt{verify\_practice.py} contains our executable implementations and numerical checks. It does not execute the supplied cheatsheet. Random outputs below are one seeded run, not target answers to memorise.
\end{itemize}

\subsection{Python and NumPy: a working mental model}
\begin{itemize}
\item \textbf{Loops and state.} Initialise an accumulator outside a loop; update it once per relevant element; return after the loop unless a match permits early exit. Python indices start at zero and \texttt{range(n)} excludes \texttt{n}. A function's inputs should determine its loop bounds, not a global list. @@PS:3--5, 8, 12--13@@ @@POLL:21@@
  \begin{itemize}
  \item A list is an ordered mutable sequence; a dictionary maps hashable keys to values. Test empty inputs explicitly. Distinguish returning a sentinel (\texttt{None}, \texttt{-1}) from raising an exception.
  \item \texttt{sorted(xs)} returns a new list; an in-place sort mutates \texttt{xs}. Do not accidentally compare timings after one method has already sorted the shared input.
  \end{itemize}
\item \textbf{Array construction and inspection.} \texttt{array}, \texttt{zeros}, \texttt{ones}, \texttt{full}, \texttt{eye}, \texttt{arange} and \texttt{linspace} create arrays. \texttt{arange} excludes its stop; \texttt{linspace} includes both endpoints by default. Inspect \texttt{shape}, \texttt{ndim}, \texttt{size}, \texttt{dtype}, \texttt{itemsize}; \texttt{len} reads the first dimension only. \texttt{astype} converts dtype. \texttt{empty} allocates uninitialised values, not guaranteed zeros. @@CHEAT:4--23, 49--56@@
\item \textbf{Indexing and shape.} \texttt{M[1,2]} selects one entry; \texttt{M[:,1]} selects a one-dimensional column; \texttt{M[:,1:2]} retains a column axis. Slices exclude the endpoint; negative indices count from the end. Boolean masks filter entries; combine comparisons with parenthesised \texttt{\&}, \texttt{|}, \texttt{\~{}} rather than Python scalar \texttt{and/or}. Integer arrays select chosen positions. @@CHEAT:59--77@@
  \begin{itemize}
  \item Reshape preserves element count; one \texttt{-1} infers a dimension. \texttt{(p,)} is a one-dimensional vector, \emph{not} an explicit row matrix. \texttt{v[:,None]} has shape \texttt{(p,1)}; \texttt{v[None,:]} has shape \texttt{(1,p)}. Transposing a one-dimensional array does not turn it into a column.
  \item \texttt{flatten()} returns a copy; \texttt{ravel()} returns a view when possible. Slices and reshapes may share data, so take a copy when independent mutation matters. \texttt{squeeze} removes singleton axes. @@CHEAT:80--91@@
  \end{itemize}
\item \textbf{Joining and reducing.} \texttt{concatenate} joins an existing axis; \texttt{stack} adds an axis. For one-dimensional inputs, \texttt{hstack} joins end-to-end and \texttt{column\_stack} makes columns; \texttt{split}/\texttt{hsplit} separate equal parts when requested. Reducing \texttt{axis=0} collapses rows, leaving a statistic per column; \texttt{axis=1} collapses columns, leaving one per row. \texttt{keepdims=True} retains singleton dimensions for later broadcasting. @@CHEAT:94--105, 125--149@@
\item \textbf{Elementwise versus matrix operations.} \texttt{*}, powers and ufuncs such as \texttt{exp}, \texttt{log}, \texttt{log1p}, \texttt{sqrt}, \texttt{abs}, \texttt{sign}, rounding, floor and ceiling act elementwise. \texttt{@} multiplies matrices. \texttt{dot}, \texttt{inner} and \texttt{matmul} agree on vector inner products, but their higher-dimensional contraction rules differ. @@CHEAT:26--37, 108--121@@
  \begin{itemize}
  \item Broadcasting compares trailing dimensions: each pair must match or have length one. Thus \texttt{(n,)} plus \texttt{(n,1)} gives \texttt{(n,n)}, not \texttt{(n,1)}. Check shapes before trusting a numerical result. @@POLL:6--7, 14@@ @@CHEAT:182--188@@
  \item \texttt{where}, \texttt{clip}, \texttt{nonzero}, \texttt{unique(return\_counts=True)}, \texttt{isnan}, \texttt{isinf} and \texttt{nan\_to\_num} support selection and diagnostics. Replacing missing or infinite data is a modelling decision, not automatic statistical repair. \texttt{sort} returns ordered values; \texttt{argsort} returns their indices. @@CHEAT:152--166@@
  \end{itemize}
\item \textbf{Linear algebra and randomness.} \texttt{solve(A,b)} solves a square nonsingular system; prefer it to explicitly forming an inverse. \texttt{pinv} handles rank-deficient cases; \texttt{lstsq} directly solves least squares. Norm, rank, trace, diagonal, determinant, eigenvalues/eigenvectors and SVD describe different matrix properties. For reproducibility use a local \texttt{default\_rng(seed)} and record the NumPy version and call order; its sequence differs from the legacy global seed interface. @@CHEAT:30--46, 169--180, 190--200@@
\end{itemize}

\subsection{PS0: worked Python practice answers}
\subsubsection{PS0 1.1 --- Compute the average}
\textbf{Worked practice answer --- not an official solution.} Exact question and both bonuses: PS0 original appendix, p.~3. @@PS:3@@
\begin{itemize}
\item Accumulate \(T=\sum_{i=1}^n x_i\), then return \(T/n\). For \([4,5,6,7]\), \(T=22\), \(n=4\), so the mean is \(5.5\).
\item Empty-list bonus: return \texttt{None} before dividing; there is no arithmetic mean of an empty list. Raising \texttt{ValueError} is another defensible contract, but do not silently call the mean zero.
\item Efficiency bonus: loop and \texttt{sum(xs)/len(xs)} both take \(O(n)\) time and \(O(1)\) auxiliary space for a list. The built-in is shorter and normally faster through lower interpreter overhead, not a better asymptotic complexity. The companion's \texttt{compute\_average} uses the requested loop.
\end{itemize}
\begin{verbatim}
def compute_average(xs):
    if not xs:
        return None
    total = 0
    for x in xs:
        total += x
    return total / len(xs)
\end{verbatim}

\subsubsection{PS0 1.2 --- Count above average}
\textbf{Worked practice answer --- not an official solution.} Exact question and three bonuses: PS0 appendix, p.~4. @@PS:4@@
\begin{itemize}
\item Compute the mean once, then increment a counter whenever \(x_i>\bar x\). Only 6 and 7 exceed 5.5, so return 2. Two passes still take \(O(n)\), not \(O(n^2)\).
\item Empty-list bonus: reuse the \texttt{None} check from 1.1 and return zero qualifying elements. This is a count convention, not a claim that the empty list has mean zero.
\item Concise bonus: after checking the mean is defined, \texttt{sum(1 for x in xs if x > avg)} counts matches. This is a generator expression, despite the question's list-comprehension wording; brackets would allocate a list. Both are \(O(n)\); the generator keeps \(O(1)\) auxiliary space. Prefer an explicit loop when learning or debugging the update.
\end{itemize}

\subsubsection{PS0 1.3 --- Linear search}
\textbf{Worked practice answer --- not an official solution.} Exact question, bonuses and complexity aside: PS0 appendix, p.~5. @@PS:5@@
\begin{itemize}
\item Scan indices from zero; on the first equality return the index; return \texttt{-1} after the loop. Searching \([10,22,35,47]\) for 35 returns 2; a missing target and an empty list both return \texttt{-1}. Duplicate targets return the first occurrence.
\item Built-in bonus: \texttt{arr.index(target)} also returns the first match but raises \texttt{ValueError} when absent. Neither contract is inherently more robust: a sentinel is convenient but \texttt{arr[-1]} is a valid last-element access, so always check it. Catch a documented exception when using \texttt{index}.
\item Worst-case time \(O(n)\), best case \(O(1)\); auxiliary space \(O(1)\). The companion includes found, absent, empty and duplicate tests.
\end{itemize}

\subsubsection{PS0 1.4 --- Binary search (optional)}
\textbf{Worked practice answer --- not an official solution.} Exact question and Q1--Q2: PS0 appendix, pp.~6--7. @@PS:6--7@@
\begin{itemize}
\item Maintain the inclusive candidate interval \([\mathrm{low},\mathrm{high}]\). Compare the middle element; move to \(\mathrm{mid}+1\) or \(\mathrm{mid}-1\), thereby discarding the middle too. Stop when low exceeds high. For \([3,5,7,9,11]\), target 7 is initially at midpoint 2.
\item Q1: sortedness justifies discarding a whole half. On \([9,3,7,1]\), the implemented search finds targets 3 and 7 at indices 1 and 2 but misses the present targets 9 and 1 (returns \texttt{-1}). An unsorted search can succeed by accident; it has no correctness guarantee.
\item Q2: after \(k\) eliminations the candidate count is at most roughly \(n/2^k\); hence worst-case \(O(\log n)\) time versus linear search's \(O(n)\). Iterative auxiliary space is \(O(1)\); recursive search using index bounds has \(O(\log n)\) stack space. Recursive list slicing adds copying overhead; that is a different implementation. Sorting first costs time and changes original indices unless tracked.
\end{itemize}
\begin{verbatim}
# Assumes xs is already sorted ascending.
lo, hi = 0, len(xs) - 1
while lo <= hi:
    mid = (lo + hi) // 2
    if xs[mid] == target:
        return mid
    if xs[mid] < target:
        lo = mid + 1
    else:
        hi = mid - 1
return -1
\end{verbatim}

\subsubsection{PS0 1.5 --- Bubble sort}
\textbf{Worked practice answer --- not an official solution.} Exact question and all bonuses: PS0 appendix, p.~8. @@PS:8@@
\begin{itemize}
\item During pass \(i\), compare indices \(j,j+1\) for \(j=0,\ldots,n-2-i\); swap if out of order. The largest remaining value moves to the rightmost unsorted position, which later passes need not revisit.
\item Trace/visualisation bonus: \([5,1,4,2,8]\) becomes \([1,4,2,5,8]\) after pass 1, then \([1,2,4,5,8]\) after pass 2. A third pass makes no swaps and the early-exit variant stops.
\item Early-exit bonus: reset \texttt{changed=False} each pass, set it on a swap, and break after a swap-free pass. Worst/average time is \(O(n^2)\), but a pre-sorted input then takes \(O(n)\). The unoptimised loop still makes \(n(n-1)/2\) comparisons on sorted inputs.
\item Performance bonus: use fresh copies of identical random inputs and time each method; the companion compares bubble, merge and built-in sorting at sizes 100, 500 and 1500. \texttt{sorted} uses a production adaptive sort, generally much faster. In-place bubble sort uses \(O(1)\) auxiliary space; saving every pass for a trace adds \(O(n^2)\) storage, so tracing is optional and off during benchmarks.
\end{itemize}
\begin{verbatim}
for i in range(len(xs)):
    changed = False
    for j in range(len(xs) - 1 - i):
        if xs[j] > xs[j + 1]:
            xs[j], xs[j + 1] = xs[j + 1], xs[j]
            changed = True
    if not changed:
        break
\end{verbatim}

\subsubsection{PS0 1.6 --- Trace merge sort}
\textbf{Worked practice answer --- not an official solution.} Exact tasks (a)--(c), reference code and bonuses: PS0 appendix, pp.~9--10. @@PS:9--10@@
\begin{itemize}
\item (a) Split tree, using floor division at each midpoint:
\[
[5,2,9,1,6]\longrightarrow[5,2]\mid[9,1,6]
\longrightarrow([5]\mid[2])\mid([9]\mid[1,6]),
\qquad[1,6]\longrightarrow[1]\mid[6].
\]
\item (b) Merge operations in recursive return order:
\[
[5]+[2]\to[2,5],\quad [1]+[6]\to[1,6],\quad
[9]+[1,6]\to[1,6,9],\quad
[2,5]+[1,6,9]\to[1,2,5,6,9].
\]
\item (c) A list of length zero or one is the base case. To merge two sorted lists, repeatedly append the smaller front element and advance only its pointer; when one side is exhausted append the other remainder. Induction: singleton outputs are sorted; each merge preserves sortedness and every element, so the final output is a sorted permutation.
\item Complexity bonus: \(T(n)=2T(n/2)+O(n)\) gives \(\Theta(n\log n)\) best and worst time for this version. Peak auxiliary storage is \(O(n)\) for output/slices, plus an \(O(\log n)\) stack; do not confuse total allocations over the whole run with peak live memory.
\item Timing bonus: the executed companion checks increasing sizes against bubble and \texttt{sorted}; it also sorts one million generated values with merge sort and verifies equality with \texttt{sorted}. The optional million-element \emph{bubble} run is deliberately not attempted: its worst case entails 499,999,500,000 comparisons. Small-input timing is evidence, not a formal proof of asymptotic rates.
\item Stability caveat: the supplied reference chooses the right side on ties (strict \texttt{<}), so it is not a stable merge for labelled equal keys. Choosing the left side on equality preserves original tie order; our companion does this.
\end{itemize}
@@BENCHMARKS@@

\subsubsection{PS0 1.7 --- Descending merge sort}
\textbf{Worked practice answer --- not an official solution.} Exact question: PS0 appendix, p.~11. @@PS:11@@
\begin{itemize}
\item Make both recursive halves descending and choose the \emph{larger} front element in the merge. Replace the comparison by \texttt{left[i] >= right[j]} to prefer the left side on ties. For the preceding example the result is \([9,6,5,2,1]\).
\item Changing only the outermost merge while leaving recursively sorted halves ascending is wrong: the merger assumes its inputs already have the desired ordering. The companion passes \texttt{descending=True} into every recursive call. Complexity is unchanged.
\end{itemize}

\subsubsection{PS0 1.8 --- Maximum and argmax}
\textbf{Worked practice answer --- not an official solution.} Exact question and three bonuses: PS0 appendix, p.~12. @@PS:12@@
\begin{itemize}
\item Start with the first element and compare every later element to the current maximum; update only when strictly greater. For \([4,7,2,9,1]\), successive records are 4, 7, 9, so return 9.
\item Empty-input bonus: our \texttt{my\_max} raises \texttt{ValueError}, matching the undefined maximum; returning \texttt{None} would require a different documented contract.
\item Index bonus: keep the index of the record rather than its value. Return index 3 here; using strict comparison returns the first occurrence of a tied maximum. Iterate over indices rather than \texttt{arr[1:]} to avoid a copied slice.
\item Divide-and-conquer bonus: recursively find each half's maximum, then compare the two. A singleton is the base case; with index bounds \(T(n)=2T(n/2)+1=O(n)\), using \(O(\log n)\) stack space versus \(O(1)\) for the loop. Exactly \(n-1\) comparisons suffice for nonempty input. Companion functions cover both methods.
\end{itemize}

\subsubsection{PS0 1.9 --- Frequency counter}
\textbf{Worked practice answer --- not an official solution.} Exact question and both bonuses: PS0 appendix, p.~13. @@PS:13@@
\begin{itemize}
\item For each value \texttt{x}, assign \texttt{counts[x] = counts.get(x,0) + 1}. The example returns \texttt{\{'cat':2,'dog':1,'bird':1\}}. Empty input returns \texttt{\{\}}. Keys must be hashable (a nested list is not).
\item Descending-frequency bonus: \texttt{sorted(counts, key=counts.get, reverse=True)} returns elements, here \texttt{['cat','dog','bird']}. Sorting is stable, so tied counts retain dictionary insertion order; state another tie rule if required. \texttt{sorted(counts.items(), ...)} instead returns value--count pairs.
\item Expected counting time is \(O(n)\) with dictionary operations, storage \(O(k)\) for \(k\) distinct values; ranking costs \(O(k\log k)\).
\end{itemize}

\subsection{PS0: worked probability and statistics answers}
\subsubsection{PS0 2.1 --- Coin flips}
\textbf{Worked practice answer --- not an official solution.} Exact task, discussion and repeated-simulation bonus: PS0 appendix, p.~14. @@PS:14@@
\begin{itemize}
\item Generate 0/1 outcomes and average them: the sample mean is the heads fraction. Our seeded run gives \(509/1000=0.509\) and \(57/100=0.57\). Different random APIs/call orders yield different valid counts.
\item For independent Bernoulli\((p)\) trials, \(E\hat p=p\), \(\operatorname{Var}(\hat p)=p(1-p)/n\). For a fair coin the standard errors are 0.01581 and 0.05. A larger sample is typically closer to one half, not guaranteed closer in every pair of runs.
\item Bonus: across 5000 repeated samples the observed standard deviations were 0.01591 and 0.05047. This tests stability across repetitions, rather than mistaking one run for a law of probability.
\end{itemize}
\begin{verbatim}
rng = np.random.default_rng(42)
flips = rng.choice([0, 1], size=1000)
heads_fraction = flips.mean()
\end{verbatim}

\subsubsection{PS0 2.2 --- Empirical pass probability}
\textbf{Worked practice answer --- not an official solution.} Exact task and all discussion/bonuses: PS0 appendix, p.~15. @@PS:15@@
\begin{itemize}
\item Four of the six outcomes are passes: \(\hat P(\mathrm{pass})=4/6=2/3\). Changing the observations changes the estimated proportion; all-pass data give 1 and all-fail data give 0. These finite-sample estimates do not prove the population probability is exactly 1 or 0.
\item Assumptions bonus: the empirical fraction itself is just a description and does not require independence. To use it as a reliable estimate for future students, ask whether observations represent the target population and are drawn under comparable conditions. IID sampling supports the usual consistency and binomial uncertainty formula; dependence can reduce effective sample size. Empty data give an undefined proportion, not zero.
\end{itemize}

\subsubsection{PS0 2.3 --- Dice and relative frequencies}
\textbf{Worked practice answer --- not an official solution.} Exact task and all bonuses: PS0 appendix, p.~16. @@PS:16@@
\begin{itemize}
\item Draw integers in \([1,7)\) and use \texttt{bincount(rolls-1,minlength=6)}. The executed 5000-roll counts for faces 1--6 were \([819,815,866,850,778,872]\); they sum to 5000 and fluctuate around \(5000/6=833.33\).
\item Relative-frequency/line bonuses: divide counts by \(n\); the resulting values are \([0.1638,0.1630,0.1732,0.1700,0.1556,0.1744]\). A count chart uses a horizontal reference \(n/6\); a relative-frequency chart uses \(1/6\), or \(100/6\) when the vertical axis is percent. Label horizontal axis ``die face'' and vertical axis ``count'' or ``relative frequency''.
\item Repeat bonus: at 100 rolls counts were \([11,23,16,24,15,11]\); at 10,000 rolls \([1682,1692,1642,1655,1703,1626]\). Relative-frequency root-mean-square errors from uniformity were 0.05185, 0.00655 and 0.00277 for \(n=100,5000,10000\). A single face's standard error is \(\sqrt{(1/6)(5/6)/n}\); absolute count fluctuations can grow with \(n\) even as relative errors shrink.
\item Plotting is specified here, but numerical counts and their uniformity diagnostics, not newly generated charts, were executed. The original question is retained unchanged.
\end{itemize}

\subsubsection{PS0 2.4 --- Mean, variance and standard deviation}
\textbf{Worked practice answer --- not an official solution.} Exact manual/NumPy tasks and bonuses: PS0 appendix, p.~17. @@PS:17@@
\[
\sum x_i=42,\quad n=7,\quad\bar x=6,\qquad
(x_i-\bar x)^2=[4,1,0,9,9,1,4],\quad \sum(x_i-\bar x)^2=28.
\]
\begin{itemize}
\item Population/descriptive variance \(v=28/7=4\); standard deviation \(\sqrt v=2\). These match \texttt{np.mean}, \texttt{np.var} and \texttt{np.std} with their default \texttt{ddof=0}.
\item Bonus: \texttt{ddof=1} divides by \(7-1\), giving \(s^2=28/6=14/3\approx4.66667\) and \(s\approx2.16025\). For IID samples with finite variance, the divisor \(n-1\) corrects the variance estimator's downward bias from estimating the mean. Its square root is not generally an unbiased estimator of the population standard deviation. Treating all observed values as the population versus estimating a larger population are different goals.
\end{itemize}

\subsubsection{PS0 2.5 --- Correlation}
\textbf{Worked practice answer --- not an official solution.} Exact tasks, discussion and both bonuses: PS0 appendix, p.~18. @@PS:18@@
\[
r=\frac{\sum_i(x_i-\bar x)(y_i-\bar y)}
 {\sqrt{\sum_i(x_i-\bar x)^2\sum_i(y_i-\bar y)^2}}.
\]
\begin{itemize}
\item For \(x=0,\ldots,9\) and \(y=x+\epsilon\), a scatter plot (horizontal \(x\), vertical \(y\), title ``signal plus Gaussian noise'') should show an upward, approximately linear cloud. \texttt{np.corrcoef(x,y)} returns the \(2\times2\) correlation matrix; entry \texttt{[0,1]} is the cross-correlation, not the whole array. Our seeded example gives \(r\approx0.97238\).
\item \(r=0\) means no linear sample association, not necessarily independence; \(r=-1\) means a perfect decreasing affine relation for nonconstant variables. Zero variance makes correlation undefined. Correlation is not evidence of causation.
\item Noise bonus: keeping the same underlying noise draw and changing its scale from 0 to 1 to 5 gives correlations approximately 1, 0.97238 and 0.77746. Larger independent noise generally weakens the signal relative to noise, but individual sample correlations need not decrease monotonically for every realisation.
\item Independent-noise bonus: replacing \(y\) by an independent Gaussian draw gives \(r\approx0.04191\) in this run; a sample of ten need not have exactly zero correlation. Plot instructions are explained, numerical correlations were executed without a plotting dependency.
\end{itemize}

\subsubsection{PS0 2.6 --- Normal distribution}
\textbf{Worked practice answer --- not an official solution.} Exact tasks and both bonuses: PS0 appendix, p.~19. @@PS:19@@
\begin{itemize}
\item In the stated variance parameterisation \(X\sim N(5,4)\), \(\mu=5\), \(\sigma^2=4\), \(\sigma=2\). Standardise: \(Z=(X-5)/2\sim N(0,1)\).
\end{itemize}
\begin{align*}
P(3\le X\le7)&=P(-1\le Z\le1)=\Phi(1)-\Phi(-1)\\
 &=0.6826894921,\\
P(X>7)&=1-\Phi(1)=0.1586552539.
\end{align*}
\begin{itemize}
\item The interval is exactly one standard deviation either side of the mean, so the last bonus has the same 68.27\% answer. Continuous distributions assign zero probability to endpoints. The supplied SciPy expression is a CDF calculation, not a Monte Carlo estimate; our verifier independently obtains the same values with \texttt{math.erf}/\texttt{erfc}, avoiding an unnecessary SciPy dependency.
\end{itemize}

\subsubsection{PS0 2.7 --- Event independence}
\textbf{Worked practice answer --- not an official solution.} Exact question and bonuses: PS0 appendix, p.~20. @@PS:20@@
\begin{itemize}
\item \(P(A)P(B)=0.3\times0.5=0.15=P(A\cap B)\), so these events are independent. Equivalently \(P(A\mid B)=0.15/0.5=0.3=P(A)\).
\item Bonus: dependence means information about one event changes the other's probability (when conditioning is defined). Example: let \(A\) be ``a fair die shows 6'' and \(B\) ``it shows an even number''. Then \(P(A\mid B)=1/3\ne1/6\). Unlike disjoint non-null events, independent events can occur together.
\end{itemize}

\subsubsection{PS0 2.8 --- Diagnostic testing and the base rate}
\textbf{Worked practice answer --- not an official solution.} Exact question and bonuses: PS0 appendix, p.~21. @@PS:21@@
\begin{itemize}
\item Let \(D\) denote disease and \(+\) a positive result. The explicit sensitivity and specificity, not the informal word ``accurate'', determine the conditionals. \(P(D)=0.001\), \(P(+\mid D)=0.99\), \(P(+\mid D^c)=0.01\).
\end{itemize}
\begin{align*}
P(D\cap +)&=0.99(0.001)=0.00099,\\
P(+)&=0.99(0.001)+0.01(0.999)=0.01098,\\
P(D\mid+)&=\frac{0.00099}{0.01098}=\frac{11}{122}
 \approx0.0901639344=9.0164\%.
\end{align*}
\begin{itemize}
\item Count interpretation/bonuses: among 100,000 people, expect 100 with disease and 99,900 without. Expect 99 true positives and 999 false positives, hence only \(99/(99+999)\) of positives are genuine. These are expected counts, not exact guarantees in a random sample.
\item Most people begin without the disease, so even a small false-positive rate produces many false alarms. Sensitivity \(P(+\mid D)\) is not the reversed conditional \(P(D\mid+)\); prevalence must enter the calculation. Do not use this pedagogical calculation as individual medical advice.
\end{itemize}

\subsubsection{PS0 2.9 --- A joint distribution}
\textbf{Worked practice answer --- not an official solution.} Exact table, tasks 1--5 and discussion bonuses: PS0 appendix, p.~22. @@PS:22@@
\begin{itemize}
\item All four entries are nonnegative and \(0.1+0.2+0.3+0.4=1\), so the table is a valid joint distribution. Marginals: \(P(X=1)=0.3+0.4=0.7\), \(P(Y=1)=0.2+0.4=0.6\).
\item \(P(X=1\mid Y=1)=0.4/0.6=2/3\). Independence would require \(P(X=1,Y=1)=0.7(0.6)=0.42\), but the actual entry is 0.4. One counterexample suffices to establish dependence.
\item Sampling bonus: sample a categorical index \(k\in\{0,1,2,3\}\) with probabilities \([0.1,0.2,0.3,0.4]\), then decode \(X=k\mathbin{//}2\), \(Y=k\bmod2\). The 1000-sample frequencies in table order were \([0.114,0.192,0.292,0.402]\), close but not equal to the specified probabilities. Sampling X and Y independently from their marginals would incorrectly replace the joint distribution.
\item Tree bonus: first branch on \(X=0\) with probability 0.3 or \(X=1\) with 0.7. Given \(X=0\), branch to \(Y=0,1\) with \(1/3,2/3\); given \(X=1\), use \(3/7,4/7\). Multiplying along the four paths recovers 0.1, 0.2, 0.3, 0.4.
\end{itemize}

\subsection{Tutorial application: OLS, loss and covariance}
\begin{itemize}
\item \textbf{OLS shapes and derivation.} Let \(X\in\mathbb R^{n\times p}\), \(\beta\in\mathbb R^p\), and \(y=X\beta+\epsilon\in\mathbb R^n\). In the supplied example \(n=2000,p=5\), and \(\beta=(0,1,2,3,4)^\top\); there is no intercept column unless one is explicitly added. @@CHEAT:39--46@@ @@POLL:1--15@@
  \begin{itemize}
  \item Minimise \(\|y-Xb\|_2^2\). Differentiating gives \(-2X^\top(y-Xb)=0\), hence \((X^\top X)\hat\beta=X^\top y\). If X has full column rank, the unique solution is \((X^\top X)^{-1}X^\top y\).
  \item Dimensions: \(X^\top:(p,n)\), \(X^\top X:(p,p)\), \(X^\top y:(p,)\). \texttt{solve} computes a linear-system solution, not an exact interpolation \(X\hat\beta=y\). The fitted residual is orthogonal to each column of X.
  \item In numerical work prefer direct \texttt{lstsq(X,y,rcond=None)} for stability: forming the normal equations squares the two-norm condition number. Singular designs do not have the unique inverse-form answer. Our run has rank 5 and \(\hat\beta\approx(0.01956,1.03668,2.00078,2.97508,4.02303)^\top\), not exactly the generating coefficients because of noise.
  \end{itemize}
\item \textbf{Empirical versus expected loss.} For squared loss, @@POLL:21--26@@
\[
\widehat R_n(f)=\frac1n\sum_{i=1}^n(f(x_i)-y_i)^2,
\qquad R(f)=E_{(X,Y)\sim P}[(f(X)-Y)^2].
\]
  \begin{itemize}
  \item Empirical loss averages observed examples; when these are the training examples, it is training loss. Expected loss evaluates a fresh draw from the deployment distribution. An empirical average can also be computed on held-out data: ``empirical'' does not intrinsically mean ``training''.
  \item For a fixed f under IID sampling the empirical average is an unbiased estimate of risk (when integrable). After choosing f to fit the same sample, its training error is typically optimistic; memorising noise can lower training error without improving fresh-data performance. There is no universal inequality ordering training and expected loss for every sample/model.
  \item Expected loss is the target generalisation metric under the specified distribution and loss; independent validation/test loss estimates it. The source's ``proxy'' wording should not reverse this relationship: the finite-sample estimate is the proxy for population risk. Distribution shift changes which population is relevant.
  \end{itemize}
\item \textbf{Multivariate Gaussian geometry.} The tutorial uses \(\mu=(0,0)^\top\) and @@POLL:27--33@@
\[
\Sigma_1=\begin{pmatrix}2&0\\0&1\end{pmatrix},\qquad
\Sigma_2=\begin{pmatrix}2&0.9\\0.9&1\end{pmatrix}.
\]
  \begin{itemize}
  \item A covariance matrix is symmetric positive semidefinite; its diagonal entries are variances, off-diagonals covariances. For any unit direction u, \(\operatorname{Var}(u^\top Z)=u^\top\Sigma u\). An eigenvector direction has variance equal to its eigenvalue, so ellipse semiaxis lengths scale as square roots of eigenvalues.
  \item \(\Sigma_1\) has eigenvalues 2 along x and 1 along y: an axis-aligned ellipse, wider horizontally. Zero covariance implies independent coordinates here because the joint distribution is Gaussian, not for arbitrary distributions.
  \item \(\det\Sigma_2=2-0.9^2=1.19>0\); its characteristic equation is \(\lambda^2-3\lambda+1.19=0\). Thus eigenvalues are \((3\pm\sqrt{4.24})/2\approx2.52956,0.47044\), both positive. Its positive covariance tilts the major axis toward the positive diagonal.
  \item Important correction: covariance 0.9 is \emph{not} correlation 0.9. The correlation is \(0.9/\sqrt{2\cdot1}\approx0.63640\). A verbal label such as ``strong'' is context-dependent; the verified conclusion is positive association of this size.
  \item Each row of a \texttt{size=1000} draw is a two-dimensional observation: shape \texttt{(1000,2)}. Estimate covariance with \texttt{np.cov(samples,rowvar=False)}. Our sample gives approximately \(\left(\begin{smallmatrix}1.92417&0.87547\\0.87547&1.02629\end{smallmatrix}\right)\), not exactly \(\Sigma_2\).
  \end{itemize}
\end{itemize}

\subsection{All 43 tutorial/poll items: numbered worked answers}
\noindent Every item below is a \textbf{Worked practice answer --- not an official solution}. Exact questions, code screenshots, answer options and scatter plots are in the tutorial/poll original appendix on the matching physical page. Option numbers count left-to-right in the original; the explanation takes precedence where a question is defective. Zero scores are never treated as correctness labels.
@@POLLANS@@

\subsection{Source discrepancies and verified corrections}
\begin{itemize}
\item \textbf{Poll 9 has multiple correct assertions.} For \(X:(2000,5)\), \(\beta:(5,)\), both \texttt{dot} and \texttt{inner} compute \(\sum_jX_{ij}\beta_j\). Both match \texttt{matmul} and have shape \texttt{(2000,)}. Options 1 and 3 are true in the stated setting; the word ``always'' must stay restricted to these dimensions. This is not an official key. @@POLL:9@@
\item \textbf{Poll 13 has no correct offered formula.} Render inspection confirms that the first two expressions use \(XX^\top\), not \(X^\top X\); the latter options invert rectangular X or \(X^\top\). Since \(\operatorname{rank}(XX^\top)\le5<2000\), \(XX^\top\) is singular here regardless of the question's invertibility proviso. Even a hypothetical \(2000\times2000\) inverse followed by \(X^\top:(5,2000)\) has incompatible dimensions. The correct \emph{comparison}, not a replacement option, is \(\hat\beta=(X^\top X)^{-1}X^\top y\) when X has full column rank. @@POLL:13@@
\item \textbf{Poll 16 conflates a comparison with a pass.} At \(j=0\), the first swap gives \([1,4,3,2]\). The complete first pass gives \([1,3,2,4]\), which is not the displayed final alternative \([2,3,1,4]\). Both interpretations are retained. @@POLL:16@@
\item \textbf{Poll 21 is not a single universal error case.} The shown function loops over a global \texttt{data}, indexes \texttt{predictions} and \texttt{targets}, but divides by \texttt{len(targets)}. Too-short inputs can raise \texttt{IndexError}; longer targets silently omit observations and misnormalise. An empty denominator with a nonempty loop can raise \texttt{ZeroDivisionError}; an empty loop can return zero without performing a division. Validate equal, nonzero input lengths and iterate over the function's arguments. @@POLL:21@@
\item \textbf{Covariance is not correlation.} The option describing 0.9 as ``strong positive correlation'' is qualitatively the closest in poll 30, but 0.9 is the covariance and the actual correlation is 0.63640, derived above. No numeric correlation of 0.9 is asserted. @@POLL:30@@
\item \textbf{Cheatsheet comments.} \texttt{np.eye(5)} creates a \(5\times5\), not a \(2\times2\), identity (line 21). A \texttt{(3,)} array is one-dimensional, not a row matrix (line 88's ``turn a row into a column'' is informal). \texttt{np.empty} is uninitialised, not an all-zero array (line 23). \texttt{inv(A) * A} is elementwise and generally does not give identity, unlike matrix multiplication. These corrections are independently checked or follow directly from operation definitions. @@CHEAT:21--23, 34--36, 87--89@@
\end{itemize}

\subsection{What was checked; what remains a source gap}
\begin{itemize}
\item The executable companion tests the stated examples, empty/absent/tie cases, all 364 lists of lengths 0--5 over \(\{-1,0,1\}\) for sorting (and nonempty maximum cases), 5000 repetitions for each coin sample size, three dice sample sizes, exact moment/probability formulas, NumPy shapes, OLS against direct least squares, and covariance eigenvalues. Concrete numerical outputs and test outcomes are in \texttt{verification-results.json}.
\item The optional plotting tasks are answered by plot specifications and executed numerical diagnostics; no new Matplotlib figures were rendered. Original figures remain in the preserved appendices. Million-element merge sort was executed; million-element bubble sort was not, for the stated resource reason. Runtime measurements depend on the host and are not reproducibility assertions about elapsed seconds.
\item No uploaded official PS0 answer set or nonzero poll key was available. Defective/ambiguous polls 9, 13, 16 and 21 require course clarification if a single-choice mark is required; their mathematical alternatives above are not silently substituted into the preserved source.
\end{itemize}
'''
polls=[
('Shape of X','Option 2: \\(X:(2000,5)\\), with 2000 observation rows and 5 feature columns; \\texttt{size=(n,p)} fixes that order.'),
('Ones column a','Option 3: \\texttt{np.ones((n,1))} gives a \\(2000\\times1\\) column, not a one-dimensional vector.'),
('Intercept column','Option 2: \\texttt{np.ones((n,1))}. Concatenate with X along axis 1, giving \\texttt{(2000,6)} if the original five columns are retained.'),
('Coefficient shapes','Option 2: beta has shape \\texttt{(5,)} and beta\\_col has shape \\texttt{(5,1)}. Reshaping does not add a sixth value.'),
('Meaning of reshape','Option 3: same five coefficients, rearranged into a column; no values are recalculated or observations created.'),
('Flattened noise','Option 3: \\(X\\beta\\), flattened error and y each have shape \\texttt{(2000,)}.'),
('Without flatten','Option 4: error is \\texttt{(2000,1)}, while \\(X\\beta\\) is \\texttt{(2000,)}. Broadcasting makes y \\texttt{(2000,2000)}; entry \\(y_{ij}=\\epsilon_i+(X\\beta)_j\\). This is a bug, not 2000 intended targets.'),
('Three vector products','Option 2: all three give \\(1(4)+2(5)+3(6)=32\\). Elementwise multiplication would instead give \\([4,10,18]\\). The poll uses \\texttt{arange(1,4)} and \\texttt{arange(4,7)}; the supplied cheatsheet has a different vector example.'),
('Matrix--vector products','Options 1 and 3 are both correct for the stated shapes: dot equals inner, and dot/matmul give shape \\texttt{(2000,)}. No automatic transpose occurs. The lowercase x in one distractor is also not the specified X. See the discrepancy derivation.'),
('Normal-equation shapes','Option 1: \\(X^\\top:(5,2000)\\), \\(A=X^\\top X:(5,5)\\), \\(b=X^\\top y:(5,)\\). Contract matching inner dimensions.'),
('Reversing the product','Option 2: \\(XX^\\top:(2000,2000)\\), not \\(X^\\top X:(5,5)\\). Matrix multiplication is not commutative.'),
('What solve solves','Option 2 states the actual system \\((X^\\top X)\\hat\\beta=X^\\top y\\). Option 4 is an equivalent algebraic solution formula only when invertible; it is not a description of forming an inverse inside \\texttt{solve}. With noise, generally \\(X\\hat\\beta\\ne y\\).'),
('Proposed OLS inverse','No offered expression is correct for the supplied rectangular design. Both first expressions use \\(XX^\\top\\); the other two invert a rectangular matrix. The corrected comparison is \\texttt{inv(X.T @ X) @ X.T @ y}, conditional on full column rank, not a replacement official option.'),
('Consistent columns','Option 2: \\(X\\beta:(2000,1)\\), error \\texttt{(2000,1)}, and y \\texttt{(2000,1)} because this screenshot explicitly reshapes beta to \\texttt{(p,1)}. No unwanted broadcast occurs.'),
('Overall OLS interpretation','Option 2: simulate a linear model with known coefficients plus noise, then estimate its coefficients with OLS. The coefficients here are a fixed sequence, not a random clustering assignment.'),
('First comparison or full pass?','At \\(j=0\\), swap 4 and 1: \\([1,4,3,2]\\), matching option 2. Continuing that pass gives \\([1,3,4,2]\\), then \\([1,3,2,4]\\). The wording conflates a comparison with a pass and none of the displayed lists is the completed pass; keep both interpretations.'),
('Already sorted bubble input','Option 3 for the displayed unoptimised algorithm: no swaps, but both loops still run. Immediate termination would require an added swap-free-pass check.'),
('Why skip the last element?','Each first pass pushes the maximum to the last position; after i passes the last i positions are already final. The invariant justifies shrinking the next inner loop.'),
('Bubble comparisons','Option 4: \\((n-1)+(n-2)+\\cdots+1=n(n-1)/2\\), hence \\(\\Theta(n^2)\\) comparisons for the shown unoptimised version.'),
('Wrong loop bound','Using the constant \\texttt{range(n-2)} never compares the last pair, so it need not sort: \\([2,1]\\) receives no comparisons and stays unsorted. For n at least 2 the loop performs \\(n(n-2)\\) comparisons and is still \\(\\Theta(n^2)\\) for growing n; unchanged complexity does not imply correctness.'),
('Mismatched loss lengths','No single option covers all mismatches. Targets shorter than the global data loop may cause \\texttt{IndexError}; longer targets silently omit entries and divide by the wrong length. Both options 1 and 3 describe possible outcomes. Validate predictions/targets and remove the global data dependency. For the equal-length example, squared errors are \\([100,400,100]\\), MSE 200.'),
('Empirical versus expected','Option 2 in this training context: observed-data mean loss versus an expectation over the true data-generating distribution. See the risk formulas; expected risk is not exactly known from a finite sample without assumptions.'),
('Why target expected loss?','Option 2: memorisation can reduce training loss while expected loss measures new-data performance. Neither universal closed forms nor nondifferentiability justify the distinction.'),
('Typical overfitting','Option 2: low training empirical loss but substantially higher population risk. This is a typical pattern, not an algebraic identity for every realised dataset.'),
('Generalisation proxy wording','Option 2 is the closest: target population patterns rather than sample noise. Its final word is truncated in the source, so no missing wording is invented. Strictly, population risk defines the objective; independent test loss is a finite-sample proxy for it.'),
('Unseen-data explanation','Minimise \\(E_{(X,Y)\\sim P}\\ell(f(X),Y)\\) to improve performance on fresh observations from P, rather than just the fitted sample. Use separate validation for model choice and independent test data for evaluation; population shift limits the interpretation.'),
('Multivariate-normal sample','Option 2, despite duplicated mathematical text in the rendered option: a \\(1000\\times2\\) array, each row an independent \\(N(\\mu,\\Sigma_1)\\) draw. Coordinates within a row need not generally be independent; here the diagonal Gaussian covariance does make them independent.'),
('Eigenvalues of sigma1','Option 1: 1 and 2 (order is immaterial). \\texttt{eigh} returns them in ascending order with the corresponding eigenvectors in columns.'),
('Meaning of eigenvalue 2','Option 2: variance 2 along the corresponding eigenvector, not mean 2 or correlation 2. The directional standard deviation is \\(\\sqrt2\\).'),
('Off-diagonal 0.9','Option 2 is the closest qualitative choice: positive dependence. Precisely, the covariance is 0.9 and the correlation is \\(0.9/\\sqrt2\\approx0.63640\\), not 0.9. ``Strong'' has no universal numerical threshold.'),
('Scatter-plot contrast','Option 2: first cloud axis-aligned, second tilted upward by positive covariance. The preserved plots use equal aspect ratios, which makes the spread comparison meaningful.'),
('Why wider horizontally?','Option 2: \\(\\operatorname{Var}(X_1)=2>1=\\operatorname{Var}(X_2)\\). Zero covariance explains axis alignment, not which direction is wider; different means would shift rather than widen the cloud.'),
('Empirical covariance','Option 2: diagonal entries fluctuate around 2 and 1 and the off-diagonal around 0.9. Use \\texttt{rowvar=False} for sample rows; a finite sample is not required to reproduce the exact matrix.'),
('Which conditional?','Option 2: \\(P(D\\mid+)\\), disease given a positive test. Sensitivity is the reverse conditional.'),
('Specificity','Option 3: \\(P(-\\mid D^c)=0.99\\). Its complement is the false-positive rate \\(P(+\\mid D^c)=0.01\\), not the probability of disease after a positive result.'),
('Who generates false positives?','Option 3: people without disease who test positive. A diseased person testing positive is a true positive.'),
('What prevalence says','Option 3: the prior probability of disease before seeing the result, \\(P(D)=0.001\\); it does not determine sensitivity or specificity.'),
('Diseased among 100000','Option 2: expect \\(100000(0.001)=100\\) people with disease, leaving 99,900 without. Counts are expectations under the stated prevalence.'),
('False-positive count','Option 2: expect \\(99900(1-0.99)=999\\) false positives.'),
('Compare true/false positives','Option 2: expect 99 true positives and 999 false positives, so positive predictive probability is \\(99/1098\\approx9.0164\\%\\), not 99\\%.'),
('Why much lower than 99 percent?','Option 3 is the intended comparative explanation: rarity creates many more disease-free people. A nonzero false-positive rate is also essential; at perfect specificity the base-rate effect would not generate false positives.'),
('Two prevalences','Option 2: with the same nondegenerate test, the rarer disease has lower positive predictive probability. At prevalence 0.001 it is 0.09016; at prevalence 0.1, \\(0.099/(0.099+0.009)=0.91667\\). Sensitivity and specificity remain unchanged.'),
('Increasing prevalence','Option 3: positive predictive probability increases for fixed positive sensitivity s and false-positive rate q. With \\(g(\\pi)=s\\pi/[s\\pi+q(1-\\pi)]\\), \\(g^{\\prime}(\\pi)=sq/[q+(s-q)\\pi]^2>0\\) when \\(s,q>0\\). Perfect specificity is a boundary case where defined PPV is already 1.')
]
answers=[]
for i,(title,text) in enumerate(polls,1):
    answers.append('\\subsubsection{Poll '+str(i)+' --- '+title+'}\n'+text+' @@POLL:'+str(i)+'@@\n')
body=body.replace('@@POLLANS@@','\n'.join(answers))
executed=json.loads((HERE/'verification-results.json').read_text())
rows=[r'\begin{center}\begin{tabular}{rrrr}\toprule',r'$n$ & Bubble (ms) & Merge (ms) & Built-in (ms) \\\midrule']
for row in executed['benchmarks_seconds']:
    rows.append(f"{row['n']} & {1000*row['bubble']:.4f} & {1000*row['merge']:.4f} & {1000*row['sorted']:.4f} "+r'\\')
rows.append(r'\bottomrule\end{tabular}\end{center}')
rows.append('Observed results from the executed practice run (not course-provided answers): bubble time grows more steeply than merge time as n increases, consistent with quadratic versus n-log-n work. Built-in sorting is fastest at these tested sizes. Million-element merge time was '+f"{executed['million_merge_seconds']:.3f}"+' seconds; see the JSON for exact host-dependent timings. @@PS:8--10@@')
body=body.replace('@@BENCHMARKS@@','\n'.join(rows))
# Correct plain-string derivative notation to valid math.
body=body.replace(r'g\prime(\pi)',r'g^{\prime}(\pi)')
def replace_cite(m):
    kind,loc=m.group(1),m.group(2)
    path={'PS':PS,'POLL':POLL,'CHEAT':CHEAT}[kind]
    locator=('lines '+loc) if kind=='CHEAT' else ('physical PDF pp. '+loc)
    return '\\sourcecite{\\detokenize{'+path+'}}{'+locator+'}'
body=re.sub(r'@@(PS|POLL|CHEAT):([^@]+)@@',replace_cite,body)
assert '@@' not in body
(HERE/'body.tex').write_text(body.strip()+'\n')
pspages={'1.1':[3],'1.2':[4],'1.3':[5],'1.4':[6,7],'1.5':[8],'1.6':[9,10],'1.7':[11],'1.8':[12],'1.9':[13],**{f'2.{i}':[13+i] for i in range(1,10)}}
bonus={'1.1':['empty input','built-in comparison'],'1.2':['empty input','generator version','readability/efficiency'],'1.3':['missing','empty','built-in index/robustness'],'1.4':['unsorted counterexample','iterative time','linear comparison','iterative space','recursive space'],'1.5':['early exit','timing comparison','per-pass trace'],'1.6':['best/worst time and space','timing increasing n and million merge','observed scaling'],'1.7':[],'1.8':['empty input','argmax','divide-and-conquer'],'1.9':['descending frequency ranking','empty input'],'2.1':['sample-size comparison','repeated stability'],'2.2':['representativeness','independence distinction','all-pass/all-fail'],'2.3':['100 and 10000 repeats','relative frequencies','expected-frequency line'],'2.4':['ddof=1','population/sample distinction'],'2.5':['scatter specification','corrcoef matrix','interpretation zero/negative','noise scale','independent y'],'2.6':['upper tail','one standard deviation'],'2.7':['meaning of dependence','dependent example'],'2.8':['surprise','rare-event interpretation'],'2.9':['1000 joint samples','tree','sample/theory comparison']}
coverage={'scope':'Week 1 Tutorial 1 (2026-10-08), PS0 not PS1','answer_status':'Worked practice answer — not an official solution','original_preservation':'Parent assembly appends all 22 PS0 and 43 poll source pages unchanged; this ledger does not claim to have verified final assembly.','counts':{'ps0_exercises':len(pspages),'poll_items':len(polls),'original_pdf_pages':65},'ps0':[{'id':k,'source':PS,'physical_pdf_pages':v,'section':'PS0 '+k,'status':'substantive worked answer','subparts_and_bonuses_addressed':bonus[k],'question_location':'Original PS0 appendix, source physical pages','code':'verify_practice.py'} for k,v in pspages.items()],'polls':[{'id':i,'source':POLL,'physical_pdf_page':i,'section':'Poll '+str(i),'title':title,'status':'worked practice interpretation','review_required':i in [9,12,13,16,21,25,27,30],'original_question_preserved_by':'parent original-page appendix'} for i,(title,_) in enumerate(polls,1)],'cheatsheet':[{'source':CHEAT,'lines':[a,b],'topic':topic,'status':'explained, raw code not executed'} for a,b,topic in [(4,23,'construction'),(26,46,'products, solves, OLS'),(49,56,'inspection'),(59,77,'indexing'),(80,91,'reshaping'),(94,105,'joining/splitting'),(108,121,'elementwise maths'),(125,149,'aggregations/axes'),(152,160,'selection/missingness'),(163,166,'sorting'),(169,180,'linear algebra'),(182,188,'broadcasting'),(190,200,'random generators')]],'execution':'verification-results.json','known_execution_limits':['No Matplotlib plots generated: numerical diagnostics and plot specifications supplied.','Million-element bubble sort not run; smaller comparisons and million-element merge sort executed.'],'style_reference':'Read-only inspection of Econometrics 1 generated lecture LaTeX: numbered subsections, nested itemize, mathematical display; not used as evidence.'}
(HERE/'coverage.json').write_text(json.dumps(coverage,indent=2)+'\n')
gaps={'official_solutions_available':False,'poll_scores_are_key':False,'review_items':[
{'id':'missing-official-PS0','source':PS,'physical_pdf_pages':[1],'type':'source gap','detail':'Source says solutions will be posted, but no separate official solution file was supplied. All answers generated and labelled as practice.'},
{'id':'poll9-multiple-valid','source':POLL,'physical_pdf_pages':[9],'type':'multiple correct assertions','detail':'Options 1 and 3 true for given matrix-vector shapes; verified numerically and by contraction indices.'},
{'id':'poll12-equivalent-formula','source':POLL,'physical_pdf_pages':[12],'type':'wording distinction','detail':'Option 2 states system solved; option 4 is equivalent solution expression if full rank, not the solve algorithm.'},
{'id':'poll13-no-valid-option','source':POLL,'physical_pdf_pages':[13],'type':'source mathematical defect','detail':'Render inspected. First two options invert XXt and combine with Xt incompatibly; XXt also singular by rank. Other options invert rectangular X or Xt. Correct comparison separately derived, no original repair.'},
{'id':'poll16-comparison-vs-pass','source':POLL,'physical_pdf_pages':[16],'type':'source ambiguity','detail':'j=0 swap gives [1,4,3,2], full pass [1,3,2,4]. Displayed final [2,3,1,4] is not full pass.'},
{'id':'poll21-length-dependent','source':POLL,'physical_pdf_pages':[21],'type':'multiple possible outcomes','detail':'Global data controls loop; shorter inputs can index-error, longer targets silently truncate/misnormalise. Empty behavior depends on whether loop runs.'},
{'id':'poll25-truncated-option','source':POLL,'physical_pdf_pages':[25],'type':'source truncation/terminology','detail':'Option 2 ends at better perfor; no invented ending. Population risk is target, test risk is proxy.'},
{'id':'poll27-duplicated-typesetting','source':POLL,'physical_pdf_pages':[27],'type':'source formatting','detail':'Second option duplicates 1000x2 and Gaussian notation; interpreted as shape (1000,2), preserved original left unchanged.'},
{'id':'poll30-covariance-not-correlation','source':POLL,'physical_pdf_pages':[30],'type':'precision correction','detail':'Off diagonal .9 is covariance; correlation .9/sqrt(2) = .636396, not .9. Qualitative strong is not a mathematical threshold.'},
{'id':'cheatsheet-eye','source':CHEAT,'lines':[21,21],'type':'source comment error','detail':'eye(5) is 5x5, not the commented 2x2.'},
{'id':'cheatsheet-vector','source':CHEAT,'lines':[87,89],'type':'terminology','detail':'Shape (3,) is 1D, not an explicit row vector.'},
{'id':'execution-limits','type':'deliberate scope limits','detail':'Plots not rendered; numerical comparisons executed. Million bubble omitted to avoid ~5e11 comparisons; million merge executed.'},
{'id':'final-render-parent','type':'handoff','detail':'Parent must compile body in shared renderer, inspect final PDFs and verify all65 original pages in both editions. No TeX compiler available on PATH in this subtask.'}
]}
(HERE/'review-gaps.json').write_text(json.dumps(gaps,indent=2)+'\n')
print(json.dumps({'body_characters':len(body),'ps0_exercises':len(pspages),'polls':len(polls),'review_items':len(gaps['review_items'])}))

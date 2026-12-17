"""Private native reconstruction builder. Supplied code is data, never executed."""
from pathlib import Path
import json,re,hashlib,textwrap
import fitz
T=Path(__file__).resolve().parent;R=T.parent
S='source/tutorials/2026-11-05_05/'
code=[];pairs=[];figures=[]
def cite(name,pages): return '\\sourcecite{'+S+name+'}{physical PDF '+pages+'}\n'
def verb(text):return '\\begin{Verbatim}[breaklines=true,breakanywhere=true,fontsize=\\small]\n'+text.rstrip('\n')+'\n\\end{Verbatim}\n'
def block(id,text,file,pages):
    code.append(dict(id=id,text=text,source=S+file,physical_pages=pages,sha256=hashlib.sha256(text.encode()).hexdigest(),representation='exact printable text; PDF visual whitespace reconstructed, no original source bytes available'))
    rendered=verb(text)
    if id.startswith('CLASS'):
        first=4 if id=='CLASS-p1-context' else 1
        rendered=rendered.replace('fontsize=\\small]', 'fontsize=\\small,numbers=left,firstnumber='+str(first)+',numbersep=5pt]')
    return '\\paragraph{Supplied code '+id.replace('_','-')+'}\n'+rendered+cite(file,'pp. '+','.join(map(str,pages)))
# Read actual PDFs (not merely extracted mirrors) and preserve full page text for audit.
pdf_text={}
for name in ['PS4.pdf','PS4_sol.pdf','machine_learning_w_c_02_11_2026.pdf']:
    d=fitz.open(R/'snapshot'/S/name);pdf_text[name]=[p.get_text() for p in d];d.close()
(T/'actual-source-text.json').write_text(json.dumps(pdf_text,indent=2))
# Select code-only ranges from pdftotext -layout; visual inspection confirmed quotes/indentation.
layout=(T/'solutions-layout.txt').read_text().split('\f')
def extract(page,start,end):
    txt=layout[page-1];txt=txt[txt.index(start):];txt=txt[:txt.index(end)]
    return textwrap.dedent(txt).rstrip()+'\n'
# Page 2 has an overall problem-list indentation, removed without changing internal indentation.
p2=layout[1].split('    import numpy as np',1)[1].split('\n\n                                                   2')[0]
p2=textwrap.dedent('    import numpy as np'+p2).rstrip()+'\n'
c1=block('PS4-S1-p2',p2,'PS4_sol.pdf',[2])
c2=block('PS4-S1-p3',extract(3,'xs_gd =','\nResult:'),'PS4_sol.pdf',[3])
c3=block('PS4-S2-p5',extract(5,'import numpy','\n\n\n\n'),'PS4_sol.pdf',[5])
c4=block('PS4-S2-p6',extract(6,'def gradient_descent_OLS','\n\n\n                                   6'),'PS4_sol.pdf',[6])
c5=block('PS4-S2-p7',extract(7,'def main','\nSome comments'),'PS4_sol.pdf',[7])
# Genuine plot crops only: coordinates in original PDF points, recorded with provenance.
def crop(page,rect,name):
    d=fitz.open(R/'snapshot'/S/'PS4_sol.pdf');p=d[page-1];dest=T/'figures'/name
    p.get_pixmap(matrix=fitz.Matrix(2,2),clip=fitz.Rect(rect)).save(dest);d.close()
    figures.append(dict(path='tutorial/figures/'+name,source=S+'PS4_sol.pdf',physical_page=page,crop_pdf_points=rect,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),type='genuine supplied plot'))
    return '\\par\\noindent\\begin{minipage}{\\linewidth}\n\\textbf{'+('Function and derivative' if page==1 else 'Supplied gradient-descent trajectory')+'}\\par\n'+cite('PS4_sol.pdf','p. '+str(page))+'\\centering\\includegraphics[width=.76\\linewidth]{tutorial/figures/'+name+'}\n\\par\\textit{Figure '+('1' if page==1 else '2')+': Caption}\\end{minipage}\\par\n'
(T/'figures').mkdir(exist_ok=True)
f1=crop(1,[135,370,470,571],'official-function.png')
f2=crop(3,[112,461,480,684],'official-trajectory.png')

def add(id,heading,q,a,qpages,apages,obligations,authority='Supplied official solution',options=None,code_ids=None,supplement=''):
    pairs.append(dict(id=id,heading=heading,complete_question=q,complete_answer=a,answer_authority=authority,question_source=S+('PS4.pdf' if id.startswith('PS') else 'machine_learning_w_c_02_11_2026.pdf'),question_physical_pages=qpages,answer_source=S+'PS4_sol.pdf' if id.startswith('PS') else None,answer_physical_pages=apages,subpart_obligations=obligations,options=options or [],code_ids=code_ids or [],supplement=supplement))
q1=r'''Consider the function $f:\mathbb R\to\mathbb R$ defined by:
\[f(x)=0.5(x-2)^2+3.\]
\begin{enumerate}[label=(\alph*)]
\item Compute the derivative $f'(x)$ of this function by hand.
\item Plot the function $f(x)$ for $x\in[0,4]$. Overlay the derivative $f'(x)$ on the same plot.
\item Does this function have a global minimum $f^*$? Explain your reasoning.
\item Is there an optimal $x$ that minimizes $f(x)$? Justify your answer.
\item Starting at $x_0=3$, perform two steps of gradient descent by hand using a constant step size $\alpha=0.1$.
\item Starting at $x_0=1$, perform two steps of gradient descent by hand using a constant step size $\alpha=0.1$.
\item Describe how the sign of the derivative $f'(x)$ affects the direction in which gradient descent updates the parameter.
\item Implement gradient descent for this function in code. Use it to run gradient descent for 10,000 steps with constant step size $\alpha=0.01$.
\begin{itemize}\item Does the algorithm converge to the global minimum?\item Report and interpret your result.\end{itemize}
\end{enumerate}
'''
a1=r'''\begin{enumerate}[label=(\alph*)]
\item $f(x)=\frac12(x-2)^2$ implies $f'(x)=x-2$.
\item Here is the plot. See below for the code to generate it.
'''+f1+r'''
\item The stationary point is the solution to $f'(x)=0$. This is $x=2$. The second derivative at this point is $f''(x)=1\geq0$. Thus, we have a local minimum. Since $f(x)$ is convex (the second derivative is $1\geq0$ everywhere, it has a unique global minimizer at $x=2$. The optimal value is
\[f^*=f(2)=\tfrac12(2-2)^2+3=3.\]
\item Yes, see above.
\item If $x_0=3$ and $\alpha=0.1$, then
\[x_{k+1}=x_k-\alpha f'(x_k)=x_k-0.1(x_k-2)=0.9x_k+0.2.\]
Hence,
\[x_1=0.9*3+0.2=2.9,\qquad x_2=0.9*2.9+0.2=2.81.\]
\item Two steps from $x_0=1$, $\alpha=0.1$:
\[x_1=0.9*1+0.2=1.1,\qquad x_2=0.9*1.1+0.2=1.19.\]
\item Effect of the derivative's sign: The update rule $x_{k+1}=x_k-\alpha f'(x_k)$ moves opposite to the sign of the derivative:
\begin{itemize}\item If $f'(x_k)>0$, then $x_{k+1}<x_k$ (move left).\item If $f'(x_k)<0$, then $x_{k+1}>x_k$ (move right).\end{itemize}
Hence gradient descent always moves downhill toward the minimum - as long as $\alpha$ is small enough so that the tangent is a good approximation to the function.
\Needspace{6\baselineskip}
\item Python implementation:
'''+c1+c2+f2+r'''
\textbf{Result:}
\[x_{\mathrm{final}}\approx2.000000000000,\qquad f(x_{\mathrm{final}})=3.000000000000.\]
The algorithm converges to the global minimum $x^*=2$, $f^*=3$.
\end{enumerate}
'''
s1=r'''\begin{itemize}
\item \textbf{Independent correction.} The written derivative line omits $+3$; differentiation is unaffected. The actual objective and both plots include $+3$.
\item \textbf{Independent convergence proof.} Since $x_{k+1}-2=(1-\alpha)(x_k-2)$, induction gives
\[x_k=2+(1-\alpha)^k(x_0-2).\]
For any $x_0\in\mathbb R$, convergence to $2$ occurs for $0<\alpha<2$ (also trivially for $x_0=2$). For a nonstationary start, $\alpha=2$ oscillates and $\alpha>2$ diverges. If $\alpha=0$, the iterate does not move. Strict convexity ($f''=1>0$), not convexity alone, establishes uniqueness. Nonnegative second derivative only at a stationary point would not alone prove a local minimum; here it is positive.
\begin{itemize}\item \textbf{Plain recap.} Each step multiplies the distance to $2$ by a factor of magnitude below one. At $\alpha=.01$, 10,000 independent scalar updates gave $x=2.000000000000022$ and $f(x)=3$; the remaining discrepancy is floating-point rounding.\end{itemize}
\item \textbf{Supplied-code caveat.} Curly quotation marks are reproduced literally, including those used as delimiters; these are not valid Python delimiters. A runnable adaptation must use straight delimiters, separately from this transcription. The second plot shows ``every 5th iterate'' and a colour bar, although the supplied code requests all iterates with fixed blue edges; both original artefacts are retained, not silently reconciled.
\end{itemize}
'''
add('PS1','Problem 1. Gradient Descent on a Simple Function',q1,a1,[1],[1,2,3],list('abcdefgh')+['h: convergence','h: report and interpretation'],code_ids=['PS4-S1-p2','PS4-S1-p3'],supplement=s1)
q2=r'''\begin{enumerate}
\item Write a function to compute the OLS estimate using the closed-form matrix formula.
\item Derive the gradient of the OLS objective w.r.t. $\beta$.
\item Write a function to compute the gradient given $X,Y,\beta$.
\item Derive the Hessian of the OLS objective.
\item Write a function to compute the Hessian given $X,Y,\beta$.
\item Let $n=50$, $p=5$. Generate $X$ with i.i.d. Uniform$[0,1]$ entries. Let $\beta=(1,2,3,4,5)$, $Y=X\beta+U$, where $U\sim N(0,I)$.
\item Implement gradient descent until within $\ell_2$ distance $0.01$ of the true solution. Plot the objective value vs iterations.
\item Implement Newton-Raphson method (without matrix inversion). Plot objective value vs iterations.
\item Compare iteration count and runtime for gradient descent and Newton-Raphson.
\item Bonus: Try different $n,p$. How do results change?
\end{enumerate}
'''
a2=r'''Let the objective be
\[f(\beta)=\|Y-X\beta\|_2^2=(Y-X\beta)^\top(Y-X\beta).\]
\begin{enumerate}
\item Closed form OLS estimate if $X^tX$ is invertible
\[\hat\beta_{\mathrm{OLS}}=(X^tX)^{-1}X^tY.\]
\item Gradient of the objective. Differentiate $f$ w.r.t. $\beta$:
\[\nabla_\beta f(\beta)=-2X^t(Y-X\beta)=2X^t(X\beta-Y).\]
\item See code below.
\item The Hessian is
\[\nabla_\beta^2 f(\beta)=2X^tX.\]
This is a positive-semidefinite matrix so that $f$ is convex: for any $v\in\mathbb R^d$
\[v^t(X^tX)v=v^tX^tXv=(Xv)^tXv=\|Xv\|_2^2\geq0.\]
\item[5.--9.] See code below.
\end{enumerate}
'''+c3+c4+c5+r'''
\textbf{Some comments}
\begin{itemize}
\item Gradient descent requires many iterations; using step size 0.01 guarantees monotone decrease because I divided objective (and hence gradient) by $n$ in the code. Iteration count increases with $p$ and $n$.
\item Newton-Raphson for this quadratic problem reaches the exact closed-form solution in one iteration (up to numerical precision) because the Hessian is constant: the Newton update is
\[\beta\leftarrow\beta-(2X^\top X)^{-1}2X^\top(X\beta-Y)=(X^\top X)^{-1}X^\top Y.\]
\item Runtime trade-off: GD has cheap iterations but many; Newton has expensive iterations but just one. Newton is faster unless $p$ is very large. Note that the code for Newton does not invert the $H$ matrix. Instead, it solves the linear system $g=Hv$ for $v$. This is equivalent to solving the inverse because the solution is $v=H^{-1}g$ but computationally much more efficient.
\end{itemize}
'''
s2=r'''\begin{itemize}
\item \textbf{Independent derivation and dimensions.} $X\in\mathbb R^{n\times p}$, $Y\in\mathbb R^n$, $\beta\in\mathbb R^p$; the official $v\in\mathbb R^d$ means $d=p$. Expand
\[f(\beta)=Y^\top Y-2\beta^\top X^\top Y+\beta^\top X^\top X\beta.\]
Differentiating gives the displayed gradient and Hessian. $X^\top X$ is invertible iff $\operatorname{rank}(X)=p$ (so necessarily $n\geq p$). Only then is the minimiser unique and the undamped Newton linear system uniquely solvable. Rank-deficient OLS remains convex and has minimisers, but the inverse formula fails; use an appropriate least-squares/pseudoinverse method instead.
\item \textbf{Independent correction: scaling and step size.} The supplied code divides by \texttt{X.shape[1]}, namely $p$, not $n$. Thus it computes $F=f/p$, $\nabla F=\nabla f/p$, $\nabla^2F=2X^\top X/p$. Positive scaling preserves minimisers, but changes stable GD step sizes. If $L=2\lambda_{\max}(X^\top X)/p>0$, $0<\alpha<2/L$ gives contraction in full-rank OLS and monotone objective decrease; $\alpha\leq1/L$ is a common sufficient choice. $\alpha=.01$ is not a universal guarantee. For example, an all-ones design has $L=2n$, so sufficiently large $n$ makes that step unstable. Iteration count depends on eigenvalues, conditioning, step size and initial error, not monotonically on dimensions alone.
\item \textbf{Independent clarification: target.} The stopping target in the supplied code is $\hat\beta_{\mathrm{OLS}}$, not the generating $\beta_{\mathrm{true}}$. With noise,
\[\hat\beta_{\mathrm{OLS}}=\beta_{\mathrm{true}}+(X^\top X)^{-1}X^\top U,\]
which need not be within $.01$ of $\beta_{\mathrm{true}}$. Interpret ``true solution'' as the exact empirical minimiser when using this stopping rule; reaching it is optimisation accuracy, not statistical recovery. A practical algorithm normally cannot use the unknown optimum as a stopping oracle: use a gradient norm or relative objective/parameter change plus an iteration cap.
\item \textbf{Independent Newton proof.} Solve $H\Delta=g$ rather than forming $H^{-1}$. For full column rank, $H=2X^\top X/p$, $g=2X^\top(X\beta-Y)/p$, hence $\Delta=\beta-\hat\beta_{\mathrm{OLS}}$ and $\beta-\Delta=\hat\beta_{\mathrm{OLS}}$. The scaling cancels. The unused \texttt{alpha} argument in the supplied Newton function does not damp its update; its loop cap is 10 despite allocating 10,001 entries. If the start is already within tolerance, it performs zero updates.
\begin{itemize}\item \textbf{Plain recap.} A quadratic has constant curvature, so solving one full-rank Newton system removes the entire parameter error; GD only removes a fraction at each step.\end{itemize}
\item \textbf{Independent runtime interpretation.} An unprecomputed GD step costs $O(np)$, whereas forming $X^\top X$ costs $O(np^2)$ and a dense solve $O(p^3)$. Actual runtimes depend on implementation and hardware. The supplied timing excludes the reference OLS solve and, for Newton, Hessian construction: it is not an end-to-end comparison.
\end{itemize}
\paragraph{Supplementary numerical experiment (independently authored, not official)}
The independent stdlib implementation uses Python \texttt{Random(0)} rather than NumPy's generator, so these are new reproducible data, not claimed outputs of the supplied program. It minimises $F=f/p$ with $\alpha=.01$ and tests distance to its full-rank OLS solution. Timings are measured loop/solve times, not universal benchmarks.
'''
results=json.loads((T/'independent-checks.json').read_text())['results']
s2+='\\begin{center}\\small\\begin{tabular}{rrrrrr}\\toprule $n$&$p$&GD steps&Newton steps&GD seconds&Newton seconds\\\\\\midrule\n'
for z in results:s2+=f"{z['n']}&{z['p']}&{z['gd_iterations']}&1&{z['gd_seconds']:.5f}&{z['newton_seconds']:.6f}\\\\\n"
s2+=r'''\bottomrule\end{tabular}\end{center}
\par\noindent\begin{minipage}{\linewidth}\textbf{Independent objective trace ($n=50,p=5$)}\par
\centering\includegraphics[width=.90\linewidth]{tutorial/figures/independent-ols.pdf}\end{minipage}\par
For the first dataset, GD reached distance $0.00994946$ after 474 updates; one Newton solve reached approximately $1.04\times10^{-14}$. The OLS estimate was $1.1530$ from the generating coefficient vector, demonstrating the target distinction. Doubling $n$ here reduced the GD iteration count, contradicting a universal dimension-monotonicity reading of the supplied comment. All four objectives decreased monotonically; finite-difference gradient checks passed.
'''
add('PS2','Problem 2. Solving OLS: Gradient Descent vs Normal Equation',q2,a2,[2],[4,5,6,7],[str(i) for i in range(1,11)],code_ids=['PS4-S2-p5','PS4-S2-p6','PS4-S2-p7'],supplement=s2)
q3=r'''\begin{enumerate}
\item For fixed $x\in\mathbb R^p$ and $y\in\mathbb R$, define $g_{x,y}(\beta)=y-\sum_{j=1}^p x_j\beta_j$. Show that:
\[g_{x,y}(\lambda\beta_1+(1-\lambda)\beta_2)=\lambda g_{x,y}(\beta_1)+(1-\lambda)g_{x,y}(\beta_2)\]
for $\lambda\in[0,1]$. Is $g_{x,y}$ convex?
\item Show that $h(z)=z^2$ is convex.
\item Let $q_{x,y}(\beta)=h(g_{x,y}(\beta))$. Show that $q_{x,y}$ is convex.
\item Show that the sum $t(w)=r(w)+s(w)$ is convex if $r,s$ are convex.
\item Use induction to show that $v(z)=\sum_{i=1}^n v_i(z)$ is convex for convex $v_i$.
\item Conclude that the OLS objective
\[f(\beta)=\sum_{i=1}^n\left(y_i-\sum_{j=1}^p x_{ij}\beta_j\right)^2\]
is convex.
\item Why is convexity useful for optimization?
\end{enumerate}
'''
a3=r'''This question is intended to show you the convexity of the OLS objective without using the positive semi-definite argument that you can find in the solution 2 part 4.
\begin{enumerate}
\item Let $g_{x,y}(\beta)=y-\sum_{j=1}^p x_j\beta_j$. For $\lambda\in[0,1]$ and $\beta_1,\beta_2\in\mathbb R^p$:
\begin{align*}
g_{x,y}(\lambda\beta_1+(1-\lambda)\beta_2)&=y-\sum_{j=1}^p x_j(\lambda\beta_{1j}+(1-\lambda)\beta_{2j})\\
&=\lambda y+(1-\lambda)y-\sum_{j=1}^p x_j(\lambda\beta_{1j}+(1-\lambda)\beta_{2j})\\
&=\lambda\Big(y-\sum_{j=1}^p x_j\beta_{1j}\Big)+(1-\lambda)\Big(y-\sum_{j=1}^p x_j\beta_{2j}\Big)\\
&=\lambda g_{x,y}(\beta_1)+(1-\lambda)g_{x,y}(\beta_2).
\end{align*}
This implies convexity because equality implies weak inequality. (It also implies concavity. In general, linear functions are convex and concave. In fact, a function is linear if and only if it is convex and concave.)
\item Let $h(z)=z^2$. A simple argument for convexity is to show that the second derivative (which is 2) is non-negative. An argument without convexity uses Young's inequality: For $a,b\in\mathbb R$,
\[ab\leq\tfrac12(a^2+b^2).\]
For any $\lambda\in[0,1]$ and $z_1,z_2\in\mathbb R$:
\begin{align*}
h(\lambda z_1+(1-\lambda)z_2)&=(\lambda z_1+(1-\lambda)z_2)^2\\
&\leq\tfrac12\lambda^2z_1^2+\tfrac12(1-\lambda)^2z_2^2\\
&\leq\lambda z_1^2+(1-\lambda)z_2^2\\
&=\lambda h(z_1)+(1-\lambda)h(z_2).
\end{align*}
\item Let $q_{x,y}(\beta)=h(g_{x,y}(\beta))=(g_{x,y}(\beta))^2$. Since $h$ is convex and non-decreasing on $[0,\infty)$ and $g_{x,y}$ is linear, $q_{x,y}$ is convex as the composition of a convex function with an affine function: For any $\beta^1,\beta^2$ and $\lambda\in[0,1]$,
\begin{align*}
q_{x,y}(\lambda\beta^1+(1-\lambda)\beta^2)&=h(g_{x,y}(\lambda\beta^1+(1-\lambda)\beta^2))\\
&=h(\lambda g_{x,y}(\beta^1)+(1-\lambda)g(\beta^2))\\
&\leq\lambda h(g_{x,y}(\beta^1))+(1-\lambda)h(g_{x,y}(\beta^2)).
\end{align*}
\item For $\lambda\in[0,1]$:
\begin{align*}
t(\lambda w_1+(1-\lambda)w_2)&=r(\lambda w_1+(1-\lambda)w_2)+s(\lambda w_1+(1-\lambda)w_2)\\
&\leq\lambda r(w_1)+(1-\lambda)r(w_2)+\lambda s(w_1)+(1-\lambda)s(w_2)\\
&\leq\lambda(r(w_1)+s(w_1))+(1-\lambda)(r(w_2)+s(w_2))\\
&=\lambda t(w_1)+(1-\lambda)t(w_2).
\end{align*}
Hence $t$ is convex.
\item To show something by induction, we first do a base-step. In this case, the base step could be $n=1$ (that would be trivial) or $n=2$ (that's the previous question). Now let's look at the inductive step. Suppose the statement is true for $n-1$. Then
\[v(z)=\sum_{i=1}^{n-1}v_i(z)+v_n(z)\]
is convex as the sum of two convex functions. Hence by induction, the sum of $n$ convex functions is convex.
\item The OLS objective is
\[f(\beta)=\sum_{i=1}^n\left(y_i-\sum_{j=1}^p x_{ij}\beta_j\right)^2=\sum_{i=1}^n q_{x_i,y_i}(\beta),\]
where each $q_{x_i,y_i}(\beta)=(y_i-x_i^\top\beta)^2$ is convex by question 3. By the previous step, the sum is convex. Hence $f(\beta)$ is convex.
\item Convexity is useful for optimization because any local minimum is also a global minimum, and efficient algorithms (gradient descent, Newton, etc.) are guaranteed to converge to the global optimum under mild conditions.
\end{enumerate}
'''
s3=r'''\begin{itemize}
\item \textbf{Independent correction: affine, not necessarily linear.} $g_{x,y}:\mathbb R^p\to\mathbb R$ is affine; it is linear only if $y=0$. On a convex domain, a real-valued function that is both convex and concave is affine, not necessarily linear. Convexity means $f(\lambda u+(1-\lambda)v)\leq\lambda f(u)+(1-\lambda)f(v)$ for every pair in the domain and every $\lambda\in[0,1]$.
\item \textbf{Independent correction: erroneous square inequality.} The first inequality in official part 2 is false: at $\lambda=1/2$ and $z_1=z_2=1$, it asserts $1\leq1/4$. The valid complete proof is
\[\lambda z_1^2+(1-\lambda)z_2^2-(\lambda z_1+(1-\lambda)z_2)^2=\lambda(1-\lambda)(z_1-z_2)^2\geq0.\]
\item \textbf{Independent composition proof.} The residual $g_{x,y}$ can be negative, so non-decreasing behaviour of $z^2$ on $[0,\infty)$ is irrelevant here. Convexity of $h:\mathbb R\to\mathbb R$ and affinity of $g$ suffice: apply the preceding inequality to $z_i=g_{x,y}(\beta^i)$. The official bare $g(\beta^2)$ is the same residual function with omitted subscripts. Thus $q$ is convex on all of $\mathbb R^p$, with no sign restriction on residuals.
\item \textbf{Independent completion of scope.} The sum proofs require a common convex domain for all summands, e.g. $\mathbb R^p$ for OLS, and finite $n\geq1$. The inductive base and step cover every finite sample size. No rank assumption is needed for convexity; full column rank is needed for strict convexity and uniqueness.
\item \textbf{Independent optimisation caveat.} Convexity alone does not give existence, uniqueness or convergence for arbitrary step sizes. For example, $e^x$ is convex on $\mathbb R$ but does not attain its infimum. OLS does attain a minimum; stable GD and nonsingular Newton conditions are stated above.
\begin{itemize}\item \textbf{Plain recap.} An affine residual respects weighted averages exactly; squaring lies below its weighted average; adding those inequalities preserves them. Therefore moving between two parameter vectors cannot bend the OLS objective above their straight-line average, and any local optimum is global.\end{itemize}
\end{itemize}
'''
add('PS3','Problem 3. Convexity of OLS',q3,a3,[3],[8,9],[str(i) for i in range(1,8)],supplement=s3)
q4=r'''A norm is a function $f:\mathbb R^p\to\mathbb R$ such that:
\begin{enumerate}
\item $f(x)\geq0$ for all $x\in\mathbb R^p$,
\item $f(x)=0$ if and only if $x=0\in\mathbb R^p$,
\item For all $x\in\mathbb R^p$ and $a\in\mathbb R$, $f(ax)=|a|f(x)$,
\item For all $x,y\in\mathbb R^p$, $f(x+y)\leq f(x)+f(y)$.
\end{enumerate}
\begin{enumerate}[label=\alph*)]
\item Show that any norm is convex using the definition from class. Which properties of a norm did you use?
\item It is common to define the distance between two points $x,y\in\mathbb R^p$ as $d(x,y)=\|x-y\|$ for some norm.
\begin{enumerate}[label=(\roman*)]
\item Interpret the properties of a norm in this context.
\item What distance does $\|x\|$ measure?
\item Find a point that:
\begin{itemize}\item is within distance 1 from the origin with respect to the $\ell_2$ norm,\item is not within distance 1 from the origin with respect to the $\ell_1$ norm.\end{itemize}
\item For any $p,q$ with $q>p$, find a point that:
\begin{itemize}\item is within distance 1 from the origin with respect to the $\ell_p$ norm,\item is not within distance 1 from the origin with respect to the $\ell_q$ norm.\end{itemize}
\end{enumerate}\end{enumerate}
'''
a4=r'''\begin{enumerate}[label=\alph*)]
\item Let $f$ be a norm. For $\lambda\in[0,1]$ and $x,y\in\mathbb R^p$:
\[f(\lambda x+(1-\lambda)y)\leq f(\lambda x)+f((1-\lambda)y)=\lambda f(x)+(1-\lambda)f(y),\]
where we used $f(ax)=|a|f(x)$ and $f(x+y)\leq f(x)+f(y)$. Hence any norm is convex.
\item Let $d(x,y)=\|x-y\|$ for a norm $\|\cdot\|$.
\begin{enumerate}[label=(\roman*)]
\item The norm properties imply for $d$:
\begin{itemize}
\item $d(x,y)\geq0$ (The distance cannot be negative.)
\item $d(x,y)=0\Longleftrightarrow x=y$ (The distance is zero if and only if the two points are the same.),
\item $d(ax,ay)=|a|d(x,y)$ (If we scale two vectors by a factor of 2, their distance also scales by 2.),
\item $d(x,z)\leq d(x,y)+d(y,z)$ (Triangle inequality: The direct distance between $x$ and $y$ is at least as short as any detour from $x$ to $y$ over $z$).
\end{itemize}
\item $\|x\|$ measures the distance from $x$ to the origin.
\item Example: $x=(1/\sqrt2,1/\sqrt2)\in\mathbb R^2$
\begin{itemize}
\item $\ell_2$ norm: $\|x\|_2=\sqrt{(1/\sqrt2)^2+(1/\sqrt2)^2}=\sqrt1=1$,
\item $\ell_1$ norm: $\|x\|_1=|1/\sqrt2|+|1/\sqrt2|=2/\sqrt2=\sqrt2\approx1.4>1$
\end{itemize}
The same argument works in any dimension by replacing $1/\sqrt2$ with $1/\sqrt d$.
\item Using the same idea as before, let
\[x=(1/\sqrt[p]d,\ldots,1/\sqrt[p]d).\]
Then $\|x\|_p=1$ but
\begin{align*}
\|x\|_q&=\left(\sum_{i=1}^d(1/\sqrt[p]d)^q\right)^{1/q}
=\left(\sum_{i=1}^d1/d^{q/p}\right)^{1/q}\\
&=(d*1/d^{q/p})^{1/q}=(d^{1-q/p})^{1/q}=d^{1/q-1/p}.
\end{align*}
If $p\ne q$, the exponent on $d$ is not 0 so that as long as $d>1$, the distance of $x$ to the origin is not 1. If $p<q$, it is less than 1 and if $p>q$, it is larger than 1.
\end{enumerate}\end{enumerate}
'''
s4=r'''\begin{itemize}
\item \textbf{Independent clarification.} Only absolute homogeneity and the triangle inequality are used in part (a), since both $\lambda$ and $1-\lambda$ are nonnegative. For the distance, symmetry follows from $\|x-y\|=\|-(y-x)\|=\|y-x\|$; translation invariance follows from cancellation. The official triangle formula is correct, but its explanatory prose uses different endpoint labels: the displayed inequality describes a detour from $x$ to $z$ via $y$.
\item \textbf{Independent dimensional restriction.} The part (iii) construction has $d$ coordinates and gives $\|x\|_2=1$, $\|x\|_1=\sqrt d>1$ for $d>1$, not literally every dimension. In dimension one the two norms coincide.
\item \textbf{Independent correction: part (b)(iv) is impossible as written.} Distinguish the dimension $d\geq1$ from the norm exponents $1\leq p<q<\infty$. For $x\in\mathbb R^d$, the $\ell_p$ norm is $\|x\|_p=(\sum_{i=1}^d|x_i|^p)^{1/p}$. If $x=0$ the result is immediate. Otherwise put $a_i=|x_i|/\|x\|_p$. Then $0\leq a_i\leq1$, $\sum_i a_i^p=1$ and, because $q>p$, $a_i^q\leq a_i^p$. Therefore
\[\|x\|_q=\|x\|_p\left(\sum_{i=1}^d a_i^q\right)^{1/q}\leq\|x\|_p.\]
For $q=\infty$, $\|x\|_\infty=\max_i|x_i|\leq\|x\|_p$ as well. Thus $\|x\|_p\leq1$ implies $\|x\|_q\leq1$; no requested point exists. This also rules it out if ``within'' is interpreted strictly. Exponents below 1 do not define norms under the stated axioms and are outside this norm claim.
\begin{itemize}\item The supplied calculation is correct but establishes $\|x\|_q<1$ when $d>1$ and $q>p$, so it does not meet the requested ``not within'' condition.
\item A \emph{different, reversed} task can be solved: $x=(d^{-1/q},\ldots,d^{-1/q})$ gives $\|x\|_q=1$ and $\|x\|_p=d^{1/p-1/q}>1$ for finite $q>p$ and $d>1$. This is an alternative example, not a solution to the original request.
\item \textbf{Plain recap.} Increasing the exponent reduces the unnormalised finite-dimensional norm. Consequently the $p$-unit ball lies inside the $q$-unit ball when $q>p$; a point cannot leave the latter while staying inside the former.
\end{itemize}
\end{itemize}
'''
add('PS4','Problem 4. Bonus: Convexity of Norms',q4,a4,[4],[10],['a','b(i)','b(ii)','b(iii)','b(iv)'],supplement=s4)
# Classroom PDF: physical p1 is a code-only context page, not a question.
common='''def generate_data(n, p):
    rng = np.random.default_rng(0)
    X = rng.random((n, p))
    beta_true = np.arange(1, p+1, dtype=float)
    U = rng.normal(size=(n,))
    Y = X@beta_true + U
    return X, Y
'''
gd='''def gradient_descent_OLS(X, Y, beta_0=None, alpha=0.01):
    if beta_0 is None:
        beta_0 = np.zeros(X.shape[1])

    beta_star = ols_closed_form(X, Y)
    b = beta_0
    max_iters = 10000
    objs_gd = np.zeros(max_iters + 1)
    objs_gd[0] = obj(X, Y, b)
    it_gd = 0

    while np.linalg.norm(b - beta_star) > 1e-2 and it_gd < max_iters:
        g = grad(X, Y, b)
        b = b - alpha * g
        it_gd += 1
        objs_gd[it_gd] = obj(X, Y, b)

    objs_gd = objs_gd[:it_gd+1]
    return b, objs_gd, it_gd
'''
context='''def ols_closed_form(X, Y):
    return np.linalg.solve(X.T@X, X.T@Y)

def obj(X, Y, b):
    r = Y - X@b
    return float(r.T@r/X.shape[1])

def grad(X, Y, b):
    return 2*(X.T@(X@b - Y))/X.shape[1]

def hess(X, Y=None, b=None):
    return 2*(X.T@X)/X.shape[1]
'''
ctx=block('CLASS-p1-context',context,'machine_learning_w_c_02_11_2026.pdf',[1])
class_specs=[
(2,'What does the following line do?','rng = np.random.default_rng(0)',[
'Generates a single random number between 0 and 1, using 0 as the starting value.',
'Creates a random number generator with a fixed seed, so that repeated use produces the same sequence of random numbers.',
'Creates an array of zeros that will later be filled with random numbers.',
"Sets NumPy’s global random seed to 0, affecting all subsequent random number generation."],
'Option (2) is the intended answer. This creates a local generator with seed 0; recreating it with the same seed reproduces its sequence. Successive calls on the same object advance its state, so they do not repeatedly return the same value. No sample is drawn by this line, and NumPy’s global legacy random state is not set.'),
(3,'What does the following line return?','X = rng.random((n, p))',[
r'An $n\times p$ array of random numbers drawn from a standard normal distribution.',
r'$n$ arrays, each containing $p$ random integers between 0 and 1.',
r'An $n\times p$ array of random numbers drawn independently from a uniform distribution between 0 and 1.',
r'A $p\times n$ array of random numbers between 0 and 1.'],
r'Option (3). For positive integer dimensions, the shape is $(n,p)$ and the entries are pseudo-random uniform floating-point draws on $[0,1)$. These are not normal draws or integer draws. Strictly, assignment binds this array to \texttt{X}; it is the right-hand-side expression that evaluates to an array.'),
(4,'What does the following line return?','beta_true = np.arange(1, p+1, dtype=float)',[
r'An array containing the integers from 1 to $p$, stored as floating-point numbers.',
r'An array containing the integers from 1 to $p+1$, stored as floating-point numbers.',
r'$p$ random coefficients between 1 and $p$.',
r'An array of length $p+1$, starting at 1 and increasing by 1.'],
r'Option (1). The stop argument $p+1$ is excluded, so for positive integer $p$ the result is the deterministic length-$p$ array $(1.,2.,\ldots,p.)$. The entries represent integer values but have floating-point dtype. Assignment binds the evaluated array to \texttt{beta\_true}.'),
(5,'What does the following line return?','U = rng.normal(size=(n,))',[
r'An $n\times1$ array of random numbers drawn uniformly between 0 and 1.',
r'A one-dimensional array containing $n$ independent random numbers from a standard normal distribution.',
r'A one-dimensional array containing $n$ random numbers from a normal distribution with mean 0 and variance $n$.',
r'An $n\times n$ matrix of independent standard normal random numbers.'],
r'Option (2). Default location 0 and scale 1 give $n$ independent pseudo-random $N(0,1)$ draws in a one-dimensional array of shape $(n,)$, not $(n,1)$ or $(n,n)$. Together these coordinates form a vector with distribution $N(0,I_n)$. Assignment stores this vector in \texttt{U}.'),
(6,'What does the following line return?','Y = X@beta_true + U',[
r'Multiplies each column of $X$ by the corresponding coefficient, adds the noise vector, and returns an $n\times p$ matrix.',
r'Calculates the matrix product of $X$ and $\beta_{\mathrm{true}}$, then adds the noise vector to produce an array of $n$ outcomes.',
r'Multiplies $\beta_{\mathrm{true}}$ by the noise vector and adds the result to $X$.',
r'Calculates the element-wise product of $X$ and $\beta_{\mathrm{true}}$, then adds the noise vector to produce an $n\times p$ matrix.'],
r'Option (2). With $X$ of shape $(n,p)$, coefficients of shape $(p,)$ and noise of shape $(n,)$, matrix multiplication produces shape $(n,)$ and vector addition preserves it: $Y_i=\sum_{j=1}^p X_{ij}\beta_j+U_i$. The \texttt{@} operator is matrix multiplication, not element-wise multiplication. Assignment binds the outcomes to \texttt{Y}.'),
(7,'What does beta_0 return?',None,[],r'\texttt{beta\_0} is an input parameter, not a function returning a result. If it is \texttt{None}, lines 2--3 initialise a length-$p$ zero vector using \texttt{X.shape[1]}; otherwise the supplied starting vector is retained. Line 6 assigns that start to \texttt{b}. The routine eventually returns the final \texttt{b}, the objective history and the update count; it does not return \texttt{beta\_0} as a separate output.'),
(8,'What does b = b - alpha*g do?',None,[],r'It performs one GD update $b_{k+1}=b_k-\alpha\nabla F(b_k)$, with \texttt{g} computed at the current iterate in line 13. Each coefficient moves opposite its partial derivative by the step size times that derivative. A sufficiently small positive step decreases this quadratic objective; an excessively large step need not. This reassignment creates a new updated array rather than an in-place subtraction from the original starting vector.'),
(9,'What does line 12 accomplish?',None,[],r'The \texttt{while} condition continues only while \emph{both} $\|b-\hat\beta_{\mathrm{OLS}}\|_2>10^{-2}$ and the update count is below 10,000. It stops on reaching tolerance or the iteration cap; a cap stop does not certify convergence. The reference is the exact empirical OLS minimiser computed in line 5, not the generating coefficients. Full column rank is needed for the preceding normal-equation solve.'),
(10,'What is the point of line 18?',None,[],r'\texttt{objs\_gd = objs\_gd[:it\_gd+1]} slices the preallocated history to keep just its populated prefix: the initial objective plus one value for each completed update. The extra 1 includes iteration zero; unused trailing zero entries would otherwise distort plots. The slice has length \texttt{it\_gd+1}; NumPy normally returns a view here, so this does not necessarily release the underlying allocation.')]
for page,prompt,line,opts,ans in class_specs:
    q=''; ids=[]
    if 3<=page<=6:
        ident=f'CLASS-p{page}-context';q+=block(ident,common,'machine_learning_w_c_02_11_2026.pdf',[page]);ids.append(ident)
    if page>=7:
        ident=f'CLASS-p{page}-code';q+=block(ident,gd,'machine_learning_w_c_02_11_2026.pdf',[page]);ids.append(ident)
    q+='\\textbf{'+prompt.replace('_',r'\_')+'}\\par\n'
    if line:
        ident=f'CLASS-p{page}-line';q+=block(ident,line+'\n','machine_learning_w_c_02_11_2026.pdf',[page]);ids.append(ident)
    if opts:q+='\\begin{enumerate}[label=(\\arabic*)]\n'+''.join('\\item '+x+'\n' for x in opts)+'\\end{enumerate}\n'
    add(f'CLASS{page-1}',f'Classroom question {page-1} (physical source page {page})',q,ans,[page],[],['prompt']+(['options 1--4'] if opts else []),authority='Independently worked answer — not an official poll key',options=opts,code_ids=ids)
body=r'''% Native reconstruction; original .tex unavailable. All dependencies confined to tutorial/.
\section{Week 5 tutorial: gradient methods and convexity}
\sourceinfo{Event-folder date: 5 November 2026 (provisional; not independently corroborated). PS4 identifies ``Discussed in week 5'' and ``EFDS 2025''; the classroom filename refers to the week commencing 2 November 2026. These identifiers are preserved without treating them as a verified event date.}
\begin{itemize}
\item \textbf{Core distinction.} A minimiser $x^*$ is a parameter; the minimum $f^*=f(x^*)$ is an objective value. OLS optimisation error is distance from the empirical minimiser, not automatically distance from the data-generating coefficient vector.
\item \textbf{Answer authority.} PS4 is paired with the complete supplied written solutions. Mathematical corrections and numerical checks are separate, independently authored additions. All classroom answers are independently worked, not official answer keys.
\end{itemize}
\subsection{Unassessed Problem Set 4}
\sourceinfo{Title metadata: Unassessed Problem Set 4; Machine Learning; EFDS 2025; Jonas Lieber and Rishindra Melanathuru; Discussed in week 5. Question-sheet affiliation: Department of Economics \& Public Policy, Imperial College London, \path{j.lieber@imperial.ac.uk}. Solution-sheet additional affiliation: Department of Mathematics, Imperial College London, \path{venkata.melanathuru19@imperial.ac.uk}.}
'''
for p in pairs[:4]:
    body+='\\par\\noindent\\begin{minipage}{\\linewidth}\n\\subsubsection{'+p['heading']+'}\\label{tutorial-'+p['id']+'}\n\\paragraph{Complete question}\n'+cite('PS4.pdf','p. '+str(p['question_physical_pages'][0]))+p['complete_question']+'\\end{minipage}\\par\n\\paragraph{Supplied official solution (retained, including defects)}\n'+cite('PS4_sol.pdf','pp. '+','.join(map(str,p['answer_physical_pages'])))+p['complete_answer']+'\\paragraph{Independent corrections and study notes (not official)}\n'+p['supplement']
body+=r'''\subsection{Classroom code questions}
\sourceinfo{All ten physical pages were visually classified. Page 1 is code-only context (no question); pages 2--6 each contain one multiple-choice question; pages 7--10 each contain one open question. The export shows zero participation/results: p1 has ``-'' and 0; pp2--6 have ``Results'', ``Total number of pins'', 0 and 0 in the text layer plus a visible participant 0; pp7--10 show participant 0. These are not correctness scores or an official answer key.}
\par\noindent\begin{minipage}{\linewidth}
\subsubsection{Physical page 1: supplied OLS helper context (not a question)}
'''+ctx+r'''
\begin{itemize}\item The helpers solve normal equations and compute the residual sum of squares, gradient and Hessian, all scaled by $1/p$ except the closed-form solve. Rank and scaling caveats above apply. There is no invented question--answer pair for this page.\end{itemize}
\end{minipage}\par
'''
for p in pairs[4:]:
    body+='\\par\\noindent\\begin{minipage}{\\linewidth}\n\\subsubsection{'+p['heading']+'}\\label{tutorial-'+p['id']+'}\n'+p['complete_question']+'\\paragraph{'+p['answer_authority']+'}\n'+p['complete_answer']+'\n'+cite('machine_learning_w_c_02_11_2026.pdf','p. '+str(p['question_physical_pages'][0]))+'\\end{minipage}\\par\\medskip\n'
(T/'body.tex').write_text(body)
(T/'practice-pairing.json').write_text(json.dumps({'pair_count':len(pairs),'pairs':pairs},indent=2,ensure_ascii=False))
(T/'source-code.json').write_text(json.dumps({'block_count':len(code),'original_source_bytes_available':False,'supplied_code_executed':False,'blocks':code},indent=2,ensure_ascii=False))
coverage=[]
for name,count in [('PS4.pdf',4),('PS4_sol.pdf',10),('machine_learning_w_c_02_11_2026.pdf',10)]:
    for page in range(1,count+1):
        if name=='PS4.pdf':linked=['PS'+str(page)];kind='complete problem statement'
        elif name=='PS4_sol.pdf':linked=['PS1' if page<=3 else 'PS2' if page<=7 else 'PS3' if page<=9 else 'PS4'];kind='supplied official solution'+(' with native code' if page in [2,3,5,6,7] else '')
        else:linked=[] if page==1 else ['CLASS'+str(page-1)];kind='code-only context; no question' if page==1 else 'multiple-choice question' if page<=6 else 'open code question'
        coverage.append(dict(source=S+name,physical_page=page,classification=kind,pair_ids=linked,visually_inspected=True,native_reconstruction=True))
(T/'coverage.json').write_text(json.dumps({'physical_page_count':len(coverage),'question_answer_pair_count':len(pairs),'ps_problem_count':4,'classroom_question_count':9,'classroom_nonquestion_pages':1,'ps_numbered_leaf_subparts':30,'ps_additional_h_bullet_obligations':2,'pages':coverage,'figure_assets':figures,'independent_figure':'tutorial/figures/independent-ols.pdf','input_fragments':[]},indent=2))
# Local validation wrapper; parent owns final integrated six PDFs.
preamble=r'''\documentclass[11pt,a4paper]{article}
\usepackage[margin=24mm]{geometry}
\usepackage{fontspec,upquote,amsmath,amssymb,graphicx,booktabs,enumitem,fvextra,xurl,needspace,hyperref}
\setmainfont{DejaVu Serif}
\setmonofont{DejaVu Sans Mono}[Scale=.83]
\setlength{\parindent}{0pt}
\setlength{\parskip}{4pt}
\setlength{\emergencystretch}{3em}
\setlist{itemsep=2pt,topsep=3pt}
\hypersetup{hidelinks}
\newcommand{\sourcecite}[2]{\par{\scriptsize\textit{Source: }\path{#1}; #2.}\par}
\newcommand{\sourceinfo}[1]{\par{\small\textit{#1}}\par}
\begin{document}
\title{Machine Learning Week 5 Tutorial — validation copy}
\date{Event date unverified (folder: 5 November 2026)}
\maketitle\tableofcontents\clearpage
\input{tutorial/body.tex}
\end{document}
'''
(T/'validation-full.tex').write_text(preamble)
(T/'validation-clean.tex').write_text(preamble.replace(r'\newcommand{\sourcecite}[2]{\par{\scriptsize\textit{Source: }\path{#1}; #2.}\par}',r'\newcommand{\sourcecite}[2]{}').replace(r'\newcommand{\sourceinfo}[1]{\par{\small\textit{#1}}\par}',r'\newcommand{\sourceinfo}[1]{}'))
print(json.dumps({'pairs':len(pairs),'pages':len(coverage),'code_blocks':len(code),'body_characters':len(body)}))

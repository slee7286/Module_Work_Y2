"""Deterministic native poll transcription using inspected raster evidence.
Never imports, evaluates or executes supplied teaching code.
"""
from pathlib import Path
import json,re
B=Path(__file__).resolve().parent.parent
O=B/'tutorial'
SRC='source/tutorials/2026-10-22_03/'
pages=json.loads((B/'extracted/tutorials_w_c_19_10_2026.pdf.json').read_text())

def tex(s):
    table={'\\':r'\textbackslash{}','{':r'\{','}':r'\}','$':r'\$','&':r'\&','#':r'\#','_':r'\_','%':r'\%','^':r'\textasciicircum{}','~':r'\textasciitilde{}'}
    return ''.join(table.get(c,c) for c in s)
def cite(p):
    return '\\sourcecite{\\detokenize{'+SRC+'tutorials_w_c_19_10_2026.pdf}}{physical PDF p.'+str(p)+'}\n'
answers={
1:r'''\textbf{Option C describes the NumPy parameter correctly; option B is also numerically true here.} The array has shape $(n,d)$, with $n$ rows of observations and $d$ coordinates. NumPy's second argument is the standard deviation, not the variance. Since it is 1, the variance is also $1^2=1$: the displayed B and C cannot be separated by their numerical distributions in this example. Entries are independent $N(\mu,1)$ when the scalar mean is broadcast to all coordinates. A vector mean can instead specify different coordinate means. Options A and D misdescribe the returned array shape.''',
2:r'''\textbf{Option C.} Axis 0 is the observation (row) axis, so averaging it collapses $n$ rows while retaining $d$ columns: $\bar X_j=n^{-1}\sum_{i=1}^nX_{ij}$. The result has shape $(d,)$, not $(n,)$ or a scalar. Averaging along axis 1 would instead give one value per row, of length $n$; this also explains why option D's stated length is wrong.''',
3:r'''\textbf{Option A.} With $\bar X$ the sample-mean vector and $\|\bar X\|^2=\sum_{j=1}^d\bar X_j^2$, the formula is
\[\hat{\boldsymbol\mu}_{JS}=\max\left(1-\frac{d-2}{n\|\bar X\|^2},0\right)\bar X.\]
Option B omits $n$, C multiplies by $n$ instead of dividing by it, and D omits the square on the norm. At the zero vector, define the estimator to be zero rather than evaluating the quotient. The independently checked example $d=5,n=5,\bar X=(1,2,0,0,0)$ has factor $1-3/25=0.88$.''',
4:r'''\textbf{Option B.} One call generates an $(n,d)$ sample, computes its ordinary mean vector and its positive-part James–Stein shrinkage vector, and returns the pair. It produces one Monte Carlo replication, not the average over $S$ replications. Both returned arrays have shape $(d,)$.''',
5:r'''\textbf{Option C.} \nolinkurl{np.linspace(-3, 3, 100)} returns a one-dimensional array of shape $(100,)$, containing both endpoints and 100 equally spaced values. Its spacing is $6/99$; it is not a $(100,1)$ column matrix and is not randomly sampled.''',
6:r'''\textbf{Option B.} Poll line 20 defines \texttt{avg\_err = [0.0] * len(Mu)}: a Python list of 100 floating-point zeros. The loop replaces entry $m$ with the estimated sample-mean risk at \texttt{Mu[m]}. It is neither a NumPy array nor one element per Monte Carlo trial.''',
7:r'''\textbf{Option C.} The shape is $(S,2,d)$: trial index first, estimator index second (0 for the sample mean, 1 for James–Stein), coordinate last. Each of the $S$ function calls returns two length-$d$ vectors; converting the list to a NumPy array introduces the outer trial axis.''',
8:r'''\textbf{Option B.} \texttt{estimates[:, 0]} selects all $S$ sample-mean vectors and \texttt{estimates[:, 1]} all $S$ James–Stein vectors. Each selection has shape $(S,d)$; the coordinate axis is retained, not reduced to its first entry.''',
9:r'''\textbf{Option B.} The result is an $(S,d)$ error array with entries $\hat\mu^{\mathrm{mean}}_{s,j}-\mu$. NumPy broadcasts the scalar \texttt{Mu[m]} to every coordinate in every trial. This is correct because this experiment sets all true coordinate means equal; unequal means require subtracting the length-$d$ vector instead.''',
10:r'''\textbf{For the literal expression in the question, none of the options is exactly correct.} Python computes \texttt{Mu[m]**2} first, then subtracts that square from each estimator entry, and sums over coordinates. The returned shape is $(S,)$, with entry
\[\sum_{j=1}^d\hat\mu^{\mathrm{mean}}_{s,j}-d\mu^2,\]
which is not squared error. In contrast, the actual poll code on line 28 is
\begin{Verbatim}[fontsize=\small,breaklines=true,breakanywhere=true]
avg_err[m] = np.mean(np.sum((estimates[:, 0]-Mu[m])**2, axis=1))
\end{Verbatim}
The inner sum now gives one squared Euclidean loss per trial; the outer mean averages those $S$ losses. \textbf{Option C is the intended description of that actual code}, although its displayed wording ends with the truncated text “averaging a”. Parentheses determine whether the error, or only the true mean, is squared.''',
11:r'''\textbf{Option D.} \nolinkurl{np.std(estimates[:, 0])} has no axis argument, so it calculates a single population-style standard deviation ($\texttt{ddof}=0$) over all $Sd$ estimator entries. It does not calculate standard deviations coordinatewise or the standard deviation of squared-error losses. Consequently it cannot justify the later bands as Monte Carlo confidence intervals for MSE.''',
13:r'''\textbf{Option B.} The solid blue line is the estimated total squared-error risk of the ordinary sample mean; the dashed orange line is the estimated total squared-error risk of the positive-part James–Stein estimator. Each horizontal position fixes a true common mean. The curves do not plot the true or estimated mean itself, and the two colours do not denote two sample sizes.''',
14:r'''\textbf{They are the bands drawn by the supplied code around the two estimated MSE curves.} For each estimator the endpoints are
\[\widehat R(\mu)\ \pm\ \frac{1.96\,s_{\mathrm{entries}}(\mu)}{\sqrt S},\]
where $s_{\mathrm{entries}}$ is the pooled standard deviation of estimator entries. They appear intended as approximate pointwise 95\% Monte Carlo intervals, but \textbf{are not justified MSE intervals}: the appropriate standard deviation is that of the $S$ trial squared-error losses. Replace the uncertainty calculation in an independent implementation, not in the supplied transcription. They are not prediction intervals for future observations and are not simultaneous confidence bands over $\mu$.''',
15:r'''\textbf{Option C.} For the formula actually plotted, half-width is $1.96\,s_{\mathrm{entries}}(\mu)/\sqrt S$ and full width is $3.92\,s_{\mathrm{entries}}(\mu)/\sqrt S$. At fixed estimated standard deviation, quadrupling $S$ halves the width. The mean can affect the estimated standard deviation indirectly; colour and legend length cannot. Because the supplied standard deviation is calculated from estimator entries, this width is not a valid MSE standard error.'''
}
formula_options=[r'$\hat\mu_{JS}=\max\left(1-\frac{d-2}{n\|\bar X\|^2},0\right)\bar X$',r'$\hat\mu_{JS}=\max\left(1-\frac{d-2}{\|\bar X\|^2},0\right)\bar X$',r'$\hat\mu_{JS}=\max\left(1-\frac{n(d-2)}{\|\bar X\|^2},0\right)\bar X$',r'$\hat\mu_{JS}=\max\left(1-\frac{d-2}{n\|\bar X\|},0\right)\bar X$']
continuation='''    plt.plot(Mu, avg_err, color = palette[0], label = "Average")
    plt.plot(Mu, JS_err, color = palette[1], label = "Weird Estimator", linestyle='--')
    plt.fill_between(Mu, np.array(avg_err) - 1.96*np.array(avg_std)/np.sqrt(S), np.array(avg_err) + 1.96*np.array(avg_std)/np.sqrt(S), color=palette[0], alpha=0.1)
    plt.fill_between(Mu, np.array(JS_err) -  1.96*np.array(JS_std)/np.sqrt(S), np.array(JS_err) + 1.96*np.array(JS_std)/np.sqrt(S), color=palette[1], alpha=0.1)
    plt.title("Monte Carlo Study of Two Estimators")
    plt.xlabel(r'True Mean $\\mu$')
    plt.ylabel("Estimated Mean-Squared Error")
    plt.legend()
    plt.show()
'''
blocks=[];pairs=[];evidence=[]
for row in pages:
    p=row['page'];text=row['text'];ident=f'poll-{p:02}'
    if p==12:
        blocks.append('\\paragraph{Poll source page 12 — plotting-code continuation}\n\\label{poll-context:12}\nNo question or answer choices are displayed on this page. The supplied continuation, with original panel line numbers, is:\n\\begin{Verbatim}[fontsize=\\small,breaklines=true,breakanywhere=true,numbers=left,firstnumber=34]\n'+continuation+'\\end{Verbatim}\n'+cite(p)+'\\sourceinfo{Results: Total number of pins 0; participant count 0. This code-only page is covered but is not counted as a practice question.}\n')
        evidence.append({'page':p,'role':'code-only','question_count':0,'code_lines':[34,42],'native_target':'poll-context:12','results':{'total_pins':0,'participants':0}})
        continue
    prefix=text.split('\nResults')[0]
    chunks=re.split(r'\n0\n',prefix)
    question=' '.join(chunks[0].split())
    options=[' '.join(x.split()) for x in chunks[1:] if x.strip() and x.strip()!='0']
    if p==3:options=formula_options
    if p==14:options=[]
    block='\\paragraph{Poll '+str(p)+'}\n% BEGIN QUESTION '+ident+'\n\\label{q:'+ident+'}\n\\textbf{Question.} '+tex(question)+'\n'
    if p in [13,14,15]:
        block='\\Needspace{22\\baselineskip}\n'+block
        block+='\\begin{center}\\includegraphics[width=0.68\\linewidth]{tutorial/figures/'+('poll13-risk-plot.png' if p==13 else 'poll-risk-plot.png')+'}\\end{center}\n'
    if options:
        block+='\\begin{enumerate}[label=\\Alph*.]\n'+''.join('\\item '+(v if p==3 else tex(v))+'\n' for v in options)+'\\end{enumerate}\n'
    else:block+='The displayed answer area has three blank slots; no option text is supplied.\n'
    block+='\\sourceinfo{Displayed option scores: '+(', '.join('0' for _ in options) if options else '0, 0, 0')+'; participant count 0.}\n'+cite(p)+'% END QUESTION '+ident+'\n% BEGIN ANSWER '+ident+'\n\\label{a:'+ident+'}\n\\textbf{Worked practice answer — not an official solution.}\n'+answers[p]+'\n'+cite(p)+'% END ANSWER '+ident+'\n'
    blocks.append(block)
    pairs.append({'question_id':ident,'answer_id':ident+'-worked','question_label':'q:'+ident,'answer_label':'a:'+ident,'question_source':SRC+'tutorials_w_c_19_10_2026.pdf','question_pages':[p],'answer_source':'independent supplementary reasoning','answer_authority':'Worked practice answer — not an official solution','option_count':len(options),'order':len(pairs)+5})
    evidence.append({'page':p,'role':'question','question_count':1,'question':question,'options':options,'native_target':'q:'+ident,'code_context_pages':list(range(1,12)) if p<=11 else [12],'score_values':[0]*len(options) if options else [0,0,0]})
(O/'poll-fragment.tex').write_text('\n'.join(blocks))
(O/'poll-evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n')
pspairs=[]
for i,ap in [(1,[1,2]),(2,[3]),(3,[4,5]),(4,[6,7])]:
    pspairs.append({'question_id':f'ps2-{i}','answer_id':f'ps2-{i}-official','question_label':f'q:ps2-{i}','answer_label':f'a:ps2-{i}','question_source':SRC+'PS2.pdf','question_pages':[i],'answer_source':SRC+'PS2_sol.pdf','answer_pages':ap,'additional_answer_source':SRC+'ps2_p4_sol.py' if i==4 else None,'additional_answer_code_lines':[1,44] if i==4 else None,'answer_authority':'Supplied official solution','order':i})
(O/'practice-pairing.json').write_text(json.dumps({'schema_version':1,'ps2_pairs':4,'question_bearing_poll_pages':14,'poll_source_pages':15,'pairs':pspairs+pairs},ensure_ascii=False,indent=2)+'\n')
print('Generated 14 poll pairs and one code-only context block.')

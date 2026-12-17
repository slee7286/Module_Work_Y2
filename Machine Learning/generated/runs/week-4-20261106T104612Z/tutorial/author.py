"""Native reconstruction. Source teaching code is data only; never executed."""
from pathlib import Path
import json,re,pymupdf
R=Path(__file__).resolve().parent.parent
O=R/'tutorial'; (O/'figures').mkdir(exist_ok=True)
code={b['id']:b for b in json.loads((O/'source-code.json').read_text())}
parts=[];pairs=[]
def cite(file,pages):
    return '\n'+''.join('\\sourcecite{\\detokenize{source/tutorials/2026-10-29_04/'+file+'}}{physical PDF p.'+str(p)+'}\n' for p in pages)
def verb(text,number=False):
    return '\n\\begin{Verbatim}[fontsize=\\small,breaklines=true,breakanywhere=true'+(',numbers=left,firstnumber=1' if number else '')+']\n'+text+'\n\\end{Verbatim}\n'
def C(page,i=1):
    b=code[f'sol-p{page}-{i}'];return '% CODE '+b['id']+'\n'+verb(b['text'])
def pair(id,title,q,a,qp,ap,supp=''):
    parts.append('\n% PAIR '+id+'\n\\Needspace{'+('38' if id=='PS3-1' else '12')+'\\baselineskip}\n\\subsubsection{'+title+'}\n% QUESTION '+id+'\n'+q+cite('ps3.pdf',qp)+'\n\\Needspace{8\\baselineskip}\n% ANSWER '+id+'\n\\noindent\\textbf{Supplied written official answer.}\\par\n'+a+cite('PS3_sol.pdf',ap)+supp+'\n% ENDPAIR '+id+'\n')
    pairs.append(dict(id=id,complete_question=q,answer=a,supplement=supp,question_source={'file':'ps3.pdf','pages':qp},answer_source={'file':'PS3_sol.pdf','pages':ap},authority='supplied written official solution; separate supplementary corrections'))
parts.append(r'''\subsection{Nearest neighbours: prediction, validation and dimensionality}
\sourceinfo{Native reconstruction of Problem Set 3 and its supplied solutions, not recovered original TeX. Both PDFs say EFDS 2025 and ``Discussed in week 4''. Authors: Jonas Lieber (Department of Economics \& Public Policy, Imperial College London; j.lieber@imperial.ac.uk) and Rishindra Melanathuru (Department of Mathematics, Imperial College London; venkata.melanathuru19@imperial.ac.uk). The folder date 29 October 2026 is provisional, not a verified timetable date. The supplied classroom PDF contains ten actual questions, not ten inferred answer keys. Its zero response/pin totals are not correct-answer indicators.}
''')
q1=r'''\textbf{Problem 1.} Consider the training data
\[
(X,Y)=\{(0.5,1),(1,0),(2,1.5),(3,4),(4,3),(5,2),(5.5,3.5)\}.
\]
Solve the following question by hand. You can use code to verify your solution.
\begin{enumerate}
\item Plot the 1-NN regression line for $x\in[0,6]$.
\item Plot the 2-NN regression line for $x\in[0,6]$.
\item Plot the 4-NN regression line for $x\in[0,6]$.
\item Compare how the smoothness of the regression function changes with $k$. How many discontinuities are there as a function of $k$?
\end{enumerate}
'''
# Crop genuine plots only, excluding question text, headers and captions.
d=pymupdf.open(R/'snapshot/source/tutorials/2026-10-29_04/PS3_sol.pdf')
# Coordinates determined from PDF image bounding boxes, not full-page screenshots.
plotboxes=[]
for pno in [0,1]:
    p=d[pno]
    for info in p.get_image_info():
        box=pymupdf.Rect(info['bbox'])
        if box.width>100 and box.height>70:
            plotboxes.append((pno,box))
for i,(pno,box) in enumerate(plotboxes,1):
    d[pno].get_pixmap(matrix=pymupdf.Matrix(2,2),clip=box).save(O/f'figures/official-knn-{i}.png')
(O/'figure-provenance.json').write_text(json.dumps([{'asset':f'tutorial/figures/official-knn-{i}.png','source':'PS3_sol.pdf','page':pno+1,'crop_pdf_points':list(box),'role':'original genuine regression plot'} for i,(pno,box) in enumerate(plotboxes,1)],indent=2))
a1='\\sourceinfo{The supplied heading reads ``Solution 1. k-means''. The actual question and all three supplied plots concern nearest-neighbour regression, not k-means.}\n'
for i,k in enumerate([1,2,4],1):
    a1+=f'\\Needspace{{15\\baselineskip}}\n\\noindent\\textbf{{Original supplied Figure {i}: {k}-Nearest Neighbor Regression Line}}\\par\n'+cite('PS3_sol.pdf',[1 if i==1 else 2])+f'\\begin{{center}}\\includegraphics[width=.64\\linewidth]{{tutorial/figures/official-knn-{i}.png}}\\end{{center}}\n'
a1+=r'''As we can see, the 1-NN regression line has 7 locally constant parts, so 6 jumps. The 2-NN regression line has 6 locally constant parts, so 5 jumps. The 4-NN regression line has 4 locally constant parts, so 3 jumps. Intuitively, we see here how 1-NN has a higher capacity than 4-NN: 1-NN can choose 7 levels and 4-NN can only choose 4. But 4-NN has more data points to take the averages over for each constant level so that the level averages should approximate the true expectation over that interval more closely.
'''
s1=r'''\paragraph{Supplementary check — not an official solution.}
For ordered inputs $x_1<\cdots<x_7$, the $k$ closest points are consecutive. A switch from window $i,\ldots,i+k-1$ to $i+1,\ldots,i+k$ occurs at $(x_i+x_{i+k})/2$. The fitted level is the mean of that window's responses.
\begin{center}\begin{tabular}{cll}\toprule
$k$ & Switch locations & Successive fitted levels\\\midrule
1 & $.75,1.5,2.5,3.5,4.5,5.25$ & $1,0,1.5,4,3,2,3.5$\\
2 & $1.25,2,3,4,4.75$ & $.5,.75,2.75,3.5,2.5,2.75$\\
4 & $2.25,3,3.75$ & $1.625,2.125,2.625,3.125$\\\bottomrule
\end{tabular}\end{center}
At an exact distance tie, a stated tie rule is needed to specify the value at the switch itself; the one-sided limits and jump counts are unchanged. For these data the count is $7-k$, $1\leq k\leq7$. In general $n-k$ is an upper bound: adjacent window averages can coincide. Increasing $k$ reduces the number of steps here; it does not make the function continuous. The original plots agree with these levels and switches.
'''
pair('PS3-1','Nearest-neighbour regression by hand',q1,a1,[1],[1,2],s1)
q2=r'''\textbf{Problem 2.} Consider the joint distribution $P_{X,Y}=P_{Y\mid X}P_X$ where $P_X$ has the linear density $f_X(x)=2x$ on $[0,1]$ and $Y$ is binary with
\[
P[Y=1\mid X=x]=\frac34\sqrt{x},\qquad x\in[0,1].
\]
Consider the following sample dataset with 8 observations.
\begin{center}\begin{tabular}{c*{8}{c}}\toprule
$X$ & 0.05 & 0.15 & 0.25 & 0.35 & 0.50 & 0.65 & 0.80 & 0.90\\
$Y$ & 0 & 1 & 0 & 0 & 1 & 0 & 1 & 1\\\bottomrule
\end{tabular}\end{center}
\begin{enumerate}
\item Compute the training error of the 1-NN classifier for 0-1 loss estimated with this data.
\item Compute the training error of the 7-NN classifier for 0-1 loss estimated with this data.
\item Compute the test error of the 1-NN classifier for 0-1 loss estimated with this data.
\item Compute the test error of the 7-NN classifier for 0-1 loss estimated with this data.
\item Estimate the test error for each of the above classifiers using leave-one-out evaluation on the training sample, under 0-1 loss.
\item Bonus: Derive the Bayes classifier for this model and its Bayes risk.
\item Interpret the results in the context of lecture 3.
\end{enumerate}
'''
a2=r'''\textbf{Solution 2. Training Error vs Test Error for k-NN and Bayes Classifier}

1-NN predicts as follows
\[
f^1(x)=\begin{cases}
0&\text{if }x\in S_0:=\bigl([0,0.1]\cup[0.2,0.425]\cup[0.575,0.725]\bigr),\\
1&\text{if }x\in S_1:=\bigl((0.1,0.2)\cup(0.425,0.575)\cup(0.725,1]\bigr).
\end{cases}
\]
7-NN predicts as follows
\[f^7(x)=\begin{cases}0&\text{if }x\leq0.475,\\1&\text{if }x>0.475.\end{cases}\]
\begin{enumerate}
\item The training error of 1-NN is 0.
\item The training error of 7-NN is $2/8$ (The observations with $X=0.15$ and $X=0.65$ are misclassified.).
\item The test error of 1-NN is, with the Law of Total Probability
\begin{align*}
P[Y\ne f^1(X)]&=P[Y\ne f^1(X)\ \&\ X\in S_1]+P[Y\ne f^1(X)\ \&\ X\in S_0]\\
&=P[Y=0\ \&\ X\in S_1]+P[Y=1\ \&\ X\in S_0]\\
&=\int_{S_1}(1-P[Y=1\mid X=x])f_X(x)\,dx+\int_{S_0}P[Y=1\mid X=x]f_X(x)\,dx\\
&=\int_{S_1}\left[1-\frac34\sqrt{x}\right]2x\,dx+\int_{S_0}\frac34\sqrt{x}\,2x\,dx\\
&=\int_{S_1}\left[2x-\frac32x^{3/2}\right]dx+\int_{S_0}\frac32x^{3/2}\,dx\\
&=\left[\left(x^2-\frac35x^{5/2}\right)\right]_{S_1}+\left[\frac35x^{5/2}\right]_{S_0}\\
&=\left[x^2-\frac35x^{5/2}\right]_{x=0.1}^{0.2}+\left[x^2-\frac35x^{5/2}\right]_{x=0.425}^{0.575}+\left[x^2-\frac35x^{5/2}\right]_{x=0.725}^{1.0}\\
&\quad+\left[\frac35x^{5/2}\right]_{x=0}^{0.1}+\left[\frac35x^{5/2}\right]_{x=0.2}^{0.425}+\left[\frac35x^{5/2}\right]_{x=0.575}^{0.725}\\
&\approx0.0211+0.07023+0.14291+0.00190+0.05992+0.11811\approx0.41423.
\end{align*}
\item We can apply the same logic to 7-NN.
\begin{align*}
P[Y\ne f^7(X)]&=P[Y\ne f^7(X)\ \&\ X\leq0.475]+P[Y\ne f^7(X)\ \&\ X>0.475]\\
&=P[Y\ne0\ \&\ X\leq0.475]+P[Y\ne1\ \&\ X>0.475]\\
&=P[Y=1\ \&\ X\leq0.475]+P[Y=0\ \&\ X>0.475]\\
&=\int_0^{0.475}P[Y=1\mid X=x]f_X(x)\,dx+\int_{0.475}^1(1-P[Y=1\mid X=x])f_X(x)\,dx\\
&=\int_0^{0.475}\frac34\sqrt{x}\,(2x)\,dx+\int_{0.475}^1\left(1-\frac34\sqrt{x}\right)(2x)\,dx\\
&=\int_0^{0.475}\frac32x^{3/2}\,dx+\int_{0.475}^1\left(2x-\frac32x^{3/2}\right)dx\\
&=\left[\frac35x^{5/2}\right]_{x=0}^{0.475}+\left[x^2-\frac35x^{5/2}\right]_{x=0.475}^{1}\\
&=\frac35(0.475)^{5/2}+\left[(1)^2-\frac35(1)^{5/2}\right]-\left[(0.475)^2-\frac35(0.475)^{5/2}\right]\\
&\approx0.36098.
\end{align*}
\item Let's first consider 7-NN. In total, the dataset has 4 0's and 4 1's. If we take out a point for testing purposes, the other 7 will vote for the opposing class so that the LOO estimate for the test error is 7/7=1. For 1-NN, 0.05, 0.15, 0.5, 0.65 are misclassified. For 0.25, one can debate, one can argue either for a mistake or not, depending on how the tie is broken. Suppose that it's classified correctly. Then the LOO estimate for the test error is 4/8. 5/8 is also possible, depending on how the tie is broken.
\item Bonus: The Bayes classifier is
\[f^*(x)=\begin{cases}0,&\text{if }x\leq\frac49,\\1,&\text{if }x>\frac49.\end{cases}\]
Using the same logic as above, the Bayes risk is
\begin{align*}
P[Y\ne f^*(X)]&=P[Y=1,X\leq\tfrac49]+P[Y=0,X>\tfrac49]\\
&=\int_0^{4/9}P[Y=1\mid X=x]f_X(x)\,dx+\int_{4/9}^1(1-P[Y=1\mid X=x])f_X(x)\,dx\\
&=\int_0^{4/9}\frac34\sqrt{x}\,(2x)\,dx+\int_{4/9}^1\left(1-\frac34\sqrt{x}\right)(2x)\,dx\\
&=\int_0^{4/9}\frac32x^{3/2}\,dx+\int_{4/9}^1\left(2x-\frac32x^{3/2}\right)dx=\frac{146}{405}\approx0.36.
\end{align*}
\item The test error of 1-NN is $\sim0.4$, much higher than its test error of 0. The LOO error estimate is way off for 1-NN, but at least we see how it is not 0. For 7-NN, the training error is below its test error. The LOO estimate for the test error is not too far off. The Bayes-classifier has the lowest risk, as expected. Since its error is 36\%, this is a pretty difficult testing problem. There is a lot of noise in the data. The test error if 7-NN is surprisingly close to the Bayes risk. We cannot get around all the noise in this example.
\end{enumerate}
'''
s2=r'''\paragraph{Supplementary verification and corrections — not an official solution.}
\begin{itemize}
\item The supplied 7-NN training-error count and named errors are correct: $.15$ and $.65$. For $x<.475$, excluding the farthest input $.90$ leaves four zeros and three ones; for $x>.475$, excluding $.05$ leaves three zeros and four ones. The printed threshold therefore agrees with direct voting.
\item The LOO 7-NN rate is $8/8=1$, not the printed denominator $7/7$, although the final value agrees. Each of eight held-out points faces all seven other labels, whose majority is its opposite.
\item For LOO 1-NN, distance ties occur at $.15$ and $.25$. Both neighbours of $.15$ have label 0, so its error is unavoidable. At $.25$ the candidates have labels 1 and 0, giving overall $5/8$ or $4/8$. The supplied two possibilities are correct. Floating-point round-off must not silently choose a mathematical tie rule.
\item In item 7, ``its test error of 0'' should read ``its training error of 0''. The assertion that the 7-NN LOO estimate is ``not too far off'' is not supported numerically: $1$ differs from $0.36098$ by about $0.63902$.
\end{itemize}
For fixed fitted classifier $g:[0,1]\to\{0,1\}$ and $\eta(x)=\frac34\sqrt{x}$, the Law of Iterated Expectations gives
\[
R(g)=\mathbb E[\mathbf1\{Y\ne g(X)\}]=\mathbb E[\eta(X)\mathbf1\{g(X)=0\}+(1-\eta(X))\mathbf1\{g(X)=1\}].
\]
At each fixed input, predicting 0 incurs conditional error $\eta(x)$ and predicting 1 incurs $1-\eta(x)$. Thus choose 1 when $\eta(x)>1/2$, equivalently $\frac34\sqrt{x}>\frac12\iff x>4/9$ on $[0,1]$.
The antiderivatives above independently give $R(f^1)=0.414220882\ldots$ (the supplied final decimal is slightly rounded differently), $R(f^7)=0.360976560\ldots$ and $R(f^*)=146/405=0.360493827\ldots$. At $x=4/9$, either Bayes label minimises the conditional error; the chosen endpoint convention has no risk effect because $X$ has a density.

\textbf{Plain-language recap.} Training error tests the fitted rule on reused labels; test risk averages fresh-label mistakes over the stated population. Choosing the more likely label at every input gives the smallest possible risk, but cannot remove the randomness in $Y$. LOO is an estimate, not a guarantee of closeness on this eight-point sample.
'''
pair('PS3-2','Training error, test risk and Bayes risk',q2,a2,[2],[3,4],s2)
q3=r'''\textbf{Problem 3. Implement k-Nearest Neighbors for Classification}

In this exercise, you’ll implement a basic version of the k-Nearest Neighbors (k-NN) algorithm for classification. Given a dataset of feature-label pairs, your goal is to classify a new data point based on the labels of its nearest neighbors.

You are given a training dataset $(X_i,Y_i)$ for $i=1,\ldots,n$, where:
\begin{itemize}
\item Each input $X_i\in\mathbb R^d$ is a $d$-dimensional feature vector.
\item Each label $Y_i\in\{0,1,\ldots,C-1\}$ is a class label.
\end{itemize}
Tasks:
\begin{enumerate}[label=(\alph*)]
\item \textbf{Distance Function:} Write a Python function to compute the distance between two vectors $x$ and $\tilde x$ using the Euclidean distance:
\[d(x,\tilde x)=\sqrt{\sum_{r=1}^d(x_r-\tilde x_r)^2}\]
(You can later extend this to other $\ell_p$ distances as a bonus.)
\item \textbf{Nearest Neighbors:} Write a function that, given a new test point $x$, computes its distances to all training points $X_i$, and returns the indices of the $k$ nearest neighbors.
\item \textbf{Majority Vote:} Using the $k$ closest training points, return the most frequent label among them (i.e., use majority vote).
\item \textbf{Complete Classifier:} Put everything together into a function:
'''+verb('def knn_classify(X_train, Y_train, x_test, k):\n    # Your code here\n    pass')+r'''This function should return the predicted label for x\_test.
\item \textbf{Try It Out:} Create a small 2D dataset with at least 2 classes and a few labeled points (e.g. 10–20). Then test your classifier with several values of $k$ (e.g. 1, 3, 5) and visualize the results.
\end{enumerate}
Bonus:
\begin{itemize}
\item Add a tie-breaking rule in case of equal votes.
\item Implement support for weighted voting: give more importance to nearer neighbors.
\item Extend the distance function to support different $p$-norms.
\end{itemize}
'''
a3=r'''\textbf{Solution 3. Implementing k-Nearest Neighbors for Classification}

\textbf{(a) Distance Function (Euclidean)} The Euclidean distance between two vectors $x,\tilde x\in\mathbb R^d$ is defined as:
\[d(x,\tilde x)=\sqrt{\sum_{r=1}^d(x_r-\tilde x_r)^2}\]
Python Implementation:
'''+C(5,1)+r'''\textbf{(b) Find Nearest Neighbors} Compute the distance of a test point to each training point and return the indices of the $k$ nearest:
'''+C(5,2)+r'''\textbf{(c) Majority Vote} Count the frequency of class labels among the $k$ nearest neighbors and return the majority:
'''+C(5,3)+r'''\textbf{(d) Complete k-NN Classifier}
'''+C(5,4)+r'''\textbf{(e) Try It Out} Create a toy dataset and classify a test point for different values of $k$:
'''+C(6,1)+r'''\textbf{Bonus (Optional Extensions)}
\begin{itemize}
\item \textbf{Tie-breaking:} Modify the vote function to resolve ties deterministically (e.g., return the smallest label).
\item \textbf{Weighted voting:} Use inverse distance weighting:
\end{itemize}
'''+C(6,2)+r'''\begin{itemize}\item \textbf{Generalized $\ell_p$ norm:}\end{itemize}
'''+C(6,3)
s3=r'''\paragraph{Supplementary implementation notes — not an official solution.}
\begin{itemize}
\item Shapes: training features $X\in\mathbb R^{n\times d}$, labels $Y\in\{0,\ldots,C-1\}^{n}$, query $x\in\mathbb R^d$, and integer $1\leq k\leq n$. Euclidean distance is scalar; the vector of all distances has shape $(n,)$. A valid $\ell_p$ norm requires $p\geq1$; $p=\infty$ uses the maximum absolute coordinate difference.
\item The supplied toy example has six points, not the suggested 10–20. Its prediction is 0 for $k=1,3,5$: the closest three labels are all 0, and a five-point vote contains three zeros and two ones.
\item Curly apostrophes in the supplied plotting strings are retained exactly, but are not valid Python string delimiters. Replace them with straight quotes in a separately edited runnable copy, not in the transcription.
\item \texttt{Counter.most\_common} resolves equal counts by encounter order, not necessarily the smallest label. Distance sorting also needs a deterministic tie rule if reproducibility is required. With multiple classes, the most frequent label is a plurality; it need not exceed half the votes.
\item The supplied inverse-distance weight uses $1/(d+10^{-5})$; this avoids division by zero but does not give exact matches exclusive priority. An alternative policy is to vote using exact matches only when any exist. Equal total weights still require a tie rule.
\end{itemize}
\Needspace{16\baselineskip}
\noindent\textbf{Supplementary computed toy example — not an official solution.}\par
\includegraphics[width=\linewidth]{tutorial/figures/supplementary-toy.png}
Twelve labelled training points satisfy the requested two-class example size. Stars mark three query points; the deterministic predictions for $k=1,3,5$ are recorded in the independent check results.
'''
pair('PS3-3','Implementing classification and weighted voting',q3,a3,[3],[5,6],s3)
q4=r'''\textbf{Problem 4. Simulating a Noisy Classification Boundary and Exploring k-Nearest Neighbors}

In this question, you’ll simulate a classification problem with a smooth and noisy decision boundary, and apply k-Nearest Neighbors (k-NN) to classify new data points.

\textbf{Background:} Imagine we want to predict whether a customer responds to a marketing campaign. Each customer is described by two features $X_1,X_2\in[0,1]$. The ground truth separating responders and non-responders is given by a smooth function $f(t)$ defined as:
\[f(t)=\frac13+\frac14\sin(3\pi t)+\frac t4\]
However, real-world data is noisy. So we simulate uncertainty in the labels using a probabilistic rule.

Tasks:
\begin{enumerate}[label=(\alph*)]
\item \textbf{Visualizing the Ground Truth} Plot the function $f(t)$ for $t\in[0,1]$ using Python. Is the function linear or nonlinear? What does its shape suggest about the classification boundary?
\item \textbf{Simulating Labels with Noise} Define the probability of a customer responding as:
\[P[Y=1\mid X_1,X_2]=\max(\mathbf1\{X_2<f(X_1)-\alpha\},\alpha)\]
where $\alpha\in[0,0.5]$ is a noise parameter.
\begin{itemize}
\item Explain in words what this rule does.
\item Why do we use the max function with $\alpha$? What could go wrong without it?
\end{itemize}
\item \textbf{Write a Simulation Function} Write a Python function that:
\begin{itemize}
\item Accepts inputs $X_1,X_2$ and a parameter $\alpha$,
\item Computes $P[Y=1\mid X_1,X_2]$,
\item Simulates a label $Y\in\{0,1\}$ using that probability.
\end{itemize}
(Hint: Use \texttt{np.random.binomial} or \texttt{np.random.rand < prob} to draw from a Bernoulli distribution. Why are these equivalent?)
\item \textbf{Generate Training and Test Sets}
\begin{itemize}
\item Generate a training dataset of $n=100$ points. Let each $(X_1,X_2)$ be sampled uniformly from $[0,1]^2$, and simulate labels using the function from (c).
\item Create a test grid of $200\times200$ points over the same space.
\end{itemize}
\item \textbf{Classify with k-NN} Use your k-NN classifier from Q2 with $k=1$ and $k=5$ to classify each point in the test grid based on the training data.
\item \textbf{Plot the Results} For each value of $k$:
\begin{itemize}
\item Show the predicted labels on the test grid (use color and opacity).
\item Overlay the training points with their true labels (use size or shape to distinguish them).
\item Optionally, plot the true boundary $f(t)$.
\end{itemize}
What differences do you observe between $k=1$ and $k=5$? Which one seems smoother or more accurate?
\item \textbf{Short Reflection} In your own words, how does increasing $k$ change the behavior of the classifier? How might this relate to ideas of overfitting and underfitting?
\end{enumerate}
Optional Bonus:
\begin{itemize}
\item Try using other values of $k$, e.g., 3 or 10. Does the decision boundary change meaningfully?
\item Visualize the classification confidence, e.g., the proportion of neighbors voting for class 1.
\end{itemize}
'''
a4=r'''\textbf{Solution 4. Simulating Classification and Model Complexity}

\textbf{(a) Plotting the function $f(t)$:} We define
\[f(t)=\frac13+\frac14\sin(3\pi t)+\frac t4,\qquad t\in[0,1]\]
The function is smooth and nonlinear. It fluctuates due to the sine term and grows gently due to the linear term.
'''+C(7,1)+r'''\textbf{(b) Understanding the probability rule:} The rule
\[P[Y=1\mid X_1,X_2]=\max(\mathbf1\{X_2<f(X_1)-\alpha\},\alpha)\]
assigns probability 1 (certainty of response) when $X_2<f(X_1)-\alpha$, but adds noise via the clipping at $\alpha$ to prevent degenerate probabilities. Without the clip, some probabilities might become exactly 0 or 1, which is not desirable for simulation.

\textbf{(c) Simulating a label:}
'''+C(7,2)+r'''\textbf{(d) Generating data and test grid:}
'''+C(7,3)+r'''\textbf{(e) k-NN Classifier:}
'''+C(8,1)+r'''\textbf{(f) Plotting predictions:}
'''+C(8,2)+r'''\textbf{(g) Discussion:} The choice of $k$ impacts the bias-variance tradeoff:
\begin{itemize}
\item Small $k$ (e.g., 1) leads to high variance (overfitting).
\item Large $k$ (e.g., 5 or more) smooths predictions but may underfit when the dataset is small or noisy.
\end{itemize}
In general:
\begin{itemize}
\item Larger $n$ (more data) allows for larger $k$.
\item Larger $\alpha$ (more noise) may benefit from larger $k$ to average out the noise.
\end{itemize}
\begin{center}\begin{tabular}{cccp{.56\linewidth}}\toprule
$n$ & $\alpha$ & Preferred $k$ & Comments\\\midrule
30 & 0.0 & 1 & Low data, low noise – small $k$ performs well\\
100 & 0.2 & 3 & More data, moderate noise – middle ground\\
1000 & 0.4 & 5 & Large data, high noise – smooth needed\\\bottomrule
\end{tabular}\end{center}
\textbf{Bonus:} Heatmaps and confidence scoring can be added by computing the proportion of neighbors voting for class 1:
'''+C(9,1)
s4=r'''\paragraph{Supplementary clarification and worked completion — not an official solution.}
\begin{itemize}
\item The literal model is asymmetric: its probability is 1 below $f(x_1)-\alpha$ and $\alpha$ elsewhere. The maximum replaces zero by $\alpha$; it does \emph{not} remove probability 1. Without the maximum, the indicator still gives valid probabilities, but labels are deterministic and there are no positive responses outside the lower region. This corrects the supplied explanation about avoiding both 0 and 1.
\item $f$ maps $[0,1]$ into $[0,1]$; $f'(t)=\frac{3\pi}{4}\cos(3\pi t)+\frac14$. For $0\leq\alpha<1/2$, the Bayes boundary is $x_2=f(x_1)-\alpha$, wherever it lies inside the square, not $f(x_1)$. At $\alpha=1/2$, both labels are optimal outside that region.
\item For $U\sim\mathrm{Uniform}[0,1)$, $\mathbf1\{U<p\}$ has success probability $p$, so it has the same Bernoulli law as a one-trial binomial draw. Two implementations need not yield the same random sequence.
\item ``Q2'' in (e) refers to a classifier implementation that actually occurs in Problem 3. The supplied example uses $k=3$, not both requested values 1 and 5. The table's preferred values are illustrative recommendations, not computed optima.
\item The independently authored deterministic experiment below uses 100 training points, a $200\times200$ grid, and $k=1,3,5,10$. It plots training labels, the nominal curve $f$, the actual probability transition $f-\alpha$, and class-1 vote proportions. Smooth-looking predictions alone do not establish lower test error.
\end{itemize}
\Needspace{18\baselineskip}
\noindent\textbf{Supplementary computed figures — not supplied artwork.}\par
\includegraphics[width=\linewidth]{tutorial/figures/supplementary-boundaries.png}
\includegraphics[width=.78\linewidth]{tutorial/figures/supplementary-confidence.png}
The class-1 vote fraction estimates local class probability; it is not automatically a calibrated confidence score. In the independently computed run, the numerical population-risk estimates are reported in the check-results table below.
'''
pair('PS3-4','Simulating asymmetric label noise',q4,a4,[4,5],[7,8,9],s4)
q5=r'''\textbf{Problem 5. Cross-Validation for k-NN Classifier}

You implemented a k-nearest neighbors classifier and explored how the performance of k-NN varies depending on the choice of $k$, the size of the training dataset $n$, and the noise level $\alpha$ in the data.

In this question, we will go one step further: rather than relying on visual inspection or manual tuning, we will use cross-validation to choose $k$ automatically.
\begin{enumerate}
\item Read the documentation of \texttt{KFold} of scikit-learn.
\item Reuse the data-generating process from Problem 4. Generate a training set of size $n=100$ using a noise level of $\alpha=0.2$. Create a plot of this dataset.
\item For a given $k\in\{1,3,5,7,9,11,13,15\}$, use 5-fold cross-validation to estimate the classification error of your k-NN classifier. Use your function from problem 2 of this problem set or \texttt{KNeighborsClassifier} from scikit-learn. Plot the result.
\item Repeat part 3. Do the 5-fold CV estimates change? Does the shape of the figure change? Briefly interpret.
\item Based on your plot, which value of $k$ minimizes the 5-fold CV error? Use this value to classify a dense test grid and visualize the prediction boundary (as in PS3).
\item Repeat the process for different values of $\alpha$, specifically $\alpha=0$, $\alpha=0.1$, $\alpha=0.3$ and $\alpha=0.4$. Does the best $k$ change with noise? Visualize your results.
\item \textbf{Multiple Hyperparameter Tuning}

Extend your cross-validation function to evaluate multiple combinations of hyperparameters:
\begin{itemize}
\item Number of neighbors: $k\in\{1,3,5,7,9\}$
\item Distance metric: "euclidean" or "manhattan"
\end{itemize}
Which is the best combination of parameters according to 5-fold CV? Which tuning parameter seems more important, metric or number of neighbors?
\end{enumerate}
'''
a5=r'''\textbf{Solution 5. Cross-Validation and Hyperparameter Tuning for k-NN}

\textbf{(a) Train-Test Split:} Split your generated dataset into a training set and a test set.
'''+C(9,2)+r'''\textbf{(b) Implement 5-Fold Cross-Validation:} Use 5-fold cross-validation to evaluate the average classification error for fixed $k$.
'''+C(9,3)+r'''\textbf{(c) Visualization:} Plot the predictions of the trained model on the test grid using the best $k$.
'''+C(9,4)+r'''\textbf{(d) Cross-Validation on the Function from PS2 Q3/Q4:} Repeat steps above using the probabilistic boundary from:
\[P[Y=1\mid X_1,X_2]=\max(\mathbf1\{X_2<f(X_1)-\alpha\},\alpha)\]
Generate labels by sampling from a Bernoulli distribution.
'''+C(10,1)+r'''\textbf{(e) Varying $k$:} Compute validation errors for various $k$.
'''+C(10,2)+r'''\textbf{(f) Comment on Best $k$:} Smaller $k$ may overfit, especially when $n$ is small or $\alpha$ is large. Larger $k$ may underfit but provide smoother boundaries. Choose the $k$ with the lowest validation error.

\textbf{(g) Hyperparameter Tuning (Optional but Recommended):} Search across:
\begin{itemize}
\item $k\in\{1,3,5,7,9\}$
\item Distance: "euclidean", "manhattan"
\item Weighting: "uniform", "distance"
\end{itemize}
'''+C(10,3)+r'''\textbf{Report and Visualize:}
\begin{itemize}
\item Plot best model’s decision boundary
\item Optionally use heatmap of validation error
\end{itemize}
\textbf{Bonus (Heatmap Example):}
'''+C(11,1)
s5=r'''\paragraph{Supplementary worked completion — not an official solution.}
\begin{itemize}
\item For each candidate, fit only on four folds and score the fifth. Here all five validation folds have 20 observations, so the mean of fold error rates equals total validation mistakes divided by 100. For unequal fold sizes these are different averaging conventions.
\item \texttt{KFold(n\_splits=5, shuffle=True, random\_state=0)} partitions row indices into five folds. It does not stratify by class. Reusing the same fixed data and random state reproduces identical estimates; changing the fold seed can change their values and ranking. A fresh data draw changes a different source of randomness.
\item The supplied solution is a partial template: its shown scan stops at 9 rather than 15; it fixes $k=3$ for the boundary without deriving it from a minimum; its metric/weight search calls an undefined \texttt{cross\_validate\_knn}; its classifier body is an ellipsis. Its heatmap averages over the omitted metric dimension by default. None of these are a verified numerical answer to the full question.
\item The references to problem 2 and PS2 Q3/Q4 are retained above; the actual generating model and classifier are Problems 4 and 3 here. Any held-out test set must stay outside tuning; a minimal CV error is not an unbiased final test-performance estimate.
\item The following deterministic experiment completes every requested $k$, noise level and metric comparison on the same fixed features and uniforms. The underlying noise model changes the probability transition as well as the labels, so the best $k$ need not rise monotonically with $\alpha$.
\end{itemize}
\Needspace{18\baselineskip}
\noindent\textbf{Supplementary computed CV curves — not an official solution.}\par
\includegraphics[width=\linewidth]{tutorial/figures/supplementary-cv.png}
\includegraphics[width=\linewidth]{tutorial/figures/supplementary-best-boundaries.png}
\input{tutorial/computed-results.tex}
'''
pair('PS3-5','Cross-validation and hyperparameter selection',q5,a5,[6],[9,10,11],s5)
q6=r'''\textbf{Problem 6. The Curse of Dimensionality}

Let $p\in\mathbb N$ be the number of features. Consider features $X\in\mathbb R^p$, where for each $j\in\{1,\ldots,p\}$, the component $X_j$ is uniformly distributed on the interval $[0,1]$. Assume the components are mutually independent. We are interested in predicting the properties of a point located at the center of the space:
\[x^*=(0.5,0.5,\ldots,0.5)\in\mathbb R^p.\]
\begin{enumerate}
\item Write a Python function that draws $n$ independent samples of such feature vectors in $\mathbb R^p$, and computes the number of neighbors (data points) within distance 0.3 of the fixed point $x^*$. Use the $\ell_\infty$ distance (maximum absolute coordinate difference) as measure of the distance of two points.
\item Write a second function that takes as input the values $n$, $p$, and $S$, performs the sampling and counting from part 1. independently $S$ times, and returns the average number of neighbors found within the specified distance.
\item Set $n=10000$ and $S=100$. Create a plot with dimension $p$ on the x-axis and the average number of neighbors (from part b) on the y-axis, for increasing values of $p$ from 1 to 30. Interpret what you see.
\item Explain, in your own words, what the “curse of dimensionality” is. How does your figure help illustrate this phenomenon?
\end{enumerate}
'''
a6=r'''\textbf{Solution 6. The Curse of Dimensionality}

We investigate how the number of neighbors near a fixed central point decays as the dimension increases. This highlights a classic challenge in high-dimensional spaces known as the “curse of dimensionality”.

\textbf{(a) Sampling and Distance Counting} We implement a function that:
\begin{itemize}
\item Draws $n$ i.i.d. samples from $[0,1]^d$
\item Computes the number of points within distance $\delta$ of $x^*=(0.5,\ldots,0.5)$, using either the $\ell_1$ or $\ell_\infty$ norm
\end{itemize}
'''+C(11,2)+r'''\textbf{(b) Repeated Sampling and Averaging} Repeat the above experiment $S$ times to obtain an average number of neighbors:
'''+C(11,3)+r'''\textbf{(c) Plotting vs Dimension} We fix $n=100$, and vary $d\in\{1,2,\ldots,20\}$. For each dimension, we compute the average number of neighbors within distance $\delta$:
'''+C(12,1)+r'''\textbf{Interpretation:} The number of neighbors close to the center drops rapidly as $d$ increases. In high dimensions, even 100 random points are unlikely to be “close” to the center.

\textbf{(d) What is the Curse of Dimensionality?} The curse of dimensionality refers to the fact that as the number of dimensions increases:
\begin{itemize}
\item Data becomes increasingly sparse.
\item Distances between points increase, hence neighbors are less comparable.
\item Neighborhood-based methods (e.g., k-NN) require exponentially (in the dimension) more data to maintain performance.
\end{itemize}
\textbf{(e) How the Plot Illustrates the Curse} As $d$ increases, the average number of neighbors within a fixed radius of the center drops toward zero. This implies that in high dimensions:
\begin{itemize}
\item Most points lie near the boundaries of the space.
\item Local information becomes hard to exploit because ”local neighborhoods” are nearly empty.
\end{itemize}
This clearly demonstrates the difficulty of using distance-based methods in high-dimensional settings without additional techniques such as dimensionality reduction.
'''
s6=r'''\paragraph{Supplementary corrected experiment — not an official solution.}
The supplied code defaults to $\ell_1$, $\delta=0.1$, $n=100$ and dimensions 1–20. These differ from the requested $\ell_\infty$, $\delta=0.3$, $n=10000$ and dimensions 1–30. Its literal code is preserved above; the independent implementation below uses the requested settings and $S=100$ independent repetitions.

Under the question's independence assumptions,
\[
\|X-x^*\|_\infty\leq0.3\iff X_j\in[0.2,0.8]\quad\text{for every }j,
\qquad q_p=P(\|X-x^*\|_\infty\leq0.3)=0.6^p.
\]
For the count $N_p$ in one repetition,
\[
N_p\sim\operatorname{Binomial}(10000,0.6^p),\quad
\mathbb E[N_p]=10000(0.6)^p,\quad
\operatorname{Var}\!\left(\frac1{100}\sum_{s=1}^{100}N_{p,s}\right)=\frac{10000(0.6)^p(1-0.6^p)}{100}.
\]
\Needspace{18\baselineskip}
\noindent\textbf{Supplementary computed figure — actual simulation and analytical expectation.}\par
\includegraphics[width=.86\linewidth]{tutorial/figures/supplementary-dimensions.png}
\input{tutorial/dimension-results.tex}
To retain an expected $m$ neighbours at this radius requires $n=m/0.6^p$: sample size grows exponentially with dimension. Under $\ell_\infty$, distance is bounded by $0.5$ at the centre; it approaches that bound rather than growing without limit. ``Near the boundaries'' means that at least one coordinate is close to a face, not that every coordinate is close to its endpoint.

\textbf{Plain-language recap.} Each extra independent coordinate imposes another 60\%-probability requirement. Multiplying these probabilities empties the fixed neighbourhood rapidly, so local averaging needs much more data.

\paragraph{Independent runnable check implementation.}
The following implementation is supplementary, deterministic and not supplied course code. It is the implementation exercised by the local verifier; it implements the question's sampling/counting and the classification/CV completions without executing any transcribed code.
\VerbatimInput[fontsize=\small,breaklines=true,breakanywhere=true]{tutorial/independent-checks.py}
'''
pair('PS3-6','Local sample density in high dimensions',q6,a6,[7],[11,12],s6)
# Polls: all ten pages are genuinely question-bearing. Raster wording transcribed after visual inspection.
polls=[
('Consider the line:','X = np.random.rand(n, 2)','What does X contain, and what is its dimension?',[
'An array with 2 rows and $n$ columns, containing $n$ observations.',
'An array with $n$ rows and 2 columns, containing the class labels and predicted probabilities.',
'An array with $n$ rows and 2 columns, containing two features for each observation, with values sampled uniformly from $[0,1)$.',
'An array with $n$ elements, each representing the Euclidean distance between two observations.'],
'C. The shape is $(n,2)$: rows are observations and columns are the two features. Each entry is a uniform draw on $[0,1)$.',True),
('Consider the expression','X[:, 1] < f(X[:, 0]) - alpha',r'What do \texttt{X[:,1]} and \texttt{X[:,0]} represent?',[
r'\texttt{X[:,1]} contains the second feature for every observation, and \texttt{X[:,0]} contains the first feature for every observation.',
r'\texttt{X[:,1]} contains the second observation, and \texttt{X[:,0]} contains the first observation.',
r'\texttt{X[:,1]} contains the class labels, and \texttt{X[:,0]} contains the predicted labels.',
r'\texttt{X[:,1]} contains the first feature, and \texttt{X[:,0]} contains the second feature.'],
'A. A colon selects all rows; the second index selects a zero-indexed column. Each result has shape $(n,)$.',True),
(r'Consider the following code, with \texttt{alpha = 0.2}:','probs = np.maximum(\n    (X[:, 1] < f(X[:, 0]) - alpha).astype(float),\n    alpha\n)',r'Which values can appear in \texttt{probs}?',[
'Either 1.0 when the condition is true or 0.2 when the condition is false.',
'Only 0.0 and 1.0, because a comparison always produces a Boolean value.',
r'Only 0.0 and 0.2, because \texttt{np.maximum} replaces ones with \texttt{alpha}.',
'Only 0.2 and 0.5, because the maximum operation caps the probabilities.'],
'A. The comparison becomes 0.0 or 1.0; taking its elementwise maximum with 0.2 gives 0.2 or 1.0. This operation floors, rather than caps, the probability.',True),
('Consider the following line:','Y = (np.random.rand(n) < probs).astype(int)','Which statement best describes what it does?',[
'It assigns label 1 exactly when the second feature is above the decision boundary.',
r'It rounds each value in \texttt{probs} to the nearest integer and uses that as the label.',
r'It generates binary labels randomly, with the probability of class 1 for each observation given by its corresponding value in \texttt{probs}.',
'It assigns each observation the majority label among its nearest neighbours.'],
'C. For each row, comparing a fresh uniform draw with its probability produces a Bernoulli label. This needs a length-$n$ probability vector with entries in $[0,1]$.',True),
('Consider the following code:','kf = KFold(\n    n_splits=5,\n    shuffle=True,\n    random_state=1\n)','What do these arguments control?',[
'The number of neighbours, whether labels are shuffled, and the number of observations.',
r'The proportion of observations used for validation, the model’s predictions, and the selected value of $k$.',
'The number of classes, whether each fold has exactly the same class proportions, and the number of repetitions.',
'The number of folds, whether observations are shuffled before splitting, and the reproducibility of the shuffled split.'],
'D. Five folds are formed after a reproducible shuffle of row indices. This is not stratification, repeated CV or a choice of neighbour count.',True),
('Consider the loop header:','for train_idx, val_idx in kf.split(X):',r'What are \texttt{train\_idx} and \texttt{val\_idx}?',[
'The actual feature values in the training set and the actual labels in the validation set.',
'Arrays of row indices identifying the observations assigned to the training and validation sets in the current fold.',
'The predicted labels for the training and validation sets.',
'The indices of the nearest and farthest neighbours of each observation.'],
'B. The arrays are row indices, not feature values or labels. Indexing the same rows in X and y preserves feature–label pairing.',False),
('7. Consider the function:','def cross_validate_knn(X, y, k, folds=5):\n    kf = KFold(n_splits=folds, shuffle=True, random_state=1)\n    errors = []\n    for train_idx, val_idx in kf.split(X):\n        X_tr, X_val = X[train_idx], X[val_idx]\n        y_tr, y_val = y[train_idx], y[val_idx]\n        model = KNeighborsClassifier(n_neighbors=k)\n        model.fit(X_tr, y_tr)\n        preds = model.predict(X_val)\n        err = 1 - accuracy_score(y_val, preds)\n        errors.append(err)\n    return np.mean(errors)','What is the main objective of this function?',[
'To estimate the classification error for a specified $k$ by averaging validation errors across the folds.',
'To fit one classifier on the full dataset and calculate its training error.',
'To calculate the theoretical Bayes risk from the conditional distribution of $Y$ given $X$.',
'To select the best value of $k$ automatically without evaluating other candidate values.'],
'A. Each fold yields one held-out error for the fixed supplied k, then the function averages those errors. Selecting k requires an outer comparison across candidate values.',True),
('8. Consider the expression:','np.linspace(0, 1, 300)','What does it return?',[
'A sequence from 0 to 1 in increments of exactly 0.01, containing 101 values.',
'An array of 300 randomly sampled values between 0 and 1.',
'An array of 300 equally spaced values between 0 and 1, including both endpoints.',
'An array containing 300 coordinate pairs whose entries sum to 1.'],
'C. There are 300 values and 299 intervals, so the step is $1/299$, not 0.01. The shape is $(300,)$.',True),
('9. Consider the following code:','xx, yy = np.meshgrid(\n    np.linspace(0, 1, 300),\n    np.linspace(0, 1, 300)\n)',r'What does \texttt{np.meshgrid} return here?',[
'Two one-dimensional arrays, each containing 300 values from the original dataset.',
'Two two-dimensional arrays, each of shape $(300,300)$, encoding the $x$- and $y$-coordinates of all combinations of the coordinate values.',
'One array containing the training features and another containing the training labels.',
'One array of shape $(90{,}000,2)$ containing coordinate pairs and one array of shape $(300,300)$ containing predicted labels.'],
'B. Default xy indexing gives two coordinate matrices. Every pair of the two one-dimensional input coordinates occurs once; there are no labels or predictions at this stage.',True),
('Consider the following line:','grid = np.c_[xx.ravel(), yy.ravel()]',r'What is contained in \texttt{grid}?',[
'The original 100 training observations arranged into two columns.',
'A two-dimensional array of shape $(300,300)$ containing predicted classes.',
'A one-dimensional array of 90,000 distances from grid points to their nearest training observations.',
'A two-dimensional array of shape $(90{,}000,2)$, with each row containing one $(x,y)$ coordinate pair from the grid.'],
'D. Each ravelled matrix contains 90,000 entries; column concatenation makes 90,000 rows and two columns. Matching flattening order preserves coordinate pairs.',True)
]
parts.append(r'''\subsection{Classroom practice: array shapes, simulation and cross-validation}
\sourceinfo{All ten classroom pages contain a prompt and four complete alternatives. No standalone code-only or introductory classroom page occurs in this particular file. Code is transcribed natively; source line numbers are retained where shown. Poll response/pin totals are zero on every page and are recorded as non-answer metadata, not used as a key. No supplied official classroom answer is present.}
''')
for i,(intro,c,question,opts,answer,number) in enumerate(polls,1):
    id=f'POLL-{i}'
    q=intro+'\n'+verb(c,number)+question+'\n\\begin{enumerate}[label=\\Alph*.]\n'+''.join('\\item '+v+'\n' for v in opts)+'\\end{enumerate}\n'
    block='\n% PAIR '+id+'\n\\Needspace{'+('38' if i==7 else '28')+'\\baselineskip}\n\\begin{minipage}{\\linewidth}\n\\subsubsection{Classroom question '+str(i)+'}\n% QUESTION '+id+'\n'+q+'\n% ANSWER '+id+'\n\\noindent\\textbf{Worked practice answer — not an official solution.}\\par\n'+answer+cite('tutorial_w_c_26_10_26_-_ml.pdf',[i])+'\\end{minipage}\n% ENDPAIR '+id+'\n'
    parts.append(block)
    pairs.append(dict(id=id,complete_question=q,answer=answer,code=c,options=opts,source_line_numbers=number,question_source={'file':'tutorial_w_c_26_10_26_-_ml.pdf','pages':[i]},answer_source={'kind':'independent check implementation','file':'tutorial/independent-checks.py'},authority='Worked practice answer — not an official solution'))
body=''.join(parts)
body=body.replace(r'\VerbatimInput[fontsize=\small,breaklines=true,breakanywhere=true]{tutorial/independent-checks.py}',verb((O/'independent-checks.py').read_text().rstrip()))
body=body.replace('j.lieber@imperial.ac.uk',r'\nolinkurl{j.lieber@imperial.ac.uk}').replace('venkata.melanathuru19@imperial.ac.uk',r'\nolinkurl{venkata.melanathuru19@imperial.ac.uk}')
body=body.replace(r'\texttt{KNeighborsClassifier}',r'\linebreak\texttt{KNeighborsClassifier}')
body=re.sub(r'(\\includegraphics\[[^\]]*\]\{[^}]*\})',r'\1\\par',body)
(O/'body.tex').write_text(body)
for p in pairs:
    ident=p['id']
    p['rendered_question_tex']=body.split('% QUESTION '+ident+'\n',1)[1].split('% ANSWER '+ident+'\n',1)[0]
    p['rendered_answer_tex']=body.split('% ANSWER '+ident+'\n',1)[1].split('% ENDPAIR '+ident+'\n',1)[0]
(O/'practice-pairing.json').write_text(json.dumps({'ordered_ids':[p['id'] for p in pairs],'pair_count':len(pairs),'pairs':pairs},ensure_ascii=False,indent=2))
# Coverage is source pages, not pair count.
coverage=[]
for f,n in [('ps3.pdf',7),('PS3_sol.pdf',12),('tutorial_w_c_26_10_26_-_ml.pdf',10)]:
    mapping= {'ps3.pdf':[[1],[2],[3],[4],[4],[5],[6]],'PS3_sol.pdf':[[1],[1],[2],[2],[3],[3],[4],[4],[4,5],[5],[5,6],[6]]}.get(f)
    for p in range(1,n+1):
        ids=[f'POLL-{p}'] if mapping is None else [f'PS3-{i}' for i in mapping[p-1]]
        coverage.append({'file':f,'physical_page':p,'pairs':ids,'inspected_text':True,'inspected_render':True,'role':'question' if f=='ps3.pdf' else 'supplied solution' if f=='PS3_sol.pdf' else 'raster question/code/options','action':'native full question/answer transcription; genuine plots cropped only','response_pin_total':0 if mapping is None else None})
obligations={ 'PS3-1':['1-NN plot','2-NN plot','4-NN plot','smoothness and jump count'], 'PS3-2':['training 1-NN','training 7-NN','test 1-NN','test 7-NN','LOO both','bonus Bayes classifier/risk','interpretation'], 'PS3-3':['(a) Euclidean','(a) bonus other lp','(b) nearest indices','(c) majority','(d) complete classifier','(e) 2D data/classify/visualise','bonus ties','bonus weights','bonus p norms'], 'PS3-4':['(a) curve plot/nonlinearity','(b) rule explanation/max','(c) simulate and Bernoulli equivalence','(d) n100/test200x200','(e) k1 and k5','(f) predictions/training/boundary/comparison','(g) reflection','bonus k3/k10','bonus confidence'], 'PS3-5':['1 KFold documentation semantics','2 n100 alpha.2 plot','3 all eight k CV/error plot','4 repeat CV','5 minimiser/grid','6 alpha0/.1/.3/.4','7 both metrics/all five k and importance'], 'PS3-6':['1 count n/p/radius.3/linfinity','2 S independent averages','3 n10000/S100/p1-30 plot','4 curse explanation'] }
(O/'coverage.json').write_text(json.dumps({'status':'passed','source_page_count':29,'ps3_complete_problem_count':6,'classroom_actual_question_count':10,'practice_pair_count':16,'pages':coverage,'obligations':obligations,'provenance':{'pdf_edition_label':'EFDS 2025','folder_date':'2026-10-29','folder_date_status':'provisional, not verified timetable','standalone_python_supplied':False,'misleading_heading':'PS3_sol.pdf p.1 Solution 1. k-means; paired by complete actual question wording'}},indent=2))
issues=[('PS3_sol.pdf',[1],'misleading k-means heading','actual nearest-neighbour question/plots aligned; full-edition provenance'),('PS3_sol.pdf',[4],'LOO 7/7 denominator, training/test typo, LOO closeness interpretation','literal supplied wording retained; visible mathematical corrections'),('PS3_sol.pdf',[6,8,9,10,11,12],'curly quotes in supplied Python strings','preserved, never executed; runnable independent implementation separate'),('PS3_sol.pdf',[7],'max does not exclude probability one','visible asymmetric-noise clarification'),('ps3.pdf',[4,6],'incorrect Q2/problem2 classifier cross-reference','preserved and clarified as Problem3'),('PS3_sol.pdf',[8],'only k3 supplied vs requested k1/k5; preferred table unverified','supplementary deterministic requested comparisons'),('PS3_sol.pdf',[9,10,11],'CV solution incomplete: no scan11-15/no numeric selected optimum/undefined CV helper/ellipsis; heatmap collapses metric','supplementary full candidate,noise,metric completion'),('PS3_sol.pdf',[11,12],'dimension settings differ from question','supplementary exact requested experiment'),('tutorial_w_c_26_10_26_-_ml.pdf',list(range(1,11)),'no supplied official classroom answers','all answers visibly non-official and independently checked')]
(O/'review-gaps.json').write_text(json.dumps({'status':'passed','unresolved_blocking_issues':[],'review_items':[{'source':f,'physical_pages':ps,'issue':issue,'resolution':res,'note_anchor':('POLL-' if f.startswith('tutorial_') else 'PS3-') } for f,ps,issue,res in issues],'parent_required':['compile both tutorial editions and combined editions','check final printable code characters in integrated PDFs','map review items to final physical pages','inspect all final rendered pages'],'source_limits':['No recording or spoken classroom answers supplied in this bounded tutorial corpus.','KFold semantics explained; no external documentation added to bounded source evidence.']},indent=2))
print('Wrote body, 16 paired questions, coverage of 29 source pages; plot crops',len(plotboxes))

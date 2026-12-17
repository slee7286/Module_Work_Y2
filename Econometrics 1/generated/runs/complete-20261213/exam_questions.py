"""Reuse confirmed native text while preserving every exam-specific difference."""
from pathlib import Path
import re
r=Path(__file__).resolve().parent
exam=r/'11-exam'
labels=['The rank of the earnings regression','Poisson complaints and shared access','Choosing controls for a lottery study','Independence of irrelevant alternatives','Bonuses, fixed effects and the Mundlak test','Holiday demand and marginal effects']
intro=r'''\textbf{Simon Quinn · Econometrics I: Example Exam}\par\medskip
Students must answer: (i) one question from Part A (‘algebraic questions’); (ii) one question from Part B (‘discussion questions’); and (iii) one question from Part C (‘coding questions’).
\sourcecite{paper}{p. 1, instructions}

\medskip
\begin{center}
\begin{tabular}{@{}lllr@{}}
\toprule
Part & Question & Method to practise & Page\\\midrule
'''
rows=[('A','Earnings','Rank and identification'),('A','Complaints','Maximum likelihood'),('B','Lottery','DAGs and adjustment'),('B','Choice sets','Odds ratios and substitution'),('C','Bonuses','Panel estimators'),('C','Holidays','Reading logit and LPM output')]
for i,(part,topic,skill) in enumerate(rows,1):intro+=rf'{part} & \hyperref[exam:{i}]{{{i}. {topic}}} & {skill} & \pageref{{exam:{i}}}\\'+'\n'
intro+=r'''\bottomrule
\end{tabular}
\end{center}
\medskip
\textbf{Practising the paper.} Pick one question in each part. Write your answer before turning the page. For coding questions, read the entire console output before attempting the subparts. Each solution begins on a new page. The worked answers follow the supplied suggested answers; extra checks and qualifications are labelled separately.
\sourcecite{key}{p. 1, suggested sketch answers}

\subsubsection*{Where the exam differs from class practice}
\begin{itemize}
\item \textbf{Algebra.} Q1 asks about a population coefficient and Q2 counts staff members, not firms. In each, state the assumption that makes the key step valid.
\item \textbf{Discussion.} In Q3(c), consider time since ticket purchase, not yacht ownership. Q4 is not a scheduled tutorial question. Use Lecture 10 to distinguish a change in choice probabilities from a change in relative odds.
\item \textbf{Coding.} Q5 asks whether the slopes differ, not just whether each is significant. In Q6 use the exam's printed intercept test. Keep the scale of each coefficient explicit.
\end{itemize}
\sourcecite{paper}{pp. 2--9, questions and output}
\ifcsname r@practice:6\endcsname
\medskip\textbf{Related practice:} \hyperref[practice:1]{Class 6, earnings} $\cdot$ \hyperref[practice:2]{Class 8, counts} $\cdot$ \hyperref[practice:3]{Class 5, controls} $\cdot$ \hyperref[lecture:10]{Lecture 10, choice} $\cdot$ \hyperref[practice:5]{Class 6, bonuses} $\cdot$ \hyperref[practice:6]{Class 9, logit}.
\fi
'''
# Standalone paper uses the paper and answer key; the crosswalk is supplementary.
for i,(week,person,pages) in enumerate([(6,'Alex','p. 2'),(8,'Lauren','p. 3'),(5,'Rachel','p. 4'),(10,'','p. 5'),(6,'Karima','pp. 6--7'),(9,'Gertrude','pp. 8--9')],1):
    if person:
        old=(r/f'{week:02}-class/body.tex').read_text(); q=old[old.index(person+' is '):].split('\\sourcecite{')[0].strip()
        q=re.sub('(?m)^%.*\n','',q).replace('\\roman','\\alph')
        assert q.count('\\item')==[6,5,5,0,5,5][i-1]
        q=r'\textit{(Week '+str(week)+' tutorial)} '+q
    else:
        q='\\textit{(Not scheduled for any tutorial)} What is meant by the term ‘Independence of Irrelevant Alternatives’? Explain how the Multinomial Logit model has this property. Discuss the advantages and disadvantages of the Multinomial Logit model for describing choice data.'
    if i==1: q=q.replace('\\hat\\beta_2=0.1','\\beta_2=0.1').replace(r'\varepsilon_i,\]',r'\varepsilon_i,\tag{1}\]')
    if i==2: q=q.replace('250 firms','250 staff members').replace('she also estimates','she estimates').replace('discussing his results','discussing her results')
    if i==3:
        q=q.replace('has booked an overseas holiday since the outcome of the lottery','has gone on an overseas holiday since the lottery').replace('a dummy for whether -- prior to the lottery -- respondent $i$ owned a luxury yacht','the number of days that have passed since respondent $i$ bought their lottery ticket').replace('prior to winning the lottery. Do you agree with Chris?', 'prior to the lottery. Do you agree with Daniela?').replace('what Ela means.', 'what Ela might mean.')
    if i==5:q=q.replace('is different from','is different between').replace('signficant','significant').replace('question.[','question. [')
    if i==6:
        q=q.replace('9.97 2.11e-23','9.35 8.58e-21');assert '8.58e-21' in q
    if i in (5,6):q=q.replace('\\Needspace{34\\baselineskip}','\\clearpage\n\\textbf{Question '+str(i)+' · R commands and output}\\par')
    part=rows[i-1][0]
    content='\\clearpage\n\\subsection{Part '+part+' · Q'+str(i)+': '+labels[i-1]+'}\\label{exam:'+str(i)+'}\n'+q+'\n\\sourcecite{paper}{'+pages+', Q'+str(i)+'}\n\\clearpage\n'
    p=exam/f'q{i}.tex'
    if not p.exists():p.write_text(content)
    intro+=f'\\input{{q{i}.tex}}\n\\input{{a{i}.tex}}\n'
if not (exam/'body.tex').exists():(exam/'body.tex').write_text(intro)

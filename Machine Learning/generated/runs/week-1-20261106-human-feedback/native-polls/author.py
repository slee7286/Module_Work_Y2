#!/usr/bin/env python3
"""Reproduce 43 poll pages using native text plus plot-only artwork.
Run with module-knowledge/.venv/bin/python. Does not execute teaching code.
"""
from pathlib import Path
import hashlib,json,re
import pymupdf as fitz
from PIL import Image
ROOT=Path(__file__).resolve().parent
RUN=ROOT.parent
REL='source/tutorials/2026-10-08_01/Tutorial 1, numpy cheatsheet, problem sheet 0.pdf'
PDF=RUN/'snapshot'/REL
CODE={
1:(1,'''import numpy as np
n = 2000
p = 5

X = np.random.normal(
    loc=0,
    scale=1,
    size=(n, p)
)

a = np.ones((n, 1))
b = np.zeros((n, 1))'''),
4:(3,'''import numpy as np
beta = np.linspace(0, p-1, p)

beta_col = beta.reshape(p, 1)

print(beta.shape)
print(beta_col.shape)
'''),
6:(21,'''n = 2000
error = np.random.normal(
    loc=0,
    scale=1,
    size=(n, 1)
).flatten()

y = np.matmul(X, beta) + error'''),
8:(30,'''a = np.arange(1, 4)
b = np.arange(4, 7)

dot_ab = np.dot(a, b)
inner_ab = np.inner(a, b)
matmul_ab = np.matmul(a, b)'''),
10:(37,'''X.shape
# (2000,5)

y.shape
# (2000,)

Xt = X.T

A = Xt @ X
b = Xt @ y'''),
12:(48,'''betahat = np.linalg.solve(
    X.T @ X,
    X.T @ y
)'''),
13:(53,'''betahat = np.linalg.solve(
    X.T @ X,
    X.T @ y
)'''),
14:(58,'''X = np.random.normal(0, 1, size=(n,p))

beta = np.linspace(0, p-1, p).reshape(p,1)

error = np.random.normal(
    0, 1, size=(n,1)
)

y = X @ beta + error
'''),
15:(68,'''n = 2000
p = 5

X = np.random.normal(
    0, 1, size=(n,p)
)

beta = np.linspace(
    0, p-1, p
)

error = np.random.normal(
    0, 1, size=(n,1)
).flatten()

y = X @ beta + error

betahat = np.linalg.solve(
    X.T @ X,
    X.T @ y
)'''),
16:(1,'''def function(lst):
    for i in range(len(lst)):
        for j in range(len(lst)-1-i):
            if lst[j] > lst[j+1]:
                lst[j], lst[j+1] = lst[j+1], lst[j]
            else:
                pass
    return lst'''),
21:(1,'''predictions = [210, 180, 250]
data = [200, 200, 240]
def loss_function(predictions,data):
    loss_fun = 0
    for i in range(len(data)):
        loss_fun += (predictions[i]-data[i])**2/len(data)
    return loss_fun
# print(loss_function(predictions,data))

def average_squared_loss(predictions,targets):
    loss = 0
    for i in range(len(data)):
        loss += (predictions[i]-targets[i])**2/len(targets)
    return loss'''),
27:(1,'''mu = np.array([0, 0])

sigma_1 = np.array([[2, 0],
                    [0, 1]])

sigma_2 = np.array([[2, 0.9],
                    [0.9, 1]])

eigenvalues_1, eigenvectors_1 = np.linalg.eigh(sigma_1)
eigenvalues_2, eigenvectors_2 = np.linalg.eigh(sigma_2)

sample_mult_1 = np.random.multivariate_normal(mu, sigma_1, 1000)
sample_mult_2 = np.random.multivariate_normal(mu, sigma_2, 1000)

x1, y1 = sample_mult_1[:, 0], sample_mult_1[:, 1]
x2, y2 = sample_mult_2[:, 0], sample_mult_2[:, 1]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
ax1.scatter(x1, y1, alpha=0.5)
ax1.set_aspect('equal')
ax2.scatter(x2, y2, alpha=0.5)
ax2.set_aspect('equal')
plt.show()''')}
MAP={**{p:1 for p in range(1,4)},4:4,5:4,6:6,7:6,8:8,9:8,10:10,11:10,12:12,13:13,14:14,15:15,**{p:16 for p in range(16,21)},**{p:21 for p in range(21,27)},**{p:27 for p in [27,28,29,30,33]}}
MEDICAL=r'''\textbf{2.8\quad Conditional Probability (Diagnostic Testing)}

A medical test for a rare disease is 99\% accurate. The disease affects only 0.1\% of the
population.

You are given:
\begin{itemize}[nosep]
\item $P(\text{Positive}\mid\text{Has Disease})=0.99$ (Sensitivity)
\item $P(\text{Negative}\mid\text{No Disease})=0.99$ (Specificity)
\item $P(\text{Has Disease})=0.001$
\end{itemize}
\textbf{Question:} If someone tests positive, what is the probability they actually have the
disease?

\textbf{Reminder:} Conditional probability is calculated using:
\[P(A\mid B)=\frac{P(A\cap B)}{P(B)}\]
\textbf{Steps to Follow:}
\begin{enumerate}[nosep]
\item Let:
\begin{itemize}[nosep]
\item Has Disease: the event that a person has the disease
\item Positive: the event that they test positive
\end{itemize}
\item You are asked to compute $P(\text{Has Disease}\mid\text{Positive})$
\item Think through:
\begin{itemize}[nosep]
\item What is $P(\text{Has Disease}\cap\text{Positive})$?
\item Use the law of total probability to calculate $P(\text{Positive})$?
\item Is the result close to 0.99, 0.5, or much lower?
\end{itemize}
\end{enumerate}
\textbf{Bonus:}
\begin{itemize}[nosep]
\item Why might this result be surprising despite the test being 99\% accurate?
\item What does this teach us about interpreting results for rare events?
\end{itemize}'''
def esc(s):
    # Literal characters remain literal; no correction of malformed options.
    d={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','—':r'\textemdash{}','×':r'\(\times\)','μ':r'\(\mu\)','Σ':r'\(\Sigma\)','∣':r'\(\mid\)','\u200b':'','\xa0':'~'}
    return ''.join(d.get(c,c) for c in s)
def native_lines(s):return r'\newline '.join(esc(t) for t in s.splitlines())
def extract(p):
    lines=[line for b in p.get_text('dict')['blocks'] if 'lines' in b for line in b['lines']]
    prompt=[];opts=[[] for _ in range(4)];scores=[]
    for l in lines:
        x,y,x1,y1=l['bbox'];s=''.join(t['text'] for t in l['spans'])
        if x>500 and y<250:prompt.append((y,x,s))
        if x>500 and y>645 and max(t['size'] for t in l['spans'])>5:
            # A PDF text line can merge adjacent option columns (notably p.14).
            groups={}
            for span in l['spans']:
                if not span['text'].strip():continue
                sx=span['bbox'][0]
                idx=0 if sx<740 else 1 if sx<950 else 2 if sx<1170 else 3
                groups.setdefault(idx,[]).append(span['text'])
            for idx,parts in groups.items():opts[idx].append((y,x,''.join(parts)))
        if 560<y<630 and s.strip()=='0':scores.append(0)
    return '\n'.join(s for y,x,s in sorted(prompt)),['\n'.join(s for y,x,s in sorted(v)) for v in opts if v],scores

def main():
    doc=fitz.open(PDF);ledger=[];blocks=[];inventory=json.loads((ROOT/'image-inventory.json').read_text())
    # The sole embedded plot is exactly artwork, not a code or question image.
    asset=ROOT/'assets';asset.mkdir(exist_ok=True)
    im=Image.open(ROOT/'renders/p31-image1.png');box=(115,95,1340,510)
    out=asset/'scatter-pair.png';im.crop(box).save(out)
    for number,page in enumerate(doc,1):
        prompt,opts,scores=extract(page)
        row={'source_page':number,'prompt':prompt,'options':opts,'scores':scores,'score_interpretation':'raw response scores, not an answer key','native':True,'visual_review':'original rendered page inspected; unique raster context enlarged and manually transcribed','source_render':f'renders/page-{number:02d}.png','source_render_sha256':hashlib.sha256((ROOT/f'renders/page-{number:02d}.png').read_bytes()).hexdigest(),'literal_preservation':True,'figures':[]}
        context_image=inventory[number-1]['images'][0 if number==1 else 1]
        context_path=Path(context_image['path'])
        row['original_embedded_context']={'path':str(context_path.relative_to(ROOT)),'sha256':hashlib.sha256(context_path.read_bytes()).hexdigest(),'pdf_rectangles':context_image['rects'],'treatment':'native code' if number in MAP else 'plot-only crop' if number in [31,32] else 'native problem text and mathematics'}
        b=[f'% BEGIN ORIGINAL POLL PAGE {number}',f'\\paragraph{{Tutorial 1 poll, original PDF page {number}.}}',r'{\small\textsf{Mentimeter (Menti)}}\par',native_lines(prompt),r'\par\medskip']
        if number in MAP:
            start,code=CODE[MAP[number]]
            row['code']={'text':code,'first_displayed_line':start,'last_displayed_line':start+len(code.split('\n'))-1,'verification':'manual visual comparison of unique raster code panel; original identifiers, operations, comments and line breaks retained; code not executed'}
            b.extend([r'{\fontsize{9}{10.5}\selectfont',r'\begin{verbatim}',code,r'\end{verbatim}',r'}'])
        else:row['code']=None
        if number>=34:
            row['context']='Complete native reproduction of embedded diagnostic-testing problem 2.8, including formula, steps and bonus bullets.'
            b.extend([r'{\fontsize{9}{10.2}\selectfont',MEDICAL,r'}\par\medskip'])
        if number in [31,32]:
            original=inventory[number-1]['images'][1]
            fig={'path':'native-polls/assets/scatter-pair.png','sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'embedded_source_image':f'renders/p{number:02d}-image1.png','embedded_source_image_sha256':hashlib.sha256((ROOT/f'renders/p{number:02d}-image1.png').read_bytes()).hexdigest(),'crop_pixels':box,'source_image_size':list(im.size),'source_page_rectangle':original['rects'][0],'contains':'only two scatterplots with numeric ticks; no code, questions or options','axis_titles':None,'plot_titles':None}
            row['figures']=[fig]
            b.extend([r'\begin{center}',r'\includegraphics[width=\linewidth]{native-polls/assets/scatter-pair.png}',r'\end{center}'])
        if number not in [16,26]:b.append(r'\textbf{Results}\par')
        if opts:
            b.extend([r'\textbf{Options (original left-to-right order).}',r'\begin{enumerate}[label=\arabic*.,leftmargin=*,itemsep=2pt,parsep=0pt]'])
            for opt in opts:b.append(r'\item{} '+native_lines(opt)+r'\quad\textit{Score: 0}')
            b.extend([r'\end{enumerate}',r'{\footnotesize Scores reproduce the displayed poll results; they are not an answer key.}\par'])
        elif scores:
            b.append(r'{\footnotesize Displayed response score: 0. The original option field is blank; this is not an answer key.}\par')
        # Native Results table reproduces the source's small repeated text table.
        # Duplicate wording is represented once above, retaining its raw zero per option.
        b.append('\\sourcecite{\\detokenize{'+REL+'}}{physical PDF p.'+str(number)+'}')
        b.append(f'% END ORIGINAL POLL PAGE {number}')
        blocks.append('\n'.join(b));ledger.append(row)
    (ROOT/'body.tex').write_text('\n\\clearpage\n'.join(blocks)+'\n')
    (ROOT/'coverage.json').write_text(json.dumps({'source':REL,'source_sha256':hashlib.sha256(PDF.read_bytes()).hexdigest(),'expected_pages':43,'reconstruction':'Native editable reproduction, not recovered original TeX. Duplicate invisible/tiny result table wording consolidated into displayed options with original scores. Raster context/code fully transcribed.','pages':ledger},indent=2,ensure_ascii=False)+'\n')
    (ROOT/'code-transcriptions.json').write_text(json.dumps({str(k):{'first_line':v[0],'code':v[1]} for k,v in CODE.items()},indent=2)+'\n')
    (ROOT/'medical-context.tex').write_text(MEDICAL+'\n')
if __name__=='__main__':main()

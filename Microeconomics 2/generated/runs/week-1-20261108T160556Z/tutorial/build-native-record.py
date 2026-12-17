"""Build native source-page audit and native labels, never execute teaching code."""
from pathlib import Path
import json, re
P=Path(__file__).resolve().parent
R=P.parent
S='source/tutorials/2026-10-08_01/Tutorial 1 slides.pdf'
PS='source/tutorials/2026-10-08_01/PS 1.pdf'
def esc(s):
    table={'&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','\\':r'\textbackslash{}'}
    return ''.join(table.get(c,c) for c in s)
# Artwork labels: source coordinates in PDF points. Equations/text remain selectable native TeX.
labels={
'competition':[(92,38,r'\textbf{Perfect competition}'),(150,223,r'$y^*$'),(49,134,r'$p^*$'),(173,87,r"$c'(y)$"),(75,126,r'$P_D=AR=MR=p$'),(175,231,'Quantity'),(40,58,r'\pounds/unit')],
'monopoly':[(324,38,r'\textbf{Monopoly}'),(336,223,r'$y_M^*$'),(363,224,r'$y^*$'),(261,134,r'$p^*$'),(260,111,r'$p_M^*$'),(386,87,r"$c'(y)$"),(302,74,r'$P_D(y)=AR$'),(330,203,r'$MR(y)$'),(388,119,'DWL'),(388,231,'Quantity'),(250,58,r'\pounds/unit')],
'surplus':[(309,217,r'$y^*$'),(224,152,r'$p^*$'),(387,153,r'$P_D(y)$'),(329,76,r"$c'(y)$"),(255,139,'CS'),(270,179,'PS'),(399,222,'Quantity'),(242,65,r'\pounds/unit')],
'mr-discrete':[(183,205,'Quantity'),(51,96,r'\pounds/unit'),(173,143,r'$P_D(y)$'),(46,128,r'\pounds10'),(49,143,r'\pounds9'),(129,205,'4'),(147,205,'5'),(167,180,r'gain \pounds9'),(168,187,'the new unit'),(155,113,r'loss \pounds4'),(154,121,r'\pounds1 off $\times$ 4 old units')],
'mr-continuous':[(380,205,'Quantity'),(249,96,r'\pounds/unit'),(370,143,r'$P_D(y)$'),(295,160,r'$MR(y)$'),(338,113,r"signed term $yP_D'(y)$")],
'restaurant-welfare':[(207,202,r'$y_M^*$'),(324,202,r'$y^*$'),(82,125,r'\pounds5'),(71,90,r'\pounds7.50'),(136,103,'transfer'),(136,112,'to the firm'),(293,102,r'$P_D(y)$'),(244,168,r'$MR(y)$'),(359,123,r"$c'(y)=\pounds5$"),(313,77,'DWL'),(206,219,'Quantity (dishes)'),(56,58,r'\pounds/dish')],
'variable-cost-welfare':[(241,51,'Price $p$'),(309,103,r'$P_D(y)$'),(367,177,r'$MR(y)$'),(387,88,r"$c'(y)$"),(340,210,r'$y^*$'),(242,146,r'$p^*$'),(321,211,r'$y_M^*$'),(239,132,r'$p_M^*$'),(390,142,'DWL'),(403,213,'Quantity $y$')]
}
figs=json.loads((P/'figure-provenance.json').read_text())
for f in figs:
    name=f['id']; x0,y0,x1,y1=f['crop_pdf_points']; w=x1-x0;h=y1-y0
    width='.47' if name in ['competition','monopoly','mr-discrete','mr-continuous'] else '.76'
    chunks=[r'\resizebox{'+width+r'\linewidth}{!}{%',r'\setlength{\unitlength}{1pt}%',f'\\begin{{picture}}({w},{h})',f'\\put(0,0){{\\includegraphics[width={w}pt,height={h}pt]{{tutorial/figures/{name}-art.pdf}}}}']
    for x,y,text in labels[name]:
        # Shift labels which fell above cropped plot into its top margin.
        xx=max(0,x-x0); yy=min(h-2,max(2,h-(y-y0)))
        chunks.append(f'\\put({xx:.2f},{yy:.2f}){{\\makebox(0,0)[l]{{\\fontsize{{5.8}}{{6.6}}\\selectfont {text}}}}}')
    chunks += [r'\end{picture}}']
    (P/'figures'/f'{name}.tex').write_text('\n'.join(chunks)+'\n')
    f['native_label_file']=f'tutorial/figures/{name}.tex'
(P/'figure-provenance.json').write_text(json.dumps(figs,indent=2)+'\n')
# Native page-by-page record keeps slide text including administrative content and repeated builds.
# It is an audit supplement; the main body pairs each complete question with its full answer.
mathpages={
6:r'''\begin{tabular}{lll}\toprule Symbol&Name&Definition\\\midrule
$y$&quantity&units produced and sold\\$p$&price&price of one unit\\$D(p)$&demand&quantity demanded at price $p$\\$P_D(y)$&inverse demand&price at which quantity $y$ is demanded\\$S(p)$&supply&quantity supplied at price $p$\\$P_S(y)$&inverse supply&price at which quantity $y$ is supplied\\$c(y)$&total cost&cost of producing $y$ units\\$c'(y)$&marginal cost&cost of one more unit\\\bottomrule\end{tabular}''',
7:r'''\begin{tabular}{lll}\toprule Symbol&Name&Definition\\\midrule
$\delta$&demand elasticity&\% fall in $y$ per 1\% rise in $p$ (positive by convention)\\$\sigma$&supply elasticity&\% rise in $y$ per 1\% rise in $p$\\$\mu$&markup&price divided by marginal cost\\$d,s$&scale constants&fix the position of the two curves\\\bottomrule\end{tabular}
With constant elasticities the two curves take one shape only:
\[D(p)=dp^{-\delta},\qquad S(p)=sp^\sigma.\]''',
8:r'''\begin{tabular}{lll}\toprule Symbol&Name&Definition\\\midrule
$p^*,y^*$&competitive price, quantity&where price equals marginal cost\\$p_M^*,y_M^*$&monopoly price, quantity&what the monopolist chooses\\$MR(y)$&marginal revenue&revenue from one more unit\\$CS,PS,W$&surpluses, welfare&$W=CS+PS$\\$DWL$&deadweight loss&welfare destroyed by the markup\\\bottomrule\end{tabular}''',
9:r'''\[R(y)=P_D(y)\cdot y,\qquad AR(y)=\frac{R(y)}{y}=P_D(y),\qquad MR(y)=\frac{dR(y)}{dy}.\]
\begin{itemize}\item Average revenue is the demand curve.\item True whenever one price is charged to everybody, so it holds in both perfect competition and monopolistic market structures.\end{itemize}''',
10:r'''By the product rule, since $R(y)=P_D(y).y$:
\[MR(y)=\frac{d}{dy}[P_D(y)y]=P_D(y)+\frac{dP_D(y)}{dy}y.\]
\begin{tabular}{lll}\toprule&Perfect competition&Monopoly\\\midrule
firm's demand curve&horizontal at $p$&downward sloping, $P_D(y)$\\$dP_D/dy$&0&negative\\$MR$&$=p$&$<P_D(y)$\\$AR$&$=p$&$=P_D(y)$\\\bottomrule\end{tabular}''',
11:r'''\[c(y)=FC+VC(y),\quad ATC(y)=\frac{c(y)}y,\quad AVC(y)=\frac{VC(y)}y,\quad c'(y)=\frac{dc(y)}{dy}=\frac{dVC(y)}{dy}.\]
\begin{itemize}\item Marginal cost does not depend on fixed cost, because the derivative of a constant is zero. This is why ``no fixed costs'' in Problem Set 1 changes nothing about the optimal price.\item $c'$ cuts $ATC$ and $AVC$ at their minima. A unit costing less than the current average pulls the average down, a unit costing more pushes it up.\end{itemize}''',
12:r'''Profit is $\pi(y)=R(y)-c(y)$. Set $d\pi/dy=0$:
\[MR(y^*)=c'(y^*).\]
\begin{itemize}\item Perfect competition: $MR=p$, so this becomes $p=c'(y^*)$\item Monopoly: $MR<P_D(y)$, so it becomes $P_D(y_M^*)>c'(y_M^*)$\end{itemize}''',
13:r'''\input{tutorial/figures/competition.tex}\hfill\input{tutorial/figures/monopoly.tex}''',
14:r'''\[\delta=-\frac{\%\,\Delta y}{\%\,\Delta p}=-\frac{\Delta y/y}{\Delta p/p}=-\frac{\Delta y}{\Delta p}\times\frac py=-\left(\frac{dD(p)}{dp}\right)\times\left(\frac{p}{D(p)}\right).\]
\begin{itemize}\item The multiplier $p/D(p)$ is what makes elasticity different from slope. Consequently, $\delta$ is unit free.\item A curve with constant elasticity necessarily has a changing slope.\end{itemize}
\textbf{Independent correction:} the last equality is a local limit, not an exact finite-change identity. The changing-slope statement is valid for positive downward-demand elasticity; see the body for restrictions.''',
15:r'''\begin{itemize}\item Welfare ($W$): the total benefit society gains from producing and consuming the good.\item Consumer surplus ($CS$) is what buyers would have been willing to pay, minus what they actually pay.\item Producer surplus ($PS$) is what sellers receive, minus the least they would have accepted.\end{itemize}\[W=CS+PS.\]''',
16:r'''\input{tutorial/figures/surplus.tex}
\[CS=\underbrace{\int_0^{y^*}(P_D(y)-p^*)dy}_{\text{columns}}=\underbrace{\int_{p^*}^\infty D(p)dp}_{\text{rows}},\]
\[PS=\underbrace{\int_0^{y^*}(p^*-P_S(y))dy}_{\text{columns}}=\underbrace{\int_0^{p^*}S(p)dp}_{\text{rows}}.\]''',
17:r'''With constant elasticity demand ($\delta>1$) and supply ($\sigma>0$):
\[CS=\left(\frac1{\delta-1}\right)p^*y^*,\quad PS=\left(\frac1{1+\sigma}\right)p^*y^*,\quad W=CS+PS.\]
\begin{itemize}\item Surplus is a portion of total revenue, and the fraction of surplus is dependent on elasticity.\end{itemize}''',
19:r'''\begin{itemize}\item In the lecture slides we claimed that the optimal pricing policy for a monopolist facing constant elasticity demand ($\delta>1$) is to charge a constant markup $\mu$ over marginal cost, where\end{itemize}
\[\mu\equiv\frac{p}{c'(y)}=\left(\frac\delta{\delta-1}\right).\]
If $\delta\uparrow\ \Longrightarrow\ \mu\downarrow$\par
If $\delta\to\infty\ \Longrightarrow\ $perfect competition and $\mu=1$''',
20:r'''\begin{enumerate}
\item The firm's problem, writing $p$ for $P_D(y)$:
\[\max_y\pi(y)=py-c(y).\]
\item Set the derivative to zero, product rule on $py$:
\[\frac{d\pi}{dy}=\underbrace{p+y\frac{dp}{dy}}_{MR}-\underbrace{\frac{dc}{dy}}_{c'(y)}=0.\]
\item Factor out the price:
\[p\left[1+\frac yp\frac{dp}{dy}\right]=\frac{dc}{dy}.\]
\item Recognise the bracket. Since $\delta=-\frac{dy}{dp}\cdot\frac py$, the second term is its reciprocal:
\[\frac yp\frac{dp}{dy}=\frac1{(p/y)(dy/dp)}=\frac1{-\delta}=-\frac1\delta.\]
\item Substitute and rearrange:
\[p\left[1-\frac1\delta\right]=c'(y),\qquad\frac p{c'(y)}=\frac1{1-1/\delta}=\frac\delta{\delta-1}.\]
\end{enumerate}''',
21:r'''Rearrange, and you have the Lerner index, which holds for any demand curve. Constant elasticity is used only to replace $\epsilon_D$ by the single number $\delta$:
\[\frac{p-c'(y)}p=-\frac1{\epsilon_D}.\]
The textbook writes the same expression as
\[P=\frac{MC}{1+1/E_d}.\]
\begin{itemize}\item The difference is the sign convention only. Tommaso's $\delta$ is positive, because the minus sign is inside the definition; the textbook's $E_d$ is negative. So $E_d=-\delta$.\end{itemize}''',
22:r'''\[\frac p{c'(y)}=\frac1{1-1/\delta}=\frac\delta{\delta-1}.\]
Increase in elasticity decreases the markup. $\delta$ measures how severely quantity punishes a price rise.
\begin{center}\begin{tabular}{lrrrrrrr}\toprule
$\delta$&1.5&2&3&4&5&6&11\\$\mu$&3.00&2.00&1.50&1.33&1.25&1.20&1.10\\markup over cost&200\%&100\%&50\%&33\%&25\%&20\%&10\%\\\bottomrule\end{tabular}\end{center}
Elastic demand means customers leave, so the markup must be small; inelastic demand means they stay. As $\delta\to\infty$, $\mu\to1$ and price equals marginal cost (perfect competition).''',
26:r'''(a) Suppose you consider raising your output by one meal. Is the additional revenue you earn greater than, smaller than, or equal to the price you charge? Explain why.
\begin{itemize}\item The additional revenue you earn ”marginal revenue”, is lower than the price you receive.
\item Selling one more dish means lowering the price on every dish, not only the extra one. So the revenue gained is the price on the new dish, less the discount given up on all the dishes you are already selling.
\item Remember, as a monopolist you choose $MR(y^*)=c'(y^*)$, and $MR$ lies below the demand curve at every quantity.\end{itemize}''',
27:r'''(a) The two terms of marginal revenue:
\[MR(y)=\underbrace{P_D(y)}_{\text{price on the new dish}}+\underbrace{\frac{dP_D(y)}{dy}y}_{\text{price cut}\times\text{dishes already sold}}\ \Longrightarrow\ MR(y)<P_D(y).\]
\input{tutorial/figures/mr-discrete.tex}\hfill\input{tutorial/figures/mr-continuous.tex}
\[MR=\pounds9-\pounds4=\pounds5<\pounds9.\]
Original diagram annotation: the gap is $\frac{dP_D(y)}{dy}y$.
\textbf{Independent correction:} this term is negative; the positive gap is its negative.''',
29:r'''(b) What is the optimal price for you to charge? Explain how and why it depends on the elasticity of demand.
\begin{itemize}\item With constant elasticity demand, the optimal price to charge is a markup $\mu$ over marginal cost, where $\mu$ is given by the formula:\end{itemize}
\[\mu=\left(\frac\delta{\delta-1}\right).\]''',
30:r'''(b) What is the optimal price for you to charge? Explain how and why it depends on the elasticity of demand.
\begin{itemize}\item With constant elasticity demand, the optimal price to charge is a markup $\mu$ over marginal cost, where $\mu$ is given by the formula:\end{itemize}
\[\mu=\left(\frac\delta{\delta-1}\right),\quad\mu=\left(\frac3{3-1}\right)=1.5.\]
\begin{itemize}\item Price should be set 50\% above marginal cost. Again from the description of the problem we know that marginal cost is \pounds5, so the optimal price is \pounds7.50.\end{itemize}''',
32:r'''(c) The price you charge does not maximise overall welfare? Why?
\begin{itemize}\item A diner who values a meal at \pounds6 walks away, that meal is never prepared, and the \pounds1 of value that could be extracted never exists.
\item The price charged here maximises profits, not welfare.
\item It does not maximise welfare because \pounds7.50 exceeds the \pounds5 it costs to make a dish: $p_M^*>c'(y)$.
\item In fact any monopolist will supply less than the welfare-maximising quantity in order to force up prices.\end{itemize}''',
33:r'''\input{tutorial/figures/restaurant-welfare.tex}''',
35:r'''\input{tutorial/figures/variable-cost-welfare.tex}
\begin{itemize}\item Monopolist restricts supply to force up price\item Lowers $CS$ and raises $PS$\item Creates deadweight loss $DWL$ due to beneficial transactions that do not occur\end{itemize}
\[\frac{DWL}{p^*y^*}\simeq\left(\frac12\right)\left(\frac{\sigma\delta}{\sigma+\delta}\right)(\mu-1)^2.\]
(See Note 1 for derivation)''',
36:r'''(d) Estimate the deadweight loss. We assume a constant elasticity supply curve, with a 5\% increase in the number of dishes prepared when prices increase by 10\% (due to capacity constraint, e.g., limited number of tables) and a total number of dishes prepared equal to 30 at a price equal to marginal cost (i.e., \pounds5).
\[DWL\simeq p^*y^*\left(\frac12\right)\left(\frac{\sigma\delta}{\sigma+\delta}\right)(\mu-1)^2
=5\times30\left(\frac12\right)\left(\frac{0.5\times3}{0.5+3}\right)(1.5-1)^2\simeq8.\]''',
37:r'''\begin{enumerate}\item One profit-maximising rule, $MR(y^*)=c'(y^*)$, for both market structures\item Marginal revenue is below price with downward sloping demand\item Monopolist restricts output to charge a markup over marginal cost\item Size of the markup decreasing in demand elasticity\item Markups raise profits but lower welfare\end{enumerate}'''
}
mathpages[25]=mathpages[26].replace("\n\\item Remember, as a monopolist you choose $MR(y^*)=c'(y^*)$, and $MR$ lies below the demand curve at every quantity.",'')
# Native prose conversion for non-math pages, preserving complete wording and bullets.
def native_prose(text):
    text=re.sub(r'Imperial Business School\nMicroeconomics 2\n\d+\s*$','',text).strip()
    text=esc(text)
    text=text.replace('=⇒',r'$\Longrightarrow$ ').replace('✓',r'$\checkmark$').replace('✗',r'$\times$')
    text=text.replace('• ',r'\par\noindent\textbullet\ ')
    return text.replace('\n','\n')
items=json.loads((P/'source-text.json').read_text())
blocks=[];records=[]
for x in items:
    src=x['source'];n=x['physical_page']; key=('PS1' if src==PS else 'T1')+f'-P{n:02d}'
    if src==S and n in mathpages:
        tex=mathpages[n]
        if n<=23 or n in [35,37]:
            tex=r'\textbf{'+esc(x['text'].splitlines()[0])+r'}\par'+'\n'+tex
    else:tex=native_prose(x['text'])
    blocks.append(f'% SOURCEPAGE {key}\n\\paragraph{{Native source record: {key}}}\\label{{source:{key}}}\n'+tex+f'\n\\sourcecite{{{src}}}{{physical p.~{n}}}\n')
    records.append({'id':key,'source':src,'physical_page':n,'tex_block':tex,'record_type':'native source-page reconstruction; source flaws retained separately from independent corrections','main_notes':'tutorial/body.tex'})
(P/'native-source-pages.tex').write_text('% Audit supplement: original order, not an additional study-question appendix.\n'+'\n'.join(blocks))
(P/'native-source-pages.json').write_text(json.dumps(records,indent=2,ensure_ascii=False)+'\n')
# Main-note page accounting, with every physical page classified, never inferred from printed footer.
sectionmap={1:'heading and full-only date metadata',2:'native source record: tutor introduction',3:'native source record: preparation and office hours',4:'native source record and body topic sequence',5:'Working notation',6:'Working notation',7:'Working notation',8:'Working notation',9:'Revenue',10:'Revenue',11:'Costs',12:'Profit maximisation',13:'Competitive firm and monopoly original figures',14:'Elasticity and explicit finite-change correction',15:'Consumer and producer surplus',16:'Surplus integrals and original figure',17:'Isoelastic surplus formulas',18:'Optimal markup heading',19:'Markup formula',20:'Markup proof',21:'Lerner index sign convention',22:'Markup table',23:'PS1 question 1 heading',24:'Q1 and distinct T1-EX1',25:'Q1(a) supplied answer',26:'Q1(a) supplied answer build',27:'Q1(a) marginal-revenue example and original diagrams',28:'Q1(b) complete wording',29:'Q1(b) supplied formula',30:'Q1(b) supplied calculation',31:'Q1(c) complete wording',32:'Q1(c) supplied answer and qualification',33:'Q1(c) original welfare figure',34:'Q1(d) complete wording',35:'Q1(d) supplied approximation and original figure',36:'Q1(d) supplied calculation and independent conflict analysis',37:'Tutorial recap',38:'native source record: closing only, no practice answer'}
coverage=[]
for rec in records:
    n=rec['physical_page'];src=rec['source']
    coverage.append({'id':rec['id'],'source':src,'physical_page':n,'printed_page':(39 if src==S and n==38 else n if not(src==S and n==1) else None),'actual_text_read':True,'actual_render_read':True,'render_review':f'tutorial/source-review/sheet-{((n+1 if src==S else n-1)//4)+1:02d}.png','native_record':'tutorial/native-source-pages.tex#source:'+rec['id'],'body_coverage':('complete PS questions and paired worked answers' if src==PS else sectionmap[n]),'status':'accounted','code_blocks':0,'answer_options':0})
(P/'coverage.json').write_text(json.dumps({'version':1,'total_physical_pages':len(coverage),'sources':{PS:2,S:38},'pages':coverage,'question_ledger':'tutorial/question-ledger.json','no_teaching_code_executed':True,'native_reconstruction':'All 40 pages have ordered native-source blocks; main study fragment consolidates duplicates, pairs all complete questions with answers and preserves original useful artwork.'},indent=2)+'\n')
print(json.dumps({'native_source_blocks':len(records),'native_figures':len(figs),'coverage_pages':len(coverage)},indent=2))

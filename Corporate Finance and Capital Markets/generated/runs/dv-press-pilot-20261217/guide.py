"""Compile the DV Press companion from one authored fragment and five verified inputs."""
import re,json,sys,os
from pathlib import Path
os.environ['NOTES_OFFLINE']='1'
from module_knowledge import latex
from module_knowledge.authoring import build_notes
root=Path(__file__).resolve().parent
out=root/sys.argv[1];out.mkdir()
src=out/'src';src.mkdir()
base=root.parent/'contents-20261216'/'book02'/'template.tex'
tex=base.read_text().replace(r'\setmainfont{Liberation Serif}',r'''\setmainfont{Liberation Serif}
\setmonofont[Scale=.94]{Liberation Mono}''');cover=r'''\begin{titlepage}
\sffamily\raggedright
{\large\color{sea}\bfseries BUSI50004\hfill %%DATE%%\par}
\vspace{9pt}{\color{sea}\hrule height 1.1pt}
\vspace{30mm}
{\large\color{sea}\bfseries SECTION 13\enspace /\enspace WORKED EXCEL CASE\par}
\vspace{6mm}
{\fontsize{34}{40}\selectfont\bfseries\color{deep}Valuing DV Press\par}
\vspace{8mm}
{\LARGE\rmfamily Would you pay \$50 a share?\par}
\vspace{12mm}
\begin{minipage}{.83\linewidth}\large\rmfamily
A printer has ten years of forecasts and five divisions it could sell. Work out what an owner would receive by keeping the business intact, then compare that value with the prices buyers have paid for similar firms.
\end{minipage}
\vfill
{\color{sea}\bfseries Workbook\par}
{\large\ttfamily DV\_Press\_Section\_13.xlsx\par}
\vspace{3mm}
{\rmfamily Start on \textbf{Practice}. The \$50 bid is a new exercise, not a reported transaction.\par}
\vspace{14mm}
{\color{sea}\hrule height .8pt}\vspace{7pt}
{\small %%MODULE%%\par}
{\footnotesize\rmfamily %%EDITION%%\par}
\hypersetup{pdfsubject={%%TITLE%%}}
\end{titlepage}'''
tex=tex[:tex.index(r'\begin{titlepage}')]+cover+tex[tex.index(r'\end{titlepage}')+len(r'\end{titlepage}'):]
tex=tex.replace('pdftitle={Corporate Finance and Capital Markets}','pdftitle={Valuing DV Press | Section 13}').replace(r'\addtocontents{toc}{\protect\studygroup{Theory and applications}}','')
tex=tex.replace(r'\begin{document}',r'''\newcommand{\where}[1]{\par\smallskip{\small\sffamily\color{sea}\bfseries #1\par}\smallskip}
\newcommand{\ask}[1]{\par\smallskip\noindent\colorbox{sea!7}{\parbox{\dimexpr\linewidth-2\fboxsep\relax}{\vspace{3pt}\raggedright\color{deep}\sffamily\small\textbf{Try it first.} #1\par\vspace{3pt}}}\par\medskip}
\newcommand{\stephead}[1]{\par\medskip{\color{deep}\sffamily\bfseries #1\par}\nobreak}
\newcommand{\cellref}[1]{\textcolor{sea}{\texttt{#1}}}
\begin{document}''')
tex=tex.replace(r'\tableofcontents\endgroup',r'''\tableofcontents\endgroup
\vspace{11mm}
\stephead{How to use the case}
\begin{enumerate}[itemsep=7pt]
\item Save a working copy of the workbook. Read \textbf{Inputs} and \textbf{Accounts}, then enter numbers or formulas in the gold cells on \textbf{Practice}. Use the hints before opening the worked tabs.
\item Check one group of answers at a time. The page numbers below are the printed numbers in this guide. The address before the exclamation mark names the worksheet, so \cellref{Flows!H6} means column H, row 6 on Flows.
\item Finish the base case before changing a blue input. The spreadsheet checks your answers against the live model. This guide keeps the original settings throughout unless it explicitly asks for a change.
\end{enumerate}
\medskip
\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lll@{}}
\toprule
\textbf{Practice cells} & \textbf{Worked tabs} & \textbf{Page}\\\midrule
B6 & Accounts and Flows & 1\\
B7:B12 & Inputs and DCF & 2\\
What-if exercise & Scenarios & 3\\
B13:B15 & Comps & 4\\
B16:B17 & Bid & 5\\\bottomrule
\end{tabular*}
\stephead{If your answer differs}
Keep the full rate in your formula. Type a percentage with its \% sign. Money is in thousands of dollars on Flows and DCF, millions on the deal and division tables, and dollars for each share. A dash in a numeric result represents zero.

Clear only \cellref{Practice!B6:B17} to try again. To restore the assumptions, paste values from Inputs column C into B6:B11 and B13:B20. Leave B12 as a formula. If you edited the underlying accounts, reopen an untouched copy.
\stephead{Course material and independent work}
The case data and four valuation methods come from Section 13 of the module (study PDF pages 72--76; cited PDF pages 91--96). The cell layout, questions, scenario tests and bid are independent teaching material. The edition with sources gives the original file and cell references.''')
tex=tex.replace(r'\pagenumbering{arabic}',r'''\pagenumbering{arabic}
\setcounter{section}{12}''')
latex._TEMPLATE=src/'template.tex';latex._TEMPLATE.write_text(tex)
records=json.loads((root/'case.json').read_text())['sources'];references={k:[] for k in records}
def resolve(m):
    key,loc=m.groups();references[key].append(loc);return r'\sourcecite{'+records[key]['path']+'}{'+loc+'}'
raw=(root/'guide.tex').read_text()
body=re.sub(r'\\sourcecite\{(s\d+)\}\{([^{}]+)\}',resolve,raw)
assert all(references.values()) and len(re.findall(r'\\subsection\{',body))==5
(src/'body.tex').write_text(body)
inputs=[dict(id=k,path=r['path'],sha256=r['sha256']) for k,r in records.items()]
resources=[dict(id=k,path=r['path'],locator='; '.join(references[k])) for k,r in records.items()]
checks=['Turn operating profit into cash','Discount the cash flows','Stress-test the price','Compare control with a quoted share','Decide what to bid','The winner’s curse']
chapter=dict(label='Section',number='13',date='1 December 2026',title='DV Press',body_file='body.tex',sources=resources,reading_checks=checks)
manifest=dict(module=root.parents[2].name,academic_year='2026–27',title='Valuing DV Press',source_files=inputs,resources=[chapter],assets=[])
path=src/'manifest.json';path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
report=build_notes([path],root/'snapshot',out/'publication','DV_Press_Section_13',pdf=True);print(report)
rec=json.loads(Path(report['report']).read_text());print('Uncited',rec['inputs'][0]['uncited_sources'])
for a in rec['artifacts']:print({k:v for k,v in a.items() if k in ('issues','warnings','pages','status','reading_checks')})

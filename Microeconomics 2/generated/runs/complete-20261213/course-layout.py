"""Apply the original figures' font and package requirements to a private copy of the shared template before publication."""
from pathlib import Path
import module_knowledge.latex as latex
r=Path(__file__).resolve().parent
t=latex._TEMPLATE.read_text().replace(r'\usepackage{fontspec}',r'''\usepackage{fontspec}
\setmainfont{Liberation Serif}
\setsansfont{Liberation Sans}
\usepackage{tikz,multirow}
\clubpenalty=10000\widowpenalty=10000\displaywidowpenalty=10000''')
t=t.replace(r'\usepackage[hidelinks]{hyperref}',r'''\definecolor{ink}{HTML}{183B50}
\definecolor{lagoon}{HTML}{087568}
\usepackage[hidelinks,bookmarksopen=false,linktoc=all]{hyperref}
\setlength{\parskip}{1.5pt plus .5pt minus .5pt}
\raggedbottom''').replace(r'\small Study notes',r'\small\hyperlink{bookcontents}{Contents}\quad /\quad Study notes').replace(r'\small %%MODULE%%',r'\small\textcolor{ink}{%%MODULE%%}')
a=t.index(r'\begin{titlepage}');z=t.index(r'\tableofcontents');t=t[:a]+r'''\begin{titlepage}
\thispagestyle{empty}
\vspace*{9mm}
{\sffamily\bfseries\color{lagoon}BUSI50001\hfill %%DATE%%\par}
\vspace{3mm}{\color{ink}\hrule height 1.1pt}
\vspace*{19mm}
{\fontsize{36}{40}\selectfont\bfseries\color{ink}%%MODULE%%\par}
\vspace{3mm}{\Large Lectures, worked problems and past papers\par}
\vspace{19mm}
\begin{tikzpicture}[x=1cm,y=1cm]
\draw[ink!30] (0,0) -- (15.6,0);
\draw[ink!30] (0,0) -- (0,4.2);
\fill[lagoon!9] (0,3.9) -- (7.8,2) -- (0,0.1) -- cycle;
\draw[ink, line width=1.3pt] (0,3.9) -- (15.6,.1);
\draw[lagoon,line width=1.3pt] (0,.1) -- (15.6,3.9);
\draw[ink!45,dashed] (0,2) -- (7.8,2) -- (7.8,0);
\fill[ink] (7.8,2) circle(2.6pt);
\end{tikzpicture}
\vspace{15mm}
{\large\bfseries\color{ink}%%TITLE%%\par}
\vspace{3mm}
{\large Markets and prices\quad $\cdot$\quad Strategic interaction\quad $\cdot$\quad Information and incentives\par}
\vfill
{\color{lagoon}\hrule height 1pt}\vspace{3mm}
{\small %%EDITION%%\par}
\end{titlepage}
\pagenumbering{roman}
\hypertarget{bookcontents}{}
''' +t[z:]
t=t.replace(r'\tableofcontents',r'\tableofcontents').replace(r'\textcolor{gray}',r'\textcolor{ink!76!black}')
(r/'template.tex').write_text(t)

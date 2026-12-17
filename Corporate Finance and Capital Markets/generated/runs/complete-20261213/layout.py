from pathlib import Path as P
from module_knowledge import latex
r=P(__file__).resolve().parent
t=latex._TEMPLATE.read_text()
t=t.replace(r'\usepackage{fontspec}',r'''\usepackage{fontspec}
\setmainfont{Liberation Serif}
\setsansfont{Liberation Sans}
\usepackage{multirow,tikz}
''')
t=t.replace('margin=24mm','margin=21mm').replace(r'\usepackage{graphicx}',r'''\allowdisplaybreaks[1]
\usepackage{graphicx}''')
t=t.replace(r'\setcounter{tocdepth}{2}',r'''\definecolor{deep}{HTML}{153249}
\definecolor{sea}{HTML}{006965}
\hypersetup{bookmarksdepth=3,bookmarksopen=true,bookmarksopenlevel=1,linktoc=all,pdfauthor={BUSI50004 study notes},pdftitle={Corporate Finance and Capital Markets}}
\setcounter{tocdepth}{1}
\setlength{\parskip}{3pt plus 0.5pt minus 1pt}
\newcommand{\studygroup}[1]{\par\addvspace{1.25em}{\color{sea}\sffamily\bfseries #1\par}\nobreak\vspace{3pt}\hrule\nobreak}
\renewcommand{\arraystretch}{1.12}
\setlength{\tabcolsep}{4.4pt}
\raggedbottom
\widowpenalty=6000\clubpenalty=6000
\makeatletter
\renewcommand\section{\clearpage\@startsection{section}{1}{\z@}{-2.0ex}{1.7ex}{\normalfont\Large\sffamily\bfseries\color{deep}\raggedright}}
\renewcommand\subsection{\Needspace{6\baselineskip}\@startsection{subsection}{2}{\z@}{-2.3ex plus -.6ex minus -.2ex}{.8ex}{\normalfont\large\bfseries\color{sea}\raggedright}}
\renewcommand\subsubsection{\Needspace{5\baselineskip}\@startsection{subsubsection}{3}{\z@}{-2ex plus -.6ex minus -.2ex}{.55ex}{\normalfont\normalsize\bfseries\color{deep}\raggedright}}
\makeatother''')
t=t.replace('\\fancyhead[R]{\\small Study notes}',r'\fancyhead[R]{\small\sffamily\color{sea}BUSI50004}').replace(r'\fancyhead[L]{\small %%MODULE%%}',r'\fancyhead[L]{\small\color{deep}%%MODULE%%}')
a=t.index(r'\begin{titlepage}');b=t.index(r'\end{titlepage}')
t=t[:a]+r'''\begin{titlepage}
\raggedright\sffamily
{\large\color{sea}\bfseries BUSI50004\hfill %%DATE%%\par}
\vspace{9pt}{\color{sea}\hrule height 1.1pt}
\vspace{36mm}
{\fontsize{33}{40}\selectfont\bfseries\color{deep}Corporate Finance\\and Capital Markets\par}
\vspace{7mm}{\Large\color{sea}%%TITLE%%\par}
\vspace{12mm}{\large\rmfamily\color{deep}Theory and applications\enspace /\enspace Tutorials and problem sets\\[3pt]Formula guide\enspace /\enspace Worked examinations\enspace /\enspace Reading notes\par}
\vfill
{\color{sea}\hrule height .8pt}\vspace{7pt}
{\small %%MODULE%%\par}
{\footnotesize\rmfamily %%EDITION%%\par}
''' +t[b:]
t=t.replace(r'{\Large\color{sea}%%TITLE%%\par}',r'{\Large\color{sea}Complete study notes\par}\hypersetup{pdfsubject={%%TITLE%%}}')
t=t.replace(r'\footnotesize\textcolor{gray}',r'\footnotesize\textcolor{black!62}').replace(r'\pagenumbering{roman}',r'\pagenumbering{roman}\begingroup\setlength{\parskip}{0pt}').replace(r'\tableofcontents',r'\tableofcontents\endgroup')
(r/'template.tex').write_text(t);latex._load_template(r/'template.tex')

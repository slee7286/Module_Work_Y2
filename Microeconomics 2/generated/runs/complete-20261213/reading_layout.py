"""Keep the reviewed base template. Give a complete volume chapter starts and direct practice links."""
from pathlib import Path

def navigable(base: Path, version: str) -> Path:
    text=base.read_text()
    # The publisher extracts everything after the arabic-numbering marker when joining chapters.
    heading=r'''\def\thisbooktitle{%%TITLE%%}
\def\completebook{Microeconomics 2 Complete}
\ifx\thisbooktitle\completebook
\par\vspace{12mm}
{\sffamily\color{ink}
\textbf{\hyperlink{bookcontents}{Contents}}\hfill\textbf{\hyperref[course:revision]{Revision guide}}\par
\vspace{4mm}{\color{ink!28}\hrule}\vspace{4mm}
\textbf{Problem sets}\hfill{\bfseries\color{lagoon}
\hyperref[course:ps1]{1}\qquad\hyperref[course:ps2]{2}\qquad\hyperref[course:ps3]{3}\qquad\hyperref[course:ps4]{4}\qquad\hyperref[course:ps5]{5}\qquad\hyperref[course:ps6]{6}}\par
\vspace{4mm}{\color{ink!28}\hrule}\vspace{4mm}
\textbf{Past papers}\hfill{\bfseries\color{lagoon}\hyperref[course:exam25]{January 2025}\qquad\hyperref[course:exam26]{January 2026}}\par}
\vspace{8mm}\noindent{\small\color{ink}The problem sets include the supplied solutions. The past papers have independent worked answers, with the lecturer’s guidance labelled separately.}\par
\else
\par\vspace{12mm}{\large\bfseries\color{ink}\thisbooktitle\par}
\fi'''
    a=text.index(r'\vspace{15mm}');z=text.index(r'\vfill',a)
    text=text[:a]+heading+'\n'+text[z:]
    text=text.replace(r'\tableofcontents',r'''\tableofcontents
\let\originalsection\section
\renewcommand{\section}{\clearpage\originalsection}''')
    text=text.replace(r'\small\hyperlink{bookcontents}{Contents}',r'\small\textcolor{lagoon}{\hyperlink{bookcontents}{Contents}}')
    target=base.with_name('layout-'+version+'.tex')
    with target.open('x') as stream: stream.write(text)
    return target

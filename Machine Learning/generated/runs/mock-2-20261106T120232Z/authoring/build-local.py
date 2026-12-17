"""Independently authored local layout validation; no course code executes."""
from pathlib import Path
import subprocess,json
A=Path(__file__).resolve().parent
R=A.parent
engine=Path('/home/siheon/.local/share/module-knowledge/tools/tectonic-0.17.0/tectonic')
preamble=r'''\documentclass[11pt,a4paper]{article}
\usepackage[margin=22mm]{geometry}
\usepackage{fontspec}
\setmainfont{FreeSerif}
\setsansfont{DejaVu Sans}
\setmonofont{DejaVu Sans Mono}
\usepackage{amsmath,amssymb,mathtools,booktabs,enumitem,hyperref,fvextra,xurl,needspace,upquote}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\newcommand{\sourcecite}[2]{\par{\footnotesize\textit{Source:} \nolinkurl{#1}; #2.}\par}
\newcommand{\sourceinfo}[1]{\par{\small\textit{#1}}\par}
\begin{document}
\title{Machine Learning: Mock Midterm 2 study notes}
\author{Practice questions, supplied official solutions and independent explanations}
\date{2025/2026 source edition}
\maketitle
\tableofcontents
\clearpage
\input{authoring/body.tex}
\end{document}
'''
results=[]
for edition in ['full','clean']:
    text=preamble.replace('authoring/body.tex',str(A/'body.tex'))
    if edition=='clean':
        text=text.replace(r'\newcommand{\sourcecite}[2]{\par{\footnotesize\textit{Source:} \nolinkurl{#1}; #2.}\par}',r'\newcommand{\sourcecite}[2]{}')
        text=text.replace(r'\newcommand{\sourceinfo}[1]{\par{\small\textit{#1}}\par}',r'\newcommand{\sourceinfo}[1]{}')
    path=A/f'local-{edition}.tex'
    path.write_text(text)
    p=subprocess.run([str(engine),'--keep-logs','--keep-intermediates','--outdir',str(A),str(path)],cwd=R,capture_output=True,text=True)
    log=p.stdout+p.stderr
    (A/f'local-{edition}-build.txt').write_text(log)
    warnings=[x for x in log.splitlines() if any(t in x.lower() for t in ['overfull','missing character','error:'])]
    results.append({'edition':edition,'returncode':p.returncode,'warnings':warnings})
    print(edition,p.returncode,'\n'.join(warnings))
(A/'local-build-results.json').write_text(json.dumps({'engine':str(engine),'editions':results},indent=2))
assert all(x['returncode']==0 for x in results)

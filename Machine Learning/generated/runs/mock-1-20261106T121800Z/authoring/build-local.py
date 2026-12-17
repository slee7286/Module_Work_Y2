"""Build strictly local wrappers; final integration belongs to parent."""
from pathlib import Path
import subprocess, json
A=Path(__file__).resolve().parent
preamble=r'''\documentclass[11pt,a4paper]{article}
\usepackage[margin=24mm]{geometry}
\usepackage{fontspec}
\setmainfont{FreeSerif}
\setsansfont{DejaVu Sans}
\setmonofont{DejaVu Sans Mono}
\usepackage{amsmath,amssymb,mathtools,booktabs,enumitem,hyperref,fvextra,xurl,needspace,upquote}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\setlist{itemsep=3pt,topsep=4pt}
'''
records=[]
for edition in ['clean','full']:
    macros=(r'\newcommand{\sourcecite}[2]{}\newcommand{\sourceinfo}[1]{}' if edition=='clean' else r'\newcommand{\sourcecite}[2]{\par{\footnotesize\textit{Source:} \nolinkurl{#1}; #2.}\par}\newcommand{\sourceinfo}[1]{\par{\small\textit{#1}}\par}')
    tex=A/f'local-{edition}.tex'
    tex.write_text(preamble+macros+'\n'+r'\begin{document}'+'\n'+r'\title{Machine Learning: Mock Midterm 1 study notes}\author{Practice questions, supplied official solutions and independent explanations}\date{2025/2026 source edition}\maketitle\tableofcontents\clearpage\section{Mock Midterm 1}'+'\n'+r'\input{'+str(A/'body.tex')+'}\n'+r'\end{document}'+'\n')
    proc=subprocess.run(['sh','/home/siheon/projects/module-knowledge/scripts/build-pdf.sh',str(tex)],capture_output=True,text=True,timeout=240)
    (A/f'local-{edition}-build.txt').write_text(proc.stdout+proc.stderr)
    records.append({'edition':edition,'returncode':proc.returncode,'pdf':str(tex.with_suffix('.pdf'))})
    print(edition,proc.returncode,proc.stdout[-1500:],proc.stderr[-2000:])
(A/'local-build-results.json').write_text(json.dumps(records,indent=2)+'\n')
assert all(x['returncode']==0 for x in records)

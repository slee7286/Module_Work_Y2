from pathlib import Path
import subprocess
T=Path(__file__).resolve().parent;R=T.parent
preamble=r'''\documentclass[11pt,a4paper]{article}
\usepackage[margin=24mm]{geometry}
\usepackage{fontspec}
\setmainfont{DejaVu Serif}
\setsansfont{Nimbus Sans}
\usepackage{upquote}
\usepackage{amsmath,amssymb,graphicx,array,booktabs,needspace}
\usepackage[obeyspaces]{url}
\usepackage{xurl}
\usepackage[hidelinks]{hyperref}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\setlength{\emergencystretch}{2em}
'''
for name,fragment,full in [('validation','body.tex',True),('validation-clean','body.tex',False),('validation-native','native-source-pages.tex',True)]:
 # Tectonic resolves child includes against its primary input directory.
 # A path resolver macro leaves all actual source fragments run-root-relative.
 wrapper=preamble+'\n'+(r'\newcommand{\sourcecite}[2]{\par{\footnotesize\nolinkurl{#1}: #2}\par}\newcommand{\sourceinfo}[1]{\par{\footnotesize #1}\par}'if full else r'\newcommand{\sourcecite}[2]{}\newcommand{\sourceinfo}[1]{}')+'\n'+r'\makeatletter\def\input@path{{'+str(R)+'/}{'+str(T)+'/'+'}}'+r'\makeatother'+'\n'+r'\graphicspath{{'+str(R)+'/}}'+'\n'+r'\begin{document}\title{Microeconomics 2 --- Week 3 Tutorial (local validation)}\date{22 October 2026 (provisional)}\maketitle\tableofcontents\clearpage'+'\n'+r'\input{'+fragment+'}\n'+r'\end{document}'
 (T/f'{name}.tex').write_text(wrapper)
 result=subprocess.run(['sh','/home/siheon/projects/module-knowledge/scripts/build-pdf.sh',str(T/f'{name}.tex')],cwd=R,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (T/f'{name}.build-output.txt').write_text(result.stdout)
 print(name,result.returncode,result.stdout[-2400:])
 if result.returncode:break

from pathlib import Path
import subprocess,os,json
O=Path(__file__).resolve().parent;R=O.parent
preamble=r'''\documentclass[11pt,a4paper]{article}
\usepackage[margin=22mm]{geometry}
\usepackage{fontspec}
\setmainfont{FreeSerif}
\setsansfont{DejaVu Sans}
\setmonofont{DejaVu Sans Mono}
\usepackage{amsmath,amssymb,mathtools,graphicx,booktabs,enumitem,hyperref,fvextra,xurl,needspace,upquote}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\newcommand{\sourcecite}[2]{\par{\footnotesize\textit{Source:} \nolinkurl{#1}; #2.}\par}
\newcommand{\sourceinfo}[1]{\par{\small\textit{#1}}\par}
\begin{document}
\section{Week 4 tutorial — local verification wrapper}
\tableofcontents
\clearpage
\input{tutorial/body.tex}
\end{document}
'''
bin=Path('/home/siheon/.local/share/module-knowledge/tools/tectonic-0.17.0/tectonic')
logs=[]
for edition in ['full','clean']:
    text=preamble
    if edition=='clean':
        text=text.replace(r'\newcommand{\sourcecite}[2]{\par{\footnotesize\textit{Source:} \nolinkurl{#1}; #2.}\par}',r'\newcommand{\sourcecite}[2]{}').replace(r'\newcommand{\sourceinfo}[1]{\par{\small\textit{#1}}\par}',r'\newcommand{\sourceinfo}[1]{}')
    localbody=(O/'body.tex').read_text().replace('{tutorial/','{'+str(O)+'/')
    (O/'local-body.tex').write_text(localbody)
    text=text.replace('tutorial/body.tex',str(O/'local-body.tex'))
    file=O/f'local-{edition}.tex';file.write_text(text)
    env=os.environ.copy();env['TEXINPUTS']=str(R)+':'+env.get('TEXINPUTS','')
    result=subprocess.run([str(bin),'--keep-logs','--keep-intermediates','--outdir',str(O),str(file)],cwd=R,env=env,text=True,capture_output=True)
    (O/f'local-{edition}-build.txt').write_text(result.stdout+result.stderr)
    print(edition,result.returncode,(result.stdout+result.stderr)[-4000:])
    logs.append({'edition':edition,'returncode':result.returncode})
(O/'local-build-results.json').write_text(json.dumps(logs,indent=2))
assert all(z['returncode']==0 for z in logs)

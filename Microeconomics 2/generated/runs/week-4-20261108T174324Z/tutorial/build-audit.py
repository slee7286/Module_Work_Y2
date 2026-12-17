from pathlib import Path
import subprocess,json,hashlib
import pymupdf as fitz
T=Path(__file__).resolve().parent; R=T.parent
builder=Path('/home/siheon/projects/module-knowledge/scripts/build-pdf.sh')
preamble=r'''\documentclass[11pt,a4paper]{article}
\usepackage[margin=24mm]{geometry}
\usepackage{fontspec}
\setmainfont{Liberation Serif}
\setsansfont{Nimbus Sans}
\usepackage{upquote}
\usepackage{amsmath,amssymb,graphicx,array,booktabs,needspace,tikz}
\usepackage[obeyspaces]{url}
\usepackage{xurl}
\usepackage[hidelinks]{hyperref}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\setlength{\emergencystretch}{2em}
'''
paths=r'\makeatletter\def\input@path{{'+str(R)+'/'+'}{'+str(T)+r'/}}\makeatother'+'\n'+r'\graphicspath{{'+str(R)+'/}}'+'\n'
for edition in ['clean','full','questions']:
    cite=r'\newcommand{\sourcecite}[2]{}\newcommand{\sourceinfo}[1]{}'
    if edition=='full':
        cite=r'''\newcommand{\sourcecite}[2]{\par{\footnotesize\color{gray}Source: \nolinkurl{#1}; #2.\par}}
\newcommand{\sourceinfo}[1]{\par{\footnotesize\color{gray}#1\par}}
'''
    if edition=='questions':
        ids=[q['id'] for q in json.loads((T/'question-ledger.json').read_text())['questions']]
        content='\n\\clearpage\n'.join(r'\input{tutorial/question-'+id+'.tex}' for id in ids)
    else:
        content=r'\title{Microeconomics 2 --- Week 4 Tutorial\\Local '+edition+r' audit edition}\author{}\date{29 October 2026 (provisional)}\maketitle\tableofcontents\clearpage'+'\n'+r'\input{tutorial/body.tex}'
    tex=T/f'audit-{edition}.tex'
    tex.write_text(preamble+'\n'+cite+'\n'+paths+r'\begin{document}'+'\n'+content+'\n'+r'\end{document}'+'\n')
    p=subprocess.run(['sh',str(builder),str(tex)],cwd=T,capture_output=True,text=True)
    (T/f'audit-{edition}.build-output.txt').write_text(p.stdout+p.stderr)
    if p.returncode: print(p.stdout,p.stderr); raise SystemExit(p.returncode)
    pdf=fitz.open(T/f'audit-{edition}.pdf')
    (T/f'audit-{edition}.extracted.txt').write_text('\n\f\n'.join(page.get_text() for page in pdf))
    print(edition,'compiled',len(pdf),'pages')
print('Pinned builder sha256',hashlib.sha256(builder.read_bytes()).hexdigest())

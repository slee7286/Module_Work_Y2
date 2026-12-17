"""Local-only clean/full validation; parent builds final component/master PDFs."""
from pathlib import Path
import subprocess
import json
import hashlib
import re

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
ENGINE = Path('/home/siheon/.local/share/module-knowledge/tools/tectonic-0.17.0/tectonic')
body = (OUT/'body.tex').read_text()
def strip_macro(text, name, n):
    pattern = re.compile(r'\\' + name + r'\b')
    while (m := pattern.search(text)):
        end = m.end()
        for _ in range(n):
            while end < len(text) and text[end].isspace(): end += 1
            assert text[end] == '{'
            depth=1; end += 1
            while depth:
                if text[end] == '\\': end += 2; continue
                if text[end] == '{': depth += 1
                if text[end] == '}': depth -= 1
                end += 1
        text = text[:m.start()] + text[end:]
    return text
pre = r'''\documentclass[11pt,a4paper]{article}
\usepackage{fontspec,upquote}
\usepackage[british]{babel}
\usepackage[margin=24mm]{geometry}
\usepackage{amsmath,amssymb,graphicx,enumitem,xcolor}
\usepackage[obeyspaces]{url}
\usepackage[hidelinks]{hyperref}
\setlength{\parindent}{0pt}
\setlength{\emergencystretch}{2em}
\setlist[itemize]{leftmargin=*,itemsep=2pt,topsep=3pt,parsep=0pt}
\newcommand{\sourcecite}[2]{{\par\footnotesize\color{gray}#1, #2\par}}
\newcommand{\sourceinfo}[1]{{\par\footnotesize\color{gray}#1\par}}
\begin{document}
\title{Microeconomics 2: Week 1 lecture\\Local validation only}
\author{Native source-grounded study notes}
\date{5 October 2026 (folder date; provisional)}
\maketitle
\tableofcontents\clearpage
\section{Lecture 1: introduction, recap and taught monopoly introduction}
'''
validation=OUT/'validation'; validation.mkdir(exist_ok=True)
results=[]
for edition in ['full','clean']:
    content=body if edition=='full' else strip_macro(strip_macro(body,'sourceinfo',1),'sourcecite',2)
    # Tectonic resolves relative assets against the wrapper's directory.
    # Keep the deliverable body run-root-relative; absolutise validation only.
    content = content.replace('{lecture/figures/', '{' + str(OUT/'figures') + '/')
    tex=OUT/f'validation-{edition}.tex'
    tex.write_text(pre+content+'\n\\end{document}\n')
    proc=subprocess.run([str(ENGINE),'--keep-logs','--keep-intermediates','-o',str(validation),str(tex)],cwd=ROOT,text=True,capture_output=True)
    (validation/f'{edition}-build-output.txt').write_text(proc.stdout+'\n'+proc.stderr)
    pdf=validation/(tex.stem+'.pdf')
    log=validation/(tex.stem+'.log')
    text=log.read_text(errors='replace') if log.exists() else ''
    results.append(dict(edition=edition,returncode=proc.returncode,pdf=str(pdf.relative_to(ROOT)),pdf_exists=pdf.exists(),missing_glyphs=len(re.findall('Missing character',text)),overfull_boxes=len(re.findall('Overfull',text)),underfull_boxes=len(re.findall('Underfull',text)),body_sha256=hashlib.sha256(body.encode()).hexdigest(),engine=str(ENGINE)))
    print(edition,proc.returncode,proc.stdout[-1200:],proc.stderr[-1200:])
(OUT/'local-render-results.json').write_text(json.dumps({'local_validation_only':True,'results':results},indent=2)+'\n')
raise SystemExit(any(r['returncode'] for r in results))

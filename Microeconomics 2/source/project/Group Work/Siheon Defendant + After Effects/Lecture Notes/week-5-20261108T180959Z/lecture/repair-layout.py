from pathlib import Path
import re
O=Path(__file__).resolve().parent
p=O/'body.tex';s=p.read_text()
# Protect each complete short prompt and at least the beginning of its labelled answer.
s=s.replace('\\paragraph{Question (','\\Needspace{48mm}\n\\paragraph{Question (')
# Keep each figure, native explanation and its adjacent typed provenance together.
pattern=r'\\Needspace\{\d+mm\}\n\\begin\{center\}\\includegraphics.*?(?=\\Needspace|\\subsection|\\paragraph|\Z)'
# Select exact graphics-led blocks ending at their sourceinfo, or next Needspace.
for n in [14,15,20,23,27,28]:
 marker=f'assets/ap-{n:02}.png'
 pos=s.index(marker);start=s.rfind('\\Needspace',0,pos)
 if n==27:
  end=s.index('\\Needspace',pos)
 else:
  si=s.index('\\sourceinfo{',pos);end=s.index('\n',si)
 block=s[start:end]
 s=s[:start]+'\\par\\noindent\\begin{minipage}{\\linewidth}\n'+block+'\n\\end{minipage}\\par\n'+s[end:]
p.write_text(s)
print('Protected 14 question starts and six original-plot explanation units')

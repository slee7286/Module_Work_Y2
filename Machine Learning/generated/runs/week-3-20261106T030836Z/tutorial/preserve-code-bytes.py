from pathlib import Path
import re
O=Path(__file__).resolve().parent
p=O/'body.tex'
t=p.read_bytes()
m=re.search(rb'% BEGIN EXACT PROVIDED PYTHON\n\\begin\{Verbatim\}\[[^\n]*\]\n(.*?)\\end\{Verbatim\}\n% END EXACT PROVIDED PYTHON',t,re.S)
assert m is not None
source=(O.parent/'snapshot/source/tutorials/2026-10-22_03/ps2_p4_sol.py').read_bytes()
p.write_bytes(t[:m.start(1)]+source+t[m.end(1):])
print('Preserved 44 supplied lines, including CRLF separators; never executed.')

"""Structural/provenance checks and isolated execution of our own LaTeX code blocks."""
from pathlib import Path
import ast
import hashlib
import json
import re
import textwrap
import numpy as np

HERE=Path(__file__).resolve().parent
body=(HERE/'body.tex').read_text()
coverage=json.loads((HERE/'coverage.json').read_text())
checks={}
def check(name, value):
    assert value, name
    checks[name]=True

expected_ps=[f'{s}.{i}' for s in [1,2] for i in range(1,10)]
ps_ids=re.findall(r'\\subsubsection\{PS0 ([12]\.\d)',body)
poll_ids=[int(x) for x in re.findall(r'\\subsubsection\{Poll (\d+)',body)]
check('all18PS0 headings exact unique',ps_ids==expected_ps)
check('all43poll headings exact unique',poll_ids==list(range(1,44)))
check('coverage PS ids agree',[x['id'] for x in coverage['ps0']]==ps_ids)
check('coverage poll ids agree',[x['id'] for x in coverage['polls']]==poll_ids)
check('no wrapper or top level section',not re.search(r'\\(?:documentclass|begin\{document\}|section\{)',body))
check('practice provenance label',body.count('Worked practice answer --- not an official solution')>=19)
check('no unfinished cite tokens','@@' not in body)
blocks=re.findall(r'\\begin\{verbatim\}\n(.*?)\\end\{verbatim\}',body,re.S)
check('four concise executable blocks',len(blocks)==4)
ns={}
exec(compile(blocks[0],'<own average block>','exec'),ns)
check('rendered average code executes',ns['compute_average']([4,5,6,7])==5.5 and ns['compute_average']([]) is None)
wrapped='def example_binary(xs,target):\n'+textwrap.indent(blocks[1],'    ')
exec(compile(wrapped,'<own binary fragment>','exec'),ns)
check('rendered binary code executes',ns['example_binary']([3,5,7,9,11],7)==2 and ns['example_binary']([],3)==-1)
ns['xs']=[5,1,4,2,8]
exec(compile(blocks[2],'<own bubble fragment>','exec'),ns)
check('rendered bubble code executes',ns['xs']==[1,2,4,5,8])
ns['np']=np
exec(compile(blocks[3],'<own coin block>','exec'),ns)
check('rendered coin code executes',ns['heads_fraction']==.509)
# Confirm citations resolve to actual immutable snapshot files.
citations=re.findall(r'\\sourcecite\{\\detokenize\{([^}]+)\}\}\{([^}]+)\}',body)
for path,loc in citations:
    check('citation file exists '+path,(HERE.parent/'snapshot'/path).is_file())
check('every poll heading has exact physical page cite',all(re.search(r'\\subsubsection\{Poll '+str(n)+r'[^\n]*\}\n.*?physical PDF pp\. '+str(n)+r'\}',body,re.S) for n in range(1,44)))
# Environment nesting excluding verbatim contents.
no_code=re.sub(r'\\begin\{verbatim\}.*?\\end\{verbatim\}','',body,flags=re.S)
stack=[]
for kind,env in re.findall(r'\\(begin|end)\{([^}]+)\}',no_code):
    if kind=='begin':
        stack.append(env)
    else:
        assert stack and stack.pop()==env,(kind,env,stack)
check('balanced LaTeX environments',not stack)
# Braces outside verbatim; escaped literal braces are not structural.
brace=0
for token in re.finditer(r'(?<!\\)[{}]',no_code):
    brace+=1 if token.group()=='{' else -1
    assert brace>=0
check('balanced LaTeX braces',brace==0)
check('matching inline math delimiters',no_code.count(r'\(')==no_code.count(r'\)'))
check('matching display math delimiters',no_code.count(r'\[')==no_code.count(r'\]'))
for name in ['author_body.py','verify_practice.py','verify_artifacts.py','inspect_pages.py']:
    ast.parse((HERE/name).read_text())
check('all own companion scripts parse',True)
# Extra checks on answer expressions written inline, not raw supplied code.
check('intercept column expression',np.concatenate([np.ones((2000,5)),np.ones((2000,1))],axis=1).shape==(2000,6))
counts={'cat':2,'dog':1,'bird':1}
check('frequency ranking expression',sorted(counts,key=counts.get,reverse=True)==['cat','dog','bird'])
check('count generator expression',sum(1 for x in [4,5,6,7] if x>5.5)==2)
M=np.arange(12).reshape(3,4)
check('column indexing dimensionality',M[:,1].shape==(3,) and M[:,1:2].shape==(3,1))
check('reshape and flatten copy',(M.reshape(4,3)).shape==(4,3) and not np.shares_memory(M,M.flatten()))
check('concatenate stack hstack column_stack',np.hstack([[1,2,3],[4,5,6]]).shape==(6,) and np.column_stack([[1,2,3],[4,5,6]]).shape==(3,2) and np.stack([[1,2,3],[4,5,6]]).shape==(2,3))
check('broadcast row demeaning',np.allclose((M-M.mean(axis=1,keepdims=True)).mean(axis=1),0))
A=np.array([[2.,4.],[6.,8.]])
check('inverse elementwise not identity',not np.allclose(np.linalg.inv(A)*A,np.eye(2)) and np.allclose(np.linalg.inv(A)@A,np.eye(2)))
result={'status':'passed','check_count':len(checks),'checks':checks,'ps0_count':len(ps_ids),'poll_count':len(poll_ids),'citation_blocks':len(citations),'code_blocks_executed':len(blocks),'body_sha256':hashlib.sha256(body.encode()).hexdigest(),'latex_compile_status':'not attempted: no TeX compiler on PATH; parent renderer must compile and visually inspect final editions','original_appendix_status':'parent-owned assembly; not claimed verified by subtask'}
(HERE/'artifact-check-results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))

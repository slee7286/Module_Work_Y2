"""Native source and coverage checks, run with module-knowledge/.venv/bin/python -B. No compilation."""
from pathlib import Path
import re,subprocess,hashlib,json,unicodedata,difflib
import pymupdf as pdf
from PIL import Image
from module_knowledge.latex import _clean_body
root=Path(__file__).resolve().parents[2];snap=root/'snapshot';src=snap/'exams'/'finals';inventory=json.loads((root/'inventory.json').read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def compact(text):return ''.join(unicodedata.normalize('NFKC',text).split())
def extract(page):return subprocess.check_output(['pdftotext','-layout','-f',str(page),'-l',str(page),str(original),'-'],text=True)
def lexical(text,latex=False):
    if latex:
        text=re.sub(r'\\begin\{Verbatim\}\[.*?\]\n(.*?)\\end\{Verbatim\}',lambda m:'' if 'import numpy' in m[1] else m[1],text,flags=re.S)
        text=re.sub(r'\\begin\{(?:enumerate|itemize)\}(?:\[.*?\])?', '', text)
        text=re.sub(r'\\begin\{(?:array|tabular)\}[^\n]*','',text)
        text=re.sub(r'\\(?:begin|end)\{[^}]+\}', '',text)
        for old,new in [(r'\ell','l'),(r'\lVert','k'),(r'\rVert','k'),(r'\in ',' '),(r'\item',' ')]:text=text.replace(old,new)
        text=re.sub(r'\\[a-zA-Z]+','',text)
    else:
        text=re.sub(r'(?m)^\s*(?:•\s*)?\([a-g]\)\s+', '',text)
    text=unicodedata.normalize('NFKC',text).replace('ℓ','l')
    return ''.join(re.findall('[A-Za-z]',text))
def prosecheck(orig,tex):
    # Alphabetical stream includes single-letter inline variables. Equation summation limits
    # are spatially reordered by pdftotext in B3 only; check that expression separately.
    if 'coordinate-wise median' in tex:
        assert r'\sum_{x\in S}\lVert x-m\rVert_1=\sum_{x\in S}|x_1-m_1|+\sum_{x\in S}|x_2-m_2|' in tex
        tex=re.sub(r'Show that.*?1 point','Show that 1 point',tex,flags=re.S)
        orig=re.sub(r'Show that.*?\(b\) Why does','Show that 1 point\n(b) Why does',orig,flags=re.S)
    a=lexical(orig);b=lexical(tex,True)
    if a!=b:
        print('lexical diff',label,[(tag,a[i-15:j+15],b[k-15:l+15]) for tag,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if tag!='equal'])
    return a==b

def check_markup(tex):
    assert tex.startswith('\\subsection{') and not re.search(r'\\(?:section|sourcecite|documentclass|usepackage|input)\b',tex)
    plain=re.sub(r'\\begin\{Verbatim\}.*?\\end\{Verbatim\}','',tex,flags=re.S)
    assert not re.search(r'(?<!\\)%',plain)
    stack=[]
    for kind,env in re.findall(r'\\(begin|end)\{([^}]+)\}',plain):
        if kind=='begin':stack.append(env)
        else:assert stack.pop()==env
    assert not stack
    assert len(re.findall(r'(?<!\\)\\\[',plain))==plain.count('\\]') and len(re.findall(r'(?<!\\)\$',plain))%2==0
    for char in re.findall(r'(?<!\\)[{}]',plain):
        if char=='{':stack.append(char)
        else:assert stack.pop()=='{'
    assert not stack

assert sorted(p.name for p in src.iterdir() if p.is_file())==['ml_revision_lectures5-10.pdf','mock_a.pdf','mock_b.pdf','study_guide.pdf']
for p in src.iterdir():
    if p.is_file():assert digest(p)==inventory[p.relative_to(snap).as_posix()]
assert 'solutions to the mock final exams' in pdf.open(src/'study_guide.pdf')[17].get_text()
assert not any('mock' in p.get_text().lower() for p in pdf.open(src/'ml_revision_lectures5-10.pdf'))
for s in 'ab':
    home=root/s;out=home/'checks';body=home/'body.tex';original=src/('mock_'+s+'.pdf');doc=pdf.open(original)
    assert len(doc)==7 and 'PAGE INTENTIONALLY BLANK' in doc[1].get_text()
    full=body.read_text();clean=_clean_body(full);assert '\\sourceinfo' not in clean
    for tex in (full,clean):check_markup(tex)
    anchors=[a for a in re.findall(r'\\(?:subsection|paragraph)\{([^{}]+)\}',full) if re.fullmatch('[A-Za-z0-9 ,:?.]{10,85}',a) and len(a.split())>=2];assert len(anchors)==9
    assert anchors[1:]==[x+' '+s.upper()+str(j) for j in range(1,5) for x in ('Complete question','Independent worked solution')]
    headings=list(re.finditer(r'\\paragraph\{(?:Complete question|Independent worked solution) [AB]\d\}\\mbox\{\}\\par\\nobreak',clean));assert len(headings)==8
    pairs: list[dict]=[]
    for j in range(4):
        q=clean[headings[j*2].end():headings[2*j+1].start()];label=s.upper()+str(j+1)
        orig=extract(j+3).split('Exam continues')[0].split('\n',1)[1]
        if j==3:
            orig=orig.split('1   import')[0].split('Problem continues')[0].split('Page 6 of 7')[0]+extract(7).split('END OF EXAM')[0]
        expected=list(map(int,re.findall(r'(\d+)\s+points?\b',orig)));found=list(map(int,re.findall(r'\\textbf\{(\d+) points?\}',q)))
        assert expected==found and sum(found)==[20,30,20,30][j],(label,expected,found)
        # Compare ordered signed numeric literals (including matrices, subscripts and tables).
        # -raw preserves order of coefficients; remove only automatic outer list numbering,
        # the top problem heading, and the spurious 7 extracted for the mapsto arrow.
        page=[3,4,5,7][j]
        raw=subprocess.check_output(['pdftotext','-raw','-f',str(page),'-l',str(page),str(original),'-'],text=True).split('END OF EXAM')[0].split('Exam continues')[0]
        if j<3:raw=raw.split('\n',1)[1]
        raw=re.sub(r'(?m)^\d+\. ', '',raw.replace('−','-').replace('7→','→'))
        token=r'-?\d+(?:\.\d+)?'
        numeric_q=re.sub(r'\\begin\{Verbatim\}\[.*?\]\n(.*?)\\end\{Verbatim\}',lambda m:'' if 'import numpy' in m[1] else m[1],q,flags=re.S)
        numeric_q=re.sub(r'\\Needspace\{\d+\\baselineskip\}','',numeric_q)
        values=re.findall(token,raw);native=re.findall(token,numeric_q)
        assert values==native,(label,values,native)
        ok=prosecheck(orig,q)
        pairs.append(dict(id=label,pages=[j+3] if j<3 else [6,7],question=anchors[j*2+1],solution=anchors[j*2+2],marks_by_subpart=found,points=sum(found),alphabetic_stream=ok,signed_numeric_tokens_matched=len(values)))
    assert sum(x['points'] for x in pairs)==100 and all(x['alphabetic_stream'] for x in pairs)
    def blocks(t):return re.findall(r'\\begin\{Verbatim\}\[breaklines=true,[^\n]+\]\n(.*?)\n\\end\{Verbatim\}',t,re.S)
    literal=blocks(full);assert literal==blocks(clean) and len(literal)==(1 if s=='a' else 2)
    lines=literal[0].splitlines();assert lines==list(json.loads((out/'line-ledger.json').read_text()).values())
    if s=='a':
        # Image-only original inspected visually. Independently check ink span/origin of each non-empty line
        # against the fixed-width cell grid. Exclude thin indentation guides on blank lines.
        ix=doc[5].get_images()[0][0];pix=pdf.Pixmap(doc,ix);im=Image.open(out/'code-source.png').convert('RGB');assert im.tobytes()==pix.samples
        for i,row in enumerate(lines):
            pts=[x for x in range(41,580) if any(min(im.getpixel((x,y)))<130 for y in range(19*i+2,19*i+16))]
            if not row:assert not pts,(i,pts);continue
            assert abs(min(pts)-47-7.7*(len(row)-len(row.lstrip())))<4 and abs(max(pts)-46-7.7*len(row))<5,(i+1,min(pts),max(pts),row)
        how='p. 6 image xref '+str(ix)+': visual line comparison, ink spans and indentation vs monospaced grid. Original raster hash '+digest(out/'code-source.png')
    else:
        source={int(i):v for i,v in re.findall(r'(?m)^ *(\d{1,2})(?: +(.*))?$',extract(6))};assert len(source)==len(lines)==35
        for i,row in enumerate(lines,1):
            assert compact(source[i]).replace('−','-')==compact(row),(i,source[i],row)
            if row:
                start=min(x for x,y,*_ in doc[5].get_text('words') if x>51 and abs(y-145.6-(i-1)*14.445)<1)
                assert abs(start-56.7-(len(row)-len(row.lstrip()))*21.5/4)<1
        assert compact(literal[1]) in compact(extract(7))
        how='p. 6 pdftotext -layout: all 35 lines match after ignoring whitespace and mapping U+2212 to ASCII minus; U+201D retained; leading indentation independently checked by word coordinates. p. 7 both supplied output lines match.'
    assets=re.findall(r'\\includegraphics\[[^\]]+\]\{(figures/[a-z0-9-]+\.pdf)\}',full)
    assert len(assets)==full.count('\\includegraphics')==(1 if s=='a' else 2)
    assert set(assets)=={str(f.relative_to(home)) for f in (home/'figures').glob('*.pdf')}
    figures={}
    for file in assets:
        pic=pdf.open(home/file);assert len(pic)==1 and len(pic[0].get_drawings())>4 and not pic[0].get_images()
        figures[file]=dict(sha256=digest(home/file),kind='independent vector answer sketch, not reproduced source',render='checks/'+Path(file).stem+'.png')
    summary=dict(source=original.relative_to(snap).as_posix(),source_sha256=digest(original),body_sha256=digest(body),instructions='p. 1, original instructions and point split. p. 2 intentionally blank; no answer. Running folios, repeated footers, logo and navigation not reproduced.',authority='All answers independent. Guide p. 18 announces a separate solution release (16 December 2026, 3 pm). No official solution in the four supplied finals files. Revision pp. 22–24 support squared-error and Ridge conventions only.',answers=pairs,marked_subparts=sum(len(x['marks_by_subpart']) for x in pairs),marks=100,reading_checks=anchors,code_lines=len(lines),code_sha256=hashlib.sha256(literal[0].encode()).hexdigest(),code_review=how,figures=figures,checks='Full/clean markup, matching question/answer anchors, question alphabetic stream (B3 summation checked separately), exact subpart marks; mathematical typography and tables reviewed visually against all source renders. See math.json for independent calculations and seeded.json for independent Q4 checks. No supplied listing executed. Compilation and integrated visual review delegated to parent.')
    (out/'coverage.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(s,'marks',summary['marks'],'parts',summary['marked_subparts'],'code',len(lines),'figure count',len(assets),'words',[p['alphabetic_stream'] for p in pairs])

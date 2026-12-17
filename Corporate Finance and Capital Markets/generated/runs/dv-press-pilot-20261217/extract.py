"""Read the two real BIFF workbooks without executing workbook code. Retain only the case evidence."""
from pathlib import Path
from hashlib import sha256
import xlrd,struct,json,olefile,shutil,math
from xlrd.formula import decompile_formula, FMLA_TYPE_CELL
root=Path(__file__).resolve().parent
module=root.parents[2]; base=root.parent/'complete-20261213'
rows=json.loads((base/'sources.json').read_text());sources={}
for k in ['s070','s071','s072','s073','s074']:
    record=rows[k]; rel=Path(record['path']);assert not rel.is_absolute() and not set(q.lower() for q in rel.parts[:-1]).intersection({'project','projects','..'})
    old=base/'snapshot'/rel; path=module/rel; dest=root/'snapshot'/rel
    for p in [old,path]:assert p.resolve()==p and sha256(p.read_bytes()).hexdigest()==record['sha256']
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():shutil.copyfile(old,dest)
    assert sha256(dest.read_bytes()).hexdigest()==record['sha256']; sources[k]=record

def inspect(k):
    path=root/'snapshot'/sources[k]['path']; book=xlrd.open_workbook(path); assert book.nsheets==1
    sheet=book.sheet_by_index(0)
    with olefile.OleFileIO(path) as ole: blob=ole.openstream('Workbook').read()
    pos=0;forms={};numeric=set()
    while pos+4<=len(blob):
        t,n=struct.unpack_from('<HH',blob,pos);pos+=4
        if t in (0x0006,0x0203,0x027e):
            i,j=struct.unpack_from('<HH',blob,pos);addr=xlrd.cellname(i,j)
            if t==6:
                size=struct.unpack_from('<H',blob,pos+20)[0]
                if addr in ('Q83','Q89','Q94','R94','N96','R96','Q96','E160','E165','E175','E177','E179','E181','E183'):
                    forms[addr]=decompile_formula(book,blob[pos+22:pos+22+size],size,FMLA_TYPE_CELL,i,j)
            else:numeric.add(addr)
        pos+=n
    refs={}
    def grab(rr,cols):
        for i in rr:
            for col in cols:
                j=ord(col)-65;value=sheet.cell_value(i-1,j); assert isinstance(value,float),(i,col,value);refs[col+str(i)]=value
    if k=='s073':
        grab([13,14,16,19,20,21,28,29,35,39,41,61,62,63,64,65,67,68,70,72,90],'EFGHIJKLMNO')
        grab([103,104,106,109,110,112,116,117,120],'CDEFGHIJKL')
        grab([89,137,139,141,143,145,147,149,151,157,160,162,165,175,177,179,181,183],'E')
        assert forms['E175']=='NPV(E165,C120:L120)'
    else:
        grab([83,86,89],'GHJKNOQR');grab([78],'HIJKNO');grab([92,96],'NQR');grab([94],'QR')
        assert 'Q86' in numeric and refs['Q86']==.726 and forms['Q83']=='G83/O83' and forms['Q89']=='G89/O89'
        assert forms['R94']=='R92*H78*I78/1000.0'
    return dict(sheet=sheet.name,source=k,values=refs,formulas=forms,constant_Q86='Q86' in numeric)
book={'sources':sources,'dcf':inspect('s073'),'comps':inspect('s071')}
(root/'case.json').write_text(json.dumps(book,ensure_ascii=False,indent=2)+'\n')
print('Frozen:',len(sources),[(s,len(book[s]['values']),book[s]['sheet']) for s in ('dcf','comps')]);print(book['dcf']['formulas'],book['comps']['formulas'])

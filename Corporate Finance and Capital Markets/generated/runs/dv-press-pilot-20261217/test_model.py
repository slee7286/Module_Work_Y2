"""Independent checks, evaluated by real Calc on copies; never execute the supplied XLS files."""
import os,sys,subprocess,math,json,hashlib,zipfile,shutil
from pathlib import Path
import openpyxl as xl
from openpyxl.utils import get_column_letter as L
from xml.etree import ElementTree as ET
from tempfile import TemporaryDirectory
root=Path(__file__).resolve().parent
case=json.loads((root/'case.json').read_text());d=case['dcf']['values'];m=case['comps']['values']
stem='DV_Press_Section_13'
tabs=['Start','Practice','Inputs','Accounts','Flows','DCF','Scenarios','Comps','Bid']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def calc(in_dir,out_dir,fmt):
    out_dir.mkdir(exist_ok=True); cmd=['docker','run','--rm','--network','none','--user','1000:1000','--cap-drop','ALL','--security-opt','no-new-privileges','--memory=1500m','--cpus=2','-e','HOME=/tmp','-v',str(in_dir)+':/in:ro','-v',str(out_dir)+':/out:rw','local/cf-calc:1','-env:UserInstallation=file:///tmp/profile','--headless','--convert-to',fmt,'--outdir','/out']
    src=sorted(in_dir.glob('*.xlsx')); assert src
    a=subprocess.run(cmd+['/in/'+q.name for q in src],text=True,capture_output=True,timeout=110); assert a.returncode==0 and all((out_dir/(q.stem+'.'+fmt)).exists() for q in src),(a.stderr,a.stdout)

def close(x,y): return isinstance(x,(float,int)) and math.isclose(x,y,abs_tol=1e-7,rel_tol=1e-9)
def check(book,scenario='base'):
    assert book.sheetnames==tabs
    def cell(t,a):return book[t][a].value
    def expect(t,a,v):
        x=cell(t,a);assert (close(x,v) if isinstance(v,(float,int)) else x==v),(scenario,t,a,x,v)
    for ws in book:
        for row in ws:
            for c in row: assert c.data_type!='e',(scenario,ws.title,c.coordinate,c.value)
    w=d['E165'];growth=d['E149']; debt=d['E147'];flows=[d[k+'120'] for k in 'CDEFGHIJKL'];bid=50
    if scenario=='growth':growth=.03
    if scenario=='spread':growth=w
    if scenario=='cost':w+=.01*.25*(1-.37)
    if scenario=='debt':debt+=3200
    if scenario=='sales':flows[0]+=1000*(1-d['E151'])
    if scenario=='overbid':bid=75
    def value(w,g):return (sum(v/(1+w)**i for i,v in enumerate(flows,1))+flows[-1]*(1+g)/(w-g)/(1+w)**10-debt)*1000/d['E145']
    for i,x in enumerate(flows,6):
        expect('Flows','H'+str(i),x);expect('Flows','J'+str(i),x/(1+w)**(i-5))
    expect('DCF','B6',d['E160']);expect('DCF','B7',w)
    for r in range(7,12):
        for j in range(2,7):
            rate=w+(r-9)*.005;g=growth+(j-4)*.01
            expect('Scenarios',L(j)+str(r),'Invalid' if rate-g<=1e-12 else value(rate,g))
    if scenario=='spread':
        expect('DCF','B19','Invalid');expect('Bid','B17','Invalid');return
    expect('DCF','B19',value(w,growth));expect('Bid','B17',(value(w,growth)-bid)*1.6)
    if scenario=='base':
        for a,b in [('B10','E175'),('B14','E177'),('B15','E179'),('B17','E181'),('B19','E183')]:expect('DCF',a,d[b])
        for a,b in [('B15','Q96'),('B16','R96'),('B17','N96')]:expect('Comps',a,m[b])
        expect('Comps','B18',(m['Q83']+m['G86']/m['O86']+m['Q89'])/3*m['O78']/1.6);expect('Bid','B12',37.5)
        for r in range(6,18):expect('Practice','C'+str(r),'Try it')
    if scenario=='correct':
        for r in range(6,18):expect('Practice','C'+str(r),'Correct')
    if scenario=='wrong':expect('Practice','C6','Retry')

def cache(original,calced,target):
    from lxml import etree as et
    ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    with zipfile.ZipFile(original) as src,zipfile.ZipFile(calced) as values,zipfile.ZipFile(target,'w') as dest:
        for z in src.infolist():
            data=src.read(z)
            if z.filename.startswith('xl/worksheets/sheet') and z.filename.endswith('.xml'):
                ws=et.fromstring(data);vc=et.fromstring(values.read(z.filename));ref={v.get('r'):v for v in vc.iter(ns+'c')}
                for cell in ws.iter(ns+'c'):
                    if cell.find(ns+'f') is None:continue
                    v=ref[cell.get('r')];typ=v.get('t','n');assert typ in ('n','str','b'),(z.filename,cell.get('r'),typ)
                    result=v.findtext(ns+'v'); assert result is not None,(z.filename,cell.get('r'))
                    cell.set('t',typ);value=cell.find(ns+'v')
                    if value is None:value=et.SubElement(cell,ns+'v')
                    value.text=result
                data=et.tostring(ws,encoding='UTF-8')
            dest.writestr(z,data)

def run(out):
    original=out/'input'/(stem+'.xlsx');assert original.exists(),'No editable model built yet'
    wb=xl.load_workbook(original);assert wb.sheetnames==tabs
    assert all(s.freeze_panes and s.print_area for s in wb)
    assert wb.calculation.fullCalcOnLoad
    n=sum(c.data_type=='f' for w in wb for row in w for c in row);assert n>200
    assert all(wb['Practice'][f'B{r}'].value is None for r in range(6,18))
    tests={'growth':('Inputs','B13',.03),'cost':('Inputs','B10',.095),'debt':('Inputs','B14',18200),'sales':('Accounts','C7',d['F14']+1000),'spread':('Inputs','B13',d['E165']),'wrong':('Practice','B6',-99),'overbid':('Inputs','B16',75)}
    with TemporaryDirectory(dir=os.environ['TMPDIR']) as tmp:
        tmp=Path(tmp);a=tmp/'cases';a.mkdir();b=tmp/'calc';shutil.copy(original,a/'base.xlsx')
        for name,(tab,addr,value) in tests.items():
            test=xl.load_workbook(original);test[tab][addr]=value;test.save(a/(name+'.xlsx'))
        # Independently derived answers for a learner who fills in all twelve cells.
        ans=[d['C120'],d['E160'],d['E165'],d['E175'],d['L120']*1.04,d['E177'],d['E183'],m['Q96'],m['R96'],m['N96'],37.50,(d['E183']-50)*1.6]
        for r,num in enumerate(ans,6):wb['Practice'][f'B{r}']=num
        wb.save(a/'correct.xlsx');calc(a,b,'xlsx')
        for name in ['base',*tests,'correct']:
            check(xl.load_workbook(b/(name+'.xlsx'),data_only=True),name);print('Calculated:',name)
        target=out/(stem+'.xlsx');cache(original,b/'base.xlsx',target)
        check(xl.load_workbook(target,data_only=True));a1=xl.load_workbook(target);a2=xl.load_workbook(original)
        assert [(s.title,c.coordinate,c.value) for s in a1 for row in s for c in row if c.data_type=='f']==[(s.title,c.coordinate,c.value) for s in a2 for row in s for c in row if c.data_type=='f']
        with zipfile.ZipFile(target) as z:
            assert not z.testzip() and not any('externalLinks' in f or 'vbaProject' in f for f in z.namelist());assert not any(b'TargetMode="External"' in z.read(f) for f in z.namelist() if f.endswith('.rels'))
        preview=tmp/'preview';preview.mkdir();shutil.copy(target,preview/target.name);calc(preview,out/'render','pdf')
    rec={'sheets':tabs,'formulas':n,'cases':['base',*tests,'correct'],'sha256':sha(target)}; (out/'model-checks.json').write_text(json.dumps(rec,indent=2));print(n,'formulas')
if __name__=='__main__':run(root/sys.argv[1])

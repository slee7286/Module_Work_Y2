"""End-to-end workbook, practice and guide checks independent of the construction code."""
from test_model import root,calc,xl,d,L,close,stem,tabs,check,sha
from tempfile import TemporaryDirectory
import sys,os,json,pymupdf as f,re
from pathlib import Path
folder=root/sys.argv[1];pdfs=root/sys.argv[2]/'publication';book=folder/(stem+'.xlsx')
wb=xl.load_workbook(book);cached=xl.load_workbook(book,data_only=True);check(cached)
links=[];formulas=[]
for sheet in wb:
    for row in sheet:
        for c in row:
            if c.hyperlink:
                dest=c.hyperlink.location;links.append(dest);assert dest in [f"'{q}'!A1" for q in tabs]
            if c.data_type=='f':
                assert cached[sheet.title][c.coordinate].value is not None
                formulas.append((sheet.title,c.coordinate))
assert len(links)==35 and len(formulas)==208
for r,original in [(15,41),(23,70),(24,72),(25,90)]:
    for j in range(11):assert close(cached['Accounts'].cell(r,j+2).value,d[L(j+5)+str(original)])
# Test the student's formula path rather than just filling answers with constants.
responses=['=Accounts!C15*(1-Inputs!B9)-Accounts!C13+Accounts!C25-Accounts!B25-(Accounts!C23-Accounts!B23)-(Accounts!C24-Accounts!B24)', '=Inputs!B7+Inputs!B8*Inputs!B6','=B7*(1-Inputs!B11)+Inputs!B11*Inputs!B10*(1-Inputs!B9)','=NPV(B8,Flows!H6:H15)','=Flows!H15*(1+Inputs!B13)','=B10/(B8-Inputs!B13)/(1+B8)^10','=(B9+B11-Inputs!B14)*1000/Inputs!B15','=AVERAGE(Comps!F6:F8)*Inputs!B18*1000000/Inputs!B15','=AVERAGE(Comps!E6:E8)*Inputs!B19*Inputs!B20*1000/Inputs!B15','=AVERAGE(Comps!H6:H8)*Inputs!B17','=(SUM(Bid!B6:B10)*1000000-Inputs!B14*1000)/Inputs!B15','=(B12-Inputs!B16)*Inputs!B15/1000000']
with TemporaryDirectory(dir=os.environ['TMPDIR']) as tmp:
    tmp=Path(tmp);src=tmp/'trials';src.mkdir();res=tmp/'results'
    for n,v in enumerate(responses,6):wb['Practice'][f'B{n}']=v
    wb.save(src/'exercise.xlsx');wb['Inputs']['B13']=.03;wb.save(src/'rerun.xlsx');calc(src,res,'xlsx')
    prices=[]
    for name,expected in [('exercise',66.30),('rerun',60.57)]:
        run=xl.load_workbook(res/(name+'.xlsx'),data_only=True);check(run,'correct' if name=='exercise' else 'growth');p=run['Practice'];assert p['B20'].value==12
        prices.append(p['B12'].value);assert round(prices[-1],2)==expected and close(prices[-1],run['Scenarios']['D9'].value)
        assert close(run['DCF']['B10'].value,d['E175']) and close(run['DCF']['B23'].value,0)
print('Live practice recalculated 12/12 twice; prices:',prices)
compact=lambda t: re.sub(r'\s+','',t)
pre=f.open(folder/'render'/(stem+'.pdf'));assert len(pre)==len(tabs)
for pg,t in zip(pre,cached):
    normal=lambda s:re.sub('[^a-zA-Z0-9]','',s)
    txt=pg.get_text();assert '###' not in txt
    for row in t:
        for c in row:
            if isinstance(c.value,str):assert normal(c.value) in normal(txt),(t.title,c.coordinate)
assert json.loads((pdfs/'build-report.json').read_text())['status']=='checks-passed'
info=[]
for s in ('','_FULL'):
    path=pdfs/(stem+s+'.pdf');doc=f.open(path);assert len(doc)==7
    toc=doc.get_toc();assert [e[2] for e in toc]==[3,3,4,5,6,7]
    assert [l['page']+1 for l in doc[1].get_links()]==[e[2] for e in toc for _ in range(2)]
    for _,title,page in toc:assert compact(title) in compact(doc[page-1].get_text())
    for i,markers in enumerate([['8,165.63','C6+D6+E6-F6-G6'],['12.56%','10.75875%','54,264.02','12,547.34','185,645.87','66,819.75','106,083.77','66.30','=NPV(B8,Flows!H6:H15)'],['60.57','48.99','B11','Invalid','12,547.60'],['0.726','1.086881','51.14','49.32','43.44','60.49','9.35'],['37.50','26.08','16.91','1.62','winner’s curse']],2):
        content=compact(doc[i].get_text())
        for item in markers:assert compact(item) in content,(i,item)
        assert ('[sources/' in content)==bool(s)
    info.append(dict(file=path.name,sha256=sha(path),pages=len(doc),contents_links=len(doc[1].get_links()),bookmarks=len(toc)))
print('Study and source guide numbers, bookmarks and page destinations verified')
record=dict(workbook=sha(book),tabs=tabs,links=len(links),formulas=len(formulas),account_ties=44,student_answers=responses,DCF_prices=prices,scores=[12,12],editions=info)
(root/'accepted.json').write_text(json.dumps(record,indent=2))

"""Prepare versioned input manifests, never postprocess the publisher's TeX."""
from pathlib import Path
import json,re,sys
r=Path(__file__).resolve().parent
ledger=json.loads((r/'source-ledger.json').read_text())
lineage=json.loads((r/'lineage.json').read_text())
checks={
'09-class':['Gertrude is interested','details of the graph','library(margins)','2.11e-23','geom_line(aes(y = yhat2)','Supplied class solution: reading','Reading the three layers','Intercept test','Go back to our lecture slides','the same student will accept','apply the two fitted equations','LPM at £20','Logit at £20','Take the model in the lecture','from latent utility','One observation','In words.'],
'11-exam':['Students must answer','Alex is a researcher','obtain OLS estimates','Suggested answer 1','Lauren is a data analyst','implication for Lauren','Suggested answer 2','Rachel is a researcher','Explain what Ela might mean','Suggested answer 3','What is meant by the term','describing choice data','Suggested answer 4','Karima is interested','answer this question','library(plm)','5.55e-06','Suggested answer 5','Gertrude is interested','details of the graph','library(margins)','8.58e-21','geom_line(aes(y = yhat2)','Suggested answer 6','Two bands']}
for name,meta in lineage.items():
    folder=r/name
    if not (folder/'body.tex').exists():continue
    refs=meta['refs']; paths={}; figs=[]; sources=[]
    for file in sorted(folder.glob('*.tex')):
        text=file.read_text()
        def register(hit):
            alias,locator=hit.groups();path=refs.get(alias,alias);assert path in ledger,(path,name)
            paths[path]=next(k for k,v in refs.items() if v==path)
            sources.append({'path':path,'locator':locator})
            return '\\sourcecite{'+path+'}{'+locator+'}'
        out=re.sub(r'\\sourcecite\{([^}]+)\}\{([^{}]+)\}',register,text)
        assert out.count('\\sourcecite{')==text.count('\\sourcecite{')
        if out!=text:file.write_text(out)
        figs.extend(re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}',out))
    event={k:meta[k] for k in ['label','number','title','date']}
    if name=='11-exam':
        event.update(label='Example exam',number=2026,title='Worked paper')
    event.update(body_file='body.tex',sources=sources,reading_checks=checks.get(name,[meta['title'].split(' and ')[0]]))
    roles={'questions':'tutorial_question','solutions':'tutorial_solution','paper':'mock_question','key':'mock_solution','slides':'lecture_slides','code':'tutorial_code','data':'tutorial_data'}
    src=[{'path':p,'role':roles.get(k,'lecture_transcript'),'sha256':ledger[p]['sha256']} for p,k in paths.items()]
    kind='lectures' if meta['label']=='Lecture' else 'resources'
    manifest={'module':'Econometrics 1','academic_year':'2026--27','title':event['label']+' '+str(event['number'])+' — '+meta['title'],'source_files':src,'assets':sorted(set(figs)),kind:[event]}
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
print('Prepared',len(list(r.glob('??-*/manifest.json'))),'manifests')

from assemble import name,load,save,r,P,os,sys,sha,re,compile_notes
import tempfile,zipfile,hashlib,pymupdf as f
out=r/sys.argv[1]; pub=out/'publication'; v=load(out/'verification.json');assert v['full_scope'];checks=load(out/'checks.json');os.environ['NOTES_OFFLINE']='1'
zip_path=pub/(name+'_LaTeX.zip'); docs=[P(a['tex']) for a in checks['artifacts'][-2:]];members=docs+sorted((pub/'figures').iterdir());assert len(members)==v['figures']+2
with zipfile.ZipFile(zip_path,'x',zipfile.ZIP_DEFLATED) as z:
 for p in members:z.write(p,p.relative_to(pub))
 z.writestr('README.txt','Corporate Finance and Capital Markets | BUSI50004\nExtract the whole archive. Open the main .tex for the study book, or _FULL.tex for the cited edition. All figures are in figures/. Use XeLaTeX twice or Tectonic (tested with 0.17.0), with Liberation Serif and Liberation Sans installed. No original lecture files or private paths are needed. Retain for private study.\n')
with tempfile.TemporaryDirectory(prefix='cf-portable-') as directory:
 root=P(directory)
 with zipfile.ZipFile(zip_path) as z:
  assert z.testzip() is None;z.extractall(root);count=len(z.namelist())
 for p in members:assert sha(root/p.relative_to(pub))==sha(p)
 test={'artifacts':[{**{k:a[k] for k in ('full','cited','reading_checks')},'tex':str(root/P(a['tex']).name)} for a in checks['artifacts'][-2:]]};compile_notes(test);print(test['status']);results={}
 for a in test['artifacts']:
  assert not a['issues'],(a['issues'],a['log'][-500:]);q=P(a['pdf']);d1=f.open(pub/q.name);d2=f.open(q);assert len(d1)==len(d2) and d1.get_toc()==d2.get_toc();assert all(x.get_text()==y.get_text() for x,y in zip(d1,d2,strict=True));results[q.name]=len(d2);print(q.name,len(d2))
 save(out/'portable.json',dict(members=count,figures=len(members)-2,sha256=sha(zip_path),verified=results))

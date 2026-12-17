"""Install only verified build outputs, preserving prior editions and refusing edits."""
from pathlib import Path
import hashlib, json, os, shutil, tempfile
from contextlib import ExitStack
base = Path(__file__).resolve().parent
home = base.parents[3]
modules = ['Corporate Finance and Capital Markets', 'Econometrics 1', 'Machine Learning', 'Microeconomics 2']
outputs = [['Corporate_Finance_and_Capital_Markets_Complete.pdf', 'Corporate_Finance_and_Capital_Markets_Complete_FULL.pdf', 'Corporate_Finance_and_Capital_Markets_Complete_LaTeX.zip', 'DV_Press_Section_13.xlsx', 'DV_Press_Section_13.pdf', 'DV_Press_Section_13_FULL.pdf', 'index.html'], ['Econometrics_1_Complete.pdf', 'Econometrics_1_Complete_FULL.pdf', 'Econometrics_1_Complete_LaTeX.zip', 'Econometrics_1_R.Rmd', 'Econometrics_1_R.html', 'index.html'], ['Machine_Learning_Complete.pdf', 'Machine_Learning_Complete_FULL.pdf', 'Machine_Learning_Complete_LaTeX.zip', 'Machine_Learning_Python.ipynb', 'Machine_Learning_Python.html', 'index.html'], ['Microeconomics_2_Complete.pdf', 'Microeconomics_2_Complete_FULL.pdf', 'Microeconomics_2_Complete_LaTeX.zip', 'index.html']]
expected = {'Corporate Finance and Capital Markets/generated/Corporate_Finance_and_Capital_Markets_Complete.pdf': 'e2146d9d8ffde213c6aa1579c605ee5ac6ec21741b32a95b24c0c9b028fa5b42', 'Corporate Finance and Capital Markets/generated/Corporate_Finance_and_Capital_Markets_Complete_FULL.pdf': 'e0ed12b62ed3d5b3c1636b0020657874257ef75e9d5bcb164f812b93ee19784f', 'Corporate Finance and Capital Markets/generated/Corporate_Finance_and_Capital_Markets_Complete_LaTeX.zip': 'b7b644c8a193e6b4a72799e6a04c6cbe33f014dda66629a7a79d3c04ae4df246', 'Corporate Finance and Capital Markets/generated/DV_Press_Section_13.xlsx': '2fd8156b01ce4441d745dd7d3872efe028fc363ea24756ad4ab70f644e64e307', 'Corporate Finance and Capital Markets/generated/DV_Press_Section_13.pdf': '26f20662d42058449a81370e6bff8309a4bad18c3a9e9773aa77723f981bb0d1', 'Corporate Finance and Capital Markets/generated/DV_Press_Section_13_FULL.pdf': 'eedf612265dcdd5fbe2fbcbaea93ac867ba97e1369f88ab9e9c5053810855d73', 'Corporate Finance and Capital Markets/generated/index.html': '9f3c1769913f53238dde8e77e91ae9d62ce64954a6337963c66d17a55129334a', 'Econometrics 1/generated/Econometrics_1_Complete.pdf': 'ee062fc0704c8b26728a92fdab228d6aef9f33b30b07b29228fb789ae905aba5', 'Econometrics 1/generated/Econometrics_1_Complete_FULL.pdf': 'b69920e21d9948b9fc4b90a73284ec1a7e411ae266c263fa9b3dbc9be1485c13', 'Econometrics 1/generated/Econometrics_1_Complete_LaTeX.zip': '9937734d15d579d9a0cc942c71321088262382101f897632b3d33dd48348979e', 'Econometrics 1/generated/Econometrics_1_R.Rmd': '98afaf1e53edc1e1c8f08931ca87e3bb05392e0831f50f2968b775a8f278d7f3', 'Econometrics 1/generated/Econometrics_1_R.html': '1a2d5432c09cb179c18c55a1d975880aab113e2b722b02d63cbeb67c67602163', 'Econometrics 1/generated/index.html': '411409b6b29629c2dfed242a0ade823880e774114f2e9400370c851a2c82ab6c', 'Machine Learning/generated/Machine_Learning_Complete.pdf': '2ffc7c514243a1f4b2815e87e3c1007191a7ee1f8518742e3e9b864639a1fdc1', 'Machine Learning/generated/Machine_Learning_Complete_FULL.pdf': 'e2de18b79e458f00492708b77628d38ca5f703fae9051c8eb144f58ccc9dd76d', 'Machine Learning/generated/Machine_Learning_Complete_LaTeX.zip': '400b1b013fe68120810c732eff826f3dffa7921684fc990a04fb62825f72fedd', 'Machine Learning/generated/Machine_Learning_Python.ipynb': 'b7070c3083a24d63b3d82007b1446f7e617379378cfdb545b15fbb6c8010a4b8', 'Machine Learning/generated/Machine_Learning_Python.html': 'fb2ec5fff1e3da84d1737ef444b35f3df11e0fbb889d1ec26542e4422664bd6c', 'Machine Learning/generated/index.html': 'a8bb2ab877f17b8d253a0981b0a0fb9a1d964fe1548af2ac8c83ed766223066a', 'Microeconomics 2/generated/Microeconomics_2_Complete.pdf': '7f134dac0007553f9f12aba56446332f5a580dc38dbcae4693cddb3ff08eb2a9', 'Microeconomics 2/generated/Microeconomics_2_Complete_FULL.pdf': 'cf1f3df72a52a947b2040620eeecb702b0d464684de779d8def9cbdfebc0eaa1', 'Microeconomics 2/generated/Microeconomics_2_Complete_LaTeX.zip': '8d4457f65668103640f9964370d903f2752476243624e798e50f96758967ebee', 'Microeconomics 2/generated/index.html': 'dfc4a25fe2179435ff71edd9b31e4eeccf5816edb31ffbcfd524386813feb061', 'Finals.html': '42137851d67b464ada8584f3ad200275adfd2f306270bf0ec670f2fb72ff2d11'}
def digest(p):
    if p.is_symlink():
        raise ValueError(p)
    if not p.exists():
        return None
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def require(ok, path):
    if not ok:
        raise ValueError(f'Unexpected state: {path}')

plans=[]
for name, names in zip(modules,outputs,strict=True):
    out=home/name/'generated'
    run=out/'runs'/base.name
    require(run.resolve()==run,run)
    prior=run/'previous'
    old=json.loads((prior/'originals.json').read_text())['published_before']
    require(old.keys()<=set(names),prior)
    for n in names:
        plans.append((run/'release'/n,out/n,prior/n if n in old else None,old.get(n)))
plans.sort(key=lambda x:x[1].name=='index.html')
plans.append((base/'Finals.html',home/'Finals.html',None,None))
require(len(plans)==len(expected),base)
with ExitStack() as stack:
    temp=Path(stack.enter_context(tempfile.TemporaryDirectory(dir=base,prefix='install-')))
    pending=[]
    for i,(s,d,b,old) in enumerate(plans):
        wanted=expected[str(d.relative_to(home))]
        require(digest(d)==old,d)
        require(digest(s)==wanted,s)
        new=temp/f'{i}-new'; prior=temp/f'{i}-saved'
        shutil.copy2(s,new);require(digest(new)==wanted,new)
        if b is not None:
            require(digest(b)==old,b)
            shutil.copy2(b,prior);require(digest(prior)==old,prior)
        pending.append((new,d,prior,old,wanted))
    changed=[]
    try:
        for new,d,prior,old,wanted in pending:
            require(digest(d)==old,d)
            os.replace(new,d)
            changed.append((d,prior,old,wanted))
        for d,prior,old,wanted in changed:
            require(digest(d)==wanted,d)
    except BaseException:
        for d,prior,old,wanted in reversed(changed):
            if digest(d)==wanted:
                if old is None:
                    d.unlink()
                else:
                    os.replace(prior,d)
        raise
    print('Installed and verified',len(changed),'files; previous editions preserved for',sum(bool(c[2]) for c in changed))

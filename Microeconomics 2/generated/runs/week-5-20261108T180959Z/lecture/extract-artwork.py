from pathlib import Path
import pymupdf as f
import json,hashlib
from PIL import Image
from io import BytesIO
O=Path(__file__).resolve().parent;R=O.parent
(O/'assets').mkdir(exist_ok=True)
d=f.open(R/'snapshot/source/lectures/2026-11-02_05/Algorithmic Pricing.pdf'); ledger=[]
for n in [5,9,10,14,15,16,17,20,23,25,27,28,32]:
 p=d[n-1]; item=p.get_images(full=True)[0]; raw=d.extract_image(item[0]); target=O/'assets'/f'ap-{n:02}.png'
 base=f.Pixmap(d,item[0]); mask=f.Pixmap(d,item[1]); rgba=f.Pixmap(base,mask)
 im=Image.open(BytesIO(rgba.tobytes('png'))).convert('RGBA'); white=Image.new('RGBA',im.size,'white'); white.alpha_composite(im); white.convert('RGB').save(target)
 ledger.append(dict(source='Algorithmic Pricing.pdf',page=n,file=str(target.relative_to(O)),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),method='original embedded image plus original soft mask, composited onto white; not a slide screenshot',xref=item[0],soft_mask_xref=item[1],width=raw['width'],height=raw['height']))
(O/'artwork-ledger.json').write_text(json.dumps(ledger,indent=2))
print(json.dumps(ledger,indent=2))

"""Render both the actual show and every hidden backup for visual QA."""
from pathlib import Path
import json,os,subprocess,re
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support';OUT=HERE/'render';OUT.mkdir(exist_ok=True)
m=json.loads((SUP/'build-manifest.json').read_text());deck=Path(m['output'])
cmd=['docker','run','--rm','--network','none','--user',f'{os.getuid()}:{os.getgid()}','-e','HOME=/output','-v',f'{deck.parent}:/input:ro','-v',f'{SUP}:/build:ro','-v',f'{OUT}:/output','local/efds-slide-renderer:1','-env:UserInstallation=file:///output/lo-profile','--headless','--convert-to','pdf','--outdir','/output','/input/'+deck.name,'/build/all-slides.pptx']
r=subprocess.run(cmd,capture_output=True,text=True,timeout=240);(SUP/'render.log').write_text(r.stdout+r.stderr);r.check_returncode()
subprocess.run(['pdftoppm','-scale-to','1400','-png',str(OUT/'all-slides.pdf'),str(OUT/'slide')],check=True,timeout=150)
imgs=sorted(OUT.glob('slide-*.png'),key=lambda p:int(p.stem.split('-')[-1]))
for off in range(0,len(imgs),4):
    sheet=Image.new('RGB',(1920,1160),'#e7ebeb');draw=ImageDraw.Draw(sheet)
    for j,f in enumerate(imgs[off:off+4]):
        im=Image.open(f);im.thumbnail((950,535));x=j%2*960;y=j//2*580;sheet.paste(im,(x,y+30));draw.text((x+10,y+8),f'Physical {off+j+1}'+(' - backup' if off+j>=20 else ''),fill='black')
    sheet.save(OUT/f'contact-{off//4+1:02}.png')
print(json.dumps({'rendered_slides':len(imgs),'contact_sheets':len(list(OUT.glob('contact-*.png'))),'main_pdf':str(OUT/(deck.stem+'.pdf'))},indent=2))

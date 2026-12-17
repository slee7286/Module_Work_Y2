"""Check actual PDF word bounds against each native PowerPoint text frame."""
from pathlib import Path
from bisect import bisect_left,bisect_right
import json,re
import pymupdf
# Default PDF font boxes include unused ascender/descender space even for digits.
# Use font-size-height boxes so those metrics are not mistaken for visible overflow.
pymupdf.TOOLS.set_small_glyph_heights(True)
from pptx import Presentation
HERE=Path(__file__).resolve().parents[1];SUP=HERE/'support'
m=json.loads((SUP/'build-manifest.json').read_text());deck=Presentation(m['output'])
pdf=pymupdf.open(HERE/'render'/(Path(m['output']).stem+'.pdf'))
def norm(t):return re.sub(r'\s+','',t).replace('ﬁ','fi').replace('ﬂ','fl').replace('\u00ad','')
issues=[];unmatched=[];count=0
for i,s in enumerate(deck.slides):
    words=pdf[i].get_text('words',sort=False);chunks=[norm(w[4]) for w in words];starts=[];ends=[];n=0
    for t in chunks:starts.append(n);n+=len(t);ends.append(n)
    flat=''.join(chunks)
    for sh in s.shapes:
        if not(sh.has_text_frame and sh.text.strip()):continue
        expected=norm(sh.text);candidates=[];start=0
        while True:
            at=flat.find(expected,start)
            if at<0:break
            end=at+len(expected);lo=bisect_left(starts,at);hi=bisect_right(ends,end)
            if lo<len(starts) and starts[lo]==at and hi>lo and ends[hi-1]==end:
                ws=words[lo:hi];box=[min(w[0] for w in ws),min(w[1] for w in ws),max(w[2] for w in ws),max(w[3] for w in ws)];candidates.append(box)
            start=at+1
        target=[v/12700 for v in [sh.left,sh.top,sh.left+sh.width,sh.top+sh.height]]
        if not candidates:unmatched.append({'slide':i+1,'text':sh.text});continue
        box=min(candidates,key=lambda b:abs(b[0]-target[0])+abs(b[1]-target[1]));count+=1
        # Native glyph metrics can extend slightly beyond a frame's font baseline.
        tolerance=3.0
        excess=[target[0]-box[0],target[1]-box[1],box[2]-target[2],box[3]-target[3]]
        if max(excess)>tolerance:issues.append({'slide':i+1,'text':sh.text,'frame_points':target,'actual_word_points':box,'excess_points':excess})
result={'status':'PASS' if not issues and not unmatched else 'FAIL','matched_text_frames':count,'unmatched':unmatched,'overflow':issues,'scope':'Actual rendered word boxes versus native text frames, allowing 3 points for font metrics. Visual review is still required for images and whitespace.'}
(SUP/'rendered-text-fit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False));print(json.dumps(result,indent=2,ensure_ascii=False))
if result['status']!='PASS':raise SystemExit(1)

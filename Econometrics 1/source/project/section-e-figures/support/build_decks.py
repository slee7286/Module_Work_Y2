"""Build replacement slide bodies, preserving the group presentation package."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
from section_e import SLIDES, SHORT


OUT = Path(__file__).resolve().parent.parent
BASE = OUT.parent / 'Metrics Draft Pres.pptx'
INTEGRATED = OUT / 'Metrics Draft Pres - Section E figures.pptx'
STANDALONE = OUT / 'Section E - Figures.pptx'
FIGURES = OUT / 'support/figures'
BASE_SHA = 'd70d5fda58258c9c7b9466c8fed79837c57e50f5f5c7bef6cd03f630a9874f52'
NAVY, BLUE, MUTED = '102D53', '164CB5', '42607E'
ICE, PALE, RULE, WHITE = 'E8F1FC', 'F4F8FC', 'C7D7E8', 'FFFFFF'
C = RGBColor.from_string
I = Inches
BRIEF = {
 45:'Group slide 28 · Dinas et al., Table 1 (1)', 46:'Group slide 26 · municipal replication of Figure 2',
 47:'Econometrics I · Weeks 2 and 7', 48:'Group slide 43 · Dinas et al., Table 1 and Supplement Table S3',
 49:'Dinas et al. · Supplement §S6.5', 50:'Dinas et al. · Supplement Figure S3, municipality panel',
 51:'Short-term response', 52:'Short-term response',
 53:'Long-term plan', 54:'Econometrics I · Week 7',
 55:'Surge contingency',
}


def rect(s, x, y, w, h, color):
    sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, I(x), I(y), I(w), I(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = C(color)
    sh.line.fill.background()
    style = sh._element.find(qn('p:style'))
    if style is not None:
        sh._element.remove(style)
    return sh


def tx(s, text, x, y, w, h, *, points: float=21, color=NAVY, font='Liberation Sans', bold=False,
       align=PP_ALIGN.LEFT, middle=False, gap=8):
    sh = s.shapes.add_textbox(I(x), I(y), I(w), I(h))
    tf = sh.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE if middle else MSO_ANCHOR.TOP
    for n, line in enumerate(text.split('\n')):
        p = tf.paragraphs[0] if n == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_before = Pt(0)
        p.space_after = Pt(gap)
        p.line_spacing = 1.10
        r = p.add_run()
        r.text = line
        r.font.name = font
        r.font.size = Pt(points)
        r.font.color.rgb = C(color)
        r.font.bold = bold
    return sh


def figure(s, i, alt):
    p = FIGURES / f'slide-{i}.png'
    # Fit the exact exported/copied bitmap without stretching or resampling it.
    frame = {45:(.62,1.90,12.08,4.83), 46:(.95,1.97,6.40,4.76),
             48:(.62,1.99,12.08,4.45), 50:(1.33,1.94,5.25,4.80)}
    x,y,w,h = frame.get(i,(.62,1.90,12.08,4.83))
    with Image.open(p) as im:
        a,b = im.size
    scale = min(w/a,h/b); dw,dh = a*scale,b*scale
    img = s.shapes.add_picture(str(p), I(x+(w-dw)/2), I(y+(h-dh)/2), I(dw), I(dh))
    img._element.find(qn('p:nvPicPr')).find(qn('p:cNvPr')).set('descr',alt)
    if i == 46:
        rect(s, 7.53, 2.15, .015, 4.28, RULE)
        tx(s, 'Hypothetical September shock', 7.88, 2.55, 4.72, .35, points=15, color='A44136', bold=True)
        tx(s, 'A coastal jobs shock could widen the gap even without arrivals.',
           7.88, 3.11, 4.53, 1.65, points=24, bold=True)
    if i == 48:
        tx(s, 'Hypothetical coastal trade disruption', .85, 6.42, 11.63, .34, points=15,
           color=MUTED, align=PP_ALIGN.CENTER)
    if i == 50:
        for j,(number, label) in enumerate([('1','Baseline DiD'), ('2','With local trends'), ('3–4','Lagged-vote placebos')]):
            yy = 2.94 + .90*j
            tx(s, number, 7.27, yy, .74, .43, points=21, color=BLUE, bold=True)
            tx(s, label, 8.23, yy, 4.34, .43, points=21)


def draw(s, data, t, *, replace=False):
    i, num, title, kicker, layout, bits, takeaway, secs, script, sources, qa = data
    if replace:
        for shape in list(s.shapes):
            shape._element.getparent().remove(shape._element)
    fill = s.background.fill
    fill.solid()
    fill.fore_color.rgb = C(WHITE)
    dark = kicker.startswith('POLICY') and bool(secs)
    if dark:
        rect(s, 0, 0, 13+1/3, 1.78, BLUE)
    else:
        rect(s, 0, 0, 13+1/3, .08, BLUE)
        rect(s, .62, 1.75, 12.07, .014, RULE)
    tx(s, 'Ε  /  ' + kicker, .62, .35, 10.7, .28, points=13, color=WHITE if dark else BLUE, bold=True)
    tx(s, num, 11.89, .36, .80, .31, points=13, color=WHITE if dark else BLUE, align=PP_ALIGN.RIGHT)
    tx(s, title, .62, .84, 12.07, .72, points=32, color=WHITE if dark else NAVY, font='Liberation Serif')
    figure(s, i, takeaway)
    tx(s, BRIEF[i], .62, 7.05, 10.0, .22, points=11, color=MUTED)
    if not secs:
        tx(s, 'Q&A  /  HIDDEN', 10.55, 7.05, 2.14, .22, points=11, color=BLUE, bold=True, align=PP_ALIGN.RIGHT)
        s._element.set('show', '0')
    elif s._element.get('show') == '0':
        s._element.attrib.pop('show')
    ft = lambda a: f'{a//60}:{a%60:02d}'
    time = f'{ft(t)}–{ft(t+secs)} (target {secs} s)' if secs else 'Backup'
    closing = '\nAdvance to Thank you.' if i == 54 else ''
    s.notes_slide.notes_text_frame.text = (
        f'Slide {i} · {time}\n\n{script}{closing}\n\n{qa}\n\n{sources}')


def xml(element):
    return etree.tostring(element, encoding='UTF-8', xml_declaration=True, standalone=True)


def main():
    base_bytes = BASE.read_bytes()
    assert sha256(base_bytes).hexdigest() == BASE_SHA, 'Named draft has changed; inspect before rebuilding.'
    group = Presentation(BASE)
    own = Presentation()
    own.slide_width, own.slide_height = group.slide_width, group.slide_height
    own.core_properties.title = 'Section E · Limitations and policy recommendations'
    own.core_properties.subject = 'Econometrics I · A6 · Waking up the Golden Dawn'
    assert len(group.slides) == 62
    assert [a[0] for a in SLIDES] == list(range(45, 56))
    parts = {}
    t = 8*60 + 10
    for data in SLIDES:
        i, *_, secs, script, sources, qa = data
        orig = group.slides[i-1]
        assert (orig._element.get('show') == '0') == (secs == 0)
        draw(orig, data, t, replace=True)
        draw(own.slides.add_slide(own.slide_layouts[6]), data, t)
        for part in (orig.part, orig.notes_slide.part):
            parts[str(part.partname).lstrip('/')] = xml(part._element)
        t += secs
    assert t == 10*60+55
    assert len(parts) == 22
    # Preserve original members outside the section; pick up only slide image
    # relationships and additional PNG parts from the edited package.
    buffer = BytesIO()
    group.save(buffer)
    with ZipFile(BASE) as a, ZipFile(buffer) as edited, ZipFile(INTEGRATED, 'w') as b:
        assert set(parts) <= set(a.namelist())
        rels = {f'{p.rsplit("/",1)[0]}/_rels/{p.rsplit("/",1)[1]}.rels'
                for p in parts if p.startswith('ppt/slides/')}
        assert len(rels) == 11 and rels <= set(a.namelist())
        added = set(edited.namelist()) - set(a.namelist())
        assert len(added) == 10 and all(p.startswith('ppt/media/') and p.endswith('.png') for p in added), added
        for member in a.infolist():
            name = member.filename
            b.writestr(member, edited.read(name) if name in rels else parts.get(name, a.read(name)))
        for name in sorted(added):
            b.writestr(edited.getinfo(name), edited.read(name))
    own.save(STANDALONE)
    print(f'{INTEGRATED.name}: 62 physical slides; scoped changes to 11 slides and notes')
    print(f'{STANDALONE.name}: 9 visible / 2 Q&A; 165 seconds at original timing')
    print(f'Short script: {len(SHORT.split())} words')


if __name__ == '__main__':
    main()

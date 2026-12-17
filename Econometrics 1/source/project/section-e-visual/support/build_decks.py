"""Build replacement slide bodies, preserving the group presentation package."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
from section_e import SLIDES, SHORT
from diagrams import Art, VISUALS

OUT = Path(__file__).resolve().parent.parent
BASE = OUT.parent / 'Metrics Draft Pres.pptx'
INTEGRATED = OUT / 'Metrics Draft Pres - Section E visual.pptx'
STANDALONE = OUT / 'Section E - Visual slides.pptx'
BASE_SHA = 'd70d5fda58258c9c7b9466c8fed79837c57e50f5f5c7bef6cd03f630a9874f52'
NAVY, BLUE, MUTED = '102D53', '164CB5', '42607E'
ICE, PALE, RULE, WHITE = 'E8F1FC', 'F4F8FC', 'C7D7E8', 'FFFFFF'
C = RGBColor.from_string
I = Inches
BRIEF = {
 45:'Dinas et al. · Table 1 (1) · group slide 28', 46:'Dinas et al. · Figure 2, pre-surge means',
 47:'Econometrics I · Weeks 2 and 7', 48:'Dinas et al. · Supplement Table S3',
 49:'Dinas et al. · Supplement §S6.5', 50:'Dinas et al. · Table 1 (1)–(3)',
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
    VISUALS[layout](Art(s, rect, tx))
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
    # Copy every original package member except the scoped slide and note XML.
    # Layouts, media, presentation ordering, links and all other notes stay byte-exact.
    with ZipFile(BASE) as a, ZipFile(INTEGRATED, 'w') as b:
        assert set(parts) <= set(a.namelist())
        for member in a.infolist():
            b.writestr(member, parts.get(member.filename, a.read(member)))
    own.save(STANDALONE)
    print(f'{INTEGRATED.name}: 62 physical slides; scoped changes to 11 slides and notes')
    print(f'{STANDALONE.name}: 9 visible / 2 Q&A; 165 seconds at original timing')
    print(f'Short script: {len(SHORT.split())} words')


if __name__ == '__main__':
    main()

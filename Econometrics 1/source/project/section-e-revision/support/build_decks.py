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

OUT = Path(__file__).resolve().parent.parent
BASE = OUT.parent / 'Metrics Draft Pres.pptx'
INTEGRATED = OUT / 'Metrics Draft Pres - Section E revised.pptx'
STANDALONE = OUT / 'Section E - Limitations and Policy.pptx'
BASE_SHA = 'd70d5fda58258c9c7b9466c8fed79837c57e50f5f5c7bef6cd03f630a9874f52'
NAVY, BLUE, MUTED = '102D53', '164CB5', '42607E'
ICE, PALE, RULE, WHITE = 'E8F1FC', 'F4F8FC', 'C7D7E8', 'FFFFFF'
C = RGBColor.from_string
I = Inches
BRIEF = {
 45:'Table 1 (1) · Group slides 26–30', 46:'Figure 2 · Table 1 (1)–(2) · Module Weeks 6–7',
 47:'Illustrative examples · Module Weeks 2 and 7', 48:'Supplement Table S3 · Module Week 5',
 49:'Paper conclusion · Supplement §§S2.3, S6.5', 50:'Table 1 · Supplement §§S6.4, S7',
 51:'Policy proposal · 2015 transit context: Supplement §S2', 52:'Policy proposal · Surge response',
 53:'Policy proposal · Long-term capacity and settlement support', 54:'Evaluation proposal · Module Week 7',
 55:'Implementation proposal · Q&A',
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


def content(s, layout, bits):
    if layout == 'estimate':
        for i, (label, desc) in enumerate(bits):
            x, y = (0.62 + i % 2 * 6.17, 2.02 + i // 2 * 1.78)
            rect(s, x, y, 5.90, 1.58, ICE if i < 2 else PALE)
            tx(s, label, x+.21, y+.13, 5.46, .64, points=(31 if i < 2 else 20),
               font=('Liberation Serif' if i < 2 else 'Liberation Sans'), color=BLUE, bold=i >= 2)
            tx(s, desc, x+.21, y+(.86 if i < 2 else .57), 5.45, .86,
               points=18.5 if i < 2 else 18)
    elif layout == 'columns':
        for i, (label, desc) in enumerate(bits):
            x = .62 + i * 6.17
            rect(s, x, 2.10, 5.90, 3.59, PALE)
            rect(s, x, 2.10, 5.90, .048, BLUE)
            tx(s, label, x+.25, 2.36, 5.36, .67, points=22, color=BLUE, bold=True)
            tx(s, desc, x+.25, 3.19, 5.33, 2.25, points=22, gap=16)
    elif layout == 'rows':
        for i, (label, desc) in enumerate(bits):
            y = 2.06 + i * 1.23
            rect(s, .62, y, 12.07, 1.05, PALE)
            rect(s, .62, y, .047, 1.05, BLUE)
            tx(s, label, .84, y+.08, 3.21, .89, points=20, color=BLUE, bold=True, middle=True)
            tx(s, desc, 4.22, y+.08, 8.20, .89, points=21, middle=True)
    elif layout == 'flow':
        for i, (label, desc) in enumerate(bits):
            x = .62 + i * 4.10
            rect(s, x, 2.20, 3.87, 3.51, PALE)
            rect(s, x, 2.20, 3.87, .047, BLUE)
            tx(s, f'0{i+1}', x+.20, 2.45, .72, .38, points=16, color=BLUE, bold=True)
            tx(s, label, x+.20, 2.96, 3.43, .46, points=20, color=BLUE, bold=True)
            tx(s, desc, x+.20, 3.53, 3.44, 1.99, points=20)
    else:
        raise ValueError(layout)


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
    content(s, layout, bits)
    rect(s, .62, 6.02, 12.07, .72, ICE)
    tx(s, takeaway, .84, 6.06, 11.65, .63, points=17.5, bold=True, middle=True)
    tx(s, BRIEF[i], .62, 7.05, 10.0, .22, points=11, color=MUTED)
    if not secs:
        tx(s, 'Q&A  /  HIDDEN', 10.55, 7.05, 2.14, .22, points=11, color=BLUE, bold=True, align=PP_ALIGN.RIGHT)
        s._element.set('show', '0')
    elif s._element.get('show') == '0':
        s._element.attrib.pop('show')
    ft = lambda a: f'{a//60}:{a%60:02d}'
    time = f'Core route · {ft(t)}–{ft(t+secs)} (target {secs} s)' if secs else 'Hidden backup · not part of the timed show'
    handoff = '\nHandoff: follow physical slide 43’s coastal-shock example. Do not repeat its setup.' if i == 45 else ''
    closing = '\nAdvance to slide 56 (Thank you).' if i == 54 else ''
    s.notes_slide.notes_text_frame.text = (
        f'Section E · physical slide {i} · {time}\n\n{script}{handoff}{closing}'
        f'\n\nFor preparation / Q&A (not timed): {qa}\n\nSources: {sources}')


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

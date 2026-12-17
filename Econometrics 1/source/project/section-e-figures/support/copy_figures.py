"""Copy the existing figures without redrawing them."""
from hashlib import sha256
from pathlib import Path

import pymupdf
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

SUPPORT = Path(__file__).resolve().parent
FIGURES = SUPPORT / 'figures'
PROJECT = SUPPORT.parent.parent
SLIDE_CROPS = {
    45: (28, (0.58, 2.06, 7.45, 6.47)),
    48: (43, (0.58, 1.92, 12.80, 5.65)),
}
PAPER_CROP = (101, 350, 244, 577.5)  # Figure S3, left panel, including axes and labels


def deck_crop(page, inches):
    box = pymupdf.Rect(*(x * 72 for x in inches))
    return page.get_pixmap(clip=box, dpi=450, alpha=False).tobytes('png')


def copy_sources():
    FIGURES.mkdir(exist_ok=True)
    deck = PROJECT / 'Metrics Draft Pres.pptx'
    assert sha256(deck.read_bytes()).hexdigest() == 'd70d5fda58258c9c7b9466c8fed79837c57e50f5f5c7bef6cd03f630a9874f52'
    with pymupdf.open(SUPPORT / 'Metrics Draft Pres.pdf') as pdf:
        assert len(pdf) == 62
        for dest, (src, clip) in SLIDE_CROPS.items():
            (FIGURES / f'slide-{dest}.png').write_bytes(deck_crop(pdf[src-1], clip))
    slide = Presentation(deck).slides[25]
    image, = (s.image for s in slide.shapes if s.shape_type == MSO_SHAPE_TYPE.PICTURE)
    assert sha256(image.blob).hexdigest() == 'f2e510858d93369078d3f971b455d9f8f26c9a44d2f461066691487156cf4f9d'
    (FIGURES / 'slide-46.png').write_bytes(image.blob)
    supplement = PROJECT / 'Supp. Materials.pdf'
    assert sha256(supplement.read_bytes()).hexdigest() == '5a0ec53a4e18f58061d54914411cdc2b5df55c51587fbf471d5dffb5b0ca8856'
    with pymupdf.open(supplement) as pdf:
        p = pdf[7]
        assert 'Figure S3:' in p.get_text()
        (FIGURES / 'slide-50.png').write_bytes(p.get_pixmap(clip=pymupdf.Rect(PAPER_CROP),dpi=600,alpha=False).tobytes('png'))
    print('Copied slides 28, 26 and 43 from the group deck and Figure S3 (municipality panel) from the paper supplement.')


if __name__ == '__main__':
    copy_sources()

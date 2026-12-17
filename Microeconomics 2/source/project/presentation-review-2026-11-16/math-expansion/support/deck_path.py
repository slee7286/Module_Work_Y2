"""Resolve a renamed download only when slide identities and visibility match."""
from pathlib import Path
from pptx import Presentation

def resolve_preview_deck(manifest,project):
    original=Path(manifest['output'])
    if original.is_file():return original
    candidate=Path(project)/'Group Work/A6 Comprehensive Development Deck - Compressed.pptx'
    if not candidate.is_file():raise FileNotFoundError(original)
    deck=Presentation(candidate);expected=manifest['manifest']
    if len(deck.slides)!=len(expected):raise ValueError('Compressed deck has a different slide count')
    if not all(slide.slide_id==row['slide_id'] and (slide._element.get('show')!='0')==row['visible'] for slide,row in zip(deck.slides,expected)):
        raise ValueError('Compressed deck identities or visibility differ from the preview')
    return candidate

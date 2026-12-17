"""Assemble a document-only presentation handoff from authored components.

Never opens a PPTX for writing; never runs reference-repo or research build code.
"""
from pathlib import Path
from collections import defaultdict
from html import escape
from urllib.parse import unquote
import argparse
import json
import re
import subprocess
import sys

PACK = Path(__file__).resolve().parents[1]
REVIEW = PACK.parent
HELPER = Path('/home/siheon/.hermes/skills/research/grounded-citations/scripts/sources.py')
LEDGER = REVIEW / 'support/sources-ledger.json'
PARTS = [
    ('Editing brief', 'EDITING-BRIEF.md'),
    ('Outcome and conclusions', 'OUTCOME-AND-CONCLUSIONS.md'),
    ('Slide-by-slide reconstruction', 'SLIDE-RECONSTRUCTION.md'),
    ('Model and visual specifications', 'MODEL-AND-VISUAL-SPEC.md'),
    ('Complete theory explanation', 'THEORY-EXPLAINED.md'),
    ('Lecture-note connections', 'LECTURE-CONNECTIONS.md'),
]

def body(text):
    return text.split('\n## Sources\n', 1)[0].rstrip()


def add_sources(path):
    result = subprocess.run([sys.executable, str(HELPER), '--ledger', str(LEDGER),
                             'render', '--replace-in', str(path)], capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)


def word_count(text):
    return len(re.findall(r"\b[\w]+(?:[’'-][\w]+)*\b", text))


def reconstruction(blueprint):
    lines = ['# Slide-by-slide reconstruction of the proposed presentation', '',
             'This is the complete content blueprint, not an edited or generated PowerPoint. '
             'It contains exact visible copy, visual instructions, proposed scripts, transitions and source locators. '
             'All scripts are recommendations, not approved statements by the named speakers. '
             'Use the [model/visual specification](MODEL-AND-VISUAL-SPEC.md) for exact values and geometry.', '',
             'The assessed main sequence is T00 plus R01–R14. Backup modules B01–B06 are not timed main slides. '
             'Some modules need more than one appendix slide to remain legible; no fixed total backup slide count is promised.', '',
             '## Running order and timing', '',
             '| Slot | Title | Speaker | Seconds | Script words |',
             '|---|---|---|---:|---:|']
    totals = defaultdict(int)
    for slide in blueprint['slides']:
        totals[slide['speaker']] += slide['seconds']
        lines.append(f"| {slide['id']} | {slide['title']} | {slide['speaker']} | {slide['seconds']} | {word_count(slide['script'])} |")
    total = sum(totals.values()) + blueprint['handovers_seconds']
    lines += ['', f"Planned speech/visual blocks plus handovers: {total // 60}:{total % 60:02d}; "
              f"reserve: {blueprint['time_limit_seconds'] - total} seconds. "
              'These are not measured rehearsal times. Word counts exclude transitions, which should fit within each block. '
              'Four five-second handovers are additional. The assignment prohibits notes/handheld devices, so scripts are for preparation.[58]', '',
              'Speaker allocations: ' + '; '.join(f'{k}: {v} seconds' for k, v in totals.items()) + '.', '']
    for slide in blueprint['slides']:
        lines += [f"## {slide['id']} — {slide['title']}", '',
                  f"**Speaker:** {slide['speaker']} · **Target:** {slide['seconds']} seconds · "
                  f"**Baseline physical slide(s):** {', '.join(map(str, slide['baseline_physical']))}", '',
                  '### Exact visible copy', '']
        lines += ['- ' + item for item in slide['visible']]
        lines += ['', '### Visual construction', '', slide['visual'], '',
                  '### Proposed spoken explanation', '', slide['script'], '',
                  '**Transition:** ' + slide['transition'], '',
                  '**Course anchors:** ' + ', '.join(slide['lecture']) + '. '
                  'Read the lecture companion for exact passages and taught-versus-extension boundaries.', '']
        if slide.get('model'):
            lines += ['**Checked model reference:** `' + slide['model'] + '` in [model checks](support/pack-verification.json).', '']
        if slide['sources']:
            lines += ['### Evidence for the case statements', '']
            for ident in slide['sources']:
                lines.append(f'- Source [{ident}].')
            lines += ['', 'Locator: ' + slide.get('source_locator', 'See source register.') + '.', '']
        else:
            lines += ['**Provenance:** original teaching illustration or proposed framing; no empirical case estimate is claimed.', '']
    lines += ['## Backup modules, outside the timed talk', '']
    for backup in blueprint['backups']:
        lines += [f"### {backup['id']} — {backup['title']}", '']
        lines += ['- ' + item for item in backup['visible']]
        lines += ['', backup['explanation'], '']
        for ident in backup['sources']:
            lines.append(f'- Source [{ident}].')
        lines.append('')
    lines += ['## Editor acceptance checklist', '',
              '- Build a separately named copy only after team approval; preserve the baseline.',
              '- All exact model values and payoff orders must match the companion and executed checks.',
              '- Separate main show from backups and working pages using actual slide flags and slideshow settings.',
              '- Preserve the original figure and source definitions; no guessed chart data.',
              '- Read text/notes back, render all slides and rehearse without notes before submission.',
              '- The document pack supplies content and instructions, not a claim of final-slide rendering or rehearsal.', '']
    (PACK / 'SLIDE-RECONSTRUCTION.md').write_text('\n'.join(lines), encoding='utf-8')


def svg_start(title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" role="img" aria-label="{escape(title)}">',
            '<rect width="1600" height="900" fill="#FCFBF7"/>',
            '<style>text{font-family:Liberation Sans,Arial,sans-serif;fill:#17212B}.title{font-size:48px;font-weight:700}.label{font-size:34px}.payoff{font-size:42px;font-weight:700}.small{font-size:27px}.branch{stroke:#8B9299;stroke-width:4}.best{stroke:#176B52;stroke-width:8}.selected{stroke:#176B52;stroke-width:11}</style>',
            f'<text x="90" y="85" class="title">{escape(title)}</text>']


def text(x, y, value, cls='label', anchor='middle'):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}">{escape(value)}</text>'


def tree_asset(name, title, fallback, replies, chosen):
    parts = svg_start(title)
    parts += [text(800, 160, 'Rival offers'), text(400, 325, 'Turner responds'), text(1200, 325, 'Turner responds')]
    for i, x in enumerate([400, 1200]):
        cls = 'selected' if i == chosen else 'branch'
        parts.append(f'<line x1="800" y1="185" x2="{x}" y2="285" class="{cls}"/>')
        parts.append(text((800+x)//2, 225, 'Low' if i == 0 else 'High'))
        leafs = [(x-200, 'A', (50, 50) if i == 0 else (60, 40)), (x+200, 'R', fallback)]
        for lx, action, payoff in leafs:
            cls = 'best' if action == replies[i] else 'branch'
            parts.append(f'<line x1="{x}" y1="355" x2="{lx}" y2="550" class="{cls}"/>')
            parts.append(text((x+lx)//2, 445, 'Accept' if action == 'A' else 'Reject'))
            if i == chosen and action == replies[i]:
                parts.append(f'<rect x="{lx-145}" y="570" width="290" height="80" rx="12" fill="none" stroke="#176B52" stroke-width="5"/>')
            parts.append(text(lx, 625, f'({payoff[0]}, {payoff[1]})', 'payoff'))
    parts += [text(800, 745, 'Illustrative profit units. Payoff order: Turner-side owner, rival.', 'small'),
              text(800, 795, 'Green response branches: optimal at each node. Box: selected equilibrium outcome.', 'small')]
    if name == 'tree-arbitration':
        parts.append(text(800, 845, 'Continuation (45,45) is assumed; baseball arbitration does not require equal profits.', 'small'))
    else:
        parts.append(text(800, 845, 'Net continuation values are teaching assumptions, not estimated case payoffs.', 'small'))
    parts.append('</svg>')
    target = PACK / 'assets' / (name + '.svg')
    target.parent.mkdir(exist_ok=True)
    target.write_text('\n'.join(parts), encoding='utf-8')


def model_spec():
    old = body((REVIEW / 'MODEL-AND-VISUAL-SPEC.md').read_text())
    old = old.replace('](../research-at-t-time-warner/', '](../../research-at-t-time-warner/')
    old = old.replace('](support/', '](../support/')
    old = old.replace('# Model and visual specification for the later PowerPoint edit', '## Exact model definitions and checked numerical contract', 1)
    # Demote inherited headings once so the appended component has clear hierarchy.
    old = '\n'.join('#' + line if line.startswith('## ') and not line.startswith('## Exact model') else
                    '#' + line if line.startswith('### ') else line for line in old.splitlines())
    layout = (PACK / 'support/layout-spec.md').read_text()
    preface = '# Model and visual specifications — complete pack\n\n' \
        'This version combines the new slide-layout contract with the full previously checked model specification. ' \
        'The R09–R14 sequence and timing follow the new reconstruction, not the earlier review. ' \
        'The model checker linked below retains its original time budget; the revised time budget is checked separately in ' \
        '[pack verification](support/pack-verification.json). No empirical model is replicated.\n\n' \
        'Ready-to-use editable tree assets: [pre-merger](assets/tree-pre-merger.svg), ' \
        '[unprotected](assets/tree-unprotected.svg), [arbitration](assets/tree-arbitration.svg), ' \
        '[lower recapture](assets/tree-lower-recapture.svg). These are teaching diagrams, not rendered PowerPoint slides.\n\n'
    layout = re.sub(r'^# ', '## ', layout, flags=re.M)
    (PACK / 'MODEL-AND-VISUAL-SPEC.md').write_text(preface + layout + '\n\n' + old + '\n', encoding='utf-8')


def master():
    missing = [name for _, name in PARTS if not (PACK / name).is_file()]
    if missing:
        raise FileNotFoundError('Required completed components missing: ' + ', '.join(missing))
    out = ['# Complete presentation handoff — AT&T / Time Warner', '',
           'One-document edition of the completed proposal. No PPTX has been changed or created. '
           'Read the individual components for smaller editing tasks. '
           'Outcome and conclusions receive dedicated treatment; theory and lecture notes are preparation material, not additional timed slides.', '',
           '## Contents', '']
    for index, (title, filename) in enumerate(PARTS, 1):
        out.append(f'{index}. [{title}](#part-{index}) — separate file: [{filename}]({filename})')
    out += ['', 'Verification and scope: [EVIDENCE-AND-VERIFICATION.md](EVIDENCE-AND-VERIFICATION.md).', '']
    for index, (title, filename) in enumerate(PARTS, 1):
        component = body((PACK / filename).read_text())
        out += [f'<a id="part-{index}"></a>', '', f'## Part {index}: {title}', '']
        # Preserve content literally, changing heading depth only.
        for line in component.splitlines():
            if re.match(r'^#{1,5} ', line):
                line = '#' + line
            out.append(line)
        out += ['', '---', '']
    (PACK / 'MASTER-HANDOFF.md').write_text('\n'.join(out), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--components-only', action='store_true')
    args = parser.parse_args()
    blueprint = json.loads((PACK / 'support/deck-blueprint.json').read_text())
    reconstruction(blueprint)
    model_spec()
    tree_asset('tree-pre-merger', 'Before the merger', (0, 0), 'AA', 0)
    tree_asset('tree-unprotected', 'Integrated, without protection', (55, 0), 'RA', 1)
    tree_asset('tree-arbitration', 'Integrated, with assumed arbitration continuation', (45, 45), 'AA', 0)
    tree_asset('tree-lower-recapture', 'Integrated, lower recapture without arbitration', (45, 0), 'AA', 0)
    for name in ['EDITING-BRIEF.md', 'OUTCOME-AND-CONCLUSIONS.md', 'SLIDE-RECONSTRUCTION.md', 'MODEL-AND-VISUAL-SPEC.md', 'EVIDENCE-AND-VERIFICATION.md']:
        add_sources(PACK / name)
    if not args.components_only:
        for name in ['THEORY-EXPLAINED.md', 'LECTURE-CONNECTIONS.md']:
            add_sources(PACK / name)
        master()
        add_sources(PACK / 'MASTER-HANDOFF.md')
    print(json.dumps({'status': 'assembled', 'components_only': args.components_only,
                      'main_slides': len(blueprint['slides']), 'backup_modules': len(blueprint['backups'])}, indent=2))


if __name__ == '__main__':
    main()

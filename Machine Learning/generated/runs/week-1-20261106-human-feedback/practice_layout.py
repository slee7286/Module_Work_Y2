"""Pair preserved native questions with the already verified Week 1 answers."""
from pathlib import Path
import json
import re
from module_knowledge.latex import assemble_practice_pairs

RUN = Path(__file__).resolve().parent


def paired_material(appendix):
    text = (RUN / 'tutorial/worked-answers-source.tex').read_text()
    ps0 = {int(n): block for n, block in re.findall(r'% SOURCE PAGE (\d+) BEGIN\n(.*?)% SOURCE PAGE \1 END', appendix, re.S)}
    polls = {int(n): block for n, block in re.findall(r'% BEGIN ORIGINAL POLL PAGE (\d+)\n(.*?)% END ORIGINAL POLL PAGE \1', appendix, re.S)}
    answers = {key: body for key, title, body in re.findall(r'\\subsubsection\{PS0 (\d\.\d) --- ([^}]+)\}(.*?)(?=\\subsubsection|\\subsection|\Z)', text, re.S)}
    poll_answers = {int(n): body for n, title, body in re.findall(r'\\subsubsection\{Poll (\d+) --- ([^}]+)\}(.*?)(?=\\subsubsection|\\subsection|\Z)', text, re.S)}
    assert set(ps0) == set(range(1, 23)) and set(polls) == set(range(1, 44))
    assert len(answers) == 18 and len(poll_answers) == 43
    groups = [(f'1.{n}', pages) for n, pages in enumerate([[3], [4], [5], [6, 7], [8], [9, 10], [11], [12], [13]], 1)]
    groups += [(f'2.{n}', [13 + n]) for n in range(1, 10)]
    # Keep consequential corrections next to the affected poll, not in a distant list.
    corrections = text.split(r'\subsection{Source discrepancies and verified corrections}', 1)[1].split(r'\subsection{What was checked;', 1)[0]
    for n in (9, 13, 16, 21):
        line = next(line for line in corrections.splitlines() if line.startswith(r'\item \textbf{Poll ' + str(n) + ' '))
        poll_answers[n] += '\n' + line.removeprefix(r'\item ') + '\n'
    for collection in (answers, poll_answers):
        for key, value in collection.items():
            collection[key] = re.sub(r'\\\((.*?)\\\)',
                                     lambda match: r'\(' + match[1].replace(',', r',\allowbreak ') + r'\)',
                                     value, flags=re.S)
    pairs = []
    ledger = []
    for key, pages in groups:
        answer = answers[key].strip()
        first, rest = answer.split('\n', 1)
        # Remove only the obsolete "see the appendix" sentence and duplicate label.
        cites = ''.join(re.findall(r'\\sourcecite\{\\detokenize\{[^{}]+\}\}\{[^{}]+\}', first))
        answer = cites + '\n' + rest
        pair = {'id': 'ps0-' + key, 'question': '\n\\clearpage\n'.join(ps0[n] for n in pages),
                'answer': answer, 'answer_label': 'Worked practice answer --- not an official solution.'}
        pairs.append(pair)
        ledger.append({'id': pair['id'], 'source': 'PS0', 'source_pages': pages})
    result = r'\clearpage\subsection{Problem Set 0: questions and worked answers}' + '\n'
    result += ps0[1] + '\n\\clearpage\n' + ps0[2] + '\n' + assemble_practice_pairs(pairs)
    pairs = []
    for n in range(1, 44):
        pair = {'id': f'poll-{n}', 'question': polls[n], 'answer': poll_answers[n].strip(),
                'answer_label': 'Worked practice answer --- not an official solution.'}
        pairs.append(pair)
        ledger.append({'id': pair['id'], 'source': 'Tutorial 1 poll', 'source_pages': [n]})
    result += r'\clearpage\subsection{Tutorial 1 polls: questions and worked answers}' + '\n' + assemble_practice_pairs(pairs)
    assert len(ledger) == 61
    (RUN / 'practice-pairing.json').write_text(json.dumps({'pairs': ledger, 'front_matter_pages_without_questions': [1, 2],
                                                        'original_source_pages_preserved': 65, 'worked_answers': 61}, indent=2) + '\n')
    return result

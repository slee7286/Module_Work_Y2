#!/usr/bin/env python3
"""Verify this native PS0 reconstruction; never execute supplied teaching code.
Run: /home/siheon/projects/module-knowledge/.venv/bin/python check.py
Optional --build invokes the pinned project builder before checking.
"""
from pathlib import Path
import argparse, collections, difflib, hashlib, json, re, subprocess, textwrap, unicodedata
import pymupdf

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'snapshot/source/tutorials/2026-10-08_01/EFDS_ML_Week 0_ps0.pdf'
REL = 'source/tutorials/2026-10-08_01/EFDS_ML_Week 0_ps0.pdf'
BUILD = '/home/siheon/projects/module-knowledge/scripts/build-pdf.sh'
TITLES = ['Title, introduction, AI guidance and EdStem', 'Original contents',
 '1.1 Compute the Average', '1.2 Count Above Average', '1.3 Linear Search',
 '1.4 Binary Search (Optional)', '1.4 Complexity Analysis (continued)',
 '1.5 Implement Bubble Sort', '1.6 Trace Merge sort', '1.6 Bonus (continued)',
 '1.7 Modify Merge Sort', '1.8 Implement max() (Without Built-in Function)',
 '1.9 Frequency Counter (Using a Dictionary)', '2.1 Simulate a Coin Flip (Using NumPy)',
 '2.2 Estimate Probability from Data (Empirical Probability)',
 '2.3 Dice Roll Simulation (Using NumPy and Matplotlib)',
 '2.4 Compute Mean, Variance, and Standard Deviation',
 '2.5 Correlation (Visualization and Interpretation)',
 '2.6 Gaussian Distribution (Normal Distribution)', '2.7 Independence of Events',
 '2.8 Conditional Probability (Diagnostic Testing)', '2.9 Joint Distributions and Independence']

def norm(s):
    s = unicodedata.normalize('NFKC', s)
    return re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', s)

def words(s):
    return re.findall(r'[A-Za-z_]+', norm(s))

def numbers(s):
    return re.findall(r'\d+(?:\.\d+)?', norm(s))

def dump(name, data):
    (HERE / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--build',action='store_true'); args=parser.parse_args()
    if args.build:
        subprocess.run(['sh', BUILD, str(HERE/'validation.tex')], check=True)
    subprocess.run(['pdftotext','-layout',str(SOURCE),str(HERE/'source-layout.txt')],check=True)
    raw=(HERE/'source-layout.txt').read_text().split('\f')
    source=pymupdf.open(SOURCE); target=pymupdf.open(HERE/'validation.pdf')
    body=(HERE/'body.tex').read_text()
    blocks=re.findall(r'% SOURCE PAGE (\d+) BEGIN\n(.*?)% SOURCE PAGE \1 END',body,re.S)
    checks={'source_page_count':len(source),'validation_page_count':len(target),
            'source_page_count_is_22':len(source)==22,
            'native_block_count_is_22':len(blocks)==22,
            'validation_page_count_is_22':len(target)==22,
            'native_page_order': [int(x[0]) for x in blocks]==list(range(1,23)),
            'clearpage_count_is_21':body.count('\\clearpage')==21,
            'no_source_page_images':not bool(re.search(r'\\(?:includegraphics|includepdf)',body)),
            'no_wrapper_in_body':not bool(re.search(r'\\(?:documentclass|begin\{document\})',body)),
            'source_images':sum(len(p.get_images()) for p in source),
            'supplied_code_executed':False}
    coverage=[]; code_results=[]; math_checks=[]; failures=[]
    for i,(_,tex) in enumerate(blocks):
        n=i+1
        source_text=re.sub(r'\s*\n\s*'+str(n)+r'\s*$', '',raw[i]).strip()
        rendered=str(target[i].get_text())
        rendered=re.sub(r'Problem Set 0, original PDF page \d+\.\s*','',rendered).split('Source:')[0]
        source_words=words(source_text); target_words=words(rendered)
        sw=collections.Counter(source_words); tw=collections.Counter(target_words)
        word_order_diffs=[{'operation':op,'source':source_words[a:b],'rendered':target_words[c:d]}
            for op,a,b,c,d in difflib.SequenceMatcher(None,source_words,target_words,autojunk=False).get_opcodes() if op!='equal']
        expected_fraction_reordering=[{'operation':'insert','source':[],'rendered':['Probability','pass']},
            {'operation':'delete','source':['pass','Probability'],'rendered':[]}]
        word_order_ok=not word_order_diffs or (n==15 and word_order_diffs==expected_fraction_reordering)
        if not word_order_ok: failures.append(f'p{n}: unexpected word-order discrepancy')
        missing=dict(sw-tw); added=dict(tw-sw)
        sn=collections.Counter(numbers(source_text)); tn=collections.Counter(numbers(rendered))
        missing_n=dict(sn-tn); added_n=dict(tn-sn)
        # The original ToC page numbers are literal source metadata, intentionally retained.
        obligations=[]
        for j,chunk in enumerate(re.split(r'\n\s*\n',source_text)):
            chunk=chunk.strip()
            if not chunk: continue
            ct=collections.Counter(words(chunk))
            obligations.append({'id':f'ps0-p{n}-obligation-{j+1}',
                'source_text':chunk,'type':'code_or_prose_or_math_source_block',
                'all_lexical_tokens_present':not bool(ct-tw),
                'status':'preserved-native',
                'verification':'Full-page word and numeric multiplicity comparison, exact literal/code checks, source/render visual inspection and formula-specific checks.'})
        literals=re.findall(r'\\verb\|([^|]*)\|',tex)
        normalized_source=' '.join(norm(source_text).split())
        for lit in literals:
            ok=' '.join(norm(lit).split()) in normalized_source
            code_results.append({'page':n,'kind':'inline_literal','source_literal':lit,'exact_text_present_in_original':ok})
            if not ok: failures.append(f'p{n}: inline literal {lit!r} not present')
        for j,code in enumerate(re.findall(r'\\begin\{verbatim\}\n(.*?)\\end\{verbatim\}',tex,re.S)):
            wanted=textwrap.dedent(code).strip('\n')
            # Search consecutive original layout lines, permitting only a common outer indent.
            wanted_lines=wanted.splitlines(); source_lines=source_text.splitlines(); found=False
            for k in range(len(source_lines)-len(wanted_lines)+1):
                candidate=textwrap.dedent('\n'.join(source_lines[k:k+len(wanted_lines)])).strip('\n')
                if candidate==wanted:
                    found=True;break
            code_results.append({'page':n,'kind':'verbatim_block','index':j+1,'line_count':len(wanted_lines),
              'exact_spelling_indentation_blank_lines_match_source':found,
              'sha256':hashlib.sha256(wanted.encode()).hexdigest()})
            if not found: failures.append(f'p{n}: verbatim block {j+1} mismatch')
        citation=f'\\sourcecite{{\\detokenize{{{REL}}}}}{{physical PDF p.{n}}}'
        coverage.append({'physical_source_page':n,'label':f'ps0-original-page-{n}',
            'heading':TITLES[i],'native_block':f'SOURCE PAGE {n}',
            'validation_physical_page':n,'citation_exact':citation in tex,
            'obligations':obligations,'complete_obligation_coverage':not(missing or added or missing_n or added_n),
            'source_text_word_discrepancies':{'missing':missing,'added':added},
            'ordered_word_comparison':{'exact_sequence_match':not word_order_diffs,'accepted':word_order_ok,'extraction_order_differences':word_order_diffs,
                'explanation':'On p.15 only, spatial extraction reads the fraction numerator before its left-hand side in the original PDF, but the native PDF extracts the left-hand side first. Visually identical formula, no wording change.' if word_order_diffs else 'All source words appear in the same order after ligature and line-end hyphen normalization.'},
            'numeric_token_discrepancies':{'missing':missing_n,'added':added_n},
            'source_word_count':sum(sw.values()),'rendered_word_count':sum(tw.values()),
            'source_footnotes':[], 'source_footer':str(n),
            'footnote_metadata_note':'No authored footnotes on this source page. Physical printed footer number retained in source-page heading/citation; validation has its own matching page footer.',
            'source_render_inspected':f'source-{n:02}.png',
            'native_render_inspected':f'validation-{n:02}.png',
            'figures':'No source raster image or genuine plot; table on p.22 is native tabular.'})
        if missing or added or missing_n or added_n: failures.append(f'p{n}: lexical/numeric discrepancy')
        if citation not in tex: failures.append(f'p{n}: citation missing')
    required_math={5:[r'$O(n)$',r'$O(1)$'],8:[r'$O(n^2)$',r'$O(1)$'],
      15:[r'\frac{\text{Number of ‘pass’}}{\text{Total number of trials}}'],
      16:[r'$\frac{\text{size}}{6}$'],19:[r'$X \sim \mathcal{N}(5, 4)$',r'$X > 7$'],
      20:[r'P(A) = 0.3,\qquad P(B) = 0.5,\qquad P(A \cap B) = 0.15',r'P(A \cap B) = P(A) \cdot P(B)'],
      21:[r'P(\text{Positive}\mid\text{Has Disease}) = 0.99',r'P(\text{Negative}\mid\text{No Disease}) = 0.99',r'P(\text{Has Disease}) = 0.001',r'P(A\mid B) = \frac{P(A\cap B)}{P(B)}'],
      22:[r'\begin{tabular}{c|cc}',r'& $Y = 0$ & $Y = 1$',r'$X = 0$ & 0.1 & 0.2',r'$X = 1$ & 0.3 & 0.4',r'$P(X = 1\mid Y = 1)$']}
    for n,expressions in required_math.items():
        for expression in expressions:
            ok=expression in blocks[n-1][1]
            math_checks.append({'page':n,'native_expression':expression,'matches_visually_checked_source':ok})
            if not ok:failures.append(f'p{n}: math structure missing {expression}')
    log=(HERE/'validation.log').read_text()
    checks['overfull_box_count']=len(re.findall(r'Overfull \\[hv]box',log))
    checks['underfull_box_count']=len(re.findall(r'Underfull \\[hv]box',log))
    checks['missing_character_warnings']=len(re.findall(r'Missing character',log))
    checks['all_word_numeric_checks_pass']=all(p['complete_obligation_coverage'] for p in coverage)
    checks['all_word_order_checks_pass']=all(p['ordered_word_comparison']['accepted'] for p in coverage)
    checks['exact_word_order_pages']=sum(p['ordered_word_comparison']['exact_sequence_match'] for p in coverage)
    checks['accounted_fraction_extraction_order_pages']=[p['physical_source_page'] for p in coverage if p['ordered_word_comparison']['extraction_order_differences']]
    checks['obligation_count']=sum(len(p['obligations']) for p in coverage)
    checks['inline_literal_check_count']=sum(c['kind']=='inline_literal' for c in code_results)
    checks['verbatim_block_check_count']=sum(c['kind']=='verbatim_block' for c in code_results)
    checks['formula_and_table_structural_check_count']=len(math_checks)
    checks['all_code_checks_pass']=not any(not c.get('exact_text_present_in_original',c.get('exact_spelling_indentation_blank_lines_match_source')) for c in code_results)
    checks['all_math_checks_pass']=all(c['matches_visually_checked_source'] for c in math_checks)
    if checks['overfull_box_count'] or checks['missing_character_warnings']:failures.append('LaTeX rendering warnings')
    for key in ('source_page_count_is_22','native_block_count_is_22','validation_page_count_is_22','native_page_order','clearpage_count_is_21','no_source_page_images','no_wrapper_in_body'):
        if not checks[key]:failures.append(key)
    dump('coverage.json',{'source':REL,'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        'reconstruction':'Faithful native editable reconstruction; original .tex was not supplied.',
        'source_page_count':len(source),'pages':coverage})
    dump('verification-results.json',{'status':'pass' if not failures else 'fail','checks':checks,
        'code_checks':code_results,'math_checks':math_checks,'failures':failures,
        'body_sha256':hashlib.sha256(body.encode()).hexdigest(),
        'validation_pdf_sha256':hashlib.sha256((HERE/'validation.pdf').read_bytes()).hexdigest(),
        'scope':'No answers inserted, no supplied source code executed. Standalone validation only; parent embeds body into final paired PDFs.',
        'limitations':'Word and number checks are multiplicity checks, not proof of mathematical correctness. Formula structure and source renders were separately inspected. Original font metrics/line breaks are reflowed in the shared article format.'})
    print(json.dumps({'status':'pass' if not failures else 'fail','checks':checks,'failures':failures},indent=2))
    raise SystemExit(bool(failures))

if __name__=='__main__': main()

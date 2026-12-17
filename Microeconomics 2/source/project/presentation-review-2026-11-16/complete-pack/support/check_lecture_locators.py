"""Check the copied lecture sources and presentation-relevant navigation."""
from pathlib import Path
from hashlib import sha256
import json
import re
import subprocess

PACK = Path(__file__).resolve().parents[1]
ROOT = PACK.parent.parent
NOTES = ROOT / 'Group Work/Siheon Defendant + After Effects/Lecture Notes/mega-weeks-1-5-20261108T183353Z'
INDEX = ROOT / 'research-at-t-time-warner/module/module-locator-index.json'


def norm(value):
    return ''.join(ch.lower() for ch in value if ch.isalnum())


def main():
    index = json.loads(INDEX.read_text())
    expected = {'body.tex': '81cb5ee96464acba1400e805c41d7b612d5e62c42c37b223cba5b4fa561e756b',
                'Microeconomics_2_Weeks_1-5.pdf': '8724624a5bec40bc585b56d09d5e622b8342a2dbffb48aaa9bfcb97eee6cfa1b',
                'Microeconomics_2_Weeks_1-5_FULL.pdf': '5d2c5add64e233aafd9cc83fbd7dbeb2cdcade5b08dc3771316e7b79460a5f47'}
    identities = {name: sha256((NOTES/name).read_bytes()).hexdigest() == value for name,value in expected.items()}
    lines = (NOTES/'body.tex').read_text().splitlines()
    quotes = {257:'Economic cost includes the best alternative use of resources',
              1189:'Output is competitive, distribution is not',
              3335:'One strictly profitable unilateral deviation is enough to reject a candidate',
              4217:'Nash allows a threat that is never tested',
              3664:'One-shot is about strategic recurrence, not contract length',
              2691:'More controls are not necessarily better',
              619:'A transfer of money is not itself deadweight loss'}
    quote_checks = {str(line): norm(quote) in norm(lines[line-1]) for line,quote in quotes.items()}
    sections = {'1.2','1.4','1.5','1.5.1','1.5.2','1.6','2.2','2.2.1','2.3','2.4','3.3.1','3.3.3','3.5',
                '5.1','5.2','5.3','5.4','5.5','5.6','5.10.2','5.10.6','5.10.7',
                '7.1','7.2','7.3','7.4','7.7.1','7.7.2','8.1','8.2','8.5','8.6','8.7','8.9','8.10',
                '11.1','11.1.1','11.5','12.1','12.2','12.3','12.4','12.5','12.6','12.7'}
    pdfs = {}
    for edition, filename in [('clean_pdf','Microeconomics_2_Weeks_1-5.pdf'),('full_pdf','Microeconomics_2_Weeks_1-5_FULL.pdf')]:
        pdfs[edition] = subprocess.check_output(['pdftotext','-layout',str(NOTES/filename),'-'],text=True).split('\f')
    heading_checks = []
    for entry in index['labels'] + index['additional_unlabelled_heading_locators']:
        for edition in ('clean_pdf','full_pdf'):
            locator = entry[edition]
            if locator['section'] not in sections:
                continue
            page = pdfs[edition][locator['physical_page']-1]
            heading = locator.get('heading',entry.get('heading',''))
            nonempty = [line.strip() for line in page.splitlines() if line.strip()]
            footer = nonempty[-1] if nonempty else ''
            heading_checks.append({'edition':edition,'section':locator['section'],
                                   'physical_page':locator['physical_page'],'printed_page':locator['printed_page'],
                                   'heading_present':norm(heading) in norm(page),
                                   'footer_present':footer == str(locator['printed_page'])})
    passed = all(identities.values()) and all(quote_checks.values()) and all(c['heading_present'] and c['footer_present'] for c in heading_checks)
    receipt = {'status':'PASS' if passed else 'FAIL','source_identities':identities,
               'seven_exact_quote_checks':quote_checks,'pdf_heading_footer_checks':heading_checks,
               'scope':'Parent recheck of copied identities, exact short excerpts, and selected indexed starts; not full-corpus reading.'}
    (PACK/'support/lecture-verification.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    print(json.dumps({'status':receipt['status'],'hashes':len(identities),'quote_checks':len(quote_checks),
                      'heading_footer_checks':len(heading_checks),
                      'failures':[c for c in heading_checks if not c['heading_present'] or not c['footer_present']],
                      'failed_quotes':{k:v for k,v in quote_checks.items() if not v}},indent=2))
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())

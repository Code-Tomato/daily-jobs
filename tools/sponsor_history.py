"""Rebuild the board-name lookup from the US Department of Labor FY2026 LCA workbooks.

python3 tools/sponsor_history.py LCA_Disclosure_Data_FY2026_Q[1-4].xlsx
https://www.dol.gov/agencies/eta/foreign-labor/performance
Only count Certified (never withdrawn) H-1B cases. No applicant, contact or address data is exported.
"""
import collections
import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/find-jobs/scripts'
SHA256 = [
    'f0ddd57b2ccd668dba774b73060c26ea5a2dffbd21d6073b42df1bc291660727',
    'f83934abf4c9d7d58380def574dbbc153769dbfd5340c60870dcca8583843eb5',
    '9bb7750ad32762b132f939e935052ba162c0979a578e97e42d1366c5e1308da3',
    '525a090def156e650a33797dde22bcb2307f51bf6b1b46a52ef84cb01af67c03',
]


def cases(path):
    with zipfile.ZipFile(path) as z:
        with z.open('xl/sharedStrings.xml') as f:
            strings = [''.join(e.itertext()) for _, e in ET.iterparse(f) if e.tag.endswith('}si')]
        with z.open('xl/worksheets/sheet1.xml') as f:
            for _, row in ET.iterparse(f):
                if not row.tag.endswith('}row'):
                    continue
                values = {}
                for c in row:
                    k = c.get('r').rstrip('0123456789')
                    if k in ('A', 'B', 'F', 'T') and c.get('t') == 's':
                        values[k] = strings[int(c.findtext('{*}v'))]
                is_header = row.get("r") == "1"
                row.clear()
                if is_header:
                    if values != {'A': 'CASE_NUMBER', 'B': 'CASE_STATUS', 'F': 'VISA_CLASS', 'T': 'EMPLOYER_NAME'}:
                        raise ValueError('Unexpected disclosure columns')
                elif values.get('A'):
                    certified = values.get('B') == 'Certified' and values.get('F') == 'H-1B'
                    yield values['A'], values.get('T', '').strip().upper() if certified else None


def key(name):
    # No substring, fuzzy, parent company or subsidiary matching.
    name = re.sub(r'[.,]', '', name.lower()).strip()
    return re.sub(r'\s+(?:incorporated|inc|llc|ltd|corp|corporation|llp|pllc|lp)$', '', name)


def matches(boards, counts):
    names = collections.defaultdict(set)
    for employer in counts:
        names[key(employer)].add(employer)
    for company in sorted(boards):
        k = key(company)
        if len(k) < 6 or len(names[k]) != 1:
            continue
        employer, = names[k]
        yield company, [employer, counts[employer]]


if __name__ == '__main__':
    paths = list(map(Path, sys.argv[1:]))
    if [hashlib.sha256(path.read_bytes()).hexdigest() for path in paths] != SHA256:
        sys.exit('Expected FY2026 Q1 through Q4 in order. Verify period, schema and digest before updating.')
    latest = {}
    for path in paths:
        latest.update(cases(path))  # a later withdrawal supersedes a prior certification
        print(path.name, len(latest), 'distinct cases to date', flush=True)
    counts = collections.Counter(employer for employer in latest.values() if employer)
    boards = {c['company'] for file in ('companies.json', 'companies-found.json')
              for c in json.loads((SCRIPTS / file).read_text())}
    data = dict(matches(boards, counts))
    if not data:
        sys.exit('No matches. Check workbook format.')
    print(sum(counts.values()), 'certified cases,', len(data), 'board names')
    (SCRIPTS / 'h1b-fy2026.json').write_text('{\n' + ',\n'.join(
        json.dumps(k) + ': ' + json.dumps(v) for k, v in data.items()) + '\n}\n')

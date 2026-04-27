"""Scan scrape JSONs and list all PDF URLs mentioned."""
import json
import glob
import re

pdf_re = re.compile(r'(https?://[^\s"\\]+\.pdf)', re.IGNORECASE)
candidates = []

for f in sorted(glob.glob('scrapes/batch_*.json')):
    data = json.loads(open(f, encoding='utf-8').read())
    for op in data:
        nr = op.get('nr')
        name = op.get('operator_name', '')
        status = op.get('fetch_status', '')
        blob = json.dumps(op, ensure_ascii=False)
        pdfs = pdf_re.findall(blob)
        if pdfs:
            candidates.append({
                'nr': nr, 'name': name, 'status': status,
                'pdfs': sorted(set(pdfs))
            })

print(f'Operators with PDF URLs: {len(candidates)}')
unique_pdfs = set()
for c in candidates:
    unique_pdfs.update(c['pdfs'])
print(f'Unique PDF URLs: {len(unique_pdfs)}')
print()

for c in sorted(candidates, key=lambda x: x['nr']):
    print(f'  #{c["nr"]:>3}  [{c["status"]:>18}]  {c["name"][:35]:35}')
    for p in c['pdfs']:
        print(f'       {p}')

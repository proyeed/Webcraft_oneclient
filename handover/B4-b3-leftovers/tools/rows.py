# List my mods' AUDIT rows and the job (if any) that covers each row's class. Usage: python tools\rows.py [mod-prefix]
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
os.environ.pop('DEBUG_JOBS', None)
from jobs import JOBS
by_cls = {}
for j in JOBS:
    by_cls.setdefault(j['cls'][:-6], []).append(j['id'])
rows = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'audit-rows.json')))
want = sys.argv[1] if len(sys.argv) > 1 else ''
n = 0
for x in rows:
    if not x['mod'].startswith(want):
        continue
    ids = by_cls.get(x['class'], [])
    n += not ids
    print(('JOB ' if ids else '--- ') + x['mod'][:10].ljust(10), x['class'].rsplit('/', 1)[-1][:48].ljust(48), x['kind'][:20].ljust(20), x['target'].rsplit('/', 1)[-1][:28].ljust(28), x['member'][:70])
print('uncovered', n)

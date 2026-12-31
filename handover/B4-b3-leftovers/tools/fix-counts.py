"""Fix the record-count lines fill-handover.py wrote with the wrong key ('state'; the records use 'status')."""
import json, collections, re
from pathlib import Path
H = Path(__file__).resolve().parent.parent
r = json.loads((H / 'logs' / 'B4-v4-all-records.json').read_text())
c = collections.Counter(x.get('status') for x in r)
na = ', '.join(f"{x.get('id')} ({x.get('status')})" for x in r if x.get('status') != 'active')
md = (H / 'HANDOVER.md').read_text(encoding='utf-8')
md = md.replace('| active / partial / error | 120 / 17 / 4 | 0 / 0 / 0 |',
                f"| active / partial / error | 120 / 17 / 4 | {c['active']} / {c['partial']} / {c['error']} (v3 without 047: 129 / 8 / 4) |")
md = re.sub(r'^Not active: .*?\. None is one of my mods:', f'Not active: {na}. None is one of my mods:', md, count=1, flags=re.M)
(H / 'HANDOVER.md').write_text(md, encoding='utf-8')
print(dict(c)); print(na)

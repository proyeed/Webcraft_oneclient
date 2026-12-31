"""Markdown list of B4's entries against B3's 96: new ones, B3 entries replaced (same original class, other port),
and B3 entries kept byte-identical. Usage: python newentries.py [out.md]"""
import json, sys, os
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
b3 = json.load(open(os.path.join(H, 'B3-all-entries.json')))
b4 = json.load(open(os.path.join(H, 'entries', 'all-entries.json')))
b3o = {e['original']: e for e in b3}
b4o = {e['original']: e for e in b4}
new, repl, same = [], [], 0
for e in b4:
    o = b3o.get(e['original'])
    if o is None:
        new.append(e)
    elif o['ported'] != e['ported']:
        repl.append((o, e))
    else:
        same += 1
lost = [e for e in b3 if e['original'] not in b4o]
out = [f'B4 entries: {len(b4)}. B3 entries kept byte-identical: {same}. B3 entries replaced: {len(repl)}. '
       f'New: {len(new)}. B3 entries missing: {len(lost)}.', '', '### New entries', '']
out += [f"- {e['name']}" for e in new]
out += ['', '### B3 entries replaced by a B4 port of the same class', '']
out += [f"- {e['name']} (B3: {o['name']})" for o, e in repl]
if lost:
    out += ['', '### B3 entries missing (must be none)', ''] + [f"- {e['name']}" for e in lost]
text = '\n'.join(out)
print(text)
if len(sys.argv) > 1:
    open(sys.argv[1], 'w', encoding='utf-8').write(text + '\n')

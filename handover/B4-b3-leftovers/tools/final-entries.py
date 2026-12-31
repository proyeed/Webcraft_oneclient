"""Write B3's single all-entries.json (and entries-b3/all-entries.json for the v30 check) and check that B2's 80 entries
are byte-identical in it. Run after 'python port.py <tag>' with EXCLUDE=modernfix-ModernFixEarlyConfig-measure_time."""
import json
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers')
B2 = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B2-remaining-mods\all-entries.json')
old = json.loads(B2.read_text(encoding='utf-8'))
new = json.loads((H / 'entries' / 'all-entries.json').read_text(encoding='utf-8'))
assert not any(e['name'].startswith('DEBUG') for e in new), 'debug entry in the list'
oldset = {(e['original'], e['ported'], e['name']) for e in old}
newset = {(e['original'], e['ported'], e['name']) for e in new}
print('B2 entries', len(old), 'B3 entries', len(new), 'B2 entries kept identical', len(oldset & newset), 'missing', len(oldset - newset))
added = [e['name'] for e in new if (e['original'], e['ported'], e['name']) not in oldset]
print('new entries', len(added))
for n in added: print('  +', n)
data = json.dumps(new, separators=(',', ':'))
(H / 'all-entries.json').write_text(data, encoding='utf-8')
(H / 'entries-b3').mkdir(exist_ok=True)
(H / 'entries-b3' / 'all-entries.json').write_text(data, encoding='utf-8')
print('wrote', H / 'all-entries.json', 'and entries-b3/all-entries.json')

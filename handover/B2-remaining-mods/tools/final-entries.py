"""Write B2's single all-entries.json and check B's 66 entries are byte-identical to the accepted ones."""
import json
from pathlib import Path
B = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B-partial-mods\entries\all-entries.json')
B2 = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B2-remaining-mods')
old = json.loads(B.read_text(encoding='utf-8'))
new = json.loads((B2 / 'entries' / 'all-entries.json').read_text(encoding='utf-8'))
oldset = {(e['original'], e['ported']) for e in old}
newset = {(e['original'], e['ported']) for e in new}
print('B entries', len(old), 'B2 entries', len(new), 'B entries kept identical', len(oldset & newset), 'B entries missing', len(oldset - newset))
added = [e['name'] for e in new if (e['original'], e['ported']) not in oldset]
print('new entries', len(added))
for n in added: print('  +', n)
replaced = [e['name'] for e in old if e['original'] in {x['original'] for x in new} and (e['original'], e['ported']) not in newset]
print('B entries replaced', replaced)
(B2 / 'all-entries.json').write_text(json.dumps(new, separators=(',', ':')), encoding='utf-8')
print('wrote', B2 / 'all-entries.json')

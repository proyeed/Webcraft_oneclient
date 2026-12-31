"""Check whether any B5 entry's original class already has an entry in B4's all-entries.json or D's ports (read-only)."""
import json, glob
from pathlib import Path
B = Path(__file__).resolve().parent.parent
mine = json.loads((B / 'entries' / 'b5-entries.json').read_text())
others = {}
for f in [r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers\all-entries.json'] + glob.glob(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70\ports\*.json'):
    d = json.load(open(f, encoding='utf-8')); d = d if isinstance(d, list) else d.get('entries', d.get('ports', []))
    for e in d:
        if isinstance(e, dict) and 'original' in e: others.setdefault(e['original'], []).append((Path(f).name, e.get('name', '')[:90]))
for e in mine:
    print(e['name'][:70], '->', others.get(e['original'], 'no other entry'))

"""Generate S11-startup-freezes\\recipes\\290-S11-stall-log-and-live-clock.json from tools\\s11.js (boot:4, 3 entries). Apply after S7-210 and S10-215."""
import json, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S11-startup-freezes'
src = open(os.path.join(H, 'tools', 's11.js'), encoding='utf-8').read()
code = '\n'.join(l for l in src.splitlines() if not l.lstrip().startswith('//')) + '\n'
W = 'function W(e){var t;'
recipe = [
    {"id": "S11-290-funcs", "target": "boot:4", "anchor": W, "replacement": code + W},
    {"id": "S11-290-hook", "target": "boot:4", "anchor": "(__s10h(e),__s7(e),e.length<400)&&W(e)", "count": 2,
     "replacement": "(__s11h(e),__s10h(e),__s7(e),e.length<400)&&W(e)"},
    {"id": "S11-290-note", "target": "boot:4", "anchor": "d.style.whiteSpace=\"pre-line\",d.textContent=t,d.hidden=!1",
     "replacement": "d.style.whiteSpace=\"pre-line\",__s11paint(d,t),d.hidden=!1"},
]
os.makedirs(os.path.join(H, 'recipes'), exist_ok=True)
out = os.path.join(H, 'recipes', '290-S11-stall-log-and-live-clock.json')
with open(out, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(recipe, f, indent=1, ensure_ascii=True)
print(out, os.path.getsize(out))
s = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-12-lobby-avatar\x12\boot\slot4.bin', encoding='utf-8').read()
for e in recipe: print(e['id'], 'anchor count in b93-12 slot4:', s.count(e['anchor']), 'want', e.get('count', 1))
print('__s11 already present:', s.count('__s11'))

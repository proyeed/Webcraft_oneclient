"""Generate S10-countdown\\recipes\\215-S10-startup-countdown.json from tools\\s10.js (boot:4, 3 entries)."""
import json, os, re
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S10-countdown'
src = open(os.path.join(H, 'tools', 's10.js'), encoding='utf-8').read()
# drop whole-line // comments; the rest stays as written (newlines are kept, so no statement joins)
code = '\n'.join(l for l in src.splitlines() if not l.lstrip().startswith('//')) + '\n'
W = 'function W(e){var t;'
recipe = [
    {"id": "S10-215-countdown-funcs", "target": "boot:4", "anchor": W, "replacement": code + W},
    {"id": "S10-215-countdown-hook", "target": "boot:4", "anchor": "(__s7(e),e.length<400)&&W(e)", "count": 2,
     "replacement": "(__s10h(e),__s7(e),e.length<400)&&W(e)"},
    {"id": "S10-215-countdown-note", "target": "boot:4", "anchor": "d&&(t?(d.textContent=t,d.hidden=!1):d.hidden=!0)",
     "replacement": "t=__s10txt(t);d&&(t?(d.style.whiteSpace=\"pre-line\",d.textContent=t,d.hidden=!1):d.hidden=!0)"},
]
os.makedirs(os.path.join(H, 'recipes'), exist_ok=True)
out = os.path.join(H, 'recipes', '215-S10-startup-countdown.json')
with open(out, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(recipe, f, indent=1, ensure_ascii=True)
print(out, os.path.getsize(out))

r"""LAG1 static checks: apply 280/281 with reapply.py's own apply_recipe to the BUILT b93-11 and b93-11-lithium scripts,
node --check the results, then run the offline behaviour tests t280.js and t281.js on them."""
import json, os, subprocess, sys
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
sys.path.insert(0, str(H / 'B90-beta90' / 'tools'))
from reapply import apply_recipe
ME = H / 'LAG1-lobby-lag'; W = ME / 'work'; W.mkdir(exist_ok=True)
NODE = r'C:\Program Files\KiroCrew\KiroCrew.exe'; ENV = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
r270 = json.load(open(ME / 'recipes' / '280-LAG1-frame-time-logger.json', encoding='utf-8'))[0]
r271 = json.load(open(ME / 'recipes' / '281-LAG1-mod-debug-to-debug-log.json', encoding='utf-8'))[0]
bad = 0
for x in ('x11', 'x11L'):
    base = H / 'B93-11' / x
    for r, src, name in ((r270, base / 'boot' / 'slot4.bin', 'slot4'), (r271, base / 'jvm' / 'js_bridge.js', 'js_bridge')):
        s = src.read_text(encoding='utf-8')
        out, how = apply_recipe(s, r, {})
        p = W / ('%s-%s.js' % (x, name)); p.write_bytes(out.encode('utf-8'))
        c = subprocess.run([NODE, '--check', str(p)], env=ENV, capture_output=True, text=True)
        ok = c.returncode == 0
        bad += not ok
        print('%-5s %-9s %-34s %s, +%d chars, node --check %s' % (x, name, r['id'], how, len(out) - len(s), 'ok' if ok else 'FAIL ' + c.stderr[-400:]))
for t in ('t280.js', 't281.js'):
    for x in ('x11', 'x11L'):
        c = subprocess.run([NODE, str(ME / 'tools' / t), str(W), x], env=ENV, capture_output=True, text=True)
        print(c.stdout.strip()); c.stderr.strip() and print(c.stderr.strip()[-1500:])
        bad += c.returncode != 0
print('RESULT', 'ALL PASS' if not bad else '%d FAIL' % bad)
sys.exit(1 if bad else 0)

"""Apply B3's recipes to v30's own scripts (dumped from OUT\\D-v30a.html = stock beta.70 + Task D's recipes by dumpjs.py)
with reapply.py's apply_recipe, and syntax-check the results with KiroCrew's Electron as node. Light check, no repack.
Usage: python check-v30-text.py [dump dir] [extra recipe json ...]  (B4: extra files, e.g. C2's 040/041, applied after B3's)"""
import sys, os, json, subprocess
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70\tools')
import reapply
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUMP = sys.argv[1] if len(sys.argv) > 1 else r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\b3-v30a'
FILES = {'jvm:js_translator.js': 'jvm_js_translator.js', 'jvm:js_bridge.js': 'jvm_js_bridge.js'}
recipes = json.load(open(os.path.join(H, 'recipes', '030-b3-hooks.json'), encoding='utf-8'))
for x in sys.argv[2:]: recipes += json.load(open(x, encoding='utf-8'))
texts, fail = {}, 0
for r in recipes:
    f = FILES[r['target']]
    if f not in texts: texts[f] = open(os.path.join(DUMP, f), encoding='utf-8').read()
    try:
        texts[f], how = reapply.apply_recipe(texts[f], r, {}); print('  ok  ', r['id'], r['target'], how[:100])
    except Exception as e:
        print('  FAIL', r['id'], e); fail += 1
node = r'C:\Program Files\KiroCrew\KiroCrew.exe'; env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
out = os.path.join(H, 'logs', 'v30-text'); os.makedirs(out, exist_ok=True)
for f, t in texts.items():
    p = os.path.join(out, f); open(p, 'w', encoding='utf-8').write(t)
    r = subprocess.run([node, '--check', p], capture_output=True, text=True, env=env)
    print('syntax', f, 'ok' if r.returncode == 0 else 'ERROR ' + (r.stderr or r.stdout)[-600:])
    fail += r.returncode != 0
print('RESULT', 'all recipes applied, syntax ok' if not fail else '%d problems' % fail)

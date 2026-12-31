"""Apply B3's recipes (recipes/*.json) to the v29-based test scripts in webcraft-B/patched-js, then syntax-check them
with KiroCrew's Electron as node. Usage: python apply_test.py   (run after port.py <tag>, before build-and-test.ps1)
Targets: jvm:js_translator.js -> patched-js/js_translator.js, jvm:js_bridge.js / js_all:js_bridge.js -> patched-js/js_bridge.js,
boot:N -> webcraft-B/patched-boot-slotN.bin (only when such a recipe exists)."""
import sys, os, json, glob, subprocess, tempfile, shutil
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70\tools')
import reapply
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B'
FILES = {'jvm:js_translator.js': os.path.join(B, 'patched-js', 'js_translator.js'),
         'js_all:js_translator.js': os.path.join(B, 'patched-js', 'js_translator.js'),
         'jvm:js_bridge.js': os.path.join(B, 'patched-js', 'js_bridge.js'),
         'js_all:js_bridge.js': os.path.join(B, 'patched-js', 'js_bridge.js')}
recipes = []
for f in sorted(glob.glob(os.path.join(H, 'recipes', '*.json'))): recipes += json.load(open(f, encoding='utf-8'))
if os.environ.get('B3_DEBUG'):
    for f in sorted(glob.glob(os.path.join(H, 'recipes-debug', '*.json'))): recipes += json.load(open(f, encoding='utf-8'))
SKIP = set(filter(None, os.environ.get('SKIP_RECIPES', '').split(',')))  # bisect runs only
recipes = [r for r in recipes if r['id'] not in SKIP and not ('*' in SKIP and r['id'].startswith('b3-'))]
texts = {}
fail = 0
for r in recipes:
    path = FILES.get(r['target'])
    if not path: print('  skip', r['id'], r['target'], '(no v29 test file)'); continue
    if path not in texts:
        # port.py rewrites patched-js/js_translator.js each build; js_bridge.js is unchanged in v29, so start from original-js
        src = path if path.endswith('js_translator.js') else path.replace('patched-js', 'original-js')
        texts[path] = open(src, encoding='utf-8').read()
    try:
        texts[path], how = reapply.apply_recipe(texts[path], r, {})
        print('  ok  ', r['id'], how[:120])
    except Exception as e:
        print('  FAIL', r['id'], e); fail += 1
if fail: sys.exit(1)
node = r'C:\Program Files\KiroCrew\KiroCrew.exe'
env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
for path, t in texts.items():
    open(path, 'w', encoding='utf-8').write(t)
    r = subprocess.run([node, '--check', path], capture_output=True, text=True, env=env)
    print('syntax', os.path.basename(path), 'ok' if r.returncode == 0 else 'ERROR ' + (r.stderr or r.stdout)[-800:])
    if r.returncode: sys.exit(1)

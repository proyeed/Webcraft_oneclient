r"""RLD1: apply recipes 395 + 396 (reapply.apply_recipe, exact x1) to the BUILT b93-21-lithium page (read only) and write
the test copy RLD1\build\webcraft-rld1-test-b93-21-lithium.html; dump the edited members to RLD1\work\chk\ and node --check them.
usage: python apply_test.py [--no-write]"""
import sys, os, json, subprocess, shutil
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
O = H + r'\RLD1-false-webgpu-reload'
sys.path.insert(0, H + r'\B90-beta90\tools')
from reapply import apply_recipe
from wc import Html
SRC = r'C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-21-lithium.html'
h = Html(SRC)
jvm = h.jvm_members(); jsall = h.js_all_members(); slots = list(h.boot_slots())
recs = []
for f in ('395-RLD1-fiber-monitor-slices.json', '396-RLD1-gpu-evidence-fallback.json'):
    recs += json.load(open(os.path.join(O, 'recipes', f), encoding='utf-8'))
for r in recs:
    t = r['target']
    if t.startswith('jvm:'):
        k = t[4:-3]; s = jvm[k].decode('utf-8'); n0 = s.count(r['anchor']); s, how = apply_recipe(s, r, {}); jvm[k] = s.encode('utf-8')
    elif t.startswith('js_all:'):
        k = t[7:-3]; s = jsall[k].decode('utf-8'); n0 = s.count(r['anchor']); s, how = apply_recipe(s, r, {}); jsall[k] = s.encode('utf-8')
    elif t.startswith('boot:'):
        k = int(t[5:]); s = slots[k].decode('utf-8'); n0 = s.count(r['anchor']); s, how = apply_recipe(s, r, {}); slots[k] = s.encode('utf-8')
    print('ok  %-42s anchor x%d (exact) -> %s' % (r['id'], n0, how))
C = O + r'\work\chk'; os.makedirs(C, exist_ok=True)
files = {'translator.js': jvm['js_translator'], 'runtime.js': jsall['runtime'], 'boot6.js': slots[6]}
NODE = r'C:\Program Files\KiroCrew\KiroCrew.exe'; env = dict(os.environ, ELECTRON_RUN_AS_NODE='1'); bad = 0
for n, b in files.items():
    p = os.path.join(C, n); open(p, 'wb').write(b)
    r = subprocess.run([NODE, '--check', p], env=env, capture_output=True, text=True)
    print('node --check %-14s rc %d %s' % (n, r.returncode, (r.stderr or '').strip()[:300])); bad |= r.returncode
if bad: sys.exit(1)
if '--no-write' in sys.argv: sys.exit(0)
h.set_jvm_members(jvm); h.set_js_all_members(jsall); h.set_boot_slots(slots); h.refresh_hashes()
os.makedirs(O + r'\build', exist_ok=True)
out = O + r'\build\webcraft-rld1-test-b93-21-lithium.html'
h.write(out); print('wrote', out, os.path.getsize(out))

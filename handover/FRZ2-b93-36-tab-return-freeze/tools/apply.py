"""FRZ2 test-page builder: b93-36s page + FRZ2 recipe files, exact anchors only (each anchor must hit `count` times).
usage: apply.py IN.html OUT.html recipe.json [recipe.json ...]
Supports js_all:<member>.js, jvm:<member>.js and boot:<n> targets (the ones FRZ2's recipes use). node --check on every changed script."""
import sys, os, json, subprocess, tempfile
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
NODE = r'C:\Program Files\KiroCrew\KiroCrew.exe'
inp, out, recs = sys.argv[1], sys.argv[2], sys.argv[3:]
h = Html(inp)
jsall, jvm, slots = h.js_all_members(), h.jvm_members(), h.boot_slots()
def b(x): return x if isinstance(x, bytes) else x.encode('utf-8')
changed = {}
def get(t):
    if t in changed: return changed[t]
    k, _, n = t.partition(':')
    v = {'js_all': lambda: jsall[n[:-3]], 'jvm': lambda: jvm[n[:-3]], 'boot': lambda: slots[int(n)]}[k]()
    changed[t] = b(v).decode('utf-8'); return changed[t]
for rf in recs:
    for r in json.load(open(rf, encoding='utf-8')):
        s = get(r['target']); c = s.count(r['anchor'])
        if c != r.get('count', 1): print('FAIL', r['id'], 'anchor hits', c); sys.exit(1)
        changed[r['target']] = s.replace(r['anchor'], r['replacement'])
        print('ok  ', r['id'], r['target'], 'exact x%d' % c)
env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
with tempfile.TemporaryDirectory() as td:
    for t, v in changed.items():
        p = os.path.join(td, t.replace(':', '_').replace('/', '_')); open(p, 'w', encoding='utf-8').write(v)
        rr = subprocess.run([NODE, '--check', p], capture_output=True, text=True, env=env)
        if rr.returncode: print('SYNTAX ERROR', t, rr.stderr[-800:]); sys.exit(1)
print('syntax check: ok', len(changed), 'scripts')
for t, v in changed.items():
    k, _, n = t.partition(':')
    if k == 'js_all': jsall[n[:-3]] = v.encode('utf-8')
    elif k == 'jvm': jvm[n[:-3]] = v.encode('utf-8')
    else: slots[int(n)] = v.encode('utf-8')
if any(t.startswith('js_all:') for t in changed): h.set_js_all_members(jsall)
if any(t.startswith('jvm:') for t in changed): h.set_jvm_members(jvm)
if any(t.startswith('boot:') for t in changed): h.set_boot_slots(slots)
h.refresh_hashes(); h.write(out)
print('wrote', out, os.path.getsize(out))

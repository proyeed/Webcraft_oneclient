"""PP3: apply recipes (exact anchors only) to an already BUILT Webcraft page and write a test copy.
usage: python apply_pp3.py IN.html OUT.html RECIPE.json [RECIPE.json ...]
Targets: jvm:<member>.js and inline:<marker>. Each recipe must match exactly `count` times (default 1).
Then: webcraft-ota-hashes + cache key refreshed, every changed script checked with node --check (KiroCrew.exe)."""
import sys, os, json, subprocess, tempfile
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html

src, out, recs = sys.argv[1], sys.argv[2], sys.argv[3:]
h = Html(src)
jvm = h.jvm_members(); jvm_changed = set(); inl = {}
fails = 0
for rf in recs:
    for r in json.load(open(rf, encoding='utf-8')):
        kind, _, name = r['target'].partition(':'); want = r.get('count', 1)
        if kind == 'jvm':
            key = name[:-3] if name.endswith('.js') else name
            body = jvm[key].decode('utf-8')
        elif kind == 'inline':
            idx = [i for i in range(len(h.inline)) if name.encode() in h.inline_body(i)]
            assert len(idx) == 1, (name, idx); key = idx[0]
            body = inl.get(key, h.inline_body(key).decode('utf-8'))
        else:
            raise SystemExit('unsupported target ' + r['target'])
        n = body.count(r['anchor'])
        if n != want:
            print('  FAIL %-34s %-24s exact x%d (want %d)' % (r['id'], r['target'][:24], n, want)); fails += 1; continue
        body = body.replace(r['anchor'], r['replacement'])
        if kind == 'jvm': jvm[key] = body.encode('utf-8'); jvm_changed.add(key)
        else: inl[key] = body
        print('  ok   %-34s %-24s exact x%d' % (r['id'], r['target'][:24], n))
if fails: raise SystemExit('%d recipe(s) failed; nothing written' % fails)
env = dict(os.environ, ELECTRON_RUN_AS_NODE='1'); bad = 0
with tempfile.TemporaryDirectory() as td:
    for k in sorted(jvm_changed):
        p = os.path.join(td, k + '.js'); open(p, 'wb').write(jvm[k])
        r = subprocess.run([r'C:\Program Files\KiroCrew\KiroCrew.exe', '--check', p], env=env, capture_output=True, text=True)
        print('syntax', k, 'ok' if r.returncode == 0 else 'FAIL ' + r.stderr[:400]); bad += r.returncode != 0
    for k, b in inl.items():
        p = os.path.join(td, 'inline%d.js' % k); open(p, 'w', encoding='utf-8').write(b)
        r = subprocess.run([r'C:\Program Files\KiroCrew\KiroCrew.exe', '--check', p], env=env, capture_output=True, text=True)
        print('syntax inline', k, 'ok' if r.returncode == 0 else 'FAIL ' + r.stderr[:400]); bad += r.returncode != 0
if bad: raise SystemExit('syntax check failed; nothing written')
if jvm_changed: h.set_jvm_members(jvm)
for k, b in inl.items(): h.set_inline(k, b.encode('utf-8'))
h.refresh_hashes(); h.write(out)
print('wrote', out, os.path.getsize(out))

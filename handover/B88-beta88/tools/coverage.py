"""coverage.py: every recipe id of the B88 set -> where the source branch carries it, plus a static evidence check:
the distinctive string literals and property names that the recipe adds (not in its anchor) are present in the branch's
target source file."""
import json, glob, os, re, subprocess, sys
T = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(T); sys.path.insert(0, T)
from reapply import lex
W = os.path.join(B, 'src-b88')
FILES = {'jvm:js_translator.js': 'target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js', 'jvm:js_bridge.js': 'target_teavm_263/wasm-gc/minecraft-web-jvm-bridge.js',
         'js_all:js_modrinth.js': 'target_teavm_263/wasm-gc/minecraft-web-modrinth.js', 'boot:4': 'target_teavm_263/wasm-gc/minecraft-web-shell.js',
         'boot:5': 'scripts/make_offline.py', 'js_all:runtime.js': 'gradle/web263/wasm-runtime-patch.gradle.kts', 'js_all:js_boot_main.js': 'scripts/make_offline.py',
         'js_all:js_updater.js': 'target_teavm_263/wasm-gc/minecraft-web-updater.js', 'inline:webcraft.ota.pendingBoot': 'scripts/make_offline.py',
         'js_all:openal.js': 'target_teavm_263/wasm-gc/minecraft-web-openal.js'}
cov = json.load(open(os.path.join(B, 'source', 'ALL-u2-coverage.b84.json'), encoding='utf-8'))['recipes']
log = subprocess.run(['git', '-C', W, 'log', '--format=%h %s', '13d9d33..HEAD'], capture_output=True, text=True).stdout
src = {}
def text(t):
    f = FILES.get(t)
    if f is None: return ''
    if f not in src: src[f] = open(os.path.join(W, f), encoding='utf-8', errors='replace').read()
    return src[f]
def sig(s):
    out = set()
    for k, t in lex(s):
        if k == 'str' and len(t) > 8 and '\\' not in t: out.add(t[1:-1])
    return out
rows = []; bad = 0
for f in sorted(glob.glob(os.path.join(B, 'recipes', '*.json'))):
    for r in json.load(open(f, encoding='utf-8')):
        i = r['id']
        where = 'U3 patch (%s)' % cov[i] if i in cov else ''
        hits = [l for l in log.splitlines() if i in l or (i.startswith('S5-160') and 'S5 160' in l)]
        if hits: where = (where + '; ' if where else '') + hits[-1][:9].strip()
        if i == 'E-accessor-ifaces-early-classes': where += '; live E 030 diff 3642bf7'
        if i == 'A2-plugin-accessors-hold-keptmesh': where += ' (070 removed db08467)'
        if i in ('A3-connectscreen-native-hooks',): where += '; CI fix 580f646'
        if i in ('S2-060-interp-leaf-def', 'S3-100-cha-safe-def'): where += '; dedup 580f646'
        new = sig(r.get('replacement', '')) - sig(r.get('anchor', ''))
        tx = text(r['target'])
        miss = sorted(x for x in new if x not in tx and x.replace('"', "'") not in tx)
        ev = 'ok (%d strings)' % len(new) if not miss else 'MISSING %s' % miss[:3]
        if 'regex' in r: ev = 'regex recipe (U3)'
        if r['id'] == 'boot-defer-teavm-load': ev = 'upstream'
        if miss and 'regex' not in r: bad += 1
        if not where: where = 'NOT CARRIED'; bad += 1
        rows.append((os.path.basename(f), i, r['target'], where, ev))
json.dump([dict(file=a, id=b, target=c, carried_by=d, evidence=e) for a, b, c, d, e in rows], open(os.path.join(B, 'source', 'B88-coverage.json'), 'w', encoding='utf-8'), indent=1)
for row in rows: print('| %s | `%s` | %s | %s | %s |' % row)
print('rows', len(rows), 'problems', bad)

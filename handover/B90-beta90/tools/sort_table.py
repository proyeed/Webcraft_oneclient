"""sort_table.py: one row per recipe of the b88-3 set (B88\\p4) against beta.90, from the B90 p1 build log."""
import json, glob, os, re
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B88 = os.path.join(os.path.dirname(N), 'B88-beta88')
raw = open(os.path.join(N, 'p1', 'build.log'), 'rb').read()
log = raw.decode('utf-16') if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else raw.decode('utf-8', 'replace')
how = {m.group(1): m.group(2) for m in re.finditer(r'^\s+ok\s+(\S+)\s+\S+\s+(.*)$', log, re.M)}
SPECIAL = {
 'c2-ctor-wrapop-1': ('merged with upstream', '#154 37be6ff added static calls to the ctor @WrapOperation check (`isStaticCall`); our recipe now extends that same check with interface calls (185), a private handler call (183) and non-void returns'),
 'c2-ctor-wrapop-2': ('done upstream, dropped', '#154 37be6ff: `ve=c.descriptor.slice(0,-2)+(de?"":"L"+me.owner+";")+...`, `wrapper={id,isStatic:!!de,...}`'),
 'c2-ctor-wrapop-3': ('done upstream, dropped', '#154 37be6ff: `operandMethod(...,isStaticCall)`: `out=creation?[0x01,0x59]:isStaticCall?[]:[0x19,args]`'),
 'c2-ctor-wrapop-5': ('done upstream, dropped', '#154 37be6ff: `w.fn(rt,w.isStatic?[self,...a,...params]:[self,...a,receiver,...params])`'),
 'tr-mixin-cache-keys': ('re-anchored', '#150 48b8235 declares the v15/v16 keys with `let`; regex takes var|let. Still needed: upstream\'s new runtime stamp changes with the Webcraft version, not with our recipes/ports'),
 'x4-text2speech-mixin-bytes': ('re-anchored', '#151 c76008b added `madeClassBytes` after `classBytes`; the X4 Narrator bytes go after both'),
 'A6-renderiteminhand-native-hooks': ('re-bound', 'beta.90 renamed ACC_ABSTRACT `Jo` -> `Yo` (bind added)'),
 'B88-139-native-safe-pack-mods': ('still needed, one id dropped', '#154 treats `libjcocoa` as optional (`ENGINE_NATIVE_OPTIONAL_BASE_RE` +jcocoa), so `ca-weblite-java-objc-bridge` (OneConfig) is dropped; the other 12 ids are still flagged on stock beta.90'),
 'B88-139-modrinth-native-safe-pack-mods': ('still needed, one id dropped', 'same as above, Modrinth twin (`NATIVE_OPTIONAL_BASE_RE` +jcocoa)'),
}
rows = []
p4 = {}
for f in sorted(glob.glob(os.path.join(B88, 'p4', 'recipes', '*.json'))):
    for r in json.load(open(f, encoding='utf-8')): p4[r['id']] = os.path.basename(f)
p1 = {}
for f in sorted(glob.glob(os.path.join(N, 'p1', 'recipes', '*.json'))):
    for r in json.load(open(f, encoding='utf-8')): p1[r['id']] = os.path.basename(f)
for i, fn in p4.items():
    if i in SPECIAL: g, d = SPECIAL[i]
    elif i not in p1: g, d = 'dropped', '?'
    else: g, d = 'still needed', 'applies on beta.90: ' + how.get(i, 'NOT IN LOG')
    rows.append((fn, i, g, d))
for i, fn in p1.items():
    if i not in p4: rows.append((fn, i, 'new in b90-1', how.get(i, 'NOT IN LOG')))
out = ['| file | recipe | beta.90 | detail |', '|---|---|---|---|']
for r in rows: out.append('| %s | `%s` | %s | %s |' % (r[0], r[1], r[2], r[3].replace('|', '\\|')))
open(os.path.join(N, 'recipe-sort-table.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
from collections import Counter
print(len(rows), Counter(r[2] for r in rows))

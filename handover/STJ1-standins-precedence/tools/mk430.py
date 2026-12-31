"""STJ1: writes recipes\\430-STJ1-standins-newest-wins.json (2 entries on jvm:js_translator.js, after B93-10's 260 and FRZ1's 390).
usage: python mk430.py [built js_translator.js to count the anchors in]
Recipe 260 used to return early whenever any webcraft-awt-standins*.jar was in the mod list, so an old stored copy beat the
build's embedded one. 430 keeps going in that case: the embedded jar is decoded and compared with each stored stand-ins jar.
 - byte-identical: nothing changes;
 - stored jar carries an entry META-INF/webcraft-standins/version-<N> with N >= EV: the stored copy is loaded (a newer dev jar);
 - otherwise (no marker = every stand-ins jar before STJ1, or a lower N): the embedded bytes are loaded under the stored file's name.
The stored file in IndexedDB is never written. A switched-off stand-ins jar stays off (260's rule, unchanged).
Future stand-ins jars: add the marker entry with a higher N and raise EV here."""
import json, sys
from pathlib import Path
F = Path(__file__).resolve().parent.parent
EV = 1  # version of the jar embedded by 260+390 (FRZ1, 80,414 bytes); unmarked jars count as 0
A1 = 'if(L.some(function(x){return/^webcraft[-_]awt[-_]stand-?ins/i.test(String(x.filename||""))})||p.has(F)&&!L.some(function(x){return x.filename===F}))return;'
R1 = ('var Q=L.filter(function(x){return/^webcraft[-_]awt[-_]stand-?ins/i.test(String(x.filename||""))});'
      'if(!Q.length&&p.has(F)&&!L.some(function(x){return x.filename===F}))return;')
A2 = 'u[i]=a.charCodeAt(i);L.push({filename:F,bytes:u});p.add(F);globalThis.__b9310Said'
R2 = ('u[i]=a.charCodeAt(i);if(Q.length){var EV=%d,ver=function(b){var k,t="",m;if(b.length===u.length){for(k=0;k<b.length&&b[k]===u[k];k++);if(k===b.length)return-1}'
      'for(k=0;k<b.length;k+=8192)t+=String.fromCharCode.apply(null,b.subarray(k,k+8192));'
      'm=/META-INF\\/webcraft-standins\\/version-(\\d+)/.exec(t);return m?+m[1]:0},msg=[];'
      'Q.forEach(function(q){var v=ver(q.bytes);if(v<0)msg.push(q.filename+" is the same as this build\'s copy");'
      'else if(v<EV){msg.push(q.filename+" ("+q.bytes.length+" bytes, stand-ins version "+v+") is older than this build\'s copy (version "+EV+", "+u.length+" bytes): this build\'s copy is loaded in its place, the stored file is not changed");q.bytes=u}'
      'else msg.push(q.filename+" (stand-ins version "+v+") is the same version or newer than this build\'s ("+EV+"): the stored copy is loaded")});'
      'globalThis.__stj1Said||(globalThis.__stj1Said=1,"undefined"!=typeof console&&console.info&&console.info("[STJ1] stand-ins jar in mods storage: "+msg.join(" | ")));return}'
      'L.push({filename:F,bytes:u});p.add(F);globalThis.__b9310Said') % EV
rec = [dict(id='STJ1-430a-standins-keep-going', target='jvm:js_translator.js', anchor=A1, replacement=R1, count=1),
       dict(id='STJ1-430b-standins-newest-wins', target='jvm:js_translator.js', anchor=A2, replacement=R2, count=1)]
out = F / 'recipes' / '430-STJ1-standins-newest-wins.json'
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(rec, indent=1), encoding='utf-8')
print('wrote', out)
if len(sys.argv) > 1:
    s = Path(sys.argv[1]).read_text(encoding='utf-8')
    for r in rec: print(r['id'], 'anchor count', s.count(r['anchor']))

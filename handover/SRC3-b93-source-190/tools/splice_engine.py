r"""Put a source build's engine into the stock beta.93 page, so the normal recipe build (all recipes, all ports)
runs on it unchanged.

    python splice_engine.py <stock-b93-ota.html> <source-built offline html> <out.html> [--report] [--force]

Every payload chunk (p-*) of the source build is compared with stock's.
- The chunks our recipes patch are p-jvm (translator, bridge), p-ppmd (js_all scripts) and p-boot (boot slots).
  They must be byte-equal. A Java-only patch does not touch them. If one differs, the toolchain does not reproduce
  the release's JS, and the script stops (--force to splice anyway, only after a manual diff).
- Every other differing chunk is taken from the source build (expected: p-wasm, p-engine-wasm, p-engine-classes,
  p-engine-table, p-engine, the last because it holds the engine sizes and cacheTag).
Webcraft-version is kept. ota hashes and minecraft-cache-key are recomputed (wc.Html.refresh_hashes).
--report only prints the comparison.
"""
import sys, os, argparse, hashlib
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html as _Html

import re
_DEC = {b'0': b'\x00', b'r': b'\x0d', b'\\': b'\\', b'L': b'<'}


class Html(_Html):
    # SRC3 fix: the beta.93 source build writes its payloads in Win1252-HTML (data-enc="win1252", make_offline's
    # default for extreme builds); B90's wc.py only knows uutf4/b64 and read those bodies as raw bytes.
    # Decoder = scripts/minecraft_xz.py win1252_html_decode at ace3e3b (byte escapes \0 \r \\ \L).
    def raw(self, cid):
        if self.enc(cid) == 'win1252':
            return re.sub(rb'\\(.?)', lambda m: _DEC[m.group(1)], self.body(cid), flags=re.S)
        return super().raw(cid)


JS = ('p-jvm', 'p-ppmd', 'p-boot')
ap = argparse.ArgumentParser()
ap.add_argument('stock'); ap.add_argument('built'); ap.add_argument('out')
ap.add_argument('--report', action='store_true'); ap.add_argument('--force', action='store_true')
a = ap.parse_args()
s, b = Html(a.stock), Html(a.built)
take, bad = [], []
for cid in sorted(set(s.spans) | set(b.spans)):
    if cid not in s.spans or cid not in b.spans:
        print('%-24s only in %s' % (cid, 'stock' if cid in s.spans else 'source build')); bad.append(cid); continue
    rs, rb = s.raw(cid), b.raw(cid)
    same = rs == rb
    print('%-24s %-8s stock %10d  source %10d' % (cid, 'same' if same else 'DIFFERS', len(rs), len(rb)))
    if not same: (bad if cid in JS else take).append(cid)
if bad and not a.force: raise SystemExit('stop: recipe-target or missing chunks differ: %s' % bad)
if a.report: print('would take:', take); sys.exit(0)
for cid in take: s.set_raw(cid, b.raw(cid)); print('took', cid)
s.refresh_hashes(); s.write(a.out)
print('wrote', a.out, os.path.getsize(a.out), 'key', s.meta('minecraft-cache-key'))

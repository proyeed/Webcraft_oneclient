"""Gunzip webcraft-W\\engine-classes-v30.wcp if needed and unpack it into webcraft-W\\engine-classes-v30 with the
same classDirectory reader task B used (webcraft-B\\unpack-engine-tool.js, read-only)."""
import gzip, os, subprocess
W = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W'
B = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B'
raw = open(os.path.join(W, 'engine-classes-v30.wcp'), 'rb').read()
print('v54 header', open(os.path.join(B, 'engine-classes.wcp'), 'rb').read(8))
if raw[:2] == b'\x1f\x8b':
    raw = gzip.decompress(raw); print('gunzipped', len(raw), raw[:8])
open(os.path.join(W, 'engine-classes-v30.raw'), 'wb').write(raw)
js = r'''
const fs=require('node:fs'),path=require('node:path');
require(process.argv[2]);
const T=globalThis.EaglerJvmTranslator;
const src=T.classDirectory(new Uint8Array(fs.readFileSync(process.argv[3])));
let c=0;for(const [n,e] of src.entries){if(!n.endsWith('.class'))continue;const o=path.join(process.argv[4],n);fs.mkdirSync(path.dirname(o),{recursive:true});fs.writeFileSync(o,T.extractZipEntry(src,e,true));c++}
console.log('extracted',c);
'''
tmp = os.path.join(os.environ['TEMP'], 'v30unpack.cjs'); open(tmp, 'w').write(js)
plain = lambda p: p.replace('\\\\?\\', '')
print(subprocess.run(['node', tmp, plain(os.path.join(B, 'unpack-engine-tool.js')), plain(os.path.join(W, 'engine-classes-v30.raw')),
                      plain(os.path.join(W, 'engine-classes-v30'))], capture_output=True, text=True))

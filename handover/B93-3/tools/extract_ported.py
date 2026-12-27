"""extract_ported.py OUTDIR DIR...: write the 'ported' class bytes of every port entry under DIRs as OUTDIR/<internal name>.class.
Only the entry that wins in the build (first per original, in the order given) is written."""
import sys, json, base64, glob, os, struct, hashlib
out = sys.argv[1]; seen = set(); n = 0
def name(b):
    i, cnt = 10, struct.unpack('>H', b[8:10])[0]; k = 1; utf = {}; cls = {}
    while k < cnt:
        t = b[i]
        if t == 1:
            l = struct.unpack('>H', b[i + 1:i + 3])[0]; utf[k] = b[i + 3:i + 3 + l].decode('utf-8', 'replace'); i += 3 + l
        elif t == 7: cls[k] = struct.unpack('>H', b[i + 1:i + 3])[0]; i += 3
        elif t in (8, 16, 19, 20): i += 3
        elif t == 15: i += 4
        elif t in (3, 4, 9, 10, 11, 12, 17, 18): i += 5
        elif t in (5, 6): i += 9; k += 1
        k += 1
    this = struct.unpack('>H', b[i + 2:i + 4])[0]
    return utf[cls[this]]
for d in sys.argv[2:]:
    for f in sorted(glob.glob(os.path.join(d, '*.json'))):
        j = json.load(open(f, encoding='utf-8-sig'))
        for e in (j if isinstance(j, list) else [j]):
            h = hashlib.sha1(base64.b64decode(e['original'])).hexdigest()
            if h in seen: continue
            seen.add(h); b = base64.b64decode(e['ported']); p = os.path.join(out, name(b) + '.class')
            os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b); n += 1
print('wrote', n)

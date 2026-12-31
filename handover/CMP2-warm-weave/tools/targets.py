"""CMP2: client-side mixin targets per plugin config (the 11 with real pre/postApply), from @Mixin value/targets.
Writes logs/targets.json {config: {mixin: [targets]}} and prints counts + overlap."""
import zipfile, io, os, json, glob, re, struct, collections
SRC = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
OUT = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP2-warm-weave\logs'
CFG = ['c2me-fixes-worldgen-threading-issues.mixins.json', 'c2me-opts-allocs.mixins.json', 'mixins.crashpatch.json', 'modernfix-fabric.mixins.json',
       'modernfix-common.mixins.json', 'particle_core.mixins.json', 'mixins.polycompose.json', 'mixins.polycompose.optional.json', 'polycrosshair.mixins.json',
       'mixins.polydium.json', 'spark.mixins.json']
zips = []
def walk(name, data, d):
    try: z = zipfile.ZipFile(io.BytesIO(data))
    except Exception: return
    zips.append((name, z))
    for n in z.namelist():
        if n.endswith('.jar') and d < 3: walk(name + '!' + n, z.read(n), d + 1)
for p in sorted(glob.glob(os.path.join(SRC, '*.jar'))): walk(os.path.basename(p), open(p, 'rb').read(), 0)
def cls(cn):
    for name, z in zips:
        try: return z.read(cn + '.class')
        except KeyError: pass
def parse(b):
    n = struct.unpack_from('>H', b, 8)[0]; cp = [None]; i = 10; k = 1
    while k < n:
        t = b[i]
        if t == 1: L = struct.unpack_from('>H', b, i + 1)[0]; cp.append(b[i + 3:i + 3 + L].decode('utf-8', 'replace')); i += 3 + L
        elif t in (3, 4): cp.append(None); i += 5
        elif t in (5, 6): cp += [None, None]; i += 9; k += 1
        elif t == 7: cp.append(('c', struct.unpack_from('>H', b, i + 1)[0])); i += 3
        elif t in (8, 16, 19, 20): cp.append(None); i += 3
        elif t == 15: cp.append(None); i += 4
        else: cp.append(None); i += 5
        k += 1
    i += 6; ni = struct.unpack_from('>H', b, i)[0]; i += 2 + 2 * ni
    for _ in range(2):  # fields, methods
        c = struct.unpack_from('>H', b, i)[0]; i += 2
        for _ in range(c):
            i += 6; ac = struct.unpack_from('>H', b, i)[0]; i += 2
            for _ in range(ac): L = struct.unpack_from('>I', b, i + 2)[0]; i += 6 + L
    ac = struct.unpack_from('>H', b, i)[0]; i += 2; res = []
    for _ in range(ac):
        nm = cp[struct.unpack_from('>H', b, i)[0]]; L = struct.unpack_from('>I', b, i + 2)[0]; body = b[i + 6:i + 6 + L]; i += 6 + L
        if nm in ('RuntimeInvisibleAnnotations', 'RuntimeVisibleAnnotations'): res += annos(body, cp)
    return res
def annos(body, cp):
    out = []; p = [2]
    def u2():
        v = struct.unpack_from('>H', body, p[0])[0]; p[0] += 2; return v
    def ev():
        tag = chr(body[p[0]]); p[0] += 1
        if tag in 'BCDFIJSZs': return cp[u2()]
        if tag == 'e': u2(); u2(); return None
        if tag == 'c': return ('class', cp[u2()])
        if tag == '@': return an()
        if tag == '[': return [ev() for _ in range(u2())]
    def an():
        t = cp[u2()]; d = {}
        for _ in range(u2()): k = cp[u2()]; d[k] = ev()
        return (t, d)
    for _ in range(struct.unpack_from('>H', body, 0)[0]): out.append(an())
    return out
res = {}; allt = collections.Counter()
for c in CFG:
    for name, z in zips:
        if c in z.namelist(): txt = z.read(c).decode('utf-8', 'replace'); break
    pkg = re.search(r'"package"\s*:\s*"([^"]+)"', txt).group(1)
    names = []
    for key in ('mixins', 'client'):
        m = re.search(r'"%s"\s*:\s*\[(.*?)\]' % key, txt, re.S)
        if m: names += re.findall(r'"([^"]+)"', m.group(1))
    d = {}
    for mn in names:
        b = cls((pkg + '.' + mn).replace('.', '/'))
        if b is None: d[mn] = ['?missing']; continue
        tg = []
        for t, kv in parse(b):
            if t == 'Lorg/spongepowered/asm/mixin/Mixin;':
                for v in kv.get('value') or []: tg.append(v[1][1:-1] if isinstance(v, tuple) else str(v))
                for v in kv.get('targets') or []: tg.append(str(v).replace('.', '/'))
        d[mn] = tg
    res[c] = d; ts = set(t for v in d.values() for t in v); allt.update(ts)
    print('%-52s mixins %3d targets %3d' % (c, len(d), len(ts)))
json.dump(res, open(os.path.join(OUT, 'targets.json'), 'w'), indent=1)
print('distinct targets over all 11:', len(allt))

r"""E10 static scan: mixin methods in the 140 jars (and their nested jars) that inject into a constructor (method "<init>...")
of an engine class with WrapOperation / Redirect / ModifyArg(s) / ModifyExpressionValue / ModifyReturnValue / WrapWithCondition /
ModifyConstant / ModifyVariable / Inject, by target class. Engine class = has a class file in webcraft-A\engine-all (26.3).
usage: python scan_ctor_mixins.py <out.json>"""
import io, json, os, struct, sys, zipfile
MODS = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
ENG = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A\engine-all'
KINDS = {'Lcom/llamalad7/mixinextras/injector/wrapoperation/WrapOperation;': 'WrapOperation',
         'Lorg/spongepowered/asm/mixin/injection/Redirect;': 'Redirect',
         'Lorg/spongepowered/asm/mixin/injection/ModifyArg;': 'ModifyArg',
         'Lorg/spongepowered/asm/mixin/injection/ModifyArgs;': 'ModifyArgs',
         'Lcom/llamalad7/mixinextras/injector/ModifyExpressionValue;': 'ModifyExpressionValue',
         'Lcom/llamalad7/mixinextras/injector/ModifyReturnValue;': 'ModifyReturnValue',
         'Lcom/llamalad7/mixinextras/injector/v2/WrapWithCondition;': 'WrapWithCondition',
         'Lcom/llamalad7/mixinextras/injector/WrapWithCondition;': 'WrapWithCondition',
         'Lorg/spongepowered/asm/mixin/injection/ModifyConstant;': 'ModifyConstant',
         'Lorg/spongepowered/asm/mixin/injection/ModifyVariable;': 'ModifyVariable',
         'Lorg/spongepowered/asm/mixin/injection/Inject;': 'Inject'}
MIXIN = 'Lorg/spongepowered/asm/mixin/Mixin;'


class R:
    def __init__(s, b): s.b, s.p = b, 0
    def u1(s): v = s.b[s.p]; s.p += 1; return v
    def u2(s): v = struct.unpack_from('>H', s.b, s.p)[0]; s.p += 2; return v
    def u4(s): v = struct.unpack_from('>I', s.b, s.p)[0]; s.p += 4; return v


def parse(b):
    r = R(b)
    if r.u4() != 0xCAFEBABE: return None
    r.u2(); r.u2(); n = r.u2(); cp = [None] * n; i = 1
    while i < n:
        t = r.u1()
        if t == 1: ln = r.u2(); cp[i] = b[r.p:r.p + ln].decode('utf-8', 'replace'); r.p += ln
        elif t in (3, 4): r.p += 4
        elif t in (5, 6): r.p += 8; i += 1
        elif t in (7, 8, 16, 19, 20): cp[i] = ('ref', r.u2())
        elif t in (9, 10, 11, 12, 17, 18): r.p += 4
        elif t == 15: r.p += 3
        i += 1
    def utf(k): return cp[k] if isinstance(cp[k], str) else None
    r.u2(); this = cp[cp[r.u2()][1]]; r.u2(); [r.u2() for _ in range(r.u2())]
    def elem():
        tag = chr(r.u1())
        if tag in 'BCDFIJSZs': return utf(r.u2()) if tag == 's' else ('const', r.u2())
        if tag == 'e': r.u2(); return ('enum', utf(r.u2()))
        if tag == 'c': return ('class', utf(r.u2()))
        if tag == '@': return ann()
        if tag == '[': return [elem() for _ in range(r.u2())]
    def ann():
        t = utf(r.u2()); vals = {}
        for _ in range(r.u2()): k = utf(r.u2()); vals[k] = elem()
        return (t, vals)
    def attrs():
        out = []
        for _ in range(r.u2()):
            nm = utf(r.u2()); ln = r.u4(); end = r.p + ln
            if nm in ('RuntimeVisibleAnnotations', 'RuntimeInvisibleAnnotations'):
                out += [ann() for _ in range(r.u2())]
            r.p = end
        return out
    for _ in range(r.u2()): r.u2(); r.u2(); r.u2(); attrs()
    meths = []
    for _ in range(r.u2()):
        r.u2(); nm = utf(r.u2()); ds = utf(r.u2()); meths.append((nm, ds, attrs()))
    return this, attrs(), meths


def jars(path, data=None, name=None):
    z = zipfile.ZipFile(io.BytesIO(data) if data is not None else path)
    for n in z.namelist():
        if n.endswith('.jar'):
            yield from jars(None, z.read(n), (name or os.path.basename(path)) + '!' + n)
        elif n.endswith('.class'):
            yield (name or os.path.basename(path)), n, z.read(n)


def flat(v):
    return [x for x in (v if isinstance(v, list) else [v])]


rows = []
for f in sorted(os.listdir(MODS)):
    if not f.endswith('.jar'): continue
    for jar, n, b in jars(os.path.join(MODS, f)):
        try: p = parse(b)
        except Exception: continue
        if not p: continue
        this, cann, meths = p
        tg = []
        for t, v in cann:
            if t == MIXIN:
                tg += [x[1][1:-1] if isinstance(x, tuple) and x[0] == 'class' else None for x in flat(v.get('value', []))]
                tg += [str(x).replace('.', '/') for x in flat(v.get('targets', [])) if isinstance(x, str)]
        tg = [t for t in tg if t]
        if not tg: continue
        for nm, ds, anns in meths:
            for t, v in anns:
                k = KINDS.get(t)
                if not k: continue
                ms = [x for x in flat(v.get('method', [])) if isinstance(x, str)]
                if not any(m.startswith('<init>') for m in ms): continue
                at = []
                for a in flat(v.get('at', [])):
                    if isinstance(a, tuple): at.append({kk: (vv if isinstance(vv, str) else str(vv)) for kk, vv in a[1].items() if kk in ('value', 'target')})
                for target in tg:
                    rows.append({'jar': f, 'nested': jar if jar != f else None, 'mixin': this, 'handler': nm, 'kind': k,
                                 'target': target, 'methods': ms, 'at': at,
                                 'engine': os.path.exists(os.path.join(ENG, target.replace('/', os.sep) + '.class'))})
json.dump(rows, open(sys.argv[1], 'w', encoding='utf-8'), indent=1)
eng = [r for r in rows if r['engine']]
print('ctor injectors', len(rows), 'on engine classes', len(eng))
by = {}
for r in eng: by.setdefault((r['target'], r['kind']), []).append(r)
for (t, k), rs in sorted(by.items()): print('%-24s %-70s %3d  %s' % (k, t, len(rs), ', '.join(sorted({x['jar'].split('-')[0] for x in rs}))))

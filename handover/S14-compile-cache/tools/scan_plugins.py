r"""S14: static scan of the 140 input jars (nested jars included) for the rule the translator uses to force
a re-weave on warm starts: a Mixin config whose plugin has a preApply/postApply that is not a bare RETURN.
Also counts client-side mixins and the target classes they name (@Mixin value/targets), and interface
mixins with more than one target (the second forcing rule).
Usage: python scan_plugins.py <jar dir> [out.json]"""
import sys, zipfile, io, json, struct
from pathlib import Path

def cls(b):
    try:
        if b[:4] != b'\xca\xfe\xba\xbe': return None
        p = 8; n = struct.unpack('>H', b[p:p+2])[0]; p += 2; cp = [None]*n; i = 1
        while i < n:
            t = b[p]; p += 1
            if t == 1:
                l = struct.unpack('>H', b[p:p+2])[0]; cp[i] = ('u', b[p+2:p+2+l].decode('utf-8', 'replace')); p += 2+l
            elif t in (3, 4): cp[i] = ('i',); p += 4
            elif t in (5, 6): cp[i] = ('l',); p += 8; i += 1
            elif t == 7: cp[i] = ('c', struct.unpack('>H', b[p:p+2])[0]); p += 2
            elif t == 8: cp[i] = ('s', struct.unpack('>H', b[p:p+2])[0]); p += 2
            elif t in (9, 10, 11, 12, 17, 18): p += 4
            elif t == 15: p += 3
            elif t in (16, 19, 20): p += 2
            else: return None
            i += 1
        u = lambda k: cp[k][1] if cp[k] and cp[k][0] == 'u' else None
        acc = struct.unpack('>H', b[p:p+2])[0]; p += 2
        this = u(cp[struct.unpack('>H', b[p:p+2])[0]][1]); p += 2
        sk = struct.unpack('>H', b[p:p+2])[0]; p += 2
        sup = u(cp[sk][1]) if sk else None
        ni = struct.unpack('>H', b[p:p+2])[0]; p += 2
        ifs = []
        for _ in range(ni): ifs.append(u(cp[struct.unpack('>H', b[p:p+2])[0]][1])); p += 2
        def attrs(p):
            na = struct.unpack('>H', b[p:p+2])[0]; p += 2; out = []
            for _ in range(na):
                an = u(struct.unpack('>H', b[p:p+2])[0]); al = struct.unpack('>I', b[p+2:p+6])[0]
                out.append((an, b[p+6:p+6+al])); p += 6+al
            return p, out
        nf = struct.unpack('>H', b[p:p+2])[0]; p += 2
        for _ in range(nf): p, _a = attrs(p+6)
        nm = struct.unpack('>H', b[p:p+2])[0]; p += 2; methods = {}
        for _ in range(nm):
            name = u(struct.unpack('>H', b[p+2:p+4])[0]); p, a = attrs(p+6)
            code = None
            for an, ab in a:
                if an == 'Code':
                    cl = struct.unpack('>I', ab[4:8])[0]; code = ab[8:8+cl]
            methods.setdefault(name, []).append(code)
        p, ca = attrs(p)
        targets = []
        for an, ab in ca:
            if an not in ('RuntimeInvisibleAnnotations', 'RuntimeVisibleAnnotations'): continue
            q = [0]
            def r2():
                v = struct.unpack('>H', ab[q[0]:q[0]+2])[0]; q[0] += 2; return v
            def ev():
                tag = chr(ab[q[0]]); q[0] += 1
                if tag in 'BCDFIJSZs': return u(r2()) if tag == 's' else r2()
                if tag == 'e': r2(); r2(); return None
                if tag == 'c': return u(r2())
                if tag == '@': ann(); return None
                if tag == '[':
                    k = r2(); return [ev() for _ in range(k)]
                return None
            def ann():
                t = u(r2()); k = r2(); vals = {}
                for _ in range(k):
                    nme = u(r2()); vals[nme] = ev()
                return t, vals
            k = r2()
            for _ in range(k):
                t, vals = ann()
                if t == 'Lorg/spongepowered/asm/mixin/Mixin;':
                    for x in (vals.get('value') or []):
                        if x: targets.append(x[1:-1] if x.startswith('L') else x)
                    for x in (vals.get('targets') or []):
                        if x: targets.append(x.replace('.', '/'))
        return dict(acc=acc, name=this, sup=sup, ifs=ifs, methods=methods, targets=targets)
    except Exception:
        return None

def jars(z, name, out):
    out.append((name, z))
    for n in z.namelist():
        if n.lower().startswith('meta-inf/jars/') and n.endswith('.jar'):
            try: jars(zipfile.ZipFile(io.BytesIO(z.read(n))), name + '!' + n, out)
            except Exception: pass

d = Path(sys.argv[1]); all_jars = []
for f in sorted(d.glob('*.jar')): jars(zipfile.ZipFile(f), f.name, all_jars)
index = {}
for name, z in all_jars:
    for n in z.namelist():
        if n.endswith('.class'): index.setdefault(n[:-6], (name, z))
def getcls(c):
    e = index.get(c)
    return cls(e[1].read(c + '.class')) if e else None
def trivial(c, seen=None):
    seen = seen or set()
    if not c or c in seen or c in ('java/lang/Object', 'org/spongepowered/asm/mixin/extensibility/IMixinConfigPlugin'): return True
    seen.add(c); k = getcls(c)
    if k is None: return False  # the translator treats a missing plugin class as non-trivial
    for m in ('preApply', 'postApply'):
        for code in k['methods'].get(m, []):
            if code is not None and code != b'\xb1': return False
    return trivial(k['sup'], seen) and all(trivial(i, seen) for i in k['ifs'])

rows = []; tgt_all = set(); forced = set(); iface_multi = set()
for name, z in all_jars:
    try: fmj = json.loads(z.read('fabric.mod.json').decode('utf-8', 'replace'))
    except Exception: continue
    for m in fmj.get('mixins') or []:
        cfgname = m if isinstance(m, str) else m.get('config')
        env = 'both' if isinstance(m, str) else m.get('environment', '*')
        if env == 'server': continue
        try: cfg = json.loads(z.read(cfgname).decode('utf-8', 'replace'))
        except Exception: continue
        pkg = (cfg.get('package') or '').replace('.', '/')
        names = list(cfg.get('mixins') or []) + list(cfg.get('client') or [])
        plugin = (cfg.get('plugin') or '').strip().replace('.', '/')
        triv = trivial(plugin) if plugin else True
        tg = set()
        for mn in names:
            k = getcls(pkg + '/' + mn.replace('.', '/'))
            if not k: continue
            t = set(k['targets'])
            tg |= t
            if (k['acc'] & 0x200) and len(t) > 1: iface_multi |= t
        tgt_all |= tg
        if not triv: forced |= tg
        rows.append(dict(jar=name, config=cfgname, plugin=plugin or None, plugin_callbacks_trivial=triv,
                         client_mixins=len(names), targets=len(tg)))
res = dict(jars=len(all_jars), configs=len(rows), plugin_configs=sum(1 for r in rows if r['plugin']),
           nontrivial_plugin_configs=[r['config'] for r in rows if not r['plugin_callbacks_trivial']],
           client_targets_named=len(tgt_all), targets_forced_by_plugin_callbacks=len(forced),
           targets_of_multi_target_interface_mixins=len(iface_multi - forced), rows=rows)
s = json.dumps(res, indent=1)
if len(sys.argv) > 2: Path(sys.argv[2]).write_text(s, encoding='utf-8')
print(json.dumps({k: v for k, v in res.items() if k != 'rows'}, indent=1))

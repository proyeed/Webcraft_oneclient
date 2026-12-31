"""FB5: full mixin index of the mod zip (all configs, all mixins, all targets) in FB1's index.json format, plus the list
of handlers that read locals: MixinExtras @Local params (any retention) or @Inject(locals=CAPTURE_*).
Writes work/index-all.json and work/locals-handlers.json. Targets limited to classes Webcraft ports (port/ in engine-classes)."""
import json, os, sys, zipfile, struct
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import cls
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W1 = os.path.join(D, '..', 'FB1-mojang-fallbacks', 'work')
from prep_all_lenient import lenient
configs = json.load(open(os.path.join(W1, 'configs.json')))
np = zipfile.ZipFile(os.path.join(W1, 'modcp-noplugin.zip'))
names = set(np.namelist())
ez = zipfile.ZipFile(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\build\mod-engine\engine-classes.zip')
ported = {n[5:-6] for n in ez.namelist() if n.startswith('port/') and n.endswith('.class')}

def param_anns(b):
    """method name+desc -> list of parameter annotation descriptors (visible + invisible), via a small reader."""
    out = {}
    p = 10; n = struct.unpack('>H', b[8:10])[0]; cp = [None] * n; i = 1
    while i < n:
        t = b[p]
        if t == 1:
            ln = struct.unpack('>H', b[p + 1:p + 3])[0]; cp[i] = b[p + 3:p + 3 + ln].decode('utf-8', 'replace'); p += 3 + ln
        elif t in (3, 4): p += 5
        elif t in (5, 6): p += 9; i += 1
        elif t in (7, 8, 16, 19, 20): p += 3
        elif t in (9, 10, 11, 12, 17, 18): p += 5
        elif t == 15: p += 4
        i += 1
    def u2():
        nonlocal p; v = struct.unpack('>H', b[p:p + 2])[0]; p += 2; return v
    def u4():
        nonlocal p; v = struct.unpack('>I', b[p:p + 4])[0]; p += 4; return v
    def skip_elem():
        nonlocal p
        tag = chr(b[p]); p += 1
        if tag in 'BCDFIJSZsc': p += 2
        elif tag == 'e': p += 4
        elif tag == '@': skip_ann()
        elif tag == '[':
            for _ in range(u2()): skip_elem()
    def skip_ann():
        t = cp[u2()]
        for _ in range(u2()): u2(); skip_elem()
        return t
    p += 6; ni = u2(); p += 2 * ni
    for _ in range(u2()):
        p += 6
        for _ in range(u2()): u2(); ln = u4(); p += ln
    for _ in range(u2()):
        p += 2; mn = cp[u2()]; md = cp[u2()]; anns = []
        for _ in range(u2()):
            an = cp[u2()]; ln = u4(); end = p + ln
            if an in ('RuntimeInvisibleParameterAnnotations', 'RuntimeVisibleParameterAnnotations'):
                np_ = b[p]; p += 1
                for _ in range(np_):
                    for _ in range(u2()): anns.append(skip_ann())
            p = end
        out[mn + md] = anns
    return out

index, local_handlers = [], []
for c, info in configs.items():
    if c not in names: continue
    try: cfg = lenient(np.read(c).decode('utf-8-sig', 'replace'))
    except Exception: continue
    pk = (cfg.get('package') or '').replace('.', '/')
    for side in ('mixins', 'client', 'server'):
        for mx in cfg.get(side) or []:
            path = pk + '/' + mx.replace('.', '/') + '.class'
            if path not in names: continue
            b = np.read(path)
            try: this, ca, methods = cls.parse(b)
            except Exception: continue
            tg = cls.mixin_targets(ca)
            if not tg: continue
            pa = param_anns(b)
            hs = []
            for mn, md, anns in methods:
                for a in anns:
                    s = cls.selectors(a)
                    if not s: continue
                    raw = repr(a)
                    uses_local = any('mixinextras/sugar/Local;' in x for x in pa.get(mn + md, [])) or 'CAPTURE_' in raw
                    h = {'handler': mn + md, 'ann': a[0], 'method': s, 'raw': raw[:1500], 'locals': uses_local}
                    hs.append(h)
                    for t in tg:
                        if uses_local and t in ported:
                            local_handlers.append({'target': t, 'config': c, 'mod': info['mod'], 'mixin': mx, 'handler': mn + md, 'ann': a[0].split('/')[-1].rstrip(';'), 'method': s,
                                                   'capture': 'CAPTURE_' in raw})
            index.append({'config': c, 'mod': info['mod'], 'side': side, 'mixin': mx, 'class': this, 'targets': tg, 'handlers': hs})
json.dump(index, open(os.path.join(D, 'work', 'index-all.json'), 'w'), indent=0)
json.dump(local_handlers, open(os.path.join(D, 'work', 'locals-handlers.json'), 'w'), indent=1)
tc = sorted({h['target'] for h in local_handlers})
print(len(index), 'mixins;', len(local_handlers), 'local-reading handlers into', len(tc), 'ported classes')
for t in tc: print(t, sum(1 for h in local_handlers if h['target'] == t))

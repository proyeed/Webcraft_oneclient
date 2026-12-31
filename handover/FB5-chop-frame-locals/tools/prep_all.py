"""FB1: one zip with every mod file (140 input jars + Webcraft's Fabric API, nested jars flattened, Webcraft's
Fabric API first), b93 port entries applied like INJ1's prep.py; plus configs.json (config -> mod id, side lists)
and index.json (every mixin into the 13 fallback classes, with its handlers' method selectors).
usage: prep_all.py OUTDIR"""
import zipfile, io, os, sys, base64, json, re
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
sys.path.insert(0, os.path.dirname(__file__))
from reapply import load_ports
import cls
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
M = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
OUT = sys.argv[1]
dirs = [os.path.join(H, 'MIX2-polydium-oneconfig', 'ports')]
dirs += sorted(os.path.join(H, 'B93-3', 'ports', d) for d in os.listdir(os.path.join(H, 'B93-3', 'ports')))
dirs += sorted(os.path.join(H, 'B90-beta90', 'p1', 'ports', d) for d in os.listdir(os.path.join(H, 'B90-beta90', 'p1', 'ports')))
dirs += [os.path.join(H, 'P1-pruned-injectors', 'ports'), os.path.join(H, 'NET1-polyplus-connection', 'ports'), os.path.join(H, 'P90-4-b90-start', 'ports', 'P90-4')]
ports = {base64.b64decode(e['original']): (base64.b64decode(e['ported']), e['name']) for e in reversed(load_ports(dirs))}
SKIP = re.compile(r'^(sodium|iris|sodium-extra|sodiumextra|sodium-shadowy)', re.I)
TARGETS = set(l.strip() for l in open(os.path.join(os.path.dirname(__file__), 'targets.txt')) if l.strip())
out = {}; applied = 0; configs = {}
def lenient(t):
    try: return json.loads(t, strict=False)
    except Exception: pass
    t = re.sub(r'("(?:[^"\\]|\\.)*")|/\*.*?\*/|//[^\n]*', lambda m: m.group(1) or '', t, flags=re.S); t = re.sub(r',\s*([}\]])', r'\1', t)
    return json.loads(t, strict=False)
def walk(z, src):
    global applied
    names = z.namelist()
    if 'fabric.mod.json' in names:
        try:
            j = lenient(z.read('fabric.mod.json').decode('utf-8-sig', 'replace'))
            for m in j.get('mixins', []):
                c = m if isinstance(m, str) else m.get('config')
                env = 'both' if isinstance(m, str) else m.get('environment', 'both')
                configs.setdefault(c, {'mod': j.get('id'), 'env': env, 'src': src})
        except Exception as e:
            print('fmj?', src, e)
    for n in names:
        if n.endswith('.jar'): walk(zipfile.ZipFile(io.BytesIO(z.read(n))), src + '!' + os.path.basename(n)); continue
        if n in out or n.endswith('/'): continue
        b = z.read(n)
        if b in ports: applied += 1; b = ports[b][0]
        out[n] = b
walk(zipfile.ZipFile(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\site\engine\fabric-api.jar'), 'webcraft-fabric-api')
for j in sorted(os.listdir(M)):
    if j.endswith('.jar') and not SKIP.match(j): walk(zipfile.ZipFile(os.path.join(M, j)), j)
index = []
for c, info in configs.items():
    if c not in out: print('missing config', c); continue
    try: cfg = lenient(out[c].decode('utf-8-sig', 'replace'))
    except Exception as e: print('cfg?', c, e); continue
    info['plugin'] = cfg.get('plugin'); info['package'] = cfg.get('package')
    pk = (cfg.get('package') or '').replace('.', '/')
    for side in ('mixins', 'client', 'server'):
        for mx in cfg.get(side) or []:
            path = pk + '/' + mx.replace('.', '/') + '.class'
            if path not in out: continue
            try: this, ca, methods = cls.parse(out[path])
            except Exception as e: print('parse?', path, e); continue
            tg = [t for t in cls.mixin_targets(ca) if t in TARGETS]
            if not tg: continue
            hs = []
            for mn, md, anns in methods:
                for a in anns:
                    s = cls.selectors(a)
                    if s: hs.append({'handler': mn + md, 'ann': a[0], 'method': s, 'raw': repr(a)[:1500]})
            index.append({'config': c, 'mod': info['mod'], 'side': side, 'mixin': mx, 'class': this, 'targets': tg, 'handlers': hs})
os.makedirs(OUT, exist_ok=True)
with zipfile.ZipFile(os.path.join(OUT, 'modcp-all.zip'), 'w') as z:
    for n, b in out.items(): z.writestr(n, b)
json.dump(configs, open(os.path.join(OUT, 'configs.json'), 'w'), indent=1)
json.dump(index, open(os.path.join(OUT, 'index.json'), 'w'), indent=1)
print(len(out), 'files,', applied, 'ports applied,', len(configs), 'configs,', len(index), 'mixins into the targets')
for e in index: print(e['targets'][0].split('/')[-1], e['mod'], e['config'], e['mixin'], [h['handler'].split('(')[0] + ':' + ','.join(h['method']) for h in e['handlers']])

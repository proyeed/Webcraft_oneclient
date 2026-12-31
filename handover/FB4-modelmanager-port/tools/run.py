"""FB1: run the harness (Webcraft's own WebMixin, FB1 logging copy) for each fallback class with every mixin
config that targets it, on the side(s) the browser printed the line on. Writes work/h/<Class>-<side>.txt
and the in/out/base classes. usage: run.py [ClassSimpleName ...]"""
import json, os, subprocess, sys, zipfile, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(D, 'work'); HD = os.path.join(W, 'h'); os.makedirs(HD, exist_ok=True)
T = os.path.join(D, 'tools')
idx = json.load(open(os.path.join(W, 'index.json')))
configs = json.load(open(os.path.join(W, 'configs.json')))
NP = os.path.join(W, 'modcp-noplugin.zip')
if not os.path.exists(NP):
    src = zipfile.ZipFile(os.path.join(W, 'modcp-all.zip'))
    with zipfile.ZipFile(NP, 'w') as z:
        for n in src.namelist():
            b = src.read(n)
            if n in configs:
                import prep_all_lenient as L
                j = L.lenient(b.decode('utf-8-sig', 'replace')); j.pop('plugin', None); b = json.dumps(j).encode()
            z.writestr(n, b)
LIB = r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries'
CP = ';'.join([os.path.join(T, 'cls'), os.path.join(D, '..', 'INJ1-fabric-architectury', 'tools', 'mixin-classes-mf.jar'),
               LIB + r'\org\apache\logging\log4j\log4j-api\2.25.2\log4j-api-2.25.2.jar',
               LIB + r'\org\slf4j\slf4j-api\2.0.17\slf4j-api-2.0.17.jar',
               LIB + r'\net\fabricmc\fabric-loader\0.19.5\fabric-loader-0.19.5.jar'])
SIDES = {'ClientLevel': ['client'], 'ParticleGroup': ['client'], 'SectionCompiler': ['client'],
         'EntityRenderDispatcher': ['client'], 'ModelManager': ['client']}
targets = [l.strip() for l in open(os.path.join(T, 'targets.txt')) if l.strip()]
want = sys.argv[1:]
for t in targets:
    simple = t.split('/')[-1]
    if want and simple not in want: continue
    for side in SIDES.get(simple, ['client', 'server']):
        cfgs = {}
        for e in idx:
            if t in e['targets']:
                env = configs[e['config']]['env']
                if env in ('both', '*', side) or (env == 'client' and side == 'client'):
                    if side == 'server' and e['side'] == 'client': continue
                    cfgs[e['config']] = e['mod']
        # overlay: each config trimmed to the mixins into this class (as INJ2 did), so an unrelated mixin whose
        # 26.2 target is gone in 26.3 cannot fail prepare and drop the rest of its config in the harness.
        ov = os.path.join(HD, simple + '-' + side + '.overlay'); os.makedirs(ov, exist_ok=True)
        npz = zipfile.ZipFile(NP)
        for c in cfgs:
            j = json.loads(npz.read(c))
            keep = {e['mixin'] for e in idx if e['config'] == c and t in e['targets']}
            for k in ('mixins', 'client', 'server'):
                if k in j: j[k] = [m for m in j[k] if m in keep]
            open(os.path.join(ov, c), 'w').write(json.dumps(j, indent=1))
        cf = os.path.join(HD, simple + '-' + side + '.cfg')
        open(cf, 'w').write('\n'.join('%s=%s' % kv for kv in cfgs.items()) + '\n')
        outp = os.path.join(HD, simple + '-' + side)
        r = subprocess.run(['java', '-Dfb1.overlay=' + ov, '-Dfb1.changed=' + os.path.join(W, 'changed.txt'), '-cp', CP, 'Harness', side, t.replace('/', '.'), NP, outp, cf],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        open(outp + '.txt', 'w', encoding='utf-8').write(r.stdout + '\n--- stderr ---\n' + r.stderr)
        lines = [l for l in r.stdout.splitlines() if l.startswith(('[FB1', '    [FB1', '[result]', '[FAILED]', '[log 1]', '[log 2]'))]
        print('==', simple, side, 'configs', len(cfgs), 'exit', r.returncode)
        for l in lines: print('  ', l[:400])
        if r.returncode: print(r.stderr[-1500:])

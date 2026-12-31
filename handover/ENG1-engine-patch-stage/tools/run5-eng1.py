"""FB5 runner: FB1/FB2 harness for any class, configs from work/index-all.json (every mixin into the class, trimmed
configs, plugins removed). usage: run5.py <tag> <internal/class/Name> ...   env: FB5_PROPS (java -D...), FB5_ENGINE
("zip/entry=path;..." engine overlays), FB5_MODS (mod overlays). Writes work/h5/<tag>/<Simple>-<side>.txt/-out.class."""
import json, os, subprocess, sys, zipfile
from concurrent.futures import ThreadPoolExecutor
D = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FB5-chop-frame-locals'   # ENG1 copy: FB5's inputs and tools, read only
W1 = os.path.join(D, '..', 'FB1-mojang-fallbacks', 'work')
T = os.path.join(D, 'tools')
idx = json.load(open(os.path.join(D, 'work', 'index-all.json')))
configs = json.load(open(os.path.join(W1, 'configs.json')))
NP = os.path.join(W1, 'modcp-noplugin.zip')
LIB = r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries'
CP = ';'.join([x for x in os.environ.get('FB5_CPFIRST', '').split(';') if x] + [os.path.join(T, 'cls'), os.path.join(D, '..', 'INJ1-fabric-architectury', 'tools', 'mixin-classes-mf.jar'),
               LIB + r'\org\apache\logging\log4j\log4j-api\2.25.2\log4j-api-2.25.2.jar',
               LIB + r'\org\slf4j\slf4j-api\2.0.17\slf4j-api-2.0.17.jar',
               LIB + r'\net\fabricmc\fabric-loader\0.19.5\fabric-loader-0.19.5.jar'])
tag = sys.argv[1]; classes = sys.argv[2:]
props = [x for x in os.environ.get('FB5_PROPS', '').split() if x] + ['-Dfb2.engine=' + os.environ.get('FB5_ENGINE', ''), '-Dfb2.mods=' + os.environ.get('FB5_MODS', '')]
HD = os.path.join(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG1-engine-patch-stage', 'work', 'h5', tag)   # ENG1: output in ENG1; os.makedirs(HD, exist_ok=True)
npz = zipfile.ZipFile(NP)
jobs = []
for t in classes:
    simple = t.replace('/', '.')
    sides = ['client'] if t.startswith(('net/minecraft/client/', 'com/mojang/blaze3d', 'com/mojang/renderpearl')) else ['client', 'server']
    for side in sides:
        cfgs = {}
        for e in idx:
            if t in e['targets'] and e['config'] in configs:
                env = configs[e['config']]['env']
                if env in ('both', '*', side) or (env == 'client' and side == 'client'):
                    if side == 'server' and e['side'] == 'client': continue
                    cfgs[e['config']] = e['mod']
        if not cfgs: continue
        ov = os.path.join(HD, simple + '-' + side + '.overlay'); os.makedirs(ov, exist_ok=True)
        for c in cfgs:
            j = json.loads(npz.read(c)) if False else None
            from prep_all_lenient import lenient
            j = lenient(npz.read(c).decode('utf-8-sig', 'replace')); j.pop('plugin', None)
            keep = {e['mixin'] for e in idx if e['config'] == c and t in e['targets']}
            for k in ('mixins', 'client', 'server'):
                if k in j: j[k] = [m for m in j[k] if m in keep]
            open(os.path.join(ov, c), 'w').write(json.dumps(j, indent=1))
        cf = os.path.join(HD, simple + '-' + side + '.cfg')
        open(cf, 'w').write('\n'.join('%s=%s' % kv for kv in cfgs.items()) + '\n')
        jobs.append((t, simple, side, ov, cf))
sys.path.insert(0, T)
def run(job):
    t, simple, side, ov, cf = job
    outp = os.path.join(HD, simple + '-' + side)
    r = subprocess.run(['java', '-Xmx3g', '-Dfb1.overlay=' + ov, '-Dfb1.changed=' + os.path.join(W1, 'changed.txt')] + props +
                       ['-cp', CP, 'Harness', side, t.replace('/', '.'), NP, outp, cf], capture_output=True, text=True, encoding='utf-8', errors='replace')
    open(outp + '.txt', 'w', encoding='utf-8').write(r.stdout + '\n--- stderr ---\n' + r.stderr)
    res = [l for l in r.stdout.splitlines() if l.startswith('[result]')]
    return '%s %s %s exit %d %s' % (tag, simple, side, r.returncode, (res[0][:300] if res else r.stderr[-300:].replace('\n', ' ')))
with ThreadPoolExecutor(int(os.environ.get('FB5_PAR', '4'))) as ex:
    for line in ex.map(run, jobs): print(line, flush=True)
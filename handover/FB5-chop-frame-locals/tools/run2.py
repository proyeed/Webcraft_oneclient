"""FB2: FB1's run.py with FB2 class overlays. Runs Webcraft's own WebMixin (FB1 logging copy) on one class with every
mixin config that targets it (trimmed to the mixins into that class, plugins removed), reading FB1's mod zip/index.
usage: run2.py <tag> <Class> [<Class> ...]
tags: base (no overlay), fb2 (all FB2 classes), lithium-broken, living-broken (fb2 with one class swapped for a broken one)
Writes work/h/<tag>/<Class>-<side>.txt and -in/-out/-base.class."""
import json, os, subprocess, sys, zipfile
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FB1 = os.path.join(D, '..', 'FB1-mojang-fallbacks')
W1 = os.path.join(FB1, 'work')
T = os.path.join(D, 'tools'); O = os.path.join(D, 'work', 'out')
idx = json.load(open(os.path.join(W1, 'index.json')))
configs = json.load(open(os.path.join(W1, 'configs.json')))
NP = os.path.join(W1, 'modcp-noplugin.zip')
LIB = r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries'
CP = ';'.join([x for x in os.environ.get('FB2_CP_FIRST', '').split(';') if x] + [os.path.join(T, 'cls'), os.path.join(D, '..', 'INJ1-fabric-architectury', 'tools', 'mixin-classes-mf.jar'),
               LIB + r'\org\apache\logging\log4j\log4j-api\2.25.2\log4j-api-2.25.2.jar',
               LIB + r'\org\slf4j\slf4j-api\2.0.17\slf4j-api-2.0.17.jar',
               LIB + r'\net\fabricmc\fabric-loader\0.19.5\fabric-loader-0.19.5.jar'])
ENG = {'LivingEntity': ('port/net/minecraft/world/entity/LivingEntity.class', 'LivingEntity-port-javac.class'),
       'ChunkMap': ('port/net/minecraft/server/level/ChunkMap.class', 'ChunkMap-port-javac.class'),
       'ServerLevel': ('port/net/minecraft/server/level/ServerLevel.class', 'ServerLevel-port-javac.class')}
MOD = {'lithium': ('net/caffeinemc/mods/lithium/mixin/world/explosions/block_raycast/skip_air/no_air_counting/ServerLevelMixin.class', 'lithium-ServerLevelMixin-fb2.class'),
       'debugify': ('dev/isxander/debugify/mixins/basic/mc224729/ChunkMapMixin.class', 'debugify-ChunkMapMixin-fb2.class'),
       'zfastnoise': ('org/codeberg/zenxarch/fastnoise/mixin/perf/noise/NoiseChunkGeneratorMixin.class', 'zfastnoise-NoiseChunkGeneratorMixin-fb2.class')}
tag = sys.argv[1]; want = sys.argv[2:]
eng, mod = dict(ENG), dict(MOD)
if tag == 'lithium-broken': mod['lithium'] = (MOD['lithium'][0], 'lithium-ServerLevelMixin-broken.class')
if tag == 'living-broken': eng['LivingEntity'] = (ENG['LivingEntity'][0], 'LivingEntity-port-broken.class')
if tag == 'lithium-ord1': mod['lithium'] = (MOD['lithium'][0], 'lithium-ServerLevelMixin-ord1.class')
if tag == 'sl-fullframes': eng['ServerLevel'] = (ENG['ServerLevel'][0], 'ServerLevel-port-fullframes.class')
if tag == 'sl-fullframes-return': eng['ServerLevel'] = (ENG['ServerLevel'][0], 'ServerLevel-port-fullframes.class'); mod['lithium'] = (MOD['lithium'][0], '../mx/lithium-ServerLevelMixin-in.class')
if tag == 'expand-tail': eng.pop('ServerLevel')
if tag == 'expand-return': eng.pop('ServerLevel'); mod['lithium'] = (MOD['lithium'][0], '../mx/lithium-ServerLevelMixin-in.class')
if tag == 'javac-return': mod['lithium'] = (MOD['lithium'][0], '../mx/lithium-ServerLevelMixin-in.class')
if tag == 'base': eng, mod = {}, {}
props = [x for x in os.environ.get('FB2_JAVA_PROPS', '').split() if x] + ['-Dfb2.engine=' + ';'.join('%s=%s' % (k, os.path.join(O, f)) for k, f in eng.values()),
         '-Dfb2.mods=' + ';'.join('%s=%s' % (k, os.path.join(O, f)) for k, f in mod.values())]
HD = os.path.join(D, 'work', 'h', tag); os.makedirs(HD, exist_ok=True)
npz = zipfile.ZipFile(NP)
for t in [l.strip() for l in open(os.path.join(FB1, 'tools', 'targets.txt')) if l.strip()]:
    simple = t.split('/')[-1]
    if simple not in want: continue
    for side in ['client', 'server']:
        cfgs = {}
        for e in idx:
            if t in e['targets']:
                env = configs[e['config']]['env']
                if env in ('both', '*', side) or (env == 'client' and side == 'client'):
                    if side == 'server' and e['side'] == 'client': continue
                    cfgs[e['config']] = e['mod']
        ov = os.path.join(HD, simple + '-' + side + '.overlay'); os.makedirs(ov, exist_ok=True)
        for c in cfgs:
            j = json.loads(npz.read(c))
            keep = {e['mixin'] for e in idx if e['config'] == c and t in e['targets']}
            for k in ('mixins', 'client', 'server'):
                if k in j: j[k] = [m for m in j[k] if m in keep]
            open(os.path.join(ov, c), 'w').write(json.dumps(j, indent=1))
        cf = os.path.join(HD, simple + '-' + side + '.cfg')
        open(cf, 'w').write('\n'.join('%s=%s' % kv for kv in cfgs.items()) + '\n')
        outp = os.path.join(HD, simple + '-' + side)
        r = subprocess.run(['java', '-Dfb1.overlay=' + ov, '-Dfb1.changed=' + os.path.join(W1, 'changed.txt')] + props +
                           ['-cp', CP, 'Harness', side, t.replace('/', '.'), NP, outp, cf],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        open(outp + '.txt', 'w', encoding='utf-8').write(r.stdout + '\n--- stderr ---\n' + r.stderr)
        lines = [l for l in r.stdout.splitlines() if l.startswith(('[FB1', '    [FB1', '[FB2', '[result]', '[FAILED]', '[log 1]', '[log 2]'))]
        print('==', tag, simple, side, 'configs', len(cfgs), 'exit', r.returncode)
        for l in lines: print('  ', l[:400])
        if r.returncode: print(r.stderr[-1500:])



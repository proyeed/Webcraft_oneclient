"""FB3: run FB1's harness (Webcraft's own WebMixin, FB1 logging copy) on the four classes with FB3's ports.
usage: run_fb3.py <scenario> [Class ...]
scenarios: base (FB1's mod zip, no FB3 change), fb3 (all FB3 mod ports + engine override), broken-sc, broken-pg,
           fb3-noengine (FB3 mod ports, unchanged engine port class), fb3-official (FB3 mod ports on Mojang's bodies)
Writes work/h-<scenario>/<Class>-client.txt, -in/-out/-base.class and prints the [FB1 ...]/[result] lines."""
import json, os, subprocess, sys, zipfile
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(D, '..', 'FB1-mojang-fallbacks')
FW = os.path.join(F, 'work'); T = os.path.join(D, 'tools'); C = os.path.join(D, 'classes')
idx = json.load(open(os.path.join(FW, 'index.json'))); configs = json.load(open(os.path.join(FW, 'configs.json')))
NP = os.path.join(FW, 'modcp-noplugin.zip')
LIB = r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries'
CP = ';'.join([os.path.join(T, 'cls'), os.path.join(D, '..', 'INJ1-fabric-architectury', 'tools', 'mixin-classes-mf.jar'),
               LIB + r'\org\apache\logging\log4j\log4j-api\2.25.2\log4j-api-2.25.2.jar',
               LIB + r'\org\slf4j\slf4j-api\2.0.17\slf4j-api-2.0.17.jar',
               LIB + r'\net\fabricmc\fabric-loader\0.19.5\fabric-loader-0.19.5.jar'])
PATHS = {
 'fabric-rendering-EntityRenderDispatcherMixin': 'net/fabricmc/fabric/mixin/client/rendering/EntityRenderDispatcherMixin.class',
 'modernfix-EntityRenderDispatcherMixin': 'org/embeddedt/modernfix/common/mixin/perf/dynamic_entity_renderers/EntityRenderDispatcherMixin.class',
 'fabric-renderer-SectionCompilerMixin': 'net/fabricmc/fabric/mixin/client/renderer/block/render/SectionCompilerMixin.class',
 'modernfix-RebuildTaskMixin': 'org/embeddedt/modernfix/common/mixin/perf/chunk_meshing/RebuildTaskMixin.class',
 'particle_core-ParticleGroupCountMixin': 'me/fzzyhmstrs/particle_core/mixins/ParticleGroupCountMixin.class',
 'polydium-MixinAnimateTickFluid': 'org/polyfrost/polydium/mixin/client/perf/MixinAnimateTickFluid.class',
}
FB3 = {k: k + '-port' for k in PATHS}
SCEN = {'base': ({}, False), 'fb3': (FB3, True), 'fb3-noengine': (FB3, False), 'fb3-official': (FB3, False),
        'broken-sc': (dict(FB3, **{'fabric-renderer-SectionCompilerMixin': 'BROKEN-fabric-renderer-SectionCompilerMixin'}), True),
        'broken-pg': (dict(FB3, **{'particle_core-ParticleGroupCountMixin': 'BROKEN-particle_core-ParticleGroupCountMixin'}), True)}
TARGETS = ['net/minecraft/client/renderer/entity/EntityRenderDispatcher', 'net/minecraft/client/renderer/chunk/SectionCompiler',
           'net/minecraft/client/particle/ParticleGroup', 'net/minecraft/client/multiplayer/ClientLevel']
scen = sys.argv[1]; want = sys.argv[2:]
repl, engine = SCEN[scen]
HD = os.path.join(D, 'work', 'h-' + scen); os.makedirs(HD, exist_ok=True)
mods = NP
if repl:
    ovz = os.path.join(HD, 'fb3-overlay.zip')
    with zipfile.ZipFile(ovz, 'w') as z:
        for k, f in repl.items(): z.writestr(PATHS[k], open(os.path.join(C, f + '.class'), 'rb').read())
    mods = ovz + ';' + NP
npz = zipfile.ZipFile(NP)
for t in TARGETS:
    simple = t.split('/')[-1]
    if want and simple not in want: continue
    side = 'client'
    cfgs = {}
    for e in idx:
        if t in e['targets']:
            env = configs[e['config']]['env']
            if env in ('both', '*', side) or env == 'client': cfgs[e['config']] = e['mod']
    ov = os.path.join(HD, simple + '.overlay'); os.makedirs(ov, exist_ok=True)
    for c in cfgs:  # each config trimmed to its mixins into this class, as FB1 did
        j = json.loads(npz.read(c))
        keep = {e['mixin'] for e in idx if e['config'] == c and t in e['targets']}
        for k in ('mixins', 'client', 'server'):
            if k in j: j[k] = [m for m in j[k] if m in keep]
        open(os.path.join(ov, c), 'w').write(json.dumps(j, indent=1))
    cf = os.path.join(HD, simple + '.cfg')
    open(cf, 'w').write('\n'.join('%s=%s' % kv for kv in cfgs.items()) + '\n')
    outp = os.path.join(HD, simple + '-' + side)
    props = ['-Dfb1.overlay=' + ov, '-Dfb1.changed=' + os.path.join(FW, 'changed.txt')]
    if engine: props.append('-Dfb3.engine=' + os.path.join(D, 'engine'))
    if scen == 'fb3-official': props.append('-Dinj1.official=true')  # Mojang's bodies only (as INJ1's -Dinj1.official)
    r = subprocess.run(['java'] + props + ['-cp', CP, 'Harness', side, t.replace('/', '.'), mods, outp, cf],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    open(outp + '.txt', 'w', encoding='utf-8').write(r.stdout + '\n--- stderr ---\n' + r.stderr)
    print('==', scen, simple, side, 'configs', len(cfgs), 'exit', r.returncode)
    for l in r.stdout.splitlines():
        if l.lstrip().startswith(('[FB1', '[FB3', '[result]', '[FAILED]', '[log 1]', '[log 2]')) or 'fit Mojang' in l: print('  ', l[:600])
    if r.returncode: print(r.stderr[-2500:])

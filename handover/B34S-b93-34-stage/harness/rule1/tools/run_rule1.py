# B34S copy of RULE1 tools\run_rule1.py: only H/T/C changed (C = env B34_CLASSES, made by ..\mkclasses.py from the b93-34s page).
"""RULE1: run FB3's harness copy (Webcraft's own WebMixin, FB1 logging copy; tools\\cls) on one target class.
usage: run_rule1.py <scenario>
Scenarios (mod class overlay goes first, so it wins over FB1's modcp-noplugin.zip, which already holds the b93 ports):
  pc        Mojang bytes only (-Dinj1.official=true), polytone + particle_core exactly as in the jars = JJ's PC
  rule1     Webcraft port body, polytone from the jar (RULE1 override = jar bytes), particle_core RULE1 port (1024/256/16384)
  b33s      Webcraft port body, polytone B4 port (09-U1-20-B4, what b93-33s ships), particle_core FB3 port (1024/16384)
  mut-b4    rule1 but polytone = B4's port (override missing)          -> check_rule1.py must FAIL
  mut-no256 / mut-257 / mut-only256  rule1 but particle_core mutant   -> check_rule1.py must FAIL
  ptd-lith  PalettedContainer, port body, Lithium chunk.no_locking + FerriteCore threaddetec configs (FB2:49 audit)
  ptd-pc    PalettedContainer, Mojang bytes, same configs
Writes work/h-<scenario>/<Class>-client.txt and -in/-out.class; prints [FB1 ...]/[result]/[log] lines."""
import json, os, subprocess, sys, zipfile
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'; FW = os.path.join(H, 'FB1-mojang-fallbacks', 'work'); T = os.path.join(H, 'RULE1-particles-polytone', 'tools'); C = os.environ['B34_CLASSES']  # B34S: harness classes from RULE1 (read-only), class set from the combined page
NP = os.path.join(FW, 'modcp-noplugin.zip')
LIB = r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries'
CP = ';'.join([os.path.join(T, 'cls'), os.path.join(H, 'INJ1-fabric-architectury', 'tools', 'mixin-classes-mf.jar'),
               LIB + r'\org\apache\logging\log4j\log4j-api\2.25.2\log4j-api-2.25.2.jar',
               LIB + r'\org\slf4j\slf4j-api\2.0.17\slf4j-api-2.0.17.jar',
               LIB + r'\net\fabricmc\fabric-loader\0.19.5\fabric-loader-0.19.5.jar'])
PT = 'net/mehvahdjukaar/polytone/mixins/ParticleGroupMixin.class'
PC_ = 'me/fzzyhmstrs/particle_core/mixins/ParticleGroupCountMixin.class'
PG = 'net/minecraft/client/particle/ParticleGroup'
PTD = 'net/minecraft/world/level/chunk/PalettedContainer'
SCEN = {
 'pc':          (PG, {PT: 'polytone-ParticleGroupMixin-original', PC_: 'particle_core-ParticleGroupCountMixin-original'}, True),
 'rule1':       (PG, {PT: 'polytone-ParticleGroupMixin-original', PC_: 'particle_core-ParticleGroupCountMixin-rule1'}, False),
 'b33s':        (PG, {PT: 'polytone-ParticleGroupMixin-b93port', PC_: 'particle_core-ParticleGroupCountMixin-fb3port'}, False),
 'mut-b4':      (PG, {PT: 'polytone-ParticleGroupMixin-b93port', PC_: 'particle_core-ParticleGroupCountMixin-rule1'}, False),
 'mut-no256':   (PG, {PT: 'polytone-ParticleGroupMixin-original', PC_: 'MUT-mut-no256-particle_core-ParticleGroupCountMixin'}, False),
 'mut-257':     (PG, {PT: 'polytone-ParticleGroupMixin-original', PC_: 'MUT-mut-257-particle_core-ParticleGroupCountMixin'}, False),
 'mut-only256': (PG, {PT: 'polytone-ParticleGroupMixin-original', PC_: 'MUT-mut-only256-particle_core-ParticleGroupCountMixin'}, False),
 'ptd-lith':    (PTD, {}, False),
 'ptd-pc':      (PTD, {}, True),
}
scen = sys.argv[1]; target, repl, official = SCEN[scen]
HD = os.path.join(D, 'work', 'h-' + scen); os.makedirs(HD, exist_ok=True)
mods = NP
if repl:
    ovz = os.path.join(HD, 'rule1-overlay.zip')
    with zipfile.ZipFile(ovz, 'w') as z:
        for path, f in repl.items(): z.writestr(path, open(os.path.join(C, f + '.class'), 'rb').read())
    mods = ovz + ';' + NP
npz = zipfile.ZipFile(NP)
if target == PG:
    idx = json.load(open(os.path.join(FW, 'index.json')))
    keepmap = {}
    for e in idx:
        if target in e['targets']: keepmap.setdefault(e['config'], set()).add(e['mixin'])
else:  # FB1's index has no PalettedContainer entries: the two mod configs whose mixins target it on a PC
    keepmap = {'lithium.mixins.json': {'chunk.no_locking.PalettedContainerMixin'}, 'ferritecore.threaddetec.mixin.json': {'PalettedContainerMixin'}}
configs = json.load(open(os.path.join(FW, 'configs.json')))
ov = os.path.join(HD, 'overlay'); os.makedirs(ov, exist_ok=True)
for c, keep in keepmap.items():  # each config trimmed to its mixins into this class, as FB1/FB3 did
    j = json.loads(npz.read(c))
    for k in ('mixins', 'client', 'server'):
        if k in j: j[k] = [m for m in j[k] if m in keep]
    open(os.path.join(ov, c), 'w').write(json.dumps(j, indent=1))
cf = os.path.join(HD, 'cfg.txt')
open(cf, 'w').write('\n'.join('%s=%s' % (c, configs[c]['mod']) for c in keepmap) + '\n')
simple = target.split('/')[-1]; outp = os.path.join(HD, simple + '-client')
props = ['-Dfb1.overlay=' + ov, '-Dfb1.changed=' + os.path.join(FW, 'changed.txt'), '-Dinj1.all=true']
if official: props.append('-Dinj1.official=true')
r = subprocess.run(['java'] + props + ['-cp', CP, 'Harness', 'client', target.replace('/', '.'), mods, outp, cf],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
open(outp + '.txt', 'w', encoding='utf-8').write(r.stdout + '\n--- stderr ---\n' + r.stderr)
print('==', scen, simple, 'configs', sorted(keepmap), 'exit', r.returncode)
for l in r.stdout.splitlines():
    s = l.lstrip()
    if s.startswith(('[FB1', '[result]', '[FAILED]')) or ('polytone' in l or 'particle_core' in l or 'no_locking' in l or 'threaddetec' in l) and s.startswith('[log'):
        print('  ', l[:500])
if r.returncode: print(r.stderr[-2500:])

# SPL1 copy of CMP2\tools\verdicts.py: imports CMP2 walker.py, reads CMP2 inputs, writes the verdict JSON to SPL1\harness\cmp2 instead of CMP2\logs.
"""CMP2: walker verdict for every mixin of the forced plugin configs, preApply and postApply (inherited when not declared)."""
import sys, os, json, re, glob
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP2-warm-weave\tools'); import walker
D = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP2-warm-weave'
T = json.load(open(os.path.join(D, 'logs', 'targets.json')))
PKG = {}
import zipfile, io
SRC = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
def walkz(name, data, d, out):
    try: z = zipfile.ZipFile(io.BytesIO(data))
    except Exception: return
    out.append(z)
    for n in z.namelist():
        if n.endswith('.jar') and d < 3: walkz(name + '!' + n, z.read(n), d + 1, out)
zs = []
for p in sorted(glob.glob(os.path.join(SRC, '*.jar'))): walkz(p, open(p, 'rb').read(), 0, zs)
for c in T:
    for z in zs:
        if c in z.namelist(): PKG[c] = re.search(r'"package"\s*:\s*"([^"]+)"', z.read(c).decode('utf-8', 'replace')).group(1); break
SIG = 'java.lang.String, org.objectweb.asm.tree.ClassNode, java.lang.String, org.spongepowered.asm.mixin.extensibility.IMixinInfo);'
ALLOW = {
 'mixins.crashpatch.json': {'Method kotlin/jvm/internal/Intrinsics.checkNotNullParameter:(Ljava/lang/Object;Ljava/lang/String;)V'},
 'c2me-opts-allocs.mixins.json': {'Method com/ishland/c2me/base/common/ModuleMixinPlugin.preApply:(Ljava/lang/String;Lorg/objectweb/asm/tree/ClassNode;Ljava/lang/String;Lorg/spongepowered/asm/mixin/extensibility/IMixinInfo;)V'},
 'modernfix-common.mixins.json': {'Field org/embeddedt/modernfix/platform/ModernFixPlatformHooks.INSTANCE:Lorg/embeddedt/modernfix/platform/ModernFixPlatformHooks;',
                                  'InterfaceMethod org/embeddedt/modernfix/platform/ModernFixPlatformHooks.applyASMTransformers:(Ljava/lang/String;Lorg/objectweb/asm/tree/ClassNode;)V'},
}
ALLOW['modernfix-fabric.mixins.json'] = ALLOW['modernfix-common.mixins.json']
FAR = {'mixins.polydium.json': {'FAR_SKY_MIXINS': ['.cirrus.MixinCirrusVertexBuffer', '.cirrus.MixinCirrusSkyRenderer', '.nuit.MixinNuitRenderBackend', '.nuit.MixinNuitSkyDisc', '.dh.MixinDhBlazeMetaRenderer', '.dh.MixinDhGlMetaRenderer', '.dh.MixinDhGlShader']}}
FLAGS = json.loads(sys.argv[1]) if len(sys.argv) > 1 else None
OUTN = sys.argv[2] if len(sys.argv) > 2 else 'verdicts.json'
res = {}
for c, mixins in T.items():
    files = sorted(glob.glob(os.path.join(D, 'scratch', 'plug', c, '*.u8.txt')))
    if c == 'mixins.polydium.json' and os.environ.get('POLY_FILE'): files = [os.environ['POLY_FILE']]
    # chain order from plugins.py: the plugin class first, then supers; pick the most-derived declaring class
    chain = [open(f, encoding='utf-8').read() for f in files]
    chain.sort(key=lambda t: 0 if 'extends java.lang.Object' not in t.split('\n', 3)[1] and 'implements' not in t.split('\n', 3)[1] else 1)
    out = {}
    for mn in mixins:
        M = PKG[c] + '.' + mn; v = {}
        for meth in ('preApply', 'postApply'):
            h = 'public void %s(%s' % (meth, SIG)
            src = None
            # most-derived class that declares it: the plugin class is the one whose name matches the config's plugin
            for t in chain:
                if h in t and src is None and 'class ' in t: src = t if t.find('extends') < 0 or True else None
            decl = [t for t in chain if h in t]
            # prefer the subclass (file that 'extends' something other than Object)
            decl.sort(key=lambda t: 0 if re.search(r'class \S+ extends (?!java\.lang\.Object)', t) else 1)
            if not decl: v[meth] = ('acts', [('-', 'method not found', '')]); continue
            v[meth] = walker.walk(decl[0], h, M, ALLOW.get(c, set()), FAR.get(c), FLAGS if c == 'mixins.polydium.json' else None)
        out[M] = 'inert' if all(x[0] == 'inert' for x in v.values()) else 'acts'
        if out[M] == 'acts': out[M] = {k: [list(map(str, e)) for e in x[1]] for k, x in v.items() if x[0] == 'acts'}
    res[c] = out
    n = sum(1 for x in out.values() if x == 'inert'); print('%-52s mixins %3d inert %3d acts %3d' % (c, len(out), n, len(out) - n))
json.dump(res, open(os.path.join(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SPL1-b93-33-splits\harness\cmp2', OUTN), 'w'), indent=1)

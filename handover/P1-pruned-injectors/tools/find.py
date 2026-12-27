"""P1: locate the 10 pruned mixin classes in the pack jars (nested jars too), save their bytes to work\orig,
and list every port entry in the b93-7 port dirs whose original equals those bytes."""
import zipfile, io, base64, json, os, glob, hashlib
P = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P1-pruned-injectors'
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
M = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
WANT = {
 'org/polyfrost/polyplus/mixin/client/MixinConnectScreen.class',
 'org/polyfrost/polyplus/mixin/client/lobby/MixinGameRenderer.class',
 'org/polyfrost/polydium/mixin/client/perf/iris/MixinGlCommandEncoder.class',
 'org/polyfrost/polydium/mixin/client/perf/sodium/MixinQuadParticleBatchWrite.class',
 'org/polyfrost/polydium/mixin/client/perf/cirrus/MixinCirrusSkyRenderer.class',
 'org/polyfrost/polydium/mixin/client/perf/MixinBobbySkyFog.class',
 'com/ishland/c2me/base/mixin/client/taskredir/MixinChunkRenderingDataPreparer.class',
 'dev/microcontrollers/overlaytweaks/mixin/GameRendererMixin.class',
 'dev/microcontrollers/shaketweaks/mixin/GameRendererMixin.class',
 'com/terraformersmc/modmenu/mixin/MixinTitleScreen.class',
}
found = {}
def walk(z, label):
    for n in z.namelist():
        if n in WANT:
            found.setdefault(n, []).append((label, z.read(n)))
        elif n.endswith('.jar'):
            try: walk(zipfile.ZipFile(io.BytesIO(z.read(n))), label + '!' + n)
            except Exception: pass
for j in glob.glob(M + r'\*.jar'):
    base = os.path.basename(j)
    if not any(k in base for k in ('polyplus', 'polydium', 'c2me', 'overlaytweaks', 'shaketweaks', 'modmenu')): continue
    walk(zipfile.ZipFile(j), base)
orig = {}
for n, lst in sorted(found.items()):
    for label, b in lst:
        print('CLASS', n, label, len(b), hashlib.sha256(b).hexdigest()[:16])
        orig[base64.b64encode(b).decode()] = n
        out = os.path.join(P, 'work', 'orig', n.replace('/', os.sep))
        os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'wb').write(b)
for n in sorted(WANT - set(found)): print('NOT FOUND', n)
dirs = []
for d in glob.glob(H + r'\B93-3\ports\*') + glob.glob(H + r'\B90-beta90\p1\ports\*') + [H + r'\P90-4-b90-start\ports\P90-4']:
    dirs += glob.glob(d + r'\*.json')
names = {n[:-6].replace('/', '.') for n in WANT}
for f in dirs:
    try: d = json.load(open(f, encoding='utf-8'))
    except Exception as e: print('bad', f, e); continue
    d = d if isinstance(d, list) else [d]
    for i, e in enumerate(d):
        if not isinstance(e, dict): continue
        if e.get('original') in orig: print('ENTRY', orig[e['original']], f, i, e.get('name', '')[:220])

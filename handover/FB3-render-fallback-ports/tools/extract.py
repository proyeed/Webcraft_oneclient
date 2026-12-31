"""FB3: for each mixin FB3 ports, write the jar original(s) (every distinct copy in Webcraft's Fabric API and the 140 input jars,
nested jars walked) and FB1's modcp copy (b93 port entries already applied) to classes/, and name every existing b93 port entry
whose original is one of those copies (dir + name), so FB3's entries can supersede them correctly."""
import zipfile, io, os, sys, hashlib, base64, json
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from reapply import load_ports
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
D = os.path.join(H, 'FB3-render-fallback-ports')
M = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
WANT = {
 'fabric-rendering-EntityRenderDispatcherMixin': 'net/fabricmc/fabric/mixin/client/rendering/EntityRenderDispatcherMixin.class',
 'modernfix-EntityRenderDispatcherMixin': 'org/embeddedt/modernfix/common/mixin/perf/dynamic_entity_renderers/EntityRenderDispatcherMixin.class',
 'modernfix-EntityRenderersMixin': 'org/embeddedt/modernfix/common/mixin/perf/dynamic_entity_renderers/EntityRenderersMixin.class',
 'polydium-MixinEntityRendererCache': 'org/polyfrost/polydium/mixin/client/perf/MixinEntityRendererCache.class',
 'fabric-renderer-SectionCompilerMixin': 'net/fabricmc/fabric/mixin/client/renderer/block/render/SectionCompilerMixin.class',
 'modernfix-RebuildTaskMixin': 'org/embeddedt/modernfix/common/mixin/perf/chunk_meshing/RebuildTaskMixin.class',
 'obe-SectionCompilerMixin': 'fr/madu59/obe/client/mixin/renderer/SectionCompilerMixin.class',
 'polydium-MixinEnclosedFluid': 'org/polyfrost/polydium/mixin/client/perf/MixinEnclosedFluid.class',
 'particle_core-ParticleGroupCountMixin': 'me/fzzyhmstrs/particle_core/mixins/ParticleGroupCountMixin.class',
 'polytone-ParticleGroupMixin': 'net/mehvahdjukaar/polytone/mixins/ParticleGroupMixin.class',
 'polydium-MixinAnimateTickFluid': 'org/polyfrost/polydium/mixin/client/perf/MixinAnimateTickFluid.class',
}
found = {k: [] for k in WANT}
def walk(z, src):
    for n in z.namelist():
        if n.endswith('.jar'): walk(zipfile.ZipFile(io.BytesIO(z.read(n))), src + '!' + os.path.basename(n)); continue
        for k, p in WANT.items():
            if n == p: found[k].append((src, z.read(n)))
walk(zipfile.ZipFile(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\site\engine\fabric-api.jar'), 'webcraft-fabric-api')
for j in sorted(os.listdir(M)):
    if j.endswith('.jar'): walk(zipfile.ZipFile(os.path.join(M, j)), j)
mc = zipfile.ZipFile(os.path.join(H, 'FB1-mojang-fallbacks', 'work', 'modcp-noplugin.zip'))
# the page's port dirs in build order (build93_11s.py): FIRST (MIX2), B93-3\ports\*, B90 p1\ports\*, EXTRA (P1, NET1, INJ1), P90-4
dirs = [os.path.join(H, 'MIX2-polydium-oneconfig', 'ports')]
dirs += sorted(os.path.join(H, 'B93-3', 'ports', d) for d in os.listdir(os.path.join(H, 'B93-3', 'ports')) if os.path.isdir(os.path.join(H, 'B93-3', 'ports', d)))
dirs += sorted(os.path.join(H, 'B90-beta90', 'p1', 'ports', d) for d in os.listdir(os.path.join(H, 'B90-beta90', 'p1', 'ports')))
dirs += [os.path.join(H, x) for x in ('P1-pruned-injectors\\ports', 'NET1-polyplus-connection\\ports', 'INJ1-fabric-architectury\\ports', 'P90-4-b90-start\\ports\\P90-4')]
byorig = {}
for d in dirs:
    for e in load_ports([d]):
        byorig.setdefault(base64.b64decode(e['original']), (d, e['name'], base64.b64decode(e['ported'])))
rep = {}
for k, p in WANT.items():
    copies = {}
    for src, b in found[k]: copies.setdefault(b, []).append(src)
    cur = mc.read(p) if p in mc.namelist() else None
    rep[k] = []
    for i, (b, srcs) in enumerate(copies.items()):
        fn = os.path.join(D, 'classes', '%s-original%s.class' % (k, '' if i == 0 else str(i + 1)))
        open(fn, 'wb').write(b)
        hit = byorig.get(b)
        rep[k].append({'file': fn, 'sha256': hashlib.sha256(b).hexdigest().upper(), 'srcs': srcs,
                       'existing_port': None if not hit else {'dir': hit[0], 'name': hit[1], 'ported_sha256': hashlib.sha256(hit[2]).hexdigest().upper(),
                                                               'ported_equals_modcp': hit[2] == cur}})
        if hit: open(os.path.join(D, 'classes', '%s-b93port%s.class' % (k, '' if i == 0 else str(i + 1))), 'wb').write(hit[2])
    if cur is not None:
        open(os.path.join(D, 'classes', k + '-modcp.class'), 'wb').write(cur)
    print(k, 'copies', len(copies), 'modcp', None if cur is None else hashlib.sha256(cur).hexdigest()[:12])
    for r in rep[k]: print('   ', r['sha256'][:12], r['srcs'], r['existing_port'] and (os.path.basename(os.path.dirname(r['existing_port']['dir'])) + '\\' + os.path.basename(r['existing_port']['dir']), r['existing_port']['name'][:140], r['existing_port']['ported_equals_modcp']))
json.dump(rep, open(os.path.join(D, 'work', 'extract.json'), 'w'), indent=1)

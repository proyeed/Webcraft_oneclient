"""FB2: writes ports/FB2-ports.json (reapply.py format {original, ported, length, name}). original = the class bytes as
shipped in the mod jar (what the page hashes), ported = FB2's class file. zfastnoise's original is the jar file whose
older entry (70-W3, 'no-lock fill ...') FB2 replaces: FB2's ported bytes are that entry's ported class plus FB2's selectors,
so this file has to be loaded before B90 p1\\ports (B93_FIRST_PORTS)."""
import base64, hashlib, io, json, os, zipfile
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
O = os.path.join(D, 'work', 'out')
items = [
    ('lithium-fabric-0.25.3+mc26.2.jar', None, 'net/caffeinemc/mods/lithium/mixin/world/explosions/block_raycast/skip_air/no_air_counting/ServerLevelMixin.class',
     'lithium-ServerLevelMixin-fb2.class',
     'Lithium: world.explosions.block_raycast.skip_air.no_air_counting.ServerLevelMixin.runDelayedExplosionWithoutCountingBlocks @At("RETURN") -> @At("TAIL") so it only sees the final RETURN, where explosion is live; the 26.3 port explode keeps its webExplosionHook early return; same handler (FB2)'),
    ('debugify-26.2.0.1.jar', None, 'dev/isxander/debugify/mixins/basic/mc224729/ChunkMapMixin.class', 'debugify-ChunkMapMixin-fb2.class',
     'debugify: basic.mc224729.ChunkMapMixin.alwaysAccessibleChunkSave method "saveChunkIfNeeded" -> 26.3 port saveChunkIfNeeded(ChunkHolder,J,BooleanSupplier)Z (Mojang (ChunkHolder,J)Z kept as 2nd selector); same handler (FB2)'),
    ('zfastnoise-1.1.1+26.2.jar', None, 'org/codeberg/zenxarch/fastnoise/mixin/perf/noise/NoiseChunkGeneratorMixin.class', 'zfastnoise-NoiseChunkGeneratorMixin-fb2.class',
     'zfastnoise: perf.noise no-lock fill and direct section palette writes ported to 26.3 buildTerrain/doFill; cancelLocking/cancelSetAdd also select the 26.3 port web263BuildTerrain (its HashSet/acquire loop is Mojang\'s lambda code); same handlers (FB2, replaces 70-W3 entry)'),
]
entries = []
for jar, nested, path, fb2, name in items:
    b = zipfile.ZipFile(os.path.join(M, jar)).read(path)
    p = open(os.path.join(O, fb2), 'rb').read()
    entries.append({'original': base64.b64encode(b).decode(), 'ported': base64.b64encode(p).decode(), 'length': len(b), 'name': name})
    print('%-60s original %d %s ported %d %s' % (path.split('/')[-1] + ' ' + jar[:20], len(b), hashlib.sha256(b).hexdigest().upper(), len(p), hashlib.sha256(p).hexdigest().upper()))
os.makedirs(os.path.join(D, 'ports'), exist_ok=True)
out = os.path.join(D, 'ports', 'FB2-ports.json')
json.dump(entries, open(out, 'w'), indent=1)
print(out, os.path.getsize(out), hashlib.sha256(open(out, 'rb').read()).hexdigest().upper())

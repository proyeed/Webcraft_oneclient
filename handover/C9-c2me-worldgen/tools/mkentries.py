"""C9: build port entries {original, ported, length, name} (Webcraft source compatibility port format, as W3 port3.py / C8 mkc2me.py)
from the C2ME 0.4.2-alpha.0.73 jar (nested module jars) and C9's compiled classes. One file per mixin in ports-c9-b90."""
import base64, io, json, zipfile, hashlib
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C9-c2me-worldgen')
OUT = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c9-b90')
JAR = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\c2me-fabric-mc26.2-0.4.2-alpha.0.73.jar')
A = 'com/ishland/c2me/base/mixin/access/'; Q = 'com/ishland/c2me/opts/dfc/mixin/equality/'; N = 'com/ishland/c2me/opts/natives_math/mixin/'
JOBS = [
 (A + 'IBlendingData', 'C9-C2ME-IBlendingData', "C2ME base: IBlendingData heights accessor typed float[] for 26.3 BlendingData (26.2 double[])"),
 (A + 'INoiseChunkGenerator', 'C9-C2ME-INoiseChunkGenerator', "C2ME base: INoiseChunkGenerator createNoiseChunk invoker with 26.3's NoiseSettings argument"),
 (A + 'IChunkNoiseSampler', 'C9-C2ME-IChunkNoiseSampler', "C2ME base: IChunkNoiseSampler on 26.3 NoiseChunk state (randomState, volume, aquifer, bufferPool, cachingSamplers; 26.2 cell-loop fields are 26.3's DensityVolume)"),
 (A + 'ISimplexNoiseSampler', 'C9-C2ME-ISimplexNoiseSampler', "C2ME base: ISimplexNoiseSampler permutation accessor on 26.3 GradientNoise.perms (byte[]; 26.2 SimplexNoise.p int[])"),
 (A + 'IOctavePerlinNoiseSampler', 'C9-C2ME-IOctavePerlinNoiseSampler', "C2ME base: IOctavePerlinNoiseSampler on 26.3 NoiseStack.layers (26.2 octave PerlinNoise noiseLevels/amplitudes/factors are 26.3 NoiseStack layers)"),
 (A + 'IDoublePerlinNoiseSampler', 'C9-C2ME-IDoublePerlinNoiseSampler', "C2ME base: IDoublePerlinNoiseSampler on 26.3 NormalNoise parameters/octaves/normalizationFactor (26.2 first/second/valueFactor)"),
 (A + 'IInterpolatedNoiseSampler', 'C9-C2ME-IInterpolatedNoiseSampler', "C2ME base: IInterpolatedNoiseSampler on 26.3 BlendedNoise (createFbmSet for the 3 octave stacks, xz/yMultiplier invokers, range, scales)"),
 (Q + 'MixinDoublePerlinNoiseSampler', 'C9-C2ME-dfc-eq-MixinDoublePerlinNoiseSampler', "C2ME opts-dfc: NormalNoise value equality over 26.3 parameters, octaves, normalizationFactor"),
 (Q + 'MixinInterpolatedNoiseSampler', 'C9-C2ME-dfc-eq-MixinInterpolatedNoiseSampler', "C2ME opts-dfc: BlendedNoise value equality over its 26.3 scales (octave stacks live in FbmSet, compared via NoiseStack equality)"),
 (Q + 'MixinOctavePerlinNoiseSampler', 'C9-C2ME-dfc-eq-MixinOctavePerlinNoiseSampler', "C2ME opts-dfc: octave noise value equality retargeted to 26.3 NoiseStack (layers)"),
 (Q + 'MixinSimplexNoiseSampler', 'C9-C2ME-dfc-eq-MixinSimplexNoiseSampler', "C2ME opts-dfc: SimplexNoise value equality over 26.3 GradientNoise perms/offsetX/Y/Z (mixin extends GradientNoise)"),
 ('com/ishland/c2me/opts/dfc/common/ducks/NoiseRouterExtension', 'C9-C2ME-dfc-NoiseRouterExtension', "C2ME opts-dfc: NoiseRouterExtension duck typed with 26.3's densityfunction.DensityFunction (26.2: levelgen.DensityFunction)"),
 (Q.replace('equality/', '') + 'MixinNoiseRouter', 'C9-C2ME-dfc-MixinNoiseRouter', "C2ME opts-dfc: MixinNoiseRouter extension values set at 26.3 NoiseRouter construction (26.3 has no mapAll; routers are never copied; finalDensity already holds the beardifier)"),
 (N + 'MixinBiomeAccess', 'C9-C2ME-natives-MixinBiomeAccess', "C2ME opts-natives-math: native biome zoom on 26.3 BiomeManager.getBiome(III) (noiseBiomeSource is a BiomeResolver; 26.3 moved the zoom loop from getBiome(BlockPos) to getBiome(III))"),
]
def find(cls):
    def s(z):
        if cls in z.namelist(): return z.read(cls)
        for n in z.namelist():
            if n.endswith('.jar'):
                r = s(zipfile.ZipFile(io.BytesIO(z.read(n))))
                if r: return r
    r = s(zipfile.ZipFile(JAR))
    if not r: raise FileNotFoundError(cls)
    return r
OUT.mkdir(parents=True, exist_ok=True); rows = []
for cls, fid, name in JOBS:
    o = find(cls + '.class'); p = (H / 'classes' / (cls + '.class')).read_bytes()
    e = [dict(original=base64.b64encode(o).decode(), ported=base64.b64encode(p).decode(), length=len(o), name=name)]
    f = OUT / (fid + '.json'); f.write_text(json.dumps(e), encoding='utf-8')
    rows.append((fid, len(o), len(p), hashlib.sha256(o).hexdigest()[:12], f.stat().st_size)); print(fid, len(o), len(p), f.stat().st_size)
print('entries', len(rows))
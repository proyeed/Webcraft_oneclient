"""C11: build port entries {original, ported, length, name} (Webcraft source compatibility port format, as C9 mkentries.py)
from the C2ME 0.4.2-alpha.0.73 jar (nested module jars) and C11's compiled classes. One file per class in ports-c11."""
import base64, io, json, zipfile, hashlib
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C11-c2me-dfc')
OUT = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c11')
JAR = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\c2me-fabric-mc26.2-0.4.2-alpha.0.73.jar')
A = 'com/ishland/c2me/base/mixin/access/'; D = 'com/ishland/c2me/opts/dfc/'; M = D + 'mixin/'; Q = M + 'equality/'
JOBS = [
 (D + 'common/ducks/IFastCacheLike', 'C11-C2ME-dfc-IFastCacheLike', "C2ME opts-dfc: IFastCacheLike duck typed for 26.3 (caches are CacheFunction / PreparedCache / CachingDensitySampler / SamplerContext cells; interpolation is InterpolatedFunction$Sampler)"),
 (D + 'common/ducks/ICompiledCachingAwareVisitor', 'C11-C2ME-dfc-ICompiledCachingAwareVisitor', "C2ME opts-dfc: ICompiledCachingAwareVisitor duck typed for 26.3 (resolve a requested density function once per scope)"),
 (D + 'common/gen/DelegatingBlendingCachingAwareVisitor', 'C11-C2ME-dfc-DelegatingBlendingCachingAwareVisitor', "C2ME opts-dfc: per-chunk DFC layer on 26.3 (per-chunk bound sampler set: one Bound per function, blending flag, final-final density, closed guard; C2ME interpolator / cache_once state)"),
 (M + 'MixinChunkNoiseSampler', 'C11-C2ME-dfc-MixinChunkNoiseSampler', "C2ME opts-dfc: MixinChunkNoiseSampler on 26.3 NoiseChunk (wrap samplersWithContext, final-final density at <init> RETURN, guard at close, DfcObjectCache and coordinate ducks)"),
 (M + 'MixinChunkNoiseSampler1', 'C11-C2ME-dfc-MixinChunkNoiseSampler1', "C2ME opts-dfc: MixinChunkNoiseSampler1 coordinate filling on 26.3 DensityVolume (26.2 NoiseChunk$1 column provider)"),
 (M + 'MixinChunkNoiseSamplerCache2D', 'C11-C2ME-dfc-MixinChunkNoiseSamplerCache2D', "C2ME opts-dfc: Cache2D duck on 26.3 DensityFunctionCompiler$PreparedCache"),
 (M + 'MixinChunkNoiseSamplerCacheOnce', 'C11-C2ME-dfc-MixinChunkNoiseSamplerCacheOnce', "C2ME opts-dfc: CacheOnce memory on 26.3 SamplerContext.sampleValueCached / sampleVolumeCached for contexts without cache cells"),
 (M + 'MixinChunkNoiseSamplerCellCache', 'C11-C2ME-dfc-MixinChunkNoiseSamplerCellCache', "C2ME opts-dfc: CellCache duck on 26.3 CachingDensitySampler"),
 (M + 'MixinChunkNoiseSamplerDensityInterpolator', 'C11-C2ME-dfc-MixinChunkNoiseSamplerDensityInterpolator', "C2ME opts-dfc: interpolator cell state on 26.3 InterpolatedFunction$Sampler.sampleValue (+ IFastCacheLike)"),
 (M + 'MixinChunkNoiseSamplerFlatCache', 'C11-C2ME-dfc-MixinChunkNoiseSamplerFlatCache', "C2ME opts-dfc: FlatCache duck (read cached values) on 26.3 SamplerContext$CacheCell"),
 (M + 'MixinDFTBinaryOperation', 'C11-C2ME-dfc-MixinDFTBinaryOperation', "C2ME opts-dfc: ADD volume fill on 26.3 BinaryFunction$AddSampler.sampleVolume"),
 (M + 'MixinDFTWrapping', 'C11-C2ME-dfc-MixinDFTWrapping', "C2ME opts-dfc: Marker duck + rebuild on 26.3 CacheFunction (rewriteChildren = 26.2 mapAll)"),
 (M + 'MixinDensityFunctionVisitorWrapper', 'C11-C2ME-dfc-MixinDensityFunctionVisitorWrapper', "C2ME opts-dfc: recursive visitor ducks on 26.3 DensityFunctionCompiler$1 (the compiler's recursive rewrite rule)"),
 (Q + 'MixinDFTEndIslands', 'C11-C2ME-dfc-eq-MixinDFTEndIslands', "C2ME opts-dfc: end islands value equality on 26.3 EndIslandFunction$Sampler.islandNoise"),
 (Q + 'MixinDensityFunctionNoise', 'C11-C2ME-dfc-eq-MixinDensityFunctionNoise', "C2ME opts-dfc: noise holder value equality on 26.3 NoiseFunction$Sampler (noise, xzScale, yScale)"),
 (Q + 'MixinPerlinNoiseSampler', 'C11-C2ME-dfc-eq-MixinPerlinNoiseSampler', "C2ME opts-dfc: ImprovedNoise value equality on 26.3 PerlinNoise (GradientNoise perms/offsets; plain PerlinNoise only)"),
 (A + 'IChunkNoiseSamplerDensityInterpolator', 'C11-C2ME-IChunkNoiseSamplerDensityInterpolator', "C2ME base: interpolator invokers on 26.3 InterpolatedFunction$Sampler (sampleWithBlockStep / sampleWithNonBlockStep)"),
 (A + 'IDensityFunctionTypesEndIslands', 'C11-C2ME-IDensityFunctionTypesEndIslands', "C2ME base: islandNoise accessor on 26.3 EndIslandFunction$Sampler"),
 (A + 'IPerlinNoiseSampler', 'C11-C2ME-IPerlinNoiseSampler', "C2ME base: permutation accessor on 26.3 GradientNoise.perms (PerlinNoise's superclass)"),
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
OUT.mkdir(parents=True, exist_ok=True)
built = {p.relative_to(H / 'classes').as_posix()[:-6] for p in (H / 'classes').rglob('*.class')}
assert built == {c for c, _, _ in JOBS}, (built ^ {c for c, _, _ in JOBS})
for cls, fid, name in JOBS:
    o = find(cls + '.class'); p = (H / 'classes' / (cls + '.class')).read_bytes()
    e = [dict(original=base64.b64encode(o).decode(), ported=base64.b64encode(p).decode(), length=len(o), name=name)]
    f = OUT / (fid + '.json'); f.write_text(json.dumps(e), encoding='utf-8')
    print(fid, len(o), len(p), hashlib.sha256(o).hexdigest()[:12], f.stat().st_size)
print('entries', len(JOBS))

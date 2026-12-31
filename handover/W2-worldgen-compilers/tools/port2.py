"""Build task W2's entries. W2 jobs (compiled from W2 ports/src) supersede W entries of the same class.
Usage: python port2.py [build-dir-name]
  entries/<id>.json per W2 job, entries/all-entries.json = W2 entries + the W entries they do not supersede
  (so it is the full worldgen set to drop into reapply.py --ports). With a name, also writes entries-build/<name>/all.json.
  EXCLUDE=id1,id2 leaves W2 jobs or W entries out (by id / by entry name prefix)."""
import os, sys, io, json, base64, zipfile
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers')
HW = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W-worldgen')
MODS = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
C2 = 'c2me-fabric-mc26.2-*.jar'
JOBS = [
    dict(id='zfastsurface-NoiseChunkGeneratorMixin', jar='zfastsurface-*.jar',
         cls='org/codeberg/zenxarch/fastsurface/mixin/perf/surface/NoiseChunkGeneratorMixin.class',
         name='zfastsurface: perf.surface trivial-rule skip and palette-array column walk ported to 26.3 MaterialSystem.buildSurface'),
]
ZM = 'org/codeberg/zenxarch/matcomp/'
ZMATCOMP = {  # zmatcomp compiler port (step 4): class -> entry name
    'mixin/perf/compiler/SurfaceBuilderMixin': 'zmatcomp: perf.compiler hook at MaterialSystem.compileOptimizedRule (flattened program, compiled when hot; leaves via Webcraft)',
    'mixin/perf/compiler/SequenceMaterialRuleMixin': 'zmatcomp: perf.compiler SequenceRule.compile through the compiler (sequences nested in mod rules)',
    'mixin/perf/surface/BiomeMaterialConditionMixin': 'zmatcomp: perf.surface BiomeCondition.compile -> BiomePredicate',
    'mixin/perf/surface/ConditionMaterialRuleMixin': 'zmatcomp: perf.surface ConditionRule.compile constant folding',
    'mixin/perf/surface/AboveYMaterialConditionMixin': 'zmatcomp: perf.surface YCondition.compile -> AboveYPredicate',
    'mixin/perf/biome/SurfaceBuilderMixin': 'zmatcomp: perf.biome FastPosToBiome getter for MaterialRuleContext in MaterialSystem.buildSurface',
    'mixin/perf/packed/ChunkGeneratingMixin': 'zmatcomp: perf.packed ChunkStatusTasks.collectPossibleBiomes (used 3x3 biomes, identity set)',
    'compiler/MaterialRuleCompilerCacheHolder': 'zmatcomp: compiler holder interface (26.3 MaterialSystem steps)',
    'compiler/MaterialRuleCompilerCache': 'zmatcomp: compiler cache by program shape',
    'compiler/MaterialRuleCompilerCache$1': 'zmatcomp: compiler cache key strategy',
    'compiler/MaterialRuleCompilerCache$CacheKey': 'zmatcomp: compiler cache key',
    'compiler/MaterialRuleCompilerCacheHeightContextSpecific': 'zmatcomp: compiler cache entry (use count, compiled class)',
    'compiler/PreCompileBlockStateRule': 'zmatcomp: flat program interpreter (before a shape is compiled)',
    'compiler/ir/FlattenedMaterialRule': 'zmatcomp: flattener for 26.3 material rules in compileOptimizedRule order',
    'compiler/cw/MaterialRuleClassWriter': 'zmatcomp: ASM class writer for 26.3 RuleEvaluator programs',
    'rules/BiomePredicate': 'zmatcomp: BiomePredicate on 26.3 ConditionEvaluator',
    'rules/BiomePredicate$ConstantBooleanSupplier': 'zmatcomp: BiomePredicate constant',
    'rules/BiomePredicate$NullBlockStateRule': 'zmatcomp: BiomePredicate null rule',
    'rules/BiomePredicate$SingleBiomePredicate': 'zmatcomp: BiomePredicate single biome',
    'rules/VanillaBiomePredicate': 'zmatcomp: VanillaBiomePredicate on 26.3',
    'rules/AboveYPredicate': 'zmatcomp: AboveYPredicate on 26.3 MaterialRuleContext',
    'rules/ConditionalBlockStateRule': 'zmatcomp: ConditionalBlockStateRule on 26.3',
    'rules/VerticalGradientPredicate': 'zmatcomp: vertical-gradient condition with allocation-free random (26.3)',
    'rules/VerticalGradientPredicate$CheckedVerticalGradientPredicate': 'zmatcomp: vertical gradient, Legacy random',
    'rules/VerticalGradientPredicate$XoroshiroVerticalGradientPredicate': 'zmatcomp: vertical gradient, Xoroshiro random',
    'biome/FastPosToBiome': 'zmatcomp: FastPosToBiome (26.3 BiomeResolver source)',
    'biome/FastPosToBiome$OptimizedGetter': 'zmatcomp: FastPosToBiome getter',
    'biome/FastPosToBiome$SingleBiomeGetter': 'zmatcomp: FastPosToBiome getter',
    'biome/FastPosToBiome$VanillaGetter': 'zmatcomp: FastPosToBiome getter',
}
JOBS.append(dict(id='c2me-vanilla-MixinTheEndBiomeSource', jar=C2, cls='com/ishland/c2me/opts/worldgen/vanilla/mixin/the_end_biome_cache/MixinTheEndBiomeSource.class',
                 name='c2me-vanilla-MixinTheEndBiomeSource: End biome cache on 26.3 TheEndBiomeSource.getNoiseBiome (erosion is a DensitySampler.Bound)'))
JOBS.append(dict(id='c2me-serializer-ChunkDataSerializer', jar=C2, cls='com/ishland/c2me/rewrites/chunk_serializer/common/ChunkDataSerializer.class',
                 name='c2me-serializer-ChunkDataSerializer: 26.3 chunk data (no carving mask; blending heights as floats)'))
JOBS.append(dict(id='c2me-chunksystem-MixinThreadedAnvilChunkStorage', jar=C2, cls='com/ishland/c2me/rewrites/chunksystem/mixin/MixinThreadedAnvilChunkStorage.class',
                 name='c2me-chunksystem-MixinThreadedAnvilChunkStorage: save handlers retargeted to 26.3 ChunkMap.saveIfTime'))
JOBS.append(dict(id='c2me-base-MixinMinecraftClient', jar=C2, cls='com/ishland/c2me/base/mixin/exp_warning/MixinMinecraftClient.class',
                 name='c2me-base-MixinMinecraftClient: experimental-version warning screen via 26.3 Gui.addInitialScreens'))
JOBS.append(dict(id='c2me-dfc-BytecodeGen', jar=C2, cls='com/ishland/c2me/opts/dfc/common/gen/jvm/BytecodeGen.class',
                 name='c2me-dfc-BytecodeGen: C2ME DFC core for 26.3 sampler trees (fused sampleValue; sampleVolume = 26.3 batched tree)'))
JOBS.append(dict(id='c2me-dfc-MixinNoiseConfig', jar=C2, cls='com/ishland/c2me/opts/dfc/mixin/MixinNoiseConfig.class',
                 name='c2me-dfc-MixinNoiseConfig: C2ME DFC hook at 26.3 DensityFunctionCompiler.optimizeAndCompile / prepareCache'))
JOBS.append(dict(id='modernfix-NoiseChunkMixin', jar='modernfix-*.jar', cls='org/embeddedt/modernfix/common/mixin/perf/worldgen_allocation/NoiseChunkMixin.class',
                 name='ModernFix: worldgen_allocation NoiseChunkMixin, fastutil DensityFunctionCompiler.preparedCaches set at constructor end'))
for k, v in ZMATCOMP.items():
    JOBS.append(dict(id='zmatcomp-' + k.replace('/', '.'), jar='zmatcomp-*.jar', cls=ZM + k + '.class', name=v))
def find_class(jar_glob, cls):
    def search(zf):
        if cls in zf.namelist(): return zf.read(cls)
        for n in zf.namelist():
            if n.endswith('.jar'):
                r = search(zipfile.ZipFile(io.BytesIO(zf.read(n))))
                if r: return r
    for j in sorted(MODS.glob(jar_glob)):
        r = search(zipfile.ZipFile(j))
        if r: return r
    raise FileNotFoundError(cls)
excl = [x for x in os.environ.get('EXCLUDE', '').split(',') if x]
new, origs = [], set()
for job in JOBS:
    if job['id'] in excl: print('excluded', job['id']); continue
    orig = find_class(job['jar'], job['cls'])
    port = (H / 'ports' / 'classes' / job['cls']).read_bytes()
    e = dict(original=base64.b64encode(orig).decode(), ported=base64.b64encode(port).decode(), length=len(orig), name=job['name'])
    (H / 'entries' / (job['id'] + '.json')).write_text(json.dumps(e), encoding='utf-8')
    new.append(e); origs.add(e['original']); print('W2', job['id'])
old = json.loads((HW / 'entries' / 'all-entries.json').read_text(encoding='utf-8'))
kept = []
for e in old:
    if e['original'] in origs: print('superseded W entry:', e['name']); continue
    if any(e['name'].startswith(x) for x in excl): print('excluded W entry:', e['name']); continue
    kept.append(e)
allp = new + kept
if not excl: (H / 'entries' / 'all-entries.json').write_text(json.dumps(allp, indent=0), encoding='utf-8')
print('entries', len(new), 'new +', len(kept), 'kept W =', len(allp))
if len(sys.argv) > 1:
    d = H / 'entries-build' / sys.argv[1]; d.mkdir(parents=True, exist_ok=True)
    for f in d.glob('*.json'): f.unlink()
    (d / 'all.json').write_text(json.dumps(allp), encoding='utf-8'); print('build dir', d)








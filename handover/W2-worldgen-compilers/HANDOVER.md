# Task W2 hand-over: worldgen compilers on Webcraft v30 (beta.70)

Item it_ca21fbf5, 2026-12-24 20:40 to 23:43 PST and 2026-12-25 11:40 to 15:45 PST. Base: Webcraft v30 (`C:\Users\JJ\Desktop\Webcraft\webcraft-v30.html`,
26.3.3-beta.70). Test builds are made from stock beta.70 with task D's `D-beta70\tools\reapply.py` (D's folder is only
read): D's `010-v29-hooks.json` + `020-updater-off.json`, D's 433 port entries and GPU relocations, plus the W/W2
entries. The step-6 builds also take the world-loading task's `030-accessor-ifaces.json` and `031-jso-null-functor.json`
(read-only from `webcraft-E\recipes`).
Paths: `H` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers`,
`HW` = `...\handover\W-worldgen` (item 1), `WW` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W`,
`OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`.

## Result

- **Entries:** `H\entries\all-entries.json` = **54 entries** = 37 W2 entries + the 17 W entries they do not
  supersede (W2 supersedes 2 W entries, table below). One file per W2 entry: `H\entries\<id>.json`, each
  `{original, ported, length, name}` (original = the class bytes in the jar; nested C2ME jars searched). Sources, each
  with a header comment on what changed 26.2 -> 26.3: `H\ports\src\...`. `tools\injar.py`: every ported class replaces
  a class that exists in its jar (0 new classes).
- **Step 1 (v30 base):** among the classes the W ports touch, v30 differs from beta.54 only in `BiomeManager`
  (`tools\v54v30diff.py`); `tools\checkrefs.py` finds every member the 19 W ports use in v30; in a browser load of
  `OUT\W2-a.html` with the 6 worldgen jars none of the 19 is left out (`logs\drive-a.out*`). None needed a rebuild.
- **Step 2 (ModernFix SequenceRuleMixin, SurfaceRulesContextMixin):** already in 26.3, no hook (conductor ruling 21:00).
- **Step 3 (zfastsurface):** column walk ported onto 26.3 `MaterialSystem.buildSurface`; same-seed world matches vanilla.
- **Step 4 (zmatcomp compiler):** ported, hooked at `MaterialSystem.compileOptimizedRule` in Webcraft's evaluation
  order, with perf.surface, perf.biome and perf.packed (3x3 chunk biomes); same-seed world matches vanilla.
- **Step 5 (C2ME density-function compiler):** core written for 26.3's float sampler trees and checked bit-exact per op
  for `sampleValue` and `sampleVolume` on a desktop JVM; browser timing not reached (C2ME worlds stall, below).
- **Step 6 (browser worlds, 6 jars, E's recipes):** the Create click works now. **With C2ME the world stops after
  "Selecting global world spawn..."**; without C2ME (the other 5 jars, all entries) the seed world loads and has
  **0 terrain-pass mismatches** against vanilla. C2ME with only its worldgen modules also loads (d6). The stop comes
  from at least two of C2ME's 10 non-worldgen modules (bisect d5-d13 in Tests; candidates and next steps in "Left").
- **X-audit rows:** all 363 not-covered rows of c2me / zmatcomp / zfastnoise / zfastsurface have a status and reason
  in `logs\audit-rows-status.tsv` (`tools\rows_status.py`). Of the 73 outside steps 1-6, smallest first: 4 C2ME classes
  ported (End biome cache, chunk serializer, chunk-system save handlers, experimental-warning screen); the others are
  classified (counts in "X-audit rows").
- Found on the way and fixed: **Webcraft does not run a mixin's instance-field initializer** (zmatcomp's cache field
  stayed null, run c1/c2). The W entry for ModernFix NoiseChunkMixin relied on one, so W2 replaces it. C2ME relies on
  such initializers in several of the suspect modules; the engine-side fix belongs with the world-loading task ("Left" 1).
- **Follow-up item (conductor ruling 21:25):** what is not done here, the C2ME stop and the rest of step 5, goes to a
  follow-up item; "Left" lists it in order.

## How the ports are built and tested (tools in `H\tools`)

- `build-src.ps1` compiles `H\ports\src` (javac --release 25) against v30's engine classes
  (`WW\engine-classes-v30`, `port\` first), `H\ports\widened` (compile-only copies with the mods' own class tweakers;
  `widen.py` + `H\ports\Widen.java`, W2 fix: the outer class's InnerClasses entry is widened too), Sponge Mixin,
  MixinExtras, ASM 9.9.1, the mod jars and C2ME's nested jars. No `$` class may be new (`injar.py`).
- `port2.py [name]` writes `H\entries\<id>.json` for each W2 job and `H\entries\all-entries.json` (W2 + the W entries
  not superseded); with a name also `H\entries-build\<name>\all.json`. `EXCLUDE=id,...` leaves jobs out (bisects).
- `build30.ps1 <tag> <dir>` / `build30e.ps1` (+ E's two recipes) run D's `reapply.py` -> `OUT\W2-<tag>.html`.
  `build-and-drive[-e].ps1` = build + one browser drive.
- `heavy.ps1` runs one heavy step under the shared lock (`lock.py`), then keeps the lock free for 10 minutes.
- `w-drive.py` (HW's driver): headless Chrome, network blocked, jars seeded into IndexedDB, `SEED_SAVE=<parts.json>`
  re-seeds a dumped world without its chunks (same seed, spawn and player). Command files `logs\drive-*.cmd`.
- Same-seed checks: `terrain_shape.py` (air / water / lava / ground at every position; feature blocks skipped; W2 adds
  melon, cocoa, sulfur to the feature list), `terrain_surface.py` (block name at positions where both saves hold an
  overworld surface-rule block), `surface_why.py` (for each surface mismatch: is a feature above it in either save).
- Desktop checks (`H\ports\test`, run by `compiler-test.ps1` and `dfc-test.ps1`; BlockState / RuleEvaluator remapped
  to test types with ASM SimpleRemapper because BlockState cannot load without a Minecraft bootstrap).

## Table: every new or changed entry

W2 = this item. "Supersedes" = the W entry (item 1) the W2 entry replaces for the same class.

| Mod | Mixin / class | 26.3 target | Supersedes | What the port does |
|---|---|---|---|---|
| zfastsurface | perf.surface.NoiseChunkGeneratorMixin | MaterialSystem.buildSurface (HEAD, cancellable) | zfastsurface-NoiseChunkGeneratorMixin (trivial-rule skip only) | For real ProtoChunks with known possible biomes (<= 64, no eroded badlands / frozen ocean): trivial-rule skip, then 26.3's column loop on zfastsurface's palette scheme (each section's palette and indices read once, every palette entry classed air / fluid / solid once; `old` and the stone-run look-ahead come from those arrays). Biome getter through zfastsurface's FastPosToBiomeBindings (zmatcomp's getter when zmatcomp is loaded). Other chunks: Webcraft's method. |
| zmatcomp | perf.compiler.SurfaceBuilderMixin | MaterialSystem.compileOptimizedRule (HEAD, cancellable; depth guard) | - | The outermost compile of a chunk becomes zmatcomp's flat program (`compiler.ir.FlattenedMaterialRule`), built in compileOptimizedRule's / collectSequenceRules' order with Webcraft's own static fold, Y narrowing, condition compiler and leaf compiler (exposed through `MaterialRuleCompilerCacheHolder`). Biome tests: reference compare when one possible biome matches (zmatcomp's SINGLE key), else HolderSet.contains. |
| zmatcomp | compiler.* (Cache, Cache$1, Cache$CacheKey, CacheHeightContextSpecific, PreCompileBlockStateRule, CacheHolder), compiler.ir.FlattenedMaterialRule, compiler.cw.MaterialRuleClassWriter | - | - | Cache by program shape; interpreter until a shape was used MAX_INVOCATIONS_BEFORE_COMPILE (256) times, then an ASM-written hidden class with the program as straight-line bytecode. One shared cache (a compiled class depends only on the shape). |
| zmatcomp | perf.compiler.SequenceMaterialRuleMixin | SequenceRule.compile (priority 2000) | - | Sequences reached outside MaterialSystem (inside mod rules) go through the same flattener (biome fold only, leaves compile themselves). |
| zmatcomp | perf.surface Biome/Condition/AboveY MaterialCondition mixins; rules.* (BiomePredicate + 3 nested, VanillaBiomePredicate, AboveYPredicate, ConditionalBlockStateRule, VerticalGradientPredicate + 2 nested) | BiomeCondition / ConditionRule / YCondition .compile | - | zmatcomp's predicates on 26.3's ConditionEvaluator / RuleEvaluator; vertical gradients with AllocFreeRandom (same float as factory.at(x,y,z).nextFloat()). |
| zmatcomp | perf.biome.SurfaceBuilderMixin, biome.FastPosToBiome + 3 nested getters | MaterialRuleContext constructor arg 4 in buildSurface | - | FastPosToBiome getter; BiomeManager.noiseBiomeSource is a BiomeResolver in 26.3, read with a private-lookup getter. |
| zmatcomp | perf.packed.ChunkGeneratingMixin | ChunkStatusTasks.collectPossibleBiomes (was NoiseBasedChunkGenerator's) | - | zmatcomp's used-biome scan of the 3x3 chunks into an identity array set. |
| C2ME opts-dfc | common.gen.jvm.BytecodeGen, mixin.MixinNoiseConfig | DensityFunctionCompiler.optimizeAndCompile (RETURN), prepareCache (CachingDensitySampler arg) | - | Step 5 core, see "Step 5". |
| C2ME opts-worldgen-vanilla | the_end_biome_cache.MixinTheEndBiomeSource | TheEndBiomeSource.getNoiseBiome (private, same descriptor) | - | C2ME's per-thread cache; erosion read with DensitySampler.Bound.sampleValue (26.3) instead of compute(SinglePointContext). Cache created lazily (no instance initializer). |
| C2ME rewrites-chunk-serializer | common.ChunkDataSerializer | SerializableChunkData | - | No carving mask (26.3 has none); blending heights written as a float list (26.3 Packed.CODEC); log4j logger -> slf4j. |
| C2ME rewrites-chunk-system | mixin.MixinThreadedAnvilChunkStorage | ChunkMap.saveIfTime | - | C2ME's two save handlers (positioned save executor; chunk type always LEVELCHUNK) retargeted from save(ChunkAccess) to saveIfTime, which now holds the body. |
| C2ME base | mixin.exp_warning.MixinMinecraftClient | Gui.addInitialScreens | - | Warning screen hook moved from Minecraft.createInitScreens. C2ME's own TheMixinPlugin never applies this mixin (returns false for exp_warning), as in 26.2. |
| ModernFix | perf.worldgen_allocation.NoiseChunkMixin | DensityFunctionCompiler.preparedCaches | modernfix-NoiseChunkMixin | Same fastutil map swap, done in an @Inject at constructor RETURN instead of a field initializer (Webcraft skips mixin instance initializers). |

Not changed by W2 and still in `all-entries.json`: the other 17 W entries (C2ME allocs x4, threading, notickvd,
IRegionBasedStorage, random statics, chunk-system MixinNoiseChunkGenerator, structure weight, aquifer, math x2;
zfastnoise x3; zmatcomp getSurfaceDepth).

Already in 26.3, no hook (conductor rulings): ModernFix SequenceRuleMixin and SurfaceRulesContextMixin (26.3
compileOptimizedRule flattens sequences into a RuleEvaluator[] with an index loop, decompiled MaterialSystem lines
792-808; MaterialRuleContext.getBiome caches per Y without allocating, javap getfield biome / ifnonnull / apply /
putfield), and C2ME's MixinMaterialRulesSequenceBlockStateRule (26.3's SequenceRule evaluator already iterates a
RuleEvaluator[]).

## Tests (logs in `H\logs`, screenshots `H\logs\shots`, save dumps `H\saves`)

Seed -896190203255285755, 169 chunks around spawn (-416, 68, -320). Every world below was created in its run.
The vanilla reference is the b world reopened with no mods and without its chunks (`SEED_SAVE`), so 26.3 itself
generates every chunk.

| Run | Build, jars | Result |
|---|---|---|
| a | W2-a (v30 + D + 19 W), 6 jars | Mods load; left out: ModernFix CreateWorldScreenMixin, VanillaRegistriesMixin, ChunkAccessMixin (not worldgen), zmatcomp perf.compiler (step 4), C2ME DFC pieces (step 5). No W entry left out. |
| b | W2-b, zfastnoise + zfastsurface + zconfig | World created, 0 mixins left out (`drive-b.out*`, `saves\b-zfs-seed`) |
| v, v2 | W2-a, no mods, reopen b twice | Vanilla reference and its own run-to-run noise (`saves\v-*`, `saves\v2-*`) |
| c1, c2 | W2-c, + zmatcomp | Failed at TERRAIN ("Parent chunk missing"); c2's logging showed an NPE: the @Unique cache field of the MaterialSystem mixin was null (Webcraft did not run the mixin's field initializer). Fixed (shared cache). |
| c | W2-c, zfastnoise + zfastsurface + zmatcomp + zconfig | World created, 0 left out (`saves\c-zmc-seed`) |
| d1 | W2-d (54 entries, D + E recipes), 6 jars | Create works (no TypeError). World gen stops after "Selecting global world spawn..."; no log for 7+ minutes (`drive-d1.out*`) |
| d2 | W2-d2 (= d without the 2 DFC entries), 6 jars | Same stop (`drive-d2.out*`) |
| d3 | W2-d, the 6 jars minus C2ME | World created and saved (`saves\d3-seed`) |
| d4 | W2-d, C2ME + zconfig | Same stop as d1 (`drive-d4.out*`) |
| d5 | W2-d, C2ME without its rewrites-chunk-system module (test jar `H\testjars`, never shipped; `tools\c2me_without.py`) + zconfig | Same stop (`drive-d5.out*`): not the chunk-system module |
| d6 | W2-d, C2ME with only its worldgen modules (fixes-*-threading, notickvd, opts-chunkio, opts-scheduling, rewrites-chunk-serializer/-chunk-system/-chunkio, threading-lighting dropped; test jar) + zconfig | World created and entered (`drive-d6.out*`, `saves\d6-seed`; only 2 chunks were full at the dump, 0 terrain-pass mismatches there). No `DFC timing` line: every tree root was a non-fused sampler, so nothing was compiled. Fixed after d6: non-fused record samplers are rebuilt with their fused children compiled (DfcTest: 161 of 200 wrapped trees rebuilt, ALL EQUAL 1,746,600 checks). |
| d7 | W2-d, C2ME without opts-scheduling (test jar) + zconfig | Same stop (`drive-d7.out*`) |
| d8 | W2-d, C2ME without threading-lighting (test jar) + zconfig | Same stop (`drive-d8.out*`) |
| d9 | W2-d, C2ME without fixes-worldgen-threading-issues (test jar) + zconfig | Same stop (`drive-d9.out*`) |
| d10 | W2-d, C2ME without its 4 IO modules (test jar) + zconfig | Same stop (`drive-d10.out*`) |
| d11 | W2-d, C2ME without fixes-general-threading and notickvd (test jar) + zconfig | Same stop (`drive-d11.out*`) |
| d12 | W2-e (= 54 entries with the DFC root-record rebuild), C2ME without chunk-system, scheduling, lighting, general-threading, notickvd (test jar) + zconfig | Same stop (``drive-d12.out*``): the IO set or fixes-worldgen-threading holds a culprit. No ``DFC timing`` / ``Compiled ... density`` line before the stop. |
| d13 | W2-e, C2ME without the IO set and fixes-worldgen-threading (keeps chunk-system, scheduling, lighting, general-threading, notickvd) + zconfig | Same stop (``drive-d13.out*``): chunk-system / scheduling / lighting / general-threading / notickvd hold a culprit too. So there is at least one culprit in each group: {IO set, worldgen-threading} and {chunk-system, scheduling, lighting, general-threading, notickvd}. |

### Same-seed terrain (`*-terrain-shape.txt`, `*-terrain-surface.txt`, `*-surface-why.txt`)

| Pair | Terrain-pass mismatches | Surface-rule mismatches |
|---|---|---|
| v vs v2 (vanilla vs vanilla) | 35 (cinnabar / water, feature blocks) | 536 (grass/dirt 506 under a feature in one save, 18 not; gravel/dirt 9, sand/dirt 3) |
| v vs b (zfastsurface) | 3 (one chunk where trees differ) | 550, same kinds and counts as v vs v2 |
| v vs c (+ zmatcomp) | 1 | 452, same kinds |
| v vs d3 (all entries, 5 jars without C2ME) | **0** | 472, same kinds |

Webcraft's feature pass places features differently from run to run (also seen in item 1), so the surface count
cannot be 0 even for vanilla vs vanilla; the mismatches with no feature above them (grass/dirt under water at
(-25,-21), gravel at y 26-27, sand at y 52) are the same positions in v vs v2. The ported surface code shows no
difference beyond that.

### Desktop checks

- `logs\W2-compiler-test.log` (`ports\test\CompilerTest.java`): 400 random flat programs (nested condition blocks, NOT
  conditions, leaves returning a block or null, block results), 80,000 evaluations each through a reference tree walk,
  the interpreter and the class MaterialRuleClassWriter writes: ALL EQUAL; AllocFreeRandom.nextFloatXoroshiro /
  nextFloatChecked == factory.at(x,y,z).nextFloat() at 200,000 positions. 560,000 checks.
- `logs\W2-dfc-test.log` (`ports\test\DfcTest.java`): for each of the 24 sampler types the DFC core fuses, 60 random
  trees with that op at the root (subtrees of all ops, depth up to 7, leaves with 0, -0, NaN, +-Inf, tiny and huge
  values), 400 points each: compiled sampleValue == 26.3 sampleValue (Float.floatToIntBits, so -0 and +0 differ; NaN
  payload bits are unspecified by the JVM and are counted separately, ~560-955 per run, varying run to run), the
  same number of leaf calls (short-circuits match), and sampleVolume equal bit for bit over a 4x24x4 volume.
  ALL EQUAL, 1,746,600 checks (incl. the wrapped-root case).

## Step 5: C2ME density-function compiler on 26.3

26.2 C2ME: McToAst turns a DensityFunction tree into an AST; BytecodeGen writes one class per tree with a point method
(compute) and an array method (fill); the hook is RandomState (MixinNoiseConfig) and NoiseChunk (MixinChunkNoiseSampler
and friends). 26.3: DensityFunction has no compute / fillArray. `DensityFunctionCompiler` turns each tree into a tree of
float `DensitySampler` records (sampleValue for a point, sampleVolume for a DensityVolume; Webcraft batches volumes and
runs the noise leaves with its SIMD kernels).

**Core (done):** `BytecodeGen.compile(sampler)` reads the sampler tree 26.3 built (so 26.3's own specialisations stay:
constant operands, non-overlapping min/max, the beardifier add, 1/c for division by a constant) and writes one hidden
class per tree whose sampleValue is the whole arithmetic tree as straight-line float bytecode, the same float op or
the same Mth / Math call per node in the same order and with the same short-circuits. Non-fused samplers are leaves
called through their own sampleValue. sampleVolume calls 26.3's tree. A tree whose root is not fused (in the browser that is most trees: interpolation, caches, splines at the top) is a record; it is rebuilt through its canonical constructor with its fused sampler children compiled and every other component unchanged (CachingDensitySampler kept as is, its input is compiled by the prepareCache hook). Added after browser run d6 logged no compiled tree; DfcTest covers it (200 wrapped trees, 161 rebuilt, values equal). Hook: `MixinNoiseConfig` on
`DensityFunctionCompiler.optimizeAndCompile` (RETURN) and the `CachingDensitySampler` built in `prepareCache`.
The first 6 compiled trees in a run are timed once in place and logged (`DFC timing tree ...`).

Op mapping (C2ME 26.2 AST node -> 26.3 sampler record -> status):

| C2ME node | 26.3 sampler | Status |
|---|---|---|
| AddNode | BinaryFunction$AddSampler / ConstAddSampler | fused, exact |
| (sub) | BinaryFunction$SubSampler / ConstSubSampler | fused, exact |
| MulNode | BinaryFunction$MulSampler (left == 0 -> 0, right not sampled) / ConstMulSampler | fused, exact |
| DivNode (INVERT) | BinaryFunction$DivSampler (left == 0 -> 0) / ConstDivSampler; UnaryFunction$ReciprocalSampler | fused, exact |
| MinNode / MinShortNode | BinaryFunction$MinSampler (left <= rightMin -> left) / ConstMinSampler | fused, exact |
| MaxNode / MaxShortNode | BinaryFunction$MaxSampler (left >= rightMax -> left) / ConstMaxSampler | fused, exact |
| AbsNode, SquareNode, CubeNode, SqrtNode | UnaryFunction$Abs/Square/Cube/SqrtSampler | fused, exact |
| NegMulNode (half/quarter negative) | UnaryFunction$LeakyReLUSampler | fused, exact |
| SqueezeNode | UnaryFunction$SqueezeSampler | fused, exact |
| (log, sign, negate: new in 26.3) | UnaryFunction$Log/Sign/NegateSampler | fused, exact |
| clamp (MaxNode(MinNode)) | ClampFunction$Sampler | fused, exact |
| ConstantNode / ConstantF32Node | ConstantFunction$Sampler | fused, exact |
| BeardifierNode | BinaryFunction$AddBeardifierSampler (private record) | leaf (not fused) |
| CacheLikeNode (cache_2d, cache_once, flat_cache, interpolated, cell cache) | CachingDensitySampler, op/InterpolatedFunction, op/CacheFunction | leaf; next part |
| RangeChoiceNode | op/RangeChoiceFunction | leaf; next part |
| IntervalSelectNode | op/IntervalSelectFunction | leaf; next part |
| SplineNormalNode / SplineAstNode | op/SplineFunction | leaf; next part |
| YClampedGradientNode | generator/GradientFunction | leaf; next part |
| GenericShiftedNoiseNode, InterpolatedNoiseSamplerNode | generator/NoiseFunction, ShiftNoiseFunction, BlendedNoise | leaf (SIMD in Webcraft); next part only if timing shows a gain |
| EndIslandsNode | generator/EndIslandFunction | leaf; next part |
| FindTopSurfaceNode | op/FindTopSurfaceFunction | leaf; next part |
| (new in 26.3) | op/LerpFunction, op/SliceFunction, op/PowFunction, op/RoundFunction, op/BlendDensityFunction, generator/DistanceToPointFunction | leaf; next part |

Desktop timing (`W2-dfc-test.log`, HotSpot after a warm-up pass, 8 trees per op, 400k sampleValue calls): compiled /
26.3 ratio 0.57 (Sub) to 0.75 (ConstDiv, Log), all 24 ops below 1. This is not the browser number: Webcraft's JVM and
its SIMD kernels are not in it.

**Plan for the rest (follow-up item):**
1. Browser timing per op (the in-place `DFC timing` log) once a C2ME world generates; keep fusion only where it wins.
2. Fuse the next ops into sampleValue in this order: RangeChoice, Clamp-like selects (IntervalSelect), Gradient, Spline
   (C2ME's spline emitter, 26.3 SplineFunction's float math), FindTopSurface, Lerp/Slice/Pow/Round. Each: copy 26.3's
   sampleValue float sequence exactly, add its case to DfcTest.
3. sampleVolume fusion: 26.3's Min/Max/Mul volume code samples the right side only over a Y slice (`web263SliceY`), so
   a fused loop must make the same slice decision to stay bit-exact (0 * -x gives -0 where the slice is sampled, +0
   where it is not). Write it per op from 26.3's code, test against `sampleVolume` with special values.
4. The 26.2 pieces this replaces (AST, emitters, MixinChunkNoiseSampler*, equality mixins, base noise accessors) stay
   unused; their audit rows are "open (step 5 follow-up)" until the plan is through.
5. C2ME natives-math: C2ME loads its x86_64/aarch64 native library through java.lang.foreign and turns the module off
   when none loads (`ModuleEntryPoint.enabled`). The browser's own version would be a WASM build of the same kernels
   bound through Webcraft's JS bridge; Webcraft's SIMD kernels already cover PerlinNoise, NoiseStack, ShiftedXz,
   Aquifer, Beardifier and BiomeManager.

## X-audit rows (`logs\audit-rows-status.tsv`)

Rows 363 (c2me 246, zmatcomp 94, zfastnoise 16, zfastsurface 7). Status counts: ported (W2) 68; superseded 65 (helper
or nested classes the ported mixins no longer load); not applicable 20 (Lithostitched / Tectonic integrations and the
OpenCL binding, none of those mods is in the pack); static false positive 3 (C2ME MixinSquared handler on VMP, resolved
at runtime; C2ME instrumentation method list whose first target exists); already in 26.3 2; open (step 5 follow-up)
204 (C2ME 26.2 DFC classes 135, base noise accessors 40, natives-math 29); open (decision) 1.

The open decision: C2ME base `client.taskredir.MixinChunkRenderingDataPreparer` redirects the executor of
`SectionOcclusionGraph.scheduleFullUpdate`'s CompletableFuture.runAsync. v30 runs the full update incrementally on the
render thread (startFullUpdate / PendingFullUpdate) and has no runAsync to redirect; moving the update onto C2ME's
executor would change Webcraft's renderer design.

## Left (next steps; nothing was dropped)

1. **C2ME world generation in the browser stops** after "Selecting global world spawn..." with no further log. Not the
   DFC (d2 has no DFC entries) and not the other 5 mods (d3 loads). With only C2ME's worldgen modules (d6) the world
   loads, so the stop is in C2ME's 10 non-worldgen modules: chunk-system, opts-scheduling, threading-lighting,
   fixes-general-threading, notickvd, fixes-worldgen-threading, and the IO set (fixes-chunkio-threading, opts-chunkio,
   rewrites-chunk-serializer, rewrites-chunkio). Dropping any one of chunk-system, scheduling, lighting,
   worldgen-threading, the IO set, or general-threading + notickvd still stops (d5, d7-d11), so **at least two of these
   modules stop it independently**: d12 and d13 show one in each group, {IO set, fixes-worldgen-threading} and {chunk-system, opts-scheduling, threading-lighting, fixes-general-threading, notickvd}. Candidates from the code:
   - Mixin instance-field initializers: zmatcomp's showed that Webcraft does not run them (run c2). C2ME relies on them
     in opts-scheduling `MixinChunkHolder` (`c2me$scheduledLightUndirty = new AtomicBoolean`, used on every light
     update), fixes-worldgen-threading `MixinStructureStart.referencesAtomic`, temple/fortress/stronghold piece flags,
     base `MixinThreadedAnvilChunkStorage.c2me$schedulingManager`, rewrites-chunk-system `MixinProtoChunk` futures and
     `MixinServerChunkManager` pools. A null there throws inside a chunk future, which would stop generation with no
     log. This is the same engine gap as the world-loading task's next step 1 (methods/members that class mixins add
     to early-defined classes are not installed); fixing it there, once, covers every mod. Recommended owner: the
     world-loading task (its `030-accessor-ifaces.json` pass already installs Mixin's output for early classes).
   - Threads: threading-lighting gives the light ConsecutiveExecutor its own ThreadPoolExecutor, rewrites-chunkio runs
     a `C2MEStorageThread` loop, fixes-general-threading throws when `Thread.currentThread()` is not the server thread
     object (Webcraft's server runs in a worker realm).
   Next: a Java stack of the server worker while it waits (a JS-side dump hook in Webcraft's
   server realm), then one port per culprit, tested one per hold.
2. Step 5 plan above (browser timing first; it needs a C2ME world that generates).
3. zmatcomp's compiled path in the browser: in a 169-chunk world no program shape reached 256 uses, so only the
   interpreter ran (`Compiled ... surface rule programs` never logged). The ASM writer is checked on the desktop; in
   the browser it needs a longer flight or a test config with a low `MAX_INVOCATIONS_BEFORE_COMPILE`
   (`config\zmatcomp.mixin.toml`).
4. Open decision: C2ME taskredir (above).

## Lock and process notes

- 21:10: `lock.py` treated a live lock as dead: it checked the holder pid with OpenProcess, which fails with
  ACCESS_DENIED for a live process of another session (pidcheck.py: pid 4 old=dead, new=alive). That removed the
  world-loading task's live locks at 20:05:51 and 20:59:29. Fixed in W2 and W copies: a pid is dead only when tasklist
  shows no process with it (asked twice, same line), no break by age, release only removes this holder's own line,
  every removal and release is logged in `locks\lock-events.log`.
- 23:05 conductor rule: one test per hold, 10 minutes without the lock after each release (`heavy.ps1`). Stalled drives
  were stopped as soon as the stall was clear (c1, d1, d2, d4) so the lock went back sooner.
- 23:36 conductor rule, in since 2026-12-25 11:45: `lock.py` takes the lock only with >= 6 GB free RAM and >= 8 GB
  commit free (GlobalMemoryStatusEx ullAvailPageFile, same number as Win32_OperatingSystem.FreeVirtualMemory);
  `heavy.ps1` runs the step as a child process, checks commit free every 2 minutes and below 2 GB kills the step's
  process tree (browser included), writes `<log>.void` and releases. No run was voided.
- 2026-12-25: after the restart each run waits for the 10-minute gap from the last `W released own lock` line
  (`run-d10.ps1` onward read it from `locks\lock-events.log`).
- All headless Chrome started by these runs closed (heavy.ps1 reports leftovers; none reported).

## Not checked / risks

- zmatcomp's hidden-class path and the DFC classes have not run in a browser world (above). In every browser run the
  DFC hook loaded `BytecodeGen` but logged no compiled tree (d6 before the root-record rebuild; d12/d13 stop before
  any log), so the DFC's browser behaviour and timing are unmeasured.
- `heavy.ps1`'s commit-free watchdog (kill the step below 2 GB) was never triggered, so its kill path is untested.
- The surface comparison counts only positions where both saves hold a surface-rule block; feature noise sets its
  floor (about 500 positions in 169 chunks).
- C2ME's chunk serializer is a recompiled decompile (Vineflower) with two changes; it saves only C2ME worlds, which do
  not generate yet, so it is untested in a world.

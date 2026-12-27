# C11: C2ME's per-chunk density-function (DFC) layer rewritten for 26.3 (item it_3e263515)

Written 2026-12-27 (started about 8:15 AM PST). **Static work only: no browser run, no Chrome, no preview built.**
`C11` = this folder. `P` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c11` (19 port entries).
`E90` = `handover\LO1-leftout-mixins\eng90\engine-classes` (beta.90). `E93` = `handover\B8-b93\eng93\engine-classes` (beta.93).

## Result

- All **16 dfc/base mixins of the brief** are ported to 26.3 as real ports (17 mixin classes counting the 26.2
  `MixinChunkNoiseSampler1`, which was listed separately), plus the 3 C2ME classes they need re-shaped for 26.3
  (`IFastCacheLike`, `ICompiledCachingAwareVisitor`, `DelegatingBlendingCachingAwareVisitor`) = **19 entries** in `P`.
- **1 mixin of the brief is not registered anywhere and stays as C2ME ships it**: natives `lithostitched.MixinFastNoiseConfig`
  (table "Not registered" below, with the evidence). Per the 8:2x AM steering, nothing else changes for it.
- Static checks pass on **beta.93 and beta.90**: compile (both engines give byte-identical classes), C11 StrictCheck `missing total 0`
  (both), task C's FitCheck 16/16 `OK` (both), ASM BasicVerifier 19/19 `OK`, clash check 0 clashes over 16 port roots (1,549
  entries, including C8/C9/C10/C12 and W2/W3), reapply dry runs rc 0 on b93-1 and b90-6 inputs, normal and -lithium
  (`ports 637` = 618 + 19).
- **Density equality, offline (desktop JVM, Webcraft's 26.3 classes):** C11's layer vs 26.3's own path, 3 seeds x 4 chunks,
  **9,874,224 bit-exact checks, 0 mismatches, 0 NaN pairs** on beta.90 and the same on beta.93 (`dfc-test-b90.log`, `dfc-test-b93.log`).

## Registration check (steering, 2026-12-27)

`c2me-opts-dfc.mixins.json` (opts-dfc jar) lists all 20 dfc mixins, among them every dfc mixin of this item:
MixinChunkNoiseSampler, MixinChunkNoiseSampler1, ...Cache2D, ...CacheOnce, ...CellCache, ...DensityInterpolator, ...FlatCache,
MixinDensityFunctionVisitorWrapper, MixinDFTBinaryOperation, MixinDFTWrapping, equality.MixinDensityFunctionNoise,
equality.MixinDFTEndIslands, equality.MixinPerlinNoiseSampler. `c2me-base.mixins.json` lists access.IChunkNoiseSamplerDensityInterpolator,
access.IDensityFunctionTypesEndIslands, access.IPerlinNoiseSampler. So all of these get the full port.

### Not registered (stays as C2ME ships it)

| Mixin | Evidence |
|---|---|
| opts-natives-math `lithostitched.MixinFastNoiseConfig` (`@Pseudo`, target `dev/worldgen/lithostitched/.../FastNoiseConfig`) | `c2me-opts-natives-math.mixins.json` lists only MixinBiomeAccess, MixinDFTypesEndIslands, MixinDoublePerlinNoiseSampler, MixinInterpolatedNoiseSampler. No json in any of the 24 C2ME module jars mentions `FastNoiseConfig` or `lithostitched` (scan of every `*.json` in `scratch-c8\c2me\c2me*.jar`). `ModuleMixinPlugin.getMixins()` returns `null` (Vineflower of the base jar's class). Lithostitched is not among the 140 jars of `input_mods`. So it never runs on a normal PC either. |

## Design: C2ME's per-chunk DFC layer on 26.3

26.2 (what C2ME was written for): every `NoiseChunk` copied the noise router (`mapAll` with a Visitor at 7 sites), wrapped caches and
interpolators in per-chunk objects (`Cache2D`, `CacheOnce`, `FlatCache`, `CacheAllInCell`, `NoiseInterpolator`, `Marker`), and stepped the
interpolators per block (`updateForY/X/Z`, `swapSlices`). C2ME compiled the router once in RandomState and hooked all of these.

26.3 (read from E90 and E93 with javap + Vineflower, `C11\dec263\out`): a DensityFunction is a definition. `DensityFunctionCompiler`
(one per RandomState) compiles each function once into a tree of `DensitySampler` records (`getSampler`, cache dedupe into
`PreparedCache` -> `CachingDensitySampler`). A NoiseChunk only builds a `SamplerContext` (user fields: beardifier, blender; its
buffer pool; cache cells) and gets the bound set `RandomState.samplersWithContext(context)`. `InterpolatedFunction$Sampler`
interpolates whole volumes itself. W2/W3's `c2me-dfc-MixinNoiseConfig` + `BytecodeGen` already run C2ME's compiler on
`DensityFunctionCompiler.optimizeAndCompile` and `prepareCache` (compile once, reuse everywhere). C11 does not touch them.

C11 puts the per-chunk half of C2ME's layer where 26.3 keeps per-chunk state:

1. **Per-chunk bound set** (`DelegatingBlendingCachingAwareVisitor`, 26.2: the per-chunk visitor wrapper). `MixinChunkNoiseSampler`
   wraps the one 26.3 site, `RandomState.samplersWithContext` in `NoiseChunk.<init>`, so `NoiseChunk.cachingSamplers` (used by the
   aquifer, `doFill`, `buildSurface`, the carvers, `getBaseHeight`'s column) is C2ME's set:
   - **dedupe per chunk:** one `DensitySampler.Bound` per function per chunk (identity map, as C2ME's `Reference2ReferenceOpenHashMap`);
     26.3 looks the sampler up and allocates a new Bound on every `get`.
   - **blending flag:** `c2me$isBlendingEnabled` = the context carries `Blender.CONTEXT_KEY`.
   - **compiled final-final density reused:** `@Inject <init> RETURN` hands the router's `finalDensity` and
     `c2me$getFinalFinalDensity()` (C9's MixinNoiseRouter) to the set; every request for finalDensity is answered with the final-final
     density's single binding (in 26.3 that is finalDensity itself, which already holds the beardifier term, unless a C2ME caller set another).
   - **interpolation-loop guard:** `@Inject close() HEAD`; after close no new binding may be created (`IllegalStateException`,
     C2ME's message adapted), because the chunk's buffer pool is back in RandomState. Bindings made before close keep working.
2. **Interpolator cell state** (26.2 `NoiseInterpolator.noise000..noise111`, stepped by C2ME's fast loop): `InterpolatedFunction$Sampler.sampleValue`
   for a block that is not a cell corner samples the input's 2x2x2 corner volume on every call in 26.3. `MixinChunkNoiseSamplerDensityInterpolator`
   keeps the last cell's eight corners per sampler, per SamplerContext (= per chunk) and per thread and lerps from them while blocks stay in
   that cell: same corner `sampleVolume` call, same `Mth.lerp3` arguments. Corner blocks keep 26.3's path.
3. **cache_once memory for contexts without cache cells**: `SamplerContext.sampleValueCached / sampleVolumeCached` recompute the input on
   every call when the context was built without `enableCaches()` (`EMPTY_UNCACHED` and the like). `MixinChunkNoiseSamplerCacheOnce` gives
   those contexts C2ME's last-position value (from `input.sampleValue`) and last-volume array (exact same volume, from `input.sampleVolume`)
   per cache id, per thread. Contexts with cache cells run 26.3's code unchanged.
4. **Ducks re-typed for 26.3** and implemented by the 26.3 classes that replaced the 26.2 wrappers (`IFastCacheLike` on CacheFunction,
   PreparedCache, CachingDensitySampler, SamplerContext$CacheCell, InterpolatedFunction$Sampler; coordinate filling on DensityVolume and
   NoiseChunk; DfcObjectCache per NoiseChunk, created on first use because Webcraft does not run a mixin's field initializers).
5. **Value equality** for the 26.3 holders of the noises C2ME compared (PerlinNoise, NoiseFunction$Sampler, EndIslandFunction$Sampler),
   next to C9's NormalNoise / BlendedNoise / NoiseStack / SimplexNoise equality.

Exactness rule used throughout: a C11 path may only reuse a value that came from the **same** 26.3 call it replaces (same sampler, same
context, same coordinates or volume). It never swaps a `sampleValue` result for a `sampleVolume` one (C2ME 26.2 did in CacheOnce; C11 drops
that one lookup and says so in the code), so a mismatch between Webcraft's SIMD volume paths and scalar paths cannot leak in.

## One row per mixin

Target count = members/injection points that resolve exactly (name + descriptor; @Inject/@WrapOperation: method found, handler arguments
match, INVOKE site present) in Webcraft's port class / Mojang's 26.3 class (`strictcheck-b93.txt`, `strictcheck.txt`; "-" = Webcraft has no
port class, only Mojang's class runs). beta.93 and beta.90 counts are identical; every target class is byte-identical between the two engines.

| # | Mixin | 26.3 target | Port file (`P\`) | b93 port / Mojang | b90 port / Mojang | What runs (26.2 job -> 26.3) | Status |
|---|---|---|---|---|---|---|---|
| 1 | opts-dfc `MixinChunkNoiseSampler` (3 ducks, 9 injectors) | `NoiseChunk` | `C11-C2ME-dfc-MixinChunkNoiseSampler.json` | 12 / 12 | 12 / 12 | modifyVisitor1+2 (7 mapAll sites in 26.2) -> `@WrapOperation` on the single 26.3 site `RandomState.samplersWithContext` in `<init>` (x1) = per-chunk dedupe + blending flag; wrapFinalFinalDensity0..3 -> `@Inject <init> RETURN` (final-final density binding); protectInterpolationLoop -> `@Inject close HEAD` (guard); `@Overwrite updateForY/X/Z, swapSlices` -> 26.3 has neither methods nor interpolator list, the per-cell state lives in row 6; ducks IDfcObjectCacheCapable / ICoordinatesFilling / IPreloadedCoordinates on the chunk's DensityVolume | ported |
| 2 | opts-dfc `MixinChunkNoiseSampler1` | `DensityVolume` (26.2 `NoiseChunk$1`, the cell-column provider) | `C11-C2ME-dfc-MixinChunkNoiseSampler1.json` | - / 6 | - / 6 | ICoordinatesFilling: x/y/z of every point in 26.3's index order (y fastest, then x, then z); row 1 fills its preloaded arrays through it | ported |
| 3 | opts-dfc `MixinChunkNoiseSamplerCache2D` | `DensityFunctionCompiler$PreparedCache` | `C11-C2ME-dfc-MixinChunkNoiseSamplerCache2D.json` | - / 7 | - / 7 | IFastCacheLike (26.2 mixin had no injector): delegate = compiled caching sampler, withDelegate = same id/range/axes around another sampler, describes `cache_2d` when the input has no Y axis | ported |
| 4 | opts-dfc `MixinChunkNoiseSamplerCacheOnce` | `SamplerContext` (Webcraft port) | `C11-C2ME-dfc-MixinChunkNoiseSamplerCacheOnce.json` | 5 / 5 | 5 / 5 | wrapSample -> `@Inject sampleValueCached HEAD`, wrapFill -> `@Inject sampleVolumeCached HEAD`: C2ME's last value / last array for contexts without cache cells (design 3) | ported |
| 5 | opts-dfc `MixinChunkNoiseSamplerCellCache` | `CachingDensitySampler` | `C11-C2ME-dfc-MixinChunkNoiseSamplerCellCache.json` | - / 5 | - / 5 | IFastCacheLike: delegate = compiled input, withDelegate = same cache id around another input. Its 26.2 wrapSample (answer a block of the current cell from the cell's filled values) is what 26.3's `SamplerContext.sampleValueCached` already does after its last-value check (`cell.volume.indexOfBlock` -> `cell.buffer.get`); a C2ME handler would be that same code in the same order (moving the buffer read first would mix sampleVolume and sampleValue results), so no second copy is injected. The read itself is exposed as C2ME code on the cell (row 7) | ported (see note) |
| 6 | opts-dfc `MixinChunkNoiseSamplerDensityInterpolator` | `InterpolatedFunction$Sampler` (Webcraft port) | `C11-C2ME-dfc-MixinChunkNoiseSamplerDensityInterpolator.json` | 9 / 9 | 9 / 9 | wrapSample -> `@Inject sampleValue HEAD cancellable`: C2ME's cell corner state (design 2); IFastCacheLike (delegate = input; withDelegate = same record around another input) | ported |
| 7 | opts-dfc `MixinChunkNoiseSamplerFlatCache` | `SamplerContext$CacheCell` (Webcraft port) | `C11-C2ME-dfc-MixinChunkNoiseSamplerFlatCache.json` | 6 / 6 | 6 / 6 | IFastCacheLike (26.2 mixin had no injector): `c2me$getCached(x,y,z)` and `(buffer, volume)` read the cell's filled values without computing (as 26.3 reads them); delegate = buffer; withDelegate throws (a cell is refilled by sampleVolumeCached) | ported |
| 8 | opts-dfc `MixinDFTBinaryOperation` | `BinaryFunction$AddSampler` (Webcraft port) | `C11-C2ME-dfc-MixinDFTBinaryOperation.json` | 12 / 12 | 12 / 12 | wrapFill -> `@Inject sampleVolume HEAD cancellable`: left into the output, right into a scratch buffer of the context's arena (= the chunk's pool, 26.2's DfcObjectCache role), element-wise float add in 26.3's order | ported |
| 9 | opts-dfc `MixinDFTWrapping` | `CacheFunction` (26.2 `DensityFunctions$Marker`) | `C11-C2ME-dfc-MixinDFTWrapping.json` | - / 8 | - / 8 | IFastCacheLike; `@Overwrite rewriteChildren` (26.3's mapAll) rebuilds through `c2me$withDelegate` as 26.2's mapAll overwrite did | ported |
| 10 | opts-dfc `MixinDensityFunctionVisitorWrapper` | `DensityFunctionCompiler$1` (26.2 `DensityFunction$1RecursiveVisitor`) | `C11-C2ME-dfc-MixinDensityFunctionVisitorWrapper.json` | - / 2 | - / 2 | IBlendingAwareVisitor (false: the rule runs once per RandomState; 26.3 blends per chunk through context fields) and ICompiledCachingAwareVisitor (resolve through the compiler's own rewrite / cache dedupe) | ported |
| 11 | opts-dfc `equality.MixinDFTEndIslands` | `EndIslandFunction$Sampler` | `C11-C2ME-dfc-eq-MixinDFTEndIslands.json` | - / 3 | - / 3 | `@Overwrite equals/hashCode` over islandNoise (26.3 moved the noise from the function into its sampler) | ported |
| 12 | opts-dfc `equality.MixinDensityFunctionNoise` | `NoiseFunction$Sampler` (Webcraft port) | `C11-C2ME-dfc-eq-MixinDensityFunctionNoise.json` | 5 / 5 | 5 / 5 | `@Overwrite equals/hashCode` over the instantiated noise; xzScale and yScale compared too (they are part of the 26.3 sampler; without them two samplers with other scales would merge) | ported |
| 13 | opts-dfc `equality.MixinPerlinNoiseSampler` | `PerlinNoise` (Webcraft port; state in `GradientNoise`) | `C11-C2ME-dfc-eq-MixinPerlinNoiseSampler.json` | 13 / 13 | 13 / 13 | equals/hashCode over perms + offsetX/Y/Z (mixin extends GradientNoise, as C9's SimplexNoise). Only plain PerlinNoise objects: 26.3's subclass SmearedPerlinNoise has a field the mixin cannot see (fudgeYScale), so it keeps identity equality | ported |
| 14 | base `access.IChunkNoiseSamplerDensityInterpolator` | `InterpolatedFunction$Sampler` | `C11-C2ME-IChunkNoiseSamplerDensityInterpolator.json` | 2 / 2 | 2 / 2 | invokers for 26.3's interpolation loops `sampleWithBlockStep`, `sampleWithNonBlockStep` (26.2: per-block `updateFor*`, `swapSlices`) | ported |
| 15 | base `access.IDensityFunctionTypesEndIslands` | `EndIslandFunction$Sampler` | `C11-C2ME-IDensityFunctionTypesEndIslands.json` | - / 1 | - / 1 | `getSampler()` -> `islandNoise` (same type, same method) | ported |
| 16 | base `access.IPerlinNoiseSampler` | `GradientNoise` | `C11-C2ME-IPerlinNoiseSampler.json` | - / 1 | - / 1 | `getPermutation()` -> `perms` (byte[], as 26.2). Same accessor as C9's ISimplexNoiseSampler on the same class; Sponge Mixin merges accessors with the same name, descriptor and field target (`MixinApplicatorStandard.mergeMethod`: equal `target` -> already applied), so both interfaces work | ported |
| 17 | natives `lithostitched.MixinFastNoiseConfig` | - | - | - | - | not registered in any C2ME mixin config, target mod not in the pack (table above) | stays as shipped |

Supporting entries (C2ME classes the ported mixins use, re-typed for 26.3):

| Class | Port file | What changed |
|---|---|---|
| `common.ducks.IFastCacheLike` | `C11-C2ME-dfc-IFastCacheLike.json` | no longer extends 26.2 `levelgen.DensityFunction`; delegates typed Object (definition or sampler); reads `c2me$getCached(x,y,z)` / `(DensityBuffer, DensityVolume)` default to "not held" (Float.NaN / false); 26.2 write methods removed (26.3 caches fill themselves) |
| `common.ducks.ICompiledCachingAwareVisitor` | `C11-C2ME-dfc-ICompiledCachingAwareVisitor.json` | `DensityFunction c2me$visitIfAbsent(DensityFunction)` (26.2: CompiledEntry + ArgumentVisitor, 26.2-only types) |
| `common.gen.DelegatingBlendingCachingAwareVisitor` | `C11-C2ME-dfc-DelegatingBlendingCachingAwareVisitor.json` | now the 26.3 per-chunk `DensitySamplerSet` (design 1) + the static cell / cache_once state used by rows 4 and 6 (a source port cannot add a class) |

Other C2ME users of the re-typed ducks (javap of every class in the opts-dfc, base and natives jars): only 26.2 DFC classes that no 26.3
code loads (McToAst, CacheLikeNode, CacheElimination, FoldConstants, DotGenRegistry, BytecodeGen$Context, CacheLikeNodeBytecodeEmitter,
AbstractCompiledDensityFunction, EachApplierVanillaInterface, CompiledDensityFunction, SubCompiledDensityFunction). W3's BytecodeGen
port imports none of them. `IPerlinNoiseSampler.getPermutation()` keeps its 26.2 signature for natives `BindingsTemplate` (the natives task).

## Density-equality test (offline, desktop JVM)

`C11\tools\DfcLayerTest.java`, run by `C11\tools\dfc-test.ps1 [-Eng <engine-classes> -Tag <b90|b93>]`. Classpath: C11 classes, Webcraft
port classes, Webcraft engine classes, then an unsigned copy of the 26.3 server jar (`tools\server-26.3-unsigned.jar`, only to fill
classes Webcraft trimmed, for `Bootstrap.bootStrap()`) and launcher libraries (`tools\testlibs.txt`). Port classes come first, so
Webcraft's InterpolatedFunction / SamplerContext / BinaryFunction / NoiseFunction ports are what runs.

Trees: overworld-shaped functions from 26.3 `DensityFunctions` (shift_a/shift_b caches, shifted 2D noises, y-clamped gradient, cached
depth, 3D cave noise, mul/add/square, clamp, `interpolated(...,4,8)` and `(...,4,4)`, squeeze, min/max, end outer islands), compiled by
26.3's own `DensityFunctionCompiler`. Seeds -896190203255285755, 0, 20261227; 4 random chunks each (16 x 384 x 16 from y -64).
Bit-exact (`Float.floatToRawIntBits`) comparisons of 26.3's own path vs C11's:

- A. per-chunk set (RandomState$2-style `getSampler(f).bind(ctx)` vs C11's set around it, chunk contexts built like NoiseChunk's):
  whole-chunk `sampleVolume` and random `sampleValue` of 8 functions; one Bound per function; final-final mapping with the same instance
  and with a separately built equal tree; closed guard (old binding served, new one refused).
- B. `InterpolatedFunction$Sampler.sampleValue` vs C11's cell state, random walks with repeats in the same cell, on chunk contexts warmed by
  the chunk volume (as doFill does) and on `EMPTY_UNCACHED`.
- C. cache inputs on `EMPTY_UNCACHED`: `input.sampleValue` / `input.sampleVolume` every call vs C11's cache_once memory.

| Engine | Result |
|---|---|
| beta.90 (`dfc-test-b90.log`) | seeds 3, chunks 12, checks 9,874,224, NaN pairs 0, mismatches 0: **ALL EQUAL** |
| beta.93 (`dfc-test-b93.log`) | seeds 3, chunks 12, checks 9,874,224, NaN pairs 0, mismatches 0: **ALL EQUAL** |

Not covered by the test (mixin bodies cannot run without a Mixin runtime; they are short and reviewed by hand): row 8's add loop (same
float add in the same order as 26.3's), the equality overwrites (rows 11-13), coordinate filling (rows 1-2), the duck bodies.

## Static checks

| Check | Tool / evidence | Result |
|---|---|---|
| compile | `tools\build.ps1` (javac --release 25; compile-only stubs `stubs\` for the private 26.3 records PreparedCache, InterpolatedFunction$Sampler and SamplerContext$CacheCell, never shipped) | rc 0, 19 classes on E90; same 19 on E93, byte-identical (`classes93`) |
| exact target check | `tools\StrictCheck.java` (C9's, extended: string targets, @Shadow methods, @WrapOperation INVOKE site and handler args, CallbackInfoReturnable for non-void targets, MC fields/types/calls in bodies and in plain classes) -> `strictcheck.txt`, `strictcheck-b93.txt` | `missing total 0` both |
| second fit check | task C's `FitCheck` over `tools\c11-ports.jar` (engine + `server-26.3-inner.jar`, B90 gpu relocations) -> `fitcheck-b90.txt`, `fitcheck-b93.txt` | 16/16 mixins `OK` both |
| bytecode verify | ASM BasicVerifier (`tools\Verify.java`) -> `verify.txt` | 19 OK, 0 FAIL |
| clash | `tools\clash.py` over B6/B7/B8/B90 p1/P90-4 ports, W2/W3 entries, webcraft-C `ports*` (C8, C9, C10, C12, ...) -> `clash.txt` | 0 clashes (1,549 entries scanned) |
| target classes b90 vs b93 | sha256 of every 26.3 target class (port and Mojang) | all identical |
| reapply dry run, beta.93 | `tools\dryrun.py [L]` = B8's b93-1 inputs with `P` first -> `dryrun.log`, `dryrunL.log` | rc 0, `ports 637`, `recipes 148` / `149`, `syntax check: ok 9 scripts`, nothing written |
| reapply dry run, beta.90 | `tools\dryrun90.py [L]` = C9's b90-6 inputs + `P` + ports-c9-b90 -> `dryrun90.log`, `dryrun90L.log` | rc 0, `ports 637`, `recipes 148` / `149`, ok, nothing written |

## Order to apply

Add `P` as one more port folder; no recipe. No class of `P` is in another entry, so folder order does not change what applies (reapply keeps
the first entry per original class; `P` was put first in the dry runs). Ship the 19 together: the mixins implement the re-typed ducks, and
rows 4 and 6 call `DelegatingBlendingCachingAwareVisitor`. Keep C9's `ports-c9-b90` (B8: `ports\04-c9`) in the build: row 1 reads C9's
`NoiseRouterExtension` (if C9's MixinNoiseRouter is missing, row 1 skips the final-final mapping instead of failing). W2/W3's
`c2me-dfc-MixinNoiseConfig` / `c2me-dfc-BytecodeGen` stay as they are.

## Risks and what a browser run should look for

- No run: whether each mixin applies in Webcraft's loader is not proven. In the first log the C2ME lines for these 16 should not say
  "left out" or "Pruned". Webcraft's injector pruner rules (LO1) were not checked on these classes.
- Mixins add interfaces to `DensityVolume`, `SamplerContext`, `GradientNoise`, `CacheFunction` and the private records. If Webcraft defines
  any of these before mods load (the world-loading task's early-class gap), the interface would be missing; the ported code only casts
  to a duck where the duck's own mixin applies (row 1 -> row 2 `ICoordinatesFilling`, only when C2ME code asks for coordinates).
- Rows 4 and 6 add a CallbackInfoReturnable per call on `sampleValueCached` / `InterpolatedFunction$Sampler.sampleValue` (Mixin's cost).
  Row 6 saves a 2x2x2 sampleVolume per repeated cell; row 4 only acts on contexts without cache cells. Browser timing is unmeasured.
- Row 6 keeps, per thread, one SamplerContext reference per interpolated sampler (small; released when the thread samples another chunk).
- Row 1's guard throws if anything creates a new binding on a NoiseChunk after `close()`. Every 26.3 / Webcraft caller found
  (`NoiseBasedChunkGenerator`, Aquifer, MaterialSystem) uses the set inside the chunk's try-with-resources.
- Row 13: value equality on PerlinNoise makes value-equal noises merge in hash maps (output identical); SmearedPerlinNoise keeps identity.

Not checked: behaviour in a world, browser timing, the mixin bodies of rows 1-2, 7-13 by an executed test (static checks only).

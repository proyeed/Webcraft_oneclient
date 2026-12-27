# C9: C2ME worldgen mixins as real 26.3 ports for Webcraft beta.90 (item it_2b67ec68)

Written 2026-12-27 about 8:15 AM PST. **Static work only: no browser run, no preview built.**
`C9` = this folder. `P` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c9-b90` (the port entries).
`E90` = beta.90 engine classes `handover\LO1-leftout-mixins\eng90\engine-classes`. `E93` = `handover\B8-b93\eng93\engine-classes`.

## Result

The b90-5 log (`LO1\logs\lo6.console.log`, the same set as b90-4) lists **16 C2ME mixins left out**. **13 are ported here** (14 entries, because
MixinNoiseRouter needs its duck interface ported too). **3 are not ported** (MixinChunkNoiseSampler and the two natives-math noise samplers), for the reasons in "Not ported".
All 14 entries pass every static check below on beta.90 and on beta.93.

## The 26.2 -> 26.3 noise mapping the ports use (read from E90, javap + Vineflower)

| 26.2 (what C2ME was written for) | 26.3 |
|---|---|
| `ImprovedNoise` (one octave: `p` byte[], `xo/yo/zo`) | `PerlinNoise extends GradientNoise` (`perms` byte[], `offsetX/Y/Z`), float math |
| `PerlinNoise` (octaves: `noiseLevels`, `amplitudes`, `lowestFreqValueFactor/InputFactor`) | `NoiseStack` (`Layer[] layers`, each layer = noise, frequency, amplitude) |
| `NormalNoise` sampler (`first`, `second`, `valueFactor`) | `NormalNoise` is the definition (`parameters`, `octaves`, `normalizationFactor`); `create(RandomSource)` builds a NoiseStack with each octave twice (f and f*1.0181268882175227), amplitude normalizationFactor*octave.amplitude |
| `SimplexNoise` (`p` int[], `xo/yo/zo`) | `SimplexNoise extends GradientNoise` (`perms`, `offsetX/Y/Z`) |
| `BlendedNoise` (3 PerlinNoise fields + scales) | record of 5 scales; the 3 stacks are `BlendedNoise.FbmSet` from `createFbmSet(RandomSource)`; `xzMultiplier()/yMultiplier()` are private methods; `maxValue` is `range()` |
| `NoiseChunk` per-cell interpolation loop (cell fields, interpolators, `wrapNew`, `updateForX/Y/Z`) | `NoiseChunk(randomState, volume, aquifer, bufferPool, cachingSamplers[, samplerContext port only])`: one `DensityVolume` sampled in one pass; samplers bound per chunk by `RandomState.samplersWithContext` |
| `NoiseRouter.mapAll(Visitor)` per chunk | no mapAll; the router is never copied; `finalDensity` already contains `DensityFunctions.beardifier()` (NoiseRouterData) |
| `BiomeManager.noiseBiomeSource` = `BiomeManager$NoiseBiomeSource`; zoom loop in `getBiome(BlockPos)` | `BiomeResolver` (same `getNoiseBiome(III)`); loop in `getBiome(int,int,int)`, `getBiome(BlockPos)` only delegates |

## One row per C2ME worldgen mixin

Target-count = members that resolve exactly (name + descriptor) in Webcraft's port class / Mojang's 26.3 class (`C9\strictcheck.txt`; "-" = Webcraft has no port class, so only Mojang's class runs).

| # | Mixin (left out in b90-4) | 26.3 target | What the port does | Port file (`P\`) | Target-count port / Mojang | Status |
|---|---|---|---|---|---|---|
| 1 | base `access.IBlendingData` | `BlendingData` | `heights` accessor typed `float[]` (26.2 `double[]`), `areaWithOldGeneration` as before | `C9-C2ME-IBlendingData.json` | - / 2 of 2 | ported |
| 2 | base `access.INoiseChunkGenerator` | `NoiseBasedChunkGenerator` | `createNoiseChunk` invoker with 26.3's 5th `NoiseSettings` argument; `globalFluidPicker` accessor | `C9-C2ME-INoiseChunkGenerator.json` | 2 / 2 | ported |
| 3 | base `access.IChunkNoiseSampler` | `NoiseChunk` | accessors for the 26.3 chunk state that replaced the 26.2 cell fields: `randomState`, `volume` (DensityVolume: min/size/step per axis), `aquifer`, `bufferPool`, `cachingSamplers` | `C9-C2ME-IChunkNoiseSampler.json` | 5 / 5 | ported |
| 4 | base `access.ISimplexNoiseSampler` | `GradientNoise` (SimplexNoise's superclass, where 26.3 keeps the table) | `perms` accessor (`byte[]`; 26.2 `p` int[]) | `C9-C2ME-ISimplexNoiseSampler.json` | - / 1 | ported |
| 5 | base `access.IOctavePerlinNoiseSampler` | `NoiseStack` | `layers` accessor (all octave state of 26.3) | `C9-C2ME-IOctavePerlinNoiseSampler.json` | 1 / 1 | ported |
| 6 | base `access.IDoublePerlinNoiseSampler` | `NormalNoise` | `parameters`, `octaves`, `normalizationFactor` (26.2 valueFactor) | `C9-C2ME-IDoublePerlinNoiseSampler.json` | - / 3 | ported |
| 7 | base `access.IInterpolatedNoiseSampler` | `BlendedNoise` | invokers `createFbmSet`, `xzMultiplier`, `yMultiplier`, `range`; accessors `xzFactor`, `yFactor`, `smearScaleMultiplier`, `xzScale`, `yScale` | `C9-C2ME-IInterpolatedNoiseSampler.json` | - / 9 | ported |
| 8 | opts-dfc `equality.MixinDoublePerlinNoiseSampler` | `NormalNoise` | value equals/hashCode over `normalizationFactor`, `parameters`, `octaves` | `C9-C2ME-dfc-eq-MixinDoublePerlinNoiseSampler.json` | - / 3 | ported |
| 9 | opts-dfc `equality.MixinInterpolatedNoiseSampler` | `BlendedNoise` | value equals/hashCode over the 5 scales (stacks live in FbmSet, compared through row 10) | `C9-C2ME-dfc-eq-MixinInterpolatedNoiseSampler.json` | - / 5 | ported |
| 10 | opts-dfc `equality.MixinOctavePerlinNoiseSampler` | `NoiseStack` | value equals/hashCode = same class and `Arrays.equals(layers)` (Layer is a record) | `C9-C2ME-dfc-eq-MixinOctavePerlinNoiseSampler.json` | 1 / 1 | ported |
| 11 | opts-dfc `equality.MixinSimplexNoiseSampler` | `SimplexNoise` | same comparison as 26.2 on `perms`, `offsetX/Y/Z`; the mixin extends `GradientNoise` because Mixin cannot @Shadow a superclass field | `C9-C2ME-dfc-eq-MixinSimplexNoiseSampler.json` | - / 13 (body refs, inherited) | ported |
| 12 | opts-dfc `MixinNoiseRouter` | `NoiseRouter` | `@Inject <init> RETURN` (26.3 has no mapAll; every router is built once by its record constructor): sets `c2me$finalFinalDensity = finalDensity` (26.3's finalDensity already holds the beardifier term) and `c2me$originalNoiseRouter = this` (26.3 never replaces the router), unless a C2ME caller set them. Fields, getters, setters as 26.2 | `C9-C2ME-dfc-MixinNoiseRouter.json` + duck `C9-C2ME-dfc-NoiseRouterExtension.json` (26.3 `densityfunction.DensityFunction` type) | - / 2 (shadow `finalDensity`, inject 1 target, handler args match) | ported |
| 13 | opts-natives-math `MixinBiomeAccess` | `BiomeManager` | shadow `noiseBiomeSource` as `BiomeResolver`; `@Overwrite getBiome(III)` with C2ME's native `c2me_natives_biome_access_sample` corner pick (W3: bit-exact with 26.3's loop, 200,000 cases). The natives library loads on b90 (`[W3-FFM] ... installed`, `Detected maximum supported ISA target: GENERIC` in lo6) | `C9-C2ME-natives-MixinBiomeAccess.json` | 4 / 4 | ported |
| 14 | opts-dfc `MixinChunkNoiseSampler` | `NoiseChunk` | - | - | - | **not ported** (below) |
| 15 | opts-natives-math `MixinDoublePerlinNoiseSampler` | (26.3: `NoiseStack` built by NormalNoise.create) | - | - | - | **not ported** (below) |
| 16 | opts-natives-math `MixinInterpolatedNoiseSampler` | (26.3: BlendedNoise's compiled sampler over FbmSet) | - | - | - | **not ported** (below) |

Sources: `C9\src\...` (javac `--release 25` against E90 + C2ME jars + sponge-mixin 0.17.5 + mixinextras, `C9\classpath.txt`).
Compile-only stubs `C9\stubs\` (NoiseStack.Layer and NormalNoise.Parameters/OctaveInfo are private/protected nested records in 26.3); never shipped,
the ported classes reference the real 26.3 classes by name. Entries built by `C9\tools\mkentries.py` (originals taken from the nested module jars of
`input_mods\c2me-fabric-mc26.2-0.4.2-alpha.0.73.jar`).

## Not ported, and exactly why

**14. opts-dfc `MixinChunkNoiseSampler`.** It has 3 duck interfaces (DfcObjectCache, coordinate filling, preloaded coordinate arrays) and 9 injectors:
`protectInterpolationLoop` (@Inject `wrapNew`), `modifyVisitor1/2` (@ModifyArg on `NoiseRouter.mapAll` / `DensityFunction.mapAll` in `<init>` and `cachedClimateSampler`),
`wrapFinalFinalDensity0..3` (@WrapOperation expressions on `cacheAllInCell(add(finalDensity, Beardifier))`), and @Overwrite `updateForX/Y/Z`, `swapSlices`.
None of these 26.2 call sites or methods exist in 26.3's NoiseChunk (FitCheck: 12 shadow fields, wrapNew, cachedClimateSampler and the 4 overwrites absent).
Their jobs are: compile the router's functions once and reuse them per chunk, dedupe per-chunk wrappers, reuse the compiled finalDensity+beardifier, and loop
interpolators fast. In 26.3 that work is done by `RandomState.getSampler` (compile once per function, `DensityFunctionCompiler` cache) and
`samplersWithContext(SamplerContext)` (bind per chunk), which W2's `c2me-dfc-MixinNoiseConfig` port already routes through C2ME's BytecodeGen
(`Applied source compatibility port: c2me-dfc-MixinNoiseConfig` in lo6). No 26.3 site does what each injector's handler expects (a Visitor, a 26.2
DensityFunction expression, an interpolator loop). The ducks could be rebuilt on `volume`, but the only users of the ducks
(`AbstractCompiledDensityFunction`, `EachApplierVanillaInterface`, `MixinChunkNoiseSampler1`, `MixinDFTBinaryOperation`) are 26.2 DFC classes that 26.3's
BytecodeGen port never references. So this one needs a decision: either a ruling on how each injector maps onto the 26.3 compile/bind path, or a
26.3 rewrite of C2ME's per-chunk DFC layer around DensityVolume as its own item.

**15/16. natives-math `MixinDoublePerlinNoiseSampler` (@Overwrite `NormalNoise.getValue(DDD)D`) and `MixinInterpolatedNoiseSampler` (@Inject BlendedNoise's
26.2 constructor, @Overwrite `compute`).** 26.3 has neither method; sampling moved to the NoiseStack that `NormalNoise.create` returns and to BlendedNoise's
compiled sampler. C2ME's native kernels (`c2me_natives_noise_perlin_double`, `c2me_natives_noise_interpolated`) compute 26.2's double-precision
ImprovedNoise; 26.3's PerlinNoise is float math (`float` relative coords, `Mth.smoothstep`/`lerp3` on floats, `perms` byte table). Retargeting the mixins
onto the 26.3 sampling sites without new kernels would give different terrain. A real port needs: new float kernels in C2ME's native C sources, bit-exact
with 26.3 (`-ffp-contract=off`), a wasm rebuild with W3's Zig toolchain, a new version of W3's java.lang.foreign recipe that serves it, new downcalls in
`Bindings` and new data layouts in `BindingsTemplate`, and an offline bit-exact test like W3's biome test. It also overlaps Webcraft's own SIMD hooks on
the same path (`NoiseStack.simdPerlinStackHook`, `PerlinNoise.simdVolumeHook` in the beta.90 port classes). That is a separate line with its own
acceptance, so it is not folded in here.

**C2ME consumers of the re-shaped accessors** (javap of every C2ME class): only `natives_math.common.BindingsTemplate` (26.2 data layouts for the kernels
in 15/16, reached only through 15/16 and the `df.MixinDFT*` mixins) and `natives_math.mixin.MixinDFTypesEndIslands` (its target does not exist in 26.3).
No class that runs on b90 calls the old accessor descriptors.

**Also not running, not in the 16 (FitCheck `ABSENT`, target class missing in 26.3, so the loader skips them without a left-out line):**
opts-dfc `MixinChunkNoiseSampler1`, `...Cache2D`, `...CacheOnce`, `...CellCache`, `...DensityInterpolator`, `...FlatCache`, `MixinDFTBinaryOperation`,
`MixinDFTWrapping`, `MixinDensityFunctionVisitorWrapper`, `equality.MixinDFTEndIslands`, `equality.MixinDensityFunctionNoise`,
`equality.MixinPerlinNoiseSampler` (26.2 ImprovedNoise = 26.3 PerlinNoise); natives `MixinDFTypesEndIslands`, `df.MixinDFTNoise/Shift/ShiftA/ShiftB`,
`lithostitched.MixinFastNoiseConfig`; base `IChunkNoiseSamplerDensityInterpolator`, `IDensityFunctionTypesEndIslands`, `IPerlinNoiseSampler`.
Also natives `MixinAquiferSamplerImpl` (NEITHER: shadows fields that another C2ME mixin adds). Listed so the conductor can scope them; untouched here.

## Static checks (all pass)

| Check | Tool / evidence | Result |
|---|---|---|
| compile | javac 25, `C9\classpath.txt` | rc 0, 14 classes |
| exact target check, beta.90 | `C9\tools\StrictCheck.java` -> `C9\strictcheck.txt`: every @Accessor/@Invoker/@Shadow/@Overwrite/@Inject (handler args vs target args) and every inherited field or MC method the bodies use, against the port class and Mojang's class | `missing total 0` |
| exact target check, beta.93 | same, against E93 -> `C9\strictcheck-b93.txt` | `missing total 0` |
| second fit check | task C's `FitCheck` over a jar of the ported classes (E90 + `server-26.3-inner.jar`) -> `C9\fitcheck.txt` | 13 mixins `OK` |
| bytecode verify | ASM BasicVerifier (`scratch-c8\Verify.java`) -> `C9\verify.txt` | 14 OK, 0 FAIL |
| clash with b90-6 ports | `C9\tools\clash.py` (class names of every entry in `B6\ports`, `B90 p1\ports`, `P90-4`, `ports-c8-b90`) -> `C9\clash.txt` | 0 clashes |
| reapply dry run (nothing written) | `C9\tools\dryrun.py` = B6's build6 inputs + `P` first, B90 `reapply.py --dry-run` -> `C9\dryrun.log`, `C9\dryrunL.log` | rc 0; b90-6: `ports 618` (604 + 14), `recipes 148`, `syntax check: ok 9 scripts`; -lithium: `ports 618`, `recipes 149`, ok |

## beta.93 (steering, 2026-12-27)

`handover\B8-b93\HANDOVER.md` did not exist yet at 8:15 AM, so I compared the classes myself: B8's `eng93\engine-classes` against E90 by sha256.
Every target class of these ports is byte-identical on beta.93 (BlendingData, GradientNoise, NoiseStack incl. its port, NormalNoise, BlendedNoise,
SimplexNoise, NoiseRouter, NoiseChunk incl. its port, BiomeManager incl. its port) **except Webcraft's port of `NoiseBasedChunkGenerator`** (changed),
which row 2 (`INoiseChunkGenerator`) touches. Its two members still resolve on beta.93 (`strictcheck-b93.txt`: 2/2 port, 2/2 Mojang).

## Order to apply

Add `P` as one more port folder. No recipe needed. None of the 14 shares a class with another b90-6 entry, so the order among folders does not matter.
Within C9, keep the two dfc router entries together: `C9-C2ME-dfc-NoiseRouterExtension.json` must ship with `C9-C2ME-dfc-MixinNoiseRouter.json`
(the ported mixin implements the 26.3-typed duck). Row 13 needs W3's natives recipe (`40__U1-090-W3-java-lang-foreign.json`, already in b90-6's recipes6).

## Risks and what a browser run should look for

- No run: whether each mixin really applies is not proven. In the first run's log, the 13 "left out" lines for rows 1-13 should be gone, and no new
  `Pruned` line should name them.
- Row 13 overwrites `getBiome(III)` in Webcraft's port class, which replaces Webcraft's per-thread biome position cache with C2ME's native call, as C2ME
  replaces the vanilla body on desktop. Watch biome lookups and speed in the world.
- Rows 8-11 give noises value equality (as C2ME does on 26.2). A HashMap keyed by noise objects now merges equal noises; their output is the same.
- The re-shaped accessors (rows 3-7) change C2ME's interface methods; their only callers are the unported 26.2 natives/DFC classes listed above.

Not checked: Webcraft's injector pruner rules (LO1's PruneCheck) on these classes; behaviour in a world.

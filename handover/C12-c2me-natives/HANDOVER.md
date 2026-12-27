# C12: C2ME natives-math on Minecraft 26.3: new float kernels (wasm), bindings, mixin ports, bit-exact test (item it_1d8e97f0)

Written 2026-12-27 about 8:50 AM PST. **Static and offline work only: no browser run, no Chrome, no preview built.**
`C12` = this folder. `P` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c12` (the port entries).
`E90` = `handover\LO1-leftout-mixins\eng90\engine-classes`, `E93` = `handover\B8-b93\eng93\engine-classes`.

## Result

The 3 natives-math mixins that C2ME registers and that were still left out on 26.3 now have real 26.3 ports:
`MixinDoublePerlinNoiseSampler`, `MixinInterpolatedNoiseSampler`, `MixinDFTypesEndIslands` (MixinBiomeAccess, the 4th
registered one, was ported by C9). They call three new C kernels written for 26.3's float noise. The kernels are
bit-exact with 26.3 Java for 5 seeds: 1,700,000 noise-stack points, 2,077,875 volume values (25,500 volumes) and
15,000 end-island columns, with 0 mismatches. That holds in wasm32, through the new recipe's java.lang.foreign path,
and through C2ME's real `Bindings` class on desktop x86_64 (beta.90 port classes, beta.93 port classes and Mojang's
classes give the same 26.3 results). Every target resolves on beta.93 and on beta.90 (`missing total 0`), and the
reapply dry runs pass for b90-6, b90-6-lithium, B8-b93 and B8-b93-lithium.

Per the ruling (steer 7ea40d55): the 5 natives-math classes that C2ME ships but never registers are left unapplied, like on
a normal PC. Their evidence table is below. None of them is registered some other way.

## Kernels (new C, in C2ME's native sources)

File: `C12\natives\src\includes\noise263.h`. Exports are appended to `C12\natives\src\exports.c`, which is a copy of
C2ME's file via W3. W3's copy is untouched. Each kernel copies the 26.3 Java line by line: (float)/(int) casts with
Java semantics, int wrap, `Math.min`/`Math.max` NaN and -0 rules, Webcraft's `Mth.floor`, `GradientNoise.wrap` with the
farlands flag, the `Gradient.dot`/`dotXz` evaluation order, and `Mth.smoothstep`/`lerp3`. Everything is compiled with
`-ffp-contract=off`, so there is no FMA.

| Export (`_generic`) | 26.3 Java it reproduces | Used by |
|---|---|---|
| `float c2me_natives_noise_stack_263_get(const noise_stack_263_t*, double x, y, z)` | `NoiseStack.Perlin.get` / `NoiseStack.SmearedPerlin.get`: `value += layer.amplitude * noise.get(x*f, y*f, z*f)`, with `PerlinNoise.get` / `SmearedPerlinNoise.get` (fudge Y) and `sampleAndLerp` | MixinDoublePerlinNoiseSampler, MixinInterpolatedNoiseSampler (point path) |
| `void c2me_natives_noise_stack_263_add_to_volume(data, float *buf, minX,minY,minZ, stepX,stepY,stepZ, sizeX,sizeY,sizeZ, double xzScale, double yScale, float amplitude, int overwrite)` | the stack's Java fallback loop: each layer's `PerlinNoise.addToVolume` / `SmearedPerlinNoise.addToVolume` (dotXz + gy*relY form, `buffer.addTo`) | both stack mixins (volume path) |
| `float c2me_natives_end_islands_263_sample(const end_islands_263_t*, int blockX, int blockZ)` | `EndIslandFunction.Sampler.sampleValue` = `(getHeightValue(noise, x/8, z/8) - 8F) / 128F`, the 26.3 float loop over `SimplexNoise.get(DD)` (double, byte perms, offsets) | MixinDFTypesEndIslands |

The data layouts are `noise_stack_263_t`: a 64-byte header with count, kind (0 Perlin, 1 Smeared) and farlands, then
64 bytes per layer (offsetX/Y/Z, frequency and fudgeYScale as doubles, amplitude as a float), then 256 bytes of perms per
layer. `end_islands_263_t` is a 64-byte header with the offsets, then 256 bytes of perms. The same layouts are defined in
BindingsTemplate (below).

## wasm build (W3's Zig toolchain)

- Script: `C12\natives\wasm\build.ps1`. It uses W3's `toolchain\zig-x86_64-windows-0.17.1\zig.exe` (SHA-256 in W3
  `toolchain\zig.sha256`) and W3's flags unchanged: `cc -target wasm32-freestanding -O3 -ffreestanding -fno-math-errno
  -ffp-contract=off -nostdlib -mbulk-memory`. The sources are `exports.c`, `flibc.c`, W3's `system_isa_wasm32.c` and
  W3's `wasm32_libm.c`. The build exports every W3/C2ME function plus the 3 new ones.
- Output: `C12\natives\wasm\c2me-opts-natives-math-263.wasm`, **167,221 bytes, SHA-256
  `F97EBBCB8022D6ACD8673B384B0E5F317E12C5D6FFC2BD57F01641A3665D9139`**, with no imports (`wasminfo.py`).
  W3's 139,495-byte wasm is not changed.
- A test-only x86_64 DLL is built by `C12\natives\x86_64\build-dll.ps1` with C2ME's CMake flags and the single
  `_generic` target. It is never shipped.

## Recipe (new version of W3's java.lang.foreign recipe)

`C12\recipes\40__U1-091-C12-W3-java-lang-foreign-263.json` is 251,593 bytes, SHA-256 `CB38084E…99A671`, built by
`C12\tools\make-recipe.py`. It is the recipe as shipped in b90-6 and B8-b93
(`40__U1-090-W3-java-lang-foreign.json`, byte-identical to W3's). It keeps the same 3 entries, the same ids, anchors and
w3-ffm.js. **Only the embedded wasm changes**: the old wasm occurs exactly once and is replaced. **This file replaces
`40__U1-090-W3-java-lang-foreign.json`; never ship both.**

## Bindings / BindingsTemplate / other C2ME classes (port entries in `P`, 7 files, `C12\tools\mkentries.py`)

| Entry | Class | Change |
|---|---|---|
| `C12-C2ME-natives-BindingsTemplate.json` | `natives_math.common.BindingsTemplate` | The original class bytes are kept. `C12\tools\MergeTemplate.java` (ASM) appends the members of `C12\src\...\BindingsTemplate263.java`: the downcall templates `c2me_natives_noise_stack_263_get_ptr` `(J D D D)F` critical(false), `..._add_to_volume_ptr` `(J, ADDRESS, 9×I, D, D, F, I)V` critical(true) for the heap float[], and `c2me_natives_end_islands_263_sample_ptr` `(J I I)F`; the layouts `noise_stack_263`, `noise_stack_263_layer`, `end_islands_263` with VarHandles; and the writers `noise_stack_263$create(...)` and `end_islands_263$create(...)`. The 26.3 static-init code runs after the original. `members-diff.txt`: 0 members removed, 13 added. `test\template-check.txt`: the merged class initializes on desktop, the original 26.2 layouts are present, and the writers give byte-identical output to the tested source. |
| `C12-C2ME-natives-Bindings.json` | `natives_math.common.Bindings` | Vineflower source plus `MH_..._263_*` and 3 static methods. 0 members removed (`members-diff.txt`). |
| `C12-C2ME-natives-TrackingVH.json` | `natives_math.common.TrackingVH` | The sample-counter VarHandle is on `NoiseStack$Perlin.c2me$sampledCount` (26.2: NormalNoise), found with `privateLookupIn` because the class is private. The FNL handle is unchanged. |
| `C12-C2ME-ISimplexNoiseSampler.json` | `base.mixin.access.ISimplexNoiseSampler` | C9's `perms` accessor plus `offsetX/Y/Z` accessors on GradientNoise, needed because 26.3 SimplexNoise adds its offsets. **This supersedes C9's `C9-C2ME-ISimplexNoiseSampler.json`.** |
| `C12-C2ME-natives-MixinDoublePerlinNoiseSampler.json`, `...MixinInterpolatedNoiseSampler.json`, `...MixinDFTypesEndIslands.json` | the 3 mixins | See the next table. |

Sources are in `C12\src\...`, compiled with javac `--release 25` against `C12\classpath.txt` (C12 classes, a
compile-only stub `C12\stubs\...\NoiseStack.java` because 26.3's constructor is private and Layer is protected, and C9's
classpath). ASM BasicVerifier (`verify.txt`): 7 classes OK.

## Mixin ports (targets and target counts)

The counts come from `C12\tools\C12Check.java`, run on `C12\check-b90.txt` and `C12\check-b93.txt`. They count members
that resolve exactly by name and descriptor in the class Webcraft runs (the port class when one exists). Each
@WrapOperation INVOKE target is counted inside every selected method. **beta.93 = beta.90: identical results, and every
target class is byte-identical between E90 and E93** (sha256: NoiseStack, NoiseStack$Perlin, NoiseStack$SmearedPerlin,
PerlinNoise, SmearedPerlinNoise, the Mth port, the SamplerContext port, the NoiseFunction$Sampler port,
EndIslandFunction(+$Sampler), SimplexNoise, GradientNoise).

| Mixin (26.2 target) | 26.3 target | What the port does | Resolves (b93 / b90) |
|---|---|---|---|
| `MixinDoublePerlinNoiseSampler` (NormalNoise.getValue) | `NoiseStack$Perlin` (port class): the stack `NormalNoise.create` returns, with each octave twice | It keeps C2ME's profiling: a counter through TrackingVH, and after 65,536 samples `noise_stack_263$create` from the port's `perms/offsetX/Y/Z/frequencies/amplitudes`. `@Overwrite get(DDD)F` uses the native kernel when data exists and otherwise 26.3's own loop. In the volume path, Webcraft's SIMD hook runs first (see the next section). `INativePointer.c2me$getPointer`. | 29 / 29: 6 shadows, `<init>` inject, overwrite `get(DDD)F`, `addToVolume` inject, wrap `evalVolume` ×1 in `addToVolume` and ×1 in `fillVolumeSimd`, 18 body refs |
| `MixinInterpolatedNoiseSampler` (BlendedNoise ctor + compute) | `NoiseStack$SmearedPerlin` (port class): the three `BlendedNoise.FbmSet` stacks. Only `BlendedNoise.createFbm` builds SmearedPerlinNoise in 26.3 (class scan of E90). | Like 26.2, it builds native data at construction (no profiling), including the fudge scales. Same `get` overwrite and volume fit, plus `allSimdValid` in the "no hook" case. 26.3's own Lerp/Clamp/ConstAdd samplers keep the composition and the main-noise early-out that C2ME's 26.2 kernel did (LerpFunction.Sampler skips the side whose alpha is 0 or 1). | 31 / 31: 8 shadows (incl. `fudgeYScales`, `allSimdValid`), the same injectors, 18 body refs |
| `MixinDFTypesEndIslands` (EndIslandDensityFunction) | `densityfunction.generator.EndIslandFunction$Sampler` (Mojang class, no port) | `<init>` RETURN copies the island noise's perms and offsets. `sampleValue` uses an @Inject HEAD, cancellable, that returns the native value. 26.2 used an @Overwrite, but the 26.3 fallback `getHeightValue` is a private static in the outer class and cannot be @Shadowed. The 26.3 body stays in place as the fallback. `sampleVolume` calls `sampleValue`, so it is native too. | 3 / 3: shadow `islandNoise`, `<init>(SimplexNoise)` inject, `sampleValue(SamplerContext,III)F` inject |
| `ISimplexNoiseSampler` (accessor) | `GradientNoise` | accessors `perms`, `offsetX`, `offsetY`, `offsetZ` | 4 / 4 |

`c2me-opts-natives-math.mixins.json` already lists these 3 mixins, so it needs no change.

## How it fits Webcraft's SIMD hooks (both run, result bit-exact)

Webcraft's `WebSimdKernels.install()` sets `NoiseStack.simdPerlinStackHook`, `simdSmearedPerlinStackHook`,
`PerlinNoise.simdVolumeHook` and others to wasm SIMD128 kernels. Those kernels cover **volumes** only, and they decline
(return false) for under 16 cells or when SIMD is unavailable. There is no hook on the point path. The C12 order is:

1. **Point path** (`get(DDD)F`): C2ME native, because no Webcraft hook exists there. Before native data exists, 26.3's
   Java runs.
2. **Volume path** (`addToVolume`, `fillVolumeSimd`): **Webcraft SIMD first, unchanged.** A @WrapOperation calls the
   original `evalVolume`. If it returns false, C2ME's native volume kernel runs instead of 26.3's Java layer loop. If no
   hook is installed (or, for smeared stacks, `allSimdValid` is false), a HEAD inject runs the native kernel instead of
   the Java loop. In fill mode (`fillVolumeSimd`, overwrite=true), the port does `buffer.fill(0.0F)` and then a native
   add, which is exactly what 26.3 runs when `fillVolumeSimd` is false.
3. 26.3's Java remains the last fallback, when there is no native data.

Every path gives the same bits: SIMD is Webcraft's own kernel (unchanged, not re-checked here), and native = Java (the
tests below). `PerlinNoise.simdVolumeHook` (per single noise) and the ShiftedXz stack hook are not touched; they sit
below or beside the stack paths.

## Bit-exact offline test vs vanilla 26.3 (`C12\test`)

The Java oracle is `test\Oracle263.java`. It runs on the desktop JVM, uses 26.3's own classes with every SIMD hook null,
and calls `Bootstrap.bootStrap()` first. Seeds: 0, 1, 42, -123456789, 8675309. For each seed it builds:
- 7 `NormalNoise.create` stacks (router-like parameter sets plus a parity one) and the legacy nether stack;
- the 3 FbmSet stacks for each of 3 `BlendedNoise` scale sets;
- `EndIslandFunction$Sampler(new SimplexNoise(random, true))`.

Each stack gets 20,000 points, with coordinates up to ±1e9 and around the ±16,777,216 wrap edge, and 300 random volumes:
sizes up to 5×17×5, steps 1–8, mins up to ±30M, router scales and random scales, add and overwrite mode. The end island
gets 3,000 columns. The native data is written by C12's real `BindingsTemplate263` writer. Script: `test\run-all.ps1`.

| Run | Path | Class set | Stack points | Volume values | End columns (non-trivial) | Mismatches |
|---|---|---|---|---|---|---|
| `result-b90.json` | wasm direct (`run-wasm.mjs`) | beta.90 port + Mojang | 1,700,000 | 2,077,875 | 15,000 (10,777) | **0** |
| `result-b93.json` | wasm direct | beta.93 port + Mojang | 1,700,000 | 2,077,875 | 15,000 | **0** |
| `result-mojang.json` | wasm direct | Mojang 26.3 server classes only | 1,700,000 | 2,077,875 | 15,000 | **0** |
| `ffm263-b93.json` | **recipe's java.lang.foreign** (libraryLookup on the served resource, BindingsTemplate descriptors, heap `float[]` slice with critical(true)) | beta.93 | 1,700,000 | 2,077,875 | 15,000 | **0** |
| `desktop-bindings.txt` | **C2ME's real `Bindings`** + merged BindingsTemplate on the JDK's FFM, x86_64 DLL | b90 / b93 / Mojang | 1,700,000 each | 2,077,875 each | 15,000 each | **0** |

The three class sets produced byte-identical case files (sha256 `1F736CE3…` each), so only `test\cases-b90.bin` is kept.
`run-all.ps1` regenerates the others. Negative controls (`negative-control*.json`): a flipped layer kind gives 177 of 850
point mismatches, and swapped perms give 162,185 point, 205,970 volume and 519 end mismatches. So the comparison catches
real differences.

## The 5 C2ME natives-math classes C2ME never registers (left unapplied, matching the real mod)

| Class | Registered anywhere? | Evidence |
|---|---|---|
| `natives_math.mixin.df.MixinDFTNoise` | no | `c2me-opts-natives-math.mixins.json` (`C12\dec-c2me\`) lists only MixinBiomeAccess, MixinDFTypesEndIslands, MixinDoublePerlinNoiseSampler, MixinInterpolatedNoiseSampler. Its plugin `base.common.ModuleMixinPlugin.getMixins()` returns null (`C12\dec-base\src`). |
| `natives_math.mixin.df.MixinDFTShift` | no | same |
| `natives_math.mixin.df.MixinDFTShiftA` | no | same |
| `natives_math.mixin.df.MixinDFTShiftB` | no | same |
| `natives_math.mixin.MixinAquiferSamplerImpl` | no | same. It also shadows `c2me$packed*` fields from `opts.worldgen.vanilla.mixin.aquifer.MixinAquiferSamplerImpl`, which is a different class (the one registered in c2me-opts-worldgen-vanilla.mixins.json). |

LO1's `logs\lo6.console.log` (b90-5) has "left out" lines only for the registered natives mixins (BiomeAccess,
Interpolated, DoublePerlin; EndIslands' 26.2 target class was absent), and no line for any of the 5.
`C12\tools\regscan.py` → `regscan.txt` scanned every mixin config, refmap and fabric.mod.json in the outer C2ME jar and
all nested module jars. No config lists any of the 5 natives classes, and no plugin class names them. The other plugins
extend ModuleMixinPlugin, and only its `getMixins` exists (null). So none is registered another way, and none is ported.

## Apply order

1. Replace recipe `40__U1-090-W3-java-lang-foreign.json` with `C12\recipes\40__U1-091-C12-W3-java-lang-foreign-263.json`
   in the recipe set (b90 `recipes6`/`recipes6L`, B8 `recipes`/`recipesL`).
2. Add `P` (ports-c12) as a port folder **before C9's** (in B8's `ports` root, e.g. as `03b-c12`, which sorts before
   `04-c9`), so C12's ISimplexNoiseSampler wins. Reapply keeps the first entry per original. Alternatively, drop C9's
   `C9-C2ME-ISimplexNoiseSampler.json`. `clash.txt`: of 983 other entries, the only same-original entries are C9's
   ISimplexNoiseSampler (B8 `04-c9` and `ports-c9-b90`).
3. Keep C9's other entries (MixinBiomeAccess etc.) and W3's ISATarget port as they are.

Dry runs (`C12\tools\dryrun.py`, reapply `--dry-run`, nothing written): b90-6 `ports 624, recipes 148`, b90-6-lithium
`recipes 149`, B8-b93 `ports 624, recipes 148`, B8-b93-lithium `recipes 149`. All give `W3-java-lang-foreign ... fuzzy
x1`, both varhandle entries `exact x1`, and `syntax check: ok 9 scripts`. On b93, `S1-023-remap-scan-indexof` skips;
that skip belongs to B8's recipe set and is not caused by C12. 624 = 604 + 14 (C9) + 7 (C12) − 1 (superseded
ISimplexNoiseSampler).

## Risks and what a browser run should look for

- No browser run, so it is not proven that Webcraft's mixin loader applies them. In the first log, the "left out" lines
  for MixinDoublePerlinNoiseSampler and MixinInterpolatedNoiseSampler should be gone, and no new left-out or `Pruned`
  line should name the 3 mixins. MixinDFTypesEndIslands now applies, so its first effect shows only in the End.
- These are the first C2ME mixins to target **private nested** engine classes by `targets=` string
  (`NoiseStack$Perlin`, `NoiseStack$SmearedPerlin`, `EndIslandFunction$Sampler`), and they @Shadow Webcraft port-only
  fields (perms, offset arrays, `fudgeYScales`, `allSimdValid`). The beta.90 and beta.93 port classes have them; Mojang's
  classes do not.
- `TrackingVH` uses `MethodHandles.privateLookupIn` + `findVarHandle` on a field the mixin adds. Webcraft's translator
  implements both and `VarHandle.getAndAdd`, but that was not run. A failure would show as an
  ExceptionInInitializerError in TrackingVH on the first NoiseStack.Perlin sample.
- Per-call cost: each native call goes through the recipe's JS downcall, and volume calls copy the buffer in and out.
  Speed in the world is not measured. The SIMD hooks keep priority on volumes ≥16 cells, so native volumes are mostly
  small or SIMD-less cases.
- `Arena.ofAuto()` in the recipe is still W3's bump allocator (never freed). The stacks allocate about 2–3 KB each: per
  smeared stack at construction, and per Perlin stack only after 65,536 samples.

Not checked: Webcraft's injector pruner (LO1 PruneCheck) on these classes; behaviour and speed in a world; Webcraft's SIMD
kernels' own exactness.

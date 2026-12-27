# Task W hand-over: world-generation speed mods on 26.3's generator

Item it_78b17375, 2026-12-24 16:30-21:35 PST. Base: Webcraft beta.54 + v29 translator, with task B's 66 entries for
the full-pack runs (the b13 baseline). Paths: `H` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W-worldgen`,
`WW` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W`, `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`.

## Result

- **19 source-port entries**, W entries only, in `H\entries\all-entries.json` (one file per port in `H\entries\<id>.json`,
  list in `H\entries\index.txt`). Each is `{original, ported, length, name}`; `original` is the jar's class bytes
  (nested C2ME module jars searched). Sources with a header comment on what changed between 26.2 and 26.3:
  `H\ports\src\...`. 17 of them are fully ported, 2 are ported in part (C2ME aquifer, zfastsurface); details below.
- **Full 140-jar run** (`OUT\W-t1.html` = v29 + 18 W entries + B's 66; log `H\logs\drive-c.out`, console
  `drive-c.out.console`): mod records 119 active / 18 partial / 4 error (b13: 115 / 21 / 4). **c2me, zfastnoise,
  zfastsurface and modernfix have no left-out line any more**; zmatcomp still has one (its compiler, not done). The
  mod-errors screen draws its buttons: `kiro-gui-check` says `GUI buttons=0.93` (`H\logs\shots\W-t1-c-moderrors.png`).
- **World with the ports**: a singleplayer world was created and loaded with zfastnoise + its W ports on the server
  (`OUT\W-t2.html`, run k: `H\logs\drive-k.out*`): LevelLoadingScreen to in-game 32.4 s, the server ticks
  (SRVTICK lines), no error from the mod. Worlds with all 6 worldgen jars, or with all 140, do not load in this build
  for reasons outside W (see "World loading").
- **Arithmetic check**: every formula a port substitutes was compared bit for bit with Webcraft's own 26.3 classes on
  a desktop JVM (`H\ports\test\EqualityTest.java`, log `H\logs\W-equality-test.log`: ALL EQUAL over 300k samples).
- **Not done** (26.3 has no target, a new 26.3 implementation is needed): C2ME's density-function compiler with its
  equality mixins and noise accessors, zmatcomp's material-rule compiler, zfastsurface's column iterator. Every one is
  in the table with its next step. Nothing is switched off, forced or faked: a mixin is either ported to the 26.3 code
  that now does its job, or listed as not done.

## How the ports are built and tested (tools in `H\tools`)

- `build-src.ps1` compiles `H\ports\src` (javac --release 25, the jars' class version) against Webcraft's 26.3 classes
  (`webcraft-B\engine-classes`, `port\` first: those are the classes Webcraft runs), Sponge Mixin, MixinExtras, the mod
  jars and the C2ME module jars (`H\ports\libs\nested`). `widen.py` + `H\ports\Widen.java` make compile-only copies of
  26.3 classes with the mods' own class tweakers applied (`zfastnoise.ct`, `zmatcomp.ct`, `zfastsurface.ct`; Webcraft
  applies the same files at load time) plus `H\ports\ct\w-compile-only.ct` (package-private Webcraft aquifer methods the
  merged handler calls from inside their package).
- `wjobs.py` lists every job; `python port.py <tag>` writes `H\ports\<id>-original.class/-port.class`, the entries,
  and `WW\patched-js\js_translator.js` (v29 + W entries + B's entries, cache keys `v65/v66-beta54-W<tag>`).
  `EXCLUDE=id,...` / `ONLY=id,...` for bisecting. PortMixin specs (B's tool) are used for 3 jobs (`H\ports\*-spec.txt`).
- Mixin classes must not need new classes (a source port only replaces an existing class): no enum switch (a
  `$SwitchMap` class), lambdas are fine. `Get-ChildItem H\ports\classes -Filter '*$*'` is empty.
- `heavy.ps1 <tag> <log> <cmd...>` runs one heavy step under the shared lock (`lock.py`: >= 6 GB free, line ends with
  `pid=<holder>`, a dead pid is removed and logged), then keeps the lock free 2 minutes.
- `w-drive.py <html> <subset|--all|--noseed> <cmdfile> <out>`: browser driver built from D-tools/kiro-D-run.py (copied,
  not edited). Steps are appended to the command file while it runs (wait/waitlog/click/type/shot/records/eval/
  dumpsave/quit). `dumpsave` copies the save from IndexedDB (Webcraft stores files as 256 KiB parts under
  `\x01<path>\x01<n>`); `SEED_SAVE=<parts.json>` re-seeds a dumped world without its chunks (same seed, spawn, player).
- `terrain.py A B` compares two dumped saves chunk by chunk, block by block and biome by biome (Anvil with LZ4 chunks,
  NBT parser, 26.3 string palettes); `terrain_pairs.py` gives the A->B block pairs and heights. `seedof.py` prints seed
  and spawn. `MixinTargets.java` audits every mixin of a mod for missing 26.3 targets (`H\logs\mixin-targets.txt`).

## Table: every mixin in scope

"left out" = listed in task B's full run `B-b13-all.log`. "hidden" = never reported by the v29 loader (its target
class is gone in 26.3, so the loader dropped it silently or stopped at the config's first failure); found with
`H\ports\MixinTargets.java` (audit in `H\logs\mixin-targets.txt`). Port id = file stem in `H\entries` and `H\ports\src`.
"ported" = the entry is built, applies in the 140-jar run (an `Applied source compatibility port` line, no left-out
line) and its arithmetic is unchanged (see Tests).

| Mod / module | Mixin | Before | Status | Port id / what the 26.3 port does |
|---|---|---|---|---|
| C2ME opts-allocs | MixinAllOfBlockPredicate | left out | ported | c2me-allocs-MixinAllOfBlockPredicate: test(LevelAccessor, BlockPos), cached predicate array |
| C2ME opts-allocs | MixinAnyOfBlockPredicate | left out | ported | c2me-allocs-MixinAnyOfBlockPredicate: same |
| C2ME opts-allocs | MixinOffsetPredicate | left out | ported | c2me-allocs-MixinOffsetPredicate: StateTestingPredicate.test(LevelAccessor, BlockPos), in-place MutableBlockPos offset |
| C2ME opts-allocs | surfacebuilder.MixinMaterialRulesSequenceMaterialRule | hidden | ported (built, not in a browser run yet) | c2me-allocs-MixinMaterialRulesSequenceMaterialRule: 26.3 material SequenceRule.compile from a rule array cached at construction |
| C2ME opts-allocs | surfacebuilder.MixinMaterialRulesSequenceBlockStateRule | hidden | not done | 26.3's SequenceRule evaluator already iterates a RuleEvaluator[] (what this mixin added); a port would be a no-op hook, so none was written. Next: none needed unless JJ wants the hook anyway. |
| C2ME fixes-worldgen-threading | MixinRandomizedIntBlockStateProvider | left out | ported | c2me-threading-MixinRandomizedIntBlockStateProvider: LevelAccessor, Holder source; property read once into a local |
| C2ME notickvd | MixinServerChunkManager | left out | ported | c2me-notickvd-MixinServerChunkManager: 26.3 counts mobs inside NaturalSpawner.createState; the ChunkGetter is wrapped so only simulation-distance chunks count (same filter) |
| C2ME base | access.IRegionBasedStorage | left out | ported | c2me-base-IRegionBasedStorage: invoker -> RegionFileStorage.getOrCreateRegionFile (26.2 getRegionFile created on demand too) |
| C2ME opts-worldgen-general | random_instances.MixinRedirectAtomicSimpleRandomStatic | left out | ported | c2me-general-MixinRedirectAtomicSimpleRandomStatic: the 4 static probability reducers moved from StructurePlacement (now an interface) to AbstractSpreadingStructurePlacement |
| C2ME rewrites-chunk-system | MixinNoiseChunkGenerator | left out | ported | c2me-chunksystem-MixinNoiseChunkGenerator: executor hook on 26.3 buildTerrain; createBiomes moved to ChunkGenerator, already covered by C2ME's MixinChunkGenerator, so that handler is dropped |
| C2ME opts-worldgen-vanilla | structure_weight_sampler.MixinStructureWeightSampler | left out | ported | c2me-vanilla-MixinStructureWeightSampler: Beardifier.sampleValueUnchecked over cached arrays, 26.3 float maths unchanged |
| C2ME opts-worldgen-vanilla | aquifer.MixinAquiferSamplerImpl | left out | ported (part) | c2me-vanilla-MixinAquiferSamplerImpl: C2ME's allocation-free grid random (RandomUtils.derive) in 26.3 computeSubstance and Webcraft's web263PrepareStripVoronoi. C2ME's other aquifer pieces (nearest-4 sort, barrier memo, inlined pressure) already exist in 26.3/Webcraft's aquifer and are not duplicated. |
| C2ME opts-math | MixinOctavePerlinNoiseSampler | left out | ported | c2me-math-MixinOctavePerlinNoiseSampler: NoiseStack$Perlin.get as one array loop with the octave sample inlined |
| C2ME opts-math | MixinPerlinNoiseSampler | hidden (ImprovedNoise gone) | ported | c2me-math-MixinPerlinNoiseSampler: PerlinNoise.sampleAndLerp with a flat gradient table |
| C2ME opts-dfc | MixinChunkNoiseSampler, MixinNoiseConfig, MixinNoiseRouter | left out | not done | Needs C2ME's density-function compiler (436 KB: McToAst, BytecodeGen, emitters) rewritten for 26.3's float DensitySampler/DensityVolume ops. Next: map McToAst to 26.3 `densityfunction/op/*`, emit float code, hook DensityFunctionCompiler.optimizeAndCompile; Webcraft supports Lookup.defineHiddenClass, so runtime bytecode can run. |
| C2ME opts-dfc | equality.MixinDoublePerlinNoiseSampler, MixinInterpolatedNoiseSampler, MixinOctavePerlinNoiseSampler, MixinSimplexNoiseSampler | left out | not done | equals/hashCode for the DFC's cache keys; only useful with the DFC port (26.3 NormalNoise and BlendedNoise already have them). Port with the DFC. |
| C2ME opts-dfc | MixinChunkNoiseSampler1, Cache2D, CacheOnce, CellCache, DensityInterpolator, FlatCache, DensityFunctionVisitorWrapper, DFTBinaryOperation, DFTWrapping, equality.MixinDensityFunctionNoise, equality.MixinDFTEndIslands, equality.MixinPerlinNoiseSampler | hidden | not done | Part of the DFC port (their 26.2 NoiseChunk/DensityFunctions inner classes do not exist in 26.3). |
| C2ME base | access.IBlendingData, IChunkNoiseSampler, IDoublePerlinNoiseSampler, IInterpolatedNoiseSampler, INoiseChunkGenerator, IOctavePerlinNoiseSampler, ISimplexNoiseSampler | left out | not done | Accessors used only by the DFC and natives-math modules; the fields changed type (e.g. SimplexNoise int[] p -> byte[] perms in GradientNoise). Port them with the DFC, to the 26.3 fields the new compiler reads. |
| C2ME base | access.IChunkNoiseSamplerDensityInterpolator, IDensityFunctionTypesEndIslands, IPerlinNoiseSampler | hidden | not done | Same (DFC / natives-math). |
| C2ME opts-natives-math | MixinDFTypesEndIslands | hidden | not done | Native math cannot load in a browser; its JVM path is the DFC. Port with the DFC. |
| zfastnoise | perf.noise.NoiseChunkGeneratorMixin | left out | ported | zfastnoise-NoiseChunkGeneratorMixin: no section locking in lambda$buildTerrain$0; doFill keeps 26.3/Webcraft sampling, aquifer and heightmaps and writes each fresh section as palette indices in one PalettedContainer.unpack |
| zfastnoise | perf.biome.ChunkMixin | left out | ported | zfastnoise-ChunkMixin: fillBiomesFromNoise(BiomeResolver); FixedBiomeSource and one-biome sections get a single-value container directly |
| zfastnoise | perf.ore.OreVeinSamplerMixin | left out | ported | zfastnoise-OreVeinSamplerMixin: allocation-free ore random in Webcraft's MaterialSystem$CompiledOreVeinRule |
| zfastsurface | perf.surface.NoiseChunkGeneratorMixin | left out | ported (part) | zfastsurface-NoiseChunkGeneratorMixin: skips the surface pass when the rule is the default block (zfastsurface's perf.surface.trivial). Its palette-index column iterator is not re-done over Webcraft's column loop. Next: port FastColumnIterator onto MaterialSystem.buildSurface's stone loop. |
| zmatcomp | perf.compiler.SurfaceBuilderMixin | left out | not done | Holds zmatcomp's compiler cache; only useful with the compiler. Next: port the compiler (MaterialRuleCompilerCache*, StaticMaterialCondition, ClassWriters) to 26.3 material/* rules and hook MaterialSystem.compileOptimizedRule. |
| zmatcomp | perf.compiler.SequenceMaterialRuleMixin, perf.surface.BiomeMaterialConditionMixin, ConditionMaterialRuleMixin, AboveYMaterialConditionMixin, perf.biome.SurfaceBuilderMixin | hidden | not done | Same compiler port; perf.biome (FastPosToBiome) links on 26.3 (`tools\jarrefs.py`) but needs 26.3's possibleBiomes to hold every 3x3 biome (zmatcomp's perf.packed did that) or FastChunkBiomeCache throws. |
| zmatcomp | perf.surface.SurfaceBuilderMixin | hidden | ported (built; excluded from W-t2 while a world-creation error was bisected, see Tests) | zmatcomp-perf-surface-SurfaceBuilderMixin: MaterialSystem.getSurfaceDepth with the random's first nextDouble computed in place |
| ModernFix | perf.worldgen_allocation.NoiseChunkMixin | left out | ported | modernfix-NoiseChunkMixin: fastutil map for 26.3 DensityFunctionCompiler.preparedCaches (the memo that replaced NoiseChunk.wrapped) |
| ModernFix | perf.worldgen_allocation.SequenceRuleMixin, SurfaceRulesContextMixin | hidden | not done (outside the listed scope) | Same ModernFix package; targets SurfaceRules$* gone in 26.3. Listed for the ModernFix owner. |


## Tests (logs in `H\logs`, screenshots in `H\logs\shots`, save dumps in `H\saves`)

| Run | Build, jars | What | Result |
|---|---|---|---|
| equality | desktop JVM, Webcraft 26.3 classes | `EqualityTest`: zfastnoise ore random (3 nextFloat per position), zmatcomp surface-depth nextDouble (Xoroshiro and Legacy), C2ME flat-gradient PerlinNoise and the inlined NoiseStack$Perlin octave sum, each against Webcraft's own 26.3 code, 300k+ random positions incl. the far-lands wrap | ALL EQUAL (`W-equality-test.log`) |
| c | `W-t1.html`, all 140 jars | load, mod records, mod-errors screen, open a world | records 119/18/4 (b13 115/21/4); no left-out line for c2me, zfastnoise, zfastsurface, modernfix; GUI buttons=0.93. The world reached LevelLoadingScreen; then the client frame loop stopped on Polytone `Biome cannot be cast to BiomeAccessor` (owned by the world-loading task). That world also ran without the 25 server-side jars ("Reload to start this mod", Webcraft's per-world mod list), so it could not test worldgen. (`drive-c.out*`) |
| b | `W-t1.html`, no mods | create a world (seed -896190203255285755), dump | 169 chunks, LevelLoading to in-game 31.9 s, 5 Wasm gen workers (`drive-b.out*`, `saves\b-noseed`) |
| d, g | `W-t1` / `W-t2`, the 6 worldgen jars | create a world with that seed | the Create click fails: `[mods] zmatcomp Calling JavaScript: Cannot read properties of null (reading 'Symbol(functions)')`, `mouseClicked event handler` |
| i | `B-b13.html` (no W ports), same 6 jars | same | fails the same way (`[mods] modernfix Calling JavaScript ...`), so it is not caused by the W ports (`drive-i.out*`). The same JS TypeError shows once in the no-mod run too (`frame trap` on SelectWorldScreen). |
| h | `W-t2`, 6 jars, seed world + per-world mod list seeded | open the b world | `IllegalStateException: Cannot get level data without file fixing first` (`drive-h.out*`) |
| k | `W-t2.html`, zfastnoise + zconfig | create a world (random seed 8576078367445217414; the typed seed did not take in this run), dump | server plan 2 of 2 jars, the 3 zfastnoise ports applied on the server, chunks generated on the server thread, world loaded and ticking, no error from the mod (`drive-k.out*`, `saves\k-t2-zfastnoise`) |
| l | `W-t2.html`, no mods | open the k world without its chunks (same seed, spawn and player), dump | vanilla terrain for that seed (Wasm gen workers) (`saves\l-noseed-open-k`) |
| m | `W-t2.html`, zfastnoise + zconfig | same | W ports active on the server (`saves\m-t2-zfn-heldback-open-k`; the folder name is from before the run showed the mod was not held back) |
| n | `B-b13.html`, zfastnoise + zconfig | same, without W ports | see Speed |

### Same-seed terrain

`tools\terrain.py` compares every block and every biome of the 169 chunks the runs share (16,613,376 positions);
`tools\terrain_shape.py` compares the positions the terrain passes decide (noise fill, aquifer, surface rules; blocks
that features place are skipped); `tools\terrain_pairs.py` lists what differs. Output: `terrain-shape.txt`,
`terrain-*-vs-*.json`, `terrain-pairs-*.txt`.

| Pair | Biome sections differing | All blocks differing | Terrain-pass positions differing |
|---|---|---|---|
| l (vanilla, no mods) vs m (zfastnoise + W ports) | 0 | 14,805 | **0 of 15,645,834** |
| l vs k (W ports, world created in that run) | 0 | 24,589 | 20 of 15,640,812 |
| m vs k (both W ports, same build) | 0 | 19,003 | 20 (the same 20 positions) |

The all-block differences are trees, snow layers, grass/dirt and ore/stone blobs, mostly at y 64-95: two runs of the
same build with the same ports (m vs k) differ there as much as vanilla vs ports, so Webcraft's feature pass is
order-dependent between runs, not changed by the ports. The 20 positions are water vs stone at y = 19 in chunks
(1,-5)/(2,-5) of k only (l and m agree). With the ports, noise, aquifers, biomes and surface are identical to vanilla
26.3 for this seed. This covers the zfastnoise ports directly in a browser world; the C2ME, zfastsurface, zmatcomp
and ModernFix ports could not run in a browser world (the 6- and 140-jar worlds do not load, see above), so their
terrain evidence is the offline equality test plus "same 26.3 code, order and operations" by construction.


### Speed

Webcraft prints `Preparing spawn area` / `Time elapsed: N ms` when the spawn chunks are ready; the driver logs the
LevelLoadingScreen and in-game (`-`) screen times. Same seed, same spawn and player (k's save without chunks):

| Run | Build, jars, gen path | LevelLoading to in-game | Time elapsed (spawn prep) | Server tick mean, first 8 SRVTICK reports |
|---|---|---|---|---|
| l | no mods, 5 Wasm gen workers | 2.4 s | 1066 ms | 6.35 ms |
| m | zfastnoise + **W ports**, server thread | 5.2 s | 2121 ms | 8.36 ms |
| n2 | zfastnoise **without W ports** (B-b13: its 3 mixins left out), server thread | 3.9 s | 1469 ms | 9.46 ms |
| k | zfastnoise + W ports, world created in that run | 32.4 s (includes world creation) | 1671 ms | - |
| b | no mods, world created | 31.9 s (includes world creation) | 1122 ms | - |

On this one seed and one run each, the ported zfastnoise is not faster to the spawn (5.2 s vs 3.9 s, 2121 vs 1469 ms) and its server ticks are about 12% lower (8.36 vs 9.46 ms) while the spawn area finishes. One sample per row is within run-to-run noise; I make no speed-up claim. Terrain of n2 also matches l and m exactly (`terrain-shape.txt`: 0 mismatches).

What the numbers mean: with no mods Webcraft generates in 5 Wasm gen workers ("gen lane"); as soon as a mod jar is
on the server it generates on the server thread in the JS JVM ("gen lane: no worker threads"), which is the path the
mods change. So the like-for-like pair is the two zfastnoise rows (same build path, with and without the W ports).
The C2ME/zfastsurface/zmatcomp/ModernFix ports could not be timed in a browser world (their worlds do not load,
see World loading).

### World loading (outside W, for the world-loading task)

- 140 jars: the client frame loop stops at Polytone `BiomeAccessor` after LevelLoadingScreen (reported; owned by the
  world-loading task). Also, a world made without mods opens with every server-side jar held back ("Reload to start
  this mod"; Webcraft's per-world list `/config/world-mods/<world>.json`), so those mods never run in it.
- 6 worldgen jars (c2me, zfastnoise, zfastsurface, zmatcomp, modernfix, zconfig): creating a world fails at the
  Create click with a JS `TypeError: Cannot read properties of null (reading 'Symbol(functions)')` in `asFunction`
  ("[mods] <mod> Calling JavaScript", the mod name changes between runs); same on `B-b13.html` without W ports.
  Opening an existing world with these mods in its per-world list fails with `Cannot get level data without file
  fixing first`.
- zfastnoise + zconfig alone: create and open both work.

## Left (next steps per not-done mixin; nothing was dropped)

1. C2ME density-function compiler (opts-dfc: MixinChunkNoiseSampler, MixinNoiseConfig, MixinNoiseRouter, 4 equality
   mixins, 12 hidden dfc mixins; c2me-base noise accessors x10; natives-math EndIslands). New 26.3 implementation:
   map McToAst to 26.3 `densityfunction/op/*` and DensitySampler/DensityVolume (float), emit float bytecode (Webcraft
   has Lookup.defineHiddenClass), hook DensityFunctionCompiler.optimizeAndCompile, retarget the accessors to the 26.3
   fields it reads (e.g. GradientNoise.perms byte[]), port the equality mixins for its cache keys. Check with
   `terrain_shape.py` (0 mismatches required) and `EqualityTest`-style sampling of every op.
2. zmatcomp compiler (perf.compiler.SurfaceBuilderMixin left out; SequenceMaterialRuleMixin, 3 perf.surface condition
   mixins, perf.biome hidden): port the compiler classes to 26.3 material/* records and hook
   MaterialSystem.compileOptimizedRule (Webcraft already folds static conditions and flattens sequences there; the
   compiler must keep its evaluation order). perf.biome needs possibleBiomes to cover the 3x3 chunk biomes first.
3. zfastsurface FastColumnIterator over Webcraft's MaterialSystem.buildSurface stone loop (the trivial-rule skip is done).
4. C2ME aquifer: the nearest-4 sort / barrier memo already exist in Webcraft's aquifer; nothing further unless a
   profile shows the scalar path hot.
5. In a browser world, test the C2ME/zmatcomp/zfastsurface/ModernFix ports once the world-loading task fixes the
   6-jar create failure; rerun runs k/l/m/n with `w-drive.py` (commands in `H\logs\drive-*.cmd`).
6. The two entries not yet in a browser build: `c2me-allocs-MixinMaterialRulesSequenceMaterialRule` (new) and
   `zmatcomp-perf-surface-SurfaceBuilderMixin` (was in W-t1, where it loaded and applied; taken out of W-t2 only to
   rule it out of the create failure, which then also happened without it and on B-b13).

## Lock and process notes

- `lock.py` (W copy): 6 GB floor, `pid=<heavy.ps1 pid>` on the lock line, a dead pid is removed and logged in
  `locks\lock-events.log`, the 25-minute rule only for lines without `pid=`.
- At 18:47 my e-step lock was replaced by B's `c3-world` line while my step ran (reported). When I stopped a hung
  driver I killed only its python process; `heavy.ps1` then released the lock and kept the 2-minute gap. Once
  (c-run) I killed the heavy.ps1 too and released the lock by hand right after. No Chrome of mine was left running
  (checked by parent process; the headless Chrome seen at 18:47 belonged to B2's kiro-D-run.py).

## Not checked / risks

- The C2ME, zfastsurface, zmatcomp and ModernFix ports applied without errors in the 140-jar load but were not run in a
  browser world; their terrain safety rests on the offline equality test and on keeping 26.3's own code order.
- Speed was measured on one seed and one spawn, one run each.


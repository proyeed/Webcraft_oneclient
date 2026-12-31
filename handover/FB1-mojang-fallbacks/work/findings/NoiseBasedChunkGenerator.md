# NoiseBasedChunkGenerator

## 1. Fallback
- Class `net/minecraft/world/level/levelgen/NoiseBasedChunkGenerator`. Restored (browser = harness, same set):
  `buildTerrain(ChunkAccess,Blender,RandomState,StructureManager,BiomeManager,WorldGenRegion,Set)CompletableFuture` and
  `lambda$buildTerrain$0(ChunkAccess,StructureManager,Blender,RandomState,NoiseSettings,BiomeManager,Set,WorldGenRegion)ChunkAccess`.
- Culprit: mod zfastnoise, `zfastnoise.mixins.json:perf.noise.NoiseChunkGeneratorMixin`, handler `zenxarch$cancelSetAdd`, `@Redirect(method=lambda$buildTerrain$0, at=@At(INVOKE, "Ljava/util/Set;add(Ljava/lang/Object;)Z"))`.
  Error: `Redirector zenxarch$cancelSetAdd(Ljava/util/Set;Ljava/lang/Object;)Z ... failed injection check, (0/1) succeeded. Scanned 0 target(s).`
- Other handlers now in the Mojang body: same mixin `zenxarch$cancelLocking` (`@Redirect` `LevelChunkSection.acquire()V` in the lambda, body = `return`);
  c2me-rewrites-chunk-system `MixinNoiseChunkGenerator.redirectPopulateNoiseExecutor` (`@ModifyArg` on `supplyAsync` executor in buildTerrain; woven as `modify$zzb000$...` before `supplyAsync`).
  (`zenxarch$populateNoise` is a `@WrapMethod` on `doFill`, not restored, applies either way.)

## 2. Why it failed on the port body
The port lambda keeps the acquired sections in an array, not a `HashSet`: Mojang `INVOKESTATIC Sets.newHashSet` / `ALOAD 14; ALOAD 16; INVOKEINTERFACE Set.add; POP`
became `ANEWARRAY LevelChunkSection` (L32) / `ALOAD 15; ILOAD 16; IINC 16 1; ALOAD 18; AASTORE` (L36). No `Set.add` call exists in the port lambda, so the redirect scans 0 targets.
`cancelLocking`'s target (`LevelChunkSection.acquire()V`, port L36) exists in both bodies.

## 3. What the port body does that Mojang's does not
- `lambda$buildTerrain$0`:
  - Section list as `LevelChunkSection[]` + counter `sectionCount` (local 16) with indexed `release()` loops, instead of a `HashSet` + iterator. Same acquire/release calls, same order of doFill/buildSurface/generateCarvers. Pure speed-up (no hashing/iterator; matters for TeaVM).
  - Decisive: `generateCarvers` call. Mojang: 7-arg `generateCarvers(...,MaterialRule)V`. Port: `ALOAD 17; ACONST_NULL; INVOKEVIRTUAL generateCarvers(...,MaterialRule,Long2ObjectOpenHashMap)V`.
    The 8-arg port overload reuses one `BiomeResolver` per RandomState (`getOrCreateUncachedCarverResolver`, only when `carverBiomeRegion == null`) and,
    with a null external cache, caches `getBiomeGenerationSettingsForCarver` per source chunk in the shared field `web263CarverBiomeCache`
    (`getCachedCarverBiomeSettings`, up to 2048 entries, `web263CarverCacheLock`), plus hoists `randomState.seed()` and allocates `ChunkPos sourcePos` lazily.
    Mojang recomputes the carver biome settings for each of the 17x17 neighbour chunks of every chunk. Pure perf; same output.
- `buildTerrain`: only control flow reshaped (`IFNE L2 ... GOTO L3`, single `ARETURN`); same calls, same executor (`Util.backgroundExecutor().forName("buildTerrain")`). No behaviour difference.
- No `net/minecraft/client/web/*` call in either restored method.
- Dependencies: the port's 7-arg `generateCarvers` is still in the class and is byte-identical to Mojang's (Dump compare: 289 vs 289 lines, 0 differences), so the restored lambda links.
  No other port method needs the restored lambda's behaviour: `web263CarverBiomeCache` is a cache only (filled/cleared lazily). The worker path does not go through the restored code:
  `WebGenWorker.java:411` calls `generator.web263BuildTerrain(chunk, beardifier, randomState, biomes, possible, d.carverBiomeCache)` (port-added, not restored).
  The restored `buildTerrain` runs on the server thread only when `Web263GenOffload.tryOffload` returns null (no handler, `blockingDepth > 0`, Blender not empty, retrogen/upgrading chunk,
  dimension declined, no idle worker: `WebGenLane.java:211-236`) or the worker declines a job (`WebGenLane.runInline`, line 463: `ChunkStatusTasks.buildTerrain`).

## 4. Ruling: (b-perf)
Lost on the inline (server-thread) terrain path only: the carver biome-settings cache and shared resolver, and the array instead of the HashSet.
No hang, no missing browser feature, same terrain. Size: per inline chunk Mojang does up to 289 `getBiomeGenerationSettingsForCarver` lookups (each a biome sample through an
uncached resolver) that the port mostly answers from the cache; not measured. Workers (the normal path) are unaffected.
Functional note: with zfastnoise on Mojang's body, `acquire()` is cancelled and the set stays empty, so `release()` never runs. That matches.

Port plan (zfastnoise `perf.noise.NoiseChunkGeneratorMixin`), so the mixin fits the port lambda on the first try:
- `zenxarch$cancelLocking`: unchanged (hits port L36 `INVOKEVIRTUAL LevelChunkSection.acquire()V`, 1 target).
- `zenxarch$cancelSetAdd`: change `@At(target="Ljava/util/Set;add(Ljava/lang/Object;)Z")` to
  `@At(value="INVOKE", target="Lnet/minecraft/world/level/chunk/LevelChunkSection;release()V")`, handler signature `(Ljava/util/Set;Ljava/lang/Object;)Z` to
  `(Lnet/minecraft/world/level/chunk/LevelChunkSection;)V` with body `return`. It then hits both port release calls (normal path after L41 `AALOAD`, exception path after L44 `AALOAD`),
  so sections that were never acquired are never released, the same net effect as an empty set in Mojang's body.
  (Equivalent alternative: drop `cancelSetAdd` and leave release alone only if `LevelChunkSection.release()` without `acquire()` is harmless; I did not check that, so prefer the redirect.)
- c2me `redirectPopulateNoiseExecutor`: unchanged; port buildTerrain has the same `supplyAsync(Supplier,Executor)` call.

## 5. Evidence
- `work\h\NoiseBasedChunkGenerator-client.txt` ([FB1 culprit]/[FB1 cause] lines).
- `work\diff\NoiseBasedChunkGenerator.txt`: lambda diff hunks at L32-L37 (HashSet vs array) and L16 (7-arg vs 8-arg `generateCarvers` with `ACONST_NULL`); WOVEN lambda shows
  `redirect$zzc000$zfastnoise$zenxarch$cancelLocking` and `...cancelSetAdd` at L35; WOVEN buildTerrain shows `modify$zzb000$c2me-rewrites-chunk-system$redirectPopulateNoiseExecutor`.
- `Dump` of `work\cls\NoiseBasedChunkGenerator-port.class` 8-arg `generateCarvers`: `ALOAD 6; IFNULL L8; ... createUncachedResolver ... L8: getOrCreateUncachedCarverResolver`, and `getCachedCarverBiomeSettings` call.
- zfastnoise mixin bytes (`org/codeberg/zenxarch/fastnoise/mixin/perf/noise/NoiseChunkGeneratorMixin.class` from `work\modcp-noplugin.zip`): `cancelLocking` = `return`; `cancelSetAdd` returns 0.
- Patch: `webcraft-b93src\patches\port263\net\minecraft\world\level\levelgen\NoiseBasedChunkGenerator.json` (carver cache, `web263BuildTerrain`).
- Browser call sites: `webcraft-b93src\port263\java\net\minecraft\world\level\chunk\status\ChunkStatusTasks.java:112-119`, `Web263GenOffload.java:60-70`,
  `target_teavm_263\src\main\java\net\minecraft\client\web\WebGenLane.java:211-236,463-469`, `WebGenWorker.java:411`.

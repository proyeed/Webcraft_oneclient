# ChunkMap

## 1. Fallback
- Class `net/minecraft/server/level/ChunkMap`. Restored (browser = harness, same set): `scheduleUnload(JChunkHolder)V`, `lambda$scheduleUnload$0(ChunkHolder,CompletableFuture,J)V`,
  `lambda$scheduleUnload$1(ChunkHolder,Void,Throwable)V`, `saveChunkIfNeeded(ChunkHolder,J)Z`.
- Culprit 1: fabric-lifecycle-events-v1, `fabric-lifecycle-events-v1.mixins.json:ChunkMapMixin`, `onChunkUnload`, `@Inject(method="lambda$scheduleUnload$0", at=@At(INVOKE, "Lnet/minecraft/server/level/ChunkMap;save(Lnet/minecraft/world/level/chunk/ChunkAccess;)Z"))`,
  5th param `@Local(name="chunk") ChunkAccess` (MixinExtras, not CAPTURE). Error: `Callback method onChunkUnload(...) failed injection check, (0/1) succeeded. Scanned 0 target(s).`
  -> restored scheduleUnload + both lambdas.
- Culprit 2: debugify, `debugify.mixins.json:basic.mc224729.ChunkMapMixin`, `alwaysAccessibleChunkSave(Z)Z`, `@ModifyExpressionValue(method="saveChunkIfNeeded", at=@At(INVOKE, "Lnet/minecraft/server/level/ChunkHolder;wasAccessibleSinceLastSave()Z"))`.
  Error: `Callback method alwaysAccessibleChunkSave(Z)Z ... (0/1) succeeded. Scanned 0 target(s).` -> also restored `saveChunkIfNeeded(ChunkHolder,J)Z`.
- No other mod handler targets the restored methods (the other ChunkMap handlers in the log, architectury `save`, modernfix `dropProtoChunks`, vmp, c2me, go to non-restored methods).

## 2. Why it failed on the port body
- Fabric: the port unload lambda never calls `save(ChunkAccess)Z`; it calls `ALOAD 6; ALOAD 7; ICONST_1; INVOKEVIRTUAL ChunkMap.saveIfTime(ChunkAccess,BooleanSupplier,Z)I` (port L6). 0 targets.
  The `@Local(name="chunk")` would resolve (port LVT `chunk ChunkAccess L4 L3 6`).
- Debugify: the port split the method. `saveChunkIfNeeded(ChunkHolder,J)Z` is now an 11-line delegate `ALOAD 0; ALOAD 1; LLOAD 2; ACONST_NULL; INVOKEVIRTUAL saveChunkIfNeeded(ChunkHolder,J,BooleanSupplier)Z; IRETURN`.
  The name-only selector picked that delegate, which has no `wasAccessibleSinceLastSave` call; the real check moved into the port-added 4-arg overload.

## 3. What the port body does that Mojang's does not
- `lambda$scheduleUnload$0` (the decisive one). Port order: re-check `pendingUnloads.get(pos) == chunkHolder`; save first with a time budget
  `saveIfTime(chunk, this.activeUnloadHaveTime, true)`; if it returns <0 (out of time): `unloadTaskDeferred = true; scheduleUnload(pos, holder); RETURN` (retry next tick, chunk stays pending);
  then `pendingUnloads.remove`, `setLoaded(false)`; if saved: `Web263ServerLoad.savesUnload++` and `this.unloadSavesThisTick++`; `level.unload`, light updates,
  `nextChunkSaveTime.remove(packedPos)` and `featureTouchedChunks.remove(packedPos)`; null chunk -> just `pendingUnloads.remove`.
  Mojang: `remove`, `setLoaded(false)`, `save(chunk)` (no budget, never defers), `level.unload`, light, `nextChunkSaveTime.remove`.
- Note `save(ChunkAccess)Z` is itself a port method: `saveIfTime(chunk, null, false) > 0`. So Mojang's restored lambda still saves through the port's browser save path
  (`webChunkSaveHook`, `SerializableChunkData.copyOf`, featureTouched/TERRAIN skip, `Web263ServerLoad.savesTotal`). No browser storage hook is lost; `markUnloaded=false` only skips a second `setLoaded(false)` that Mojang already did.
- What is lost, and which non-restored port methods depend on it (all in `port263\java\net\minecraft\server\level\ChunkMap.java`):
  - `unloadSavesThisTick++`: `processUnloads` (line 492ff) caps unload saves at `MAX_UNLOAD_SAVES_PER_TICK = 10` when the queue is <= 256 and gates `saveChunksEagerly` on `unloadSavesThisTick < 10`.
    With the Mojang lambda the counter stays 0: the cap never triggers, only `haveTime` bounds unload saves, and eager saves run every tick that has time left.
  - `activeUnloadHaveTime` / `unloadTaskDeferred`: set and checked by `processUnloads`; the Mojang lambda never reads/sets them, so a save started near the end of the tick budget always runs.
  - `featureTouchedChunks.remove`: the set (filled by `applyStep` FEATURES and by loads of TERRAIN chunks, lines 645/718) is read by `saveIfTime` to decide whether a TERRAIN..pre-FEATURES proto chunk must be saved.
    Without the remove, unloaded positions stay in the set: memory grows by one long per touched chunk, and a regenerated proto chunk at that position is saved when the port would skip it. Only extra saves, never a missed save.
  - `Web263ServerLoad.savesUnload`: stats counter only.
- `saveChunkIfNeeded(ChunkHolder,J)`: only caller `saveAllChunks(false)` path (port javap: `saveAllChunks` @192). Port = 4-arg with `haveTime=null`, which calls `saveIfTime(chunk, null, false)`
  and returns `status > 0`; Mojang calls `save(chunk)` = the same `saveIfTime(chunk, null, false) > 0`. Same checks (`wasAccessibleSinceLastSave`, `isReadyForSaving`, Imposter/LevelChunk, `isUnsaved`, `nextChunkSaveTime`, `refreshAccessibility`, +10000 ms). Identical behaviour.
- `scheduleUnload`, `lambda$scheduleUnload$1`: identical (diff shows only parameter-name lines).

## 4. Ruling
- `saveChunkIfNeeded(ChunkHolder,J)`: (a) nothing lost (proof above: with null haveTime the port path reduces to Mojang's `save()` call).
- `lambda$scheduleUnload$0`: (b-perf). Unload saves lose the 10-per-tick cap and the mid-task time-budget deferral, eager saves lose their gate, and `featureTouchedChunks` leaks.
  In the browser this means more chunk serialisations per tick while chunks unload (flying, teleport, view-distance drop), so longer server ticks / hitches; size not measured.
  No hang (Mojang's loop is still bounded by `haveTime` per task in `processUnloads`), no lost save, browser storage hook still runs.
- Side note (functional, debugify): in the woven class debugify's fix sits only in the restored 2-param method; the port's 4-arg overload, which `saveChunksEagerly` calls (javap @165), has no handler
  (Dump of `ChunkMap-client-out.class` 4-arg: plain `wasAccessibleSinceLastSave`, no `modifyExpressionValue$...debugify`). So MC-224729's fix misses the eager-save path. The plan below fixes that too.

Port plan:
- fabric-lifecycle-events-v1 `ChunkMapMixin.onChunkUnload`: change `at` from `@At(value="INVOKE", target="Lnet/minecraft/server/level/ChunkMap;save(Lnet/minecraft/world/level/chunk/ChunkAccess;)Z")`
  to `@At(value="INVOKE", target="Lnet/minecraft/world/level/chunk/LevelChunk;setLoaded(Z)V", shift=At.Shift.AFTER)` (ordinal 0). Keep `@Local(name="chunk")`.
  It then hits port L11 `INVOKEVIRTUAL LevelChunk.setLoaded(Z)V` (after the deferral return and after `pendingUnloads.remove` succeeded), so it fires once per real unload, before `level.unload`, as Mojang does
  (Mojang also fires right after `setLoaded(false)`). The handler only acts on `LevelChunk` (`instanceof` at offset 2), the same branch the setLoaded call is in. `saveIfTime`'s own `setLoaded` is in another method, so no second match.
  Caveat: in the port the chunk is already saved when the event fires (Mojang fires just before `save`). Targeting `saveIfTime` instead keeps "before save" but fires again on every deferral. If a mod in the pack writes chunk data in `CHUNK_UNLOAD`, that decides it; I did not check the listeners.
- debugify `mc224729.ChunkMapMixin.alwaysAccessibleChunkSave`: change `method="saveChunkIfNeeded"` to
  `method="saveChunkIfNeeded(Lnet/minecraft/server/level/ChunkHolder;JLjava/util/function/BooleanSupplier;)Z"`. It then hits the port 4-arg's first instruction pair `ALOAD 1; INVOKEVIRTUAL ChunkHolder.wasAccessibleSinceLastSave()Z` (1 target),
  covering `saveAllChunks` (through the delegate) and `saveChunksEagerly`, which together are Mojang's two callers of `saveChunkIfNeeded`.

## 5. Evidence
- `work\h\ChunkMap-client.txt` ([FB1 culprit]/[FB1 cause]/[result] lines).
- `work\diff\ChunkMap.txt`: lambda diff (port L4-L16: `pendingUnloads.get`, `saveIfTime`, `unloadTaskDeferred`, `Web263ServerLoad.savesUnload`, `unloadSavesThisTick`, `featureTouchedChunks.remove`);
  saveChunkIfNeeded diff (80 vs 11 lines, delegate); WOVEN lambda with `handler$zza000$fabric-lifecycle-events-v1$onChunkUnload` before `save`; WOVEN saveChunkIfNeeded with `modifyExpressionValue$zzj000$debugify$alwaysAccessibleChunkSave`.
- `Dump` of `work\cls\ChunkMap-port.class`: `save(ChunkAccess)Z` = `saveIfTime(chunk,null,false) > 0`; `saveIfTime` (budget check `ALOAD 2; IFNULL; getAsBoolean; IFNE; ICONST_M1; IRETURN`, `webChunkSaveHook`, `featureTouchedChunks.contains`); 4-arg `saveChunkIfNeeded`.
- `javap -c -p work\cls\ChunkMap-port.class` field users: `processUnloads` (unloadSavesThisTick, activeUnloadHaveTime, unloadTaskDeferred), `saveChunksEagerly` -> 4-arg @165, `saveAllChunks` -> 2-param @192.
- Mod bytes from `work\modcp-noplugin.zip`: `net/fabricmc/fabric/mixin/event/lifecycle/ChunkMapMixin.class` (Inject + `@Local(name="chunk")`), `dev/isxander/debugify/mixins/basic/mc224729/ChunkMapMixin.class`.
- Source: `webcraft-b93src\port263\java\net\minecraft\server\level\ChunkMap.java` lines 426-445, 492-545, 598-608, 642-646, 715-720.

# FB2: LivingEntity, ServerLevel, ChunkMap and NoiseBasedChunkGenerator mixins fit Webcraft's 26.3 port bodies (FB1 plans 1, 2, 8, 9)

Written 2026-12-28 (item it_7771e1b6). `F` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FB2-server-fallback-ports`, `H` = `...\webcraft-goal\handover`, `SRC` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src`.
Offline only (JJ online): no browser, no CDP, no test Chrome, no InitTest, no engine source build. Nothing was written outside `F`; the client-side classes and ModelManager were not touched. No mixin or option was switched off, no `require=0`, no handler body was written or changed: the three mod-side ports change injector annotations only, and the three port-side changes change Webcraft's port source so the mods' own injectors fit.

## 0. Result

| class | fallback before (b93-32 harness) | FB2 change | fallback after | mod handlers applied (client / server) | Webcraft port code in the woven body |
|---|---|---|---|---|---|
| LivingEntity | `hurtServer` restored (fabric-entity-events `afterDamage`) | **port-side**: `float originalDamage = damage;` after the clamp, passed to both `CriteriaTriggers` | **none** (`restored=null`) | 99/100, 61/61 (same as before; the 1 miss is particle_core, unrelated, see 3.5) | `webServerDamageHook.onDamage` kept |
| ServerLevel | `explode` restored (Lithium `runDelayedExplosionWithoutCountingBlocks`) | **port-side**: player-loop variables declared before the loop (no CHOP frames; root cause in 1.2) + **mod-side**: Lithium `@At("RETURN")` -> `@At("TAIL")` | **none** | 32/32, 32/32 | `webExplosionHook.onExplosion` + its cancel `RETURN` kept |
| ChunkMap | `scheduleUnload` + lambdas, `saveChunkIfNeeded(ChunkHolder,J)` restored (fabric-lifecycle `onChunkUnload`, debugify `alwaysAccessibleChunkSave`) | **port-side**: unload lambda runs in Mojang's order (budget check first, then remove, `setLoaded(false)`, `save(chunk)`) + **mod-side**: debugify selects the port's 4-arg `saveChunkIfNeeded` | **none** | 37/38, 37/38 (same as before; the miss is vmp, unrelated) | 10-per-tick cap, deferral, `featureTouchedChunks.remove`, `Web263ServerLoad.savesUnload` kept |
| NoiseBasedChunkGenerator | `buildTerrain` + `lambda$buildTerrain$0` restored (zfastnoise `cancelSetAdd`) | **mod-side, annotation only**: `cancelLocking` and `cancelSetAdd` also select the port's `web263BuildTerrain` | **none** | 5/5, 5/5 | array section list and carver-biome cache (8-arg `generateCarvers`) kept |

Broken ports were caught (section 4.4). Both b93-32 pages check-build with FB2's entries: **310 ok / 0 FAIL / 1 skip**, `syntax check: ok 11 scripts` (section 5).

**What can ship when:** the three mod-side entries (`F\ports\FB2-ports.json`) work in a page build now. The three port-side changes are source patches for the next engine source build (`F\patches\port263\...`); a page build cannot carry them. Until then LivingEntity, ServerLevel and ChunkMap keep falling back exactly as in b93-32 (the Lithium TAIL entry alone changes nothing there; proven in 4.3).

## 1. Per class: what changed and why

### 1.1 LivingEntity.hurtServer (FB1 plan 1, port-side)
- Why it fell back: the decompiled source the port is built on lost Mojang's `float originalDamage = damage;` (both triggers got `damage, damage`), so `afterDamage`'s `@Local(name="originalDamage")` matched nothing at TAIL.
- Change (`F\patches\java\LivingEntity.diff`): the local is re-added right after `if (damage < 0.0F) damage = 0.0F;`, as in Mojang's body, and both `CriteriaTriggers.ENTITY_HURT_PLAYER/PLAYER_HURT_ENTITY.trigger(...)` get `originalDamage, damage`. The web hook stays before `isSleeping()`, so `originalDamage` records the hook-adjusted, clamped damage, the same point Mojang records it. Side effect: the advancement triggers get the real original damage again (it was a decompiler bug).
- javac puts the local in slot 4 (`LOCALVARIABLE originalDamage F L11 L49 4` in the woven body).

### 1.2 ServerLevel.explode (FB1 plan 2)
- FB1's plan (TAIL only) **does not work on its own**. The harness proves TAIL still fails on the port body (`F\logs` / 4.3). The root cause was found offline:
  - Mixin 0.8.7 (Webcraft's `mixin-classes`, byte-identical `Locals.class` and `ClassInfo$FrameData.class` to Fabric's sponge-mixin 0.17.5) computes the locals at an injection point from the class's **compressed** StackMapTable. At a CHOP frame, `FrameData.size` is clamped up to the method's parameter size (`size = max(rawSize, initialFrameSize)`, decompiled in `F\work\decomp\out\ClassInfo.java:927-933`), and `getAdjustedFrameSize` subtracts that, so every local past the parameters is reset (`Locals.java`, CHOP branch). javac ends the player loop with `chop 2` + `chop 1` right before the final `RETURN`, so at that RETURN `explosion` (slot 19) is invisible to `@Local`.
  - Evidence (`F\evidence\locals-at-returns-ServerLevel-explode.txt`, Mixin's own `Locals.getLocalsAt` run through `F\tools\src\LocTest.java` with ClassInfo built from the same bytes): port body at the final RETURN `17=- 18=- 19=- ...`; Mojang's own 26.3 body the same; the same port bytes with ClassInfo read with expanded frames: `19=explosion`. So Mojang's body has the same problem; the b93-32 "fit Mojang's bodies" retry only succeeded because ClassInfo still held the port's frame list (17 frames) while the restored Mojang body has 16, which shifts the CHOP away from the RETURN by accident.
- Port-side change (`F\patches\java\ServerLevel.diff`): the loop `for (ServerPlayer player : this.players)` becomes an iterator loop with `playerIterator`, `player` and `playerKnockback` declared (as `null`) before it. Same calls in the same order, one `getHitPlayers()` call per player as before; javac then writes no CHOP frame after `explosion` (`F\evidence\stackmap-ServerLevel-explode-javac-fb2.txt`: the last frames are `full_frame` x4 and `same`). `webExplosionHook` and its cancel are unchanged.
- Mod-side change: Lithium `runDelayedExplosionWithoutCountingBlocks` `@At("RETURN")` -> `@At("TAIL")`. With the port-side change alone the unchanged Lithium mixin also applies once (4.3): MixinExtras skips the hook's early RETURN only because `explosion` cannot be resolved there. TAIL states the intended single target (the final RETURN, where `explosion` is live), so a later Mixin that resolves locals differently cannot place the callback on the early return with an unassigned slot. Mojang's body has one RETURN, so TAIL = RETURN there.

### 1.3 ChunkMap (FB1 plan 8)
- **fabric-lifecycle `onChunkUnload`, port-side (no mod change).** The brief requires the event at the same point relative to the save as on a PC. Mojang's lambda (`SRC\build\raw\...\ChunkMap.java:524-529`): `pendingUnloads.remove`, `setLoaded(false)`, **event**, `save(chunk)`, `level.unload`. The port saved first (`saveIfTime(chunk, haveTime, true)`) so it could defer when out of time, so no point in the port body gives "after setLoaded, before save, once" (FB1's `setLoaded shift=AFTER` retarget fires after the save). So the port body changed (`F\patches\java\ChunkMap.diff`):
  - the time-budget check moves in front: `if (haveTime != null && chunk.isUnsaved() && !haveTime.getAsBoolean())` -> `unloadTaskDeferred = true; scheduleUnload(...); return;` (chunk stays pending, as before);
  - then Mojang's order: `pendingUnloads.remove`, `setLoaded(false)`, `boolean saved = this.save(chunk)` (`save` = `saveIfTime(chunk, null, false) > 0`, the port's browser save path with `webChunkSaveHook`);
  - kept: `savesUnload++`/`unloadSavesThisTick++` when saved, `level.unload`, light updates, `nextChunkSaveTime.remove`, `featureTouchedChunks.remove`.
  - Fabric's original `@At(INVOKE ChunkMap.save(ChunkAccess)Z)` + `@Local(name="chunk")` now fits: woven lambda calls `setLoaded(false)` (line 66), `onChunkUnload` (line 76), `save` (line 77) in `F\evidence\woven-ChunkMap.txt`.
  - Cost: a save that runs out of budget after the status checks inside `saveIfTime` (e.g. after an `isExistingChunkFull` storage read) now completes instead of deferring. Only the 10-per-tick cap and the up-front check bound it. Not measured.
- **CHUNK_UNLOAD listeners in the pack** (`F\logs\chunk_unload_listeners.txt`, `...2.txt`, scan of all 140 jars + Webcraft's Fabric API): Fabric's own `LifecycleEventsImpl` (marks the chunk unloaded in `LoadedChunksCache`, fires `BLOCK_ENTITY_UNLOAD`, which `fabric-api-lookup` `BlockApiCacheImpl` uses to drop caches), Architectury `EventHandlerImpl` (re-fires `ChunkEvent.UNLOAD`; no other jar listens to it), and C2ME's `LifecycleEventInvoker` (fires the event itself from its own chunk system). None writes chunk data, but with the Mojang order they all see the chunk before it is serialised, as on a PC.
- **debugify `alwaysAccessibleChunkSave`, mod-side**: `method="saveChunkIfNeeded"` -> `["saveChunkIfNeeded(ChunkHolder,J,BooleanSupplier)Z", "saveChunkIfNeeded(ChunkHolder,J)Z"]`. The port's 2-arg method is a delegate without the check; the check is in the port's 4-arg overload, which both `saveAllChunks` (via the delegate) and `saveChunksEagerly` call, so MC-224729's fix now also covers the eager-save path it missed in b93-32. Mojang's 2-arg stays as second selector for any restore.

### 1.4 NoiseBasedChunkGenerator (FB1 plan 9, annotation-only port found)
- The port's `lambda$buildTerrain$0` has no `Set.add` (sections go into an array), so no annotation can make `cancelSetAdd`'s `(Set,Object)Z` redirect hit it. But the port's `web263BuildTerrain` (the gen-worker path, `WebGenWorker.java:411`) **is** Mojang's lambda loop: `Sets.newHashSet`, `acquire()`, `Set.add`, `release()` loops (`F\work\nbcg-port.javap.txt`, offsets 115/141/148/200/244).
- Port (annotation only, handler bodies untouched): both `zenxarch$cancelLocking` and `zenxarch$cancelSetAdd` keep their lambda selector and add `web263BuildTerrain(ChunkAccess,Beardifier,RandomState,BiomeManager,Set,Long2ObjectOpenHashMap)V`. Woven (`F\evidence\woven-NoiseBasedChunkGenerator.txt`): lambda line 67 `cancelLocking`; `web263BuildTerrain` lines 394 `cancelLocking`, 402 `cancelSetAdd`.
- zfastnoise's net effect is kept on both paths:
  - Mojang/PC: `acquire()` skipped, `Set.add` skipped, so the set is empty and `release()` never runs (no locking at all).
  - port `web263BuildTerrain`: identical to that.
  - port lambda: `acquire()` skipped; the array still holds the sections and `release()` runs on them (woven lines 121, 138). In Webcraft that is a no-op chain: `LevelChunkSection.release` -> `PalettedContainer.release` -> `ThreadingDetector.checkAndUnlock`, whose port body is a bare `return` (javap of `port/net/minecraft/util/ThreadingDetector.class`: `checkAndLock` and `checkAndUnlock` = `0: return`). So no lock is taken or released, the same net effect.
- Gain: zfastnoise now also applies to the gen-worker path, which b93-32 never wove (it only restored the server-thread lambda).
- The ported class starts from the existing 70-W3 port (`B90-beta90\p1\ports\13-U1-70-W3\70-W3.json`, "no-lock fill and direct section palette writes"), so FB2's entry has the same `original` and must be loaded first (section 6).

## 2. Files (sha256)

| file | bytes | sha256 |
|---|---|---|
| `F\ports\FB2-ports.json` (3 entries, reapply format) | 49,771 | `A271E843A0844F3F3E2BA7C3495CE37D960098B97D006AB8062ABDA40FC12320` |
| `F\patches\port263\net\minecraft\world\entity\LivingEntity.json` | 1,254 | `22BF320CB6C69A98FAC46F9F84C1A64E1216C1912CDBED13EF12A60C7BDC5949` |
| `F\patches\port263\net\minecraft\server\level\ServerLevel.json` | 3,678 | `442301EE40AD57A0434939A5068CAE75BD07135AB082907FF5167FC4B6225644` |
| `F\patches\port263\net\minecraft\server\level\ChunkMap.json` | 10,028 | `D92E5FEEDF4FA5C07AFB7959BA8C59D6F5DD71BE75D8F5A1AA085EFFC088BE3E` |
| `F\patches\java\LivingEntity.java` / `.diff` | 159,390 | `5C4C646A86CA39E27965C5F763BF1F29E641FD76113603262A161004D47D22BF` |
| `F\patches\java\ServerLevel.java` / `.diff` | 80,940 | `ADDA238EE0F481F54192ACECF7F4EF002B8E45C6C813BC0BEDE2EFBD1E8239A0` |
| `F\patches\java\ChunkMap.java` / `.diff` | 65,326 | `E19DEDBC3DA2D8C937D58D8109DEF73C832C8117138A6C1A865F3094516424B5` |
| `F\work\out\LivingEntity-port-javac.class` (proof class) | 148,908 | `C8E8190271C90731EF97CE9283EE5959556384AB7F8F15FEBD9143FCCC91FD1D` |
| `F\work\out\ServerLevel-port-javac.class` (proof class) | 99,538 | `A17ED264024F2F6370291244ED884E38BD3433AB6A30859455E257A110B006AC` |
| `F\work\out\ChunkMap-port-javac.class` (proof class) | 77,439 | `F64D1A5A7548DC3C14F14E178F22C36605373AF0AD79DC3CF339DFF834600DBC` |
| `F\work\out\lithium-ServerLevelMixin-fb2.class` | 4,680 | `9A5180E505DE9A5D3D39BB23CF2CB0370704FE9EF65E7D9DCD16BE521D77219D` |
| `F\work\out\debugify-ChunkMapMixin-fb2.class` | 4,103 | `E409CAEC6C47FFCAFEFAB21C3E480C485E89AB79EA08AFD847A6AEFEB790E5F7` |
| `F\work\out\zfastnoise-NoiseChunkGeneratorMixin-fb2.class` | 12,186 | `F44054FC6FEBBCD19C270E272BE62841160230CA336214BB48045899A1C75DF2` |
| `F\tools\build22-fb2.py` | 3,329 | `9C0D8827D75466AB545C65554FAB235E88B66A24D96C848518B7DB40BF0FF52B` |

Port entries (original = the jar's class bytes, what the page hashes):

| entry | original (bytes, sha256) | ported (bytes, sha256) |
|---|---|---|
| Lithium `no_air_counting.ServerLevelMixin` (lithium-fabric-0.25.3+mc26.2) | 4,682 `2636AB16...0165FABF` | 4,680 `9A5180E5...1D77219D` |
| debugify `mc224729.ChunkMapMixin` (debugify-26.2.0.1) | 3,956 `D90D5D3E...4EB9515E` | 4,103 `E409CAEC...B790E5F7` |
| zfastnoise `perf.noise.NoiseChunkGeneratorMixin` (zfastnoise-1.1.1+26.2) | 6,947 `FEEF6957...A205B5D9` | 12,186 `F44054FC...A1C75DF2` |

Tools: `F\tools\src\FB2Port.java` (ASM: annotation edits; `transplant` copies javac-compiled methods into the engine port class; also the ASM experiments), `F\tools\run2.py` (FB1 harness runner + `-Dfb2.engine/-Dfb2.mods` overlays), `F\tools\src\Harness.java` (FB1's + overlays), `F\tools\count.py` (handler counts, port-code markers), `F\tools\cmpbody.py`, `F\tools\mkentries.py`, `F\tools\mkpatches.py` (writes the patches with Webcraft's own `scripts\source_edits.py` and checks `apply_edits(raw, patch) == edited source`), `F\tools\src\LocTest.java` (Mixin `Locals.getLocalsAt` probe).

## 3. How the port-side changes were proven without an engine build

1. `mkpatches.py` applies the edits to `SRC\port263\java\...` and regenerates each patch from `SRC\build\raw` (asserts the old patch rebuilds the current port source, and the new patch rebuilds the edited source).
2. javac 25 (`-g:vars -proc:none`, classpath = engine-classes.zip unpacked (port first) + 222 Prism library jars, sourcepath port263 + target_teavm_263) compiles the **current** port sources to bodies that are code-identical to the engine's port classes: `cmpbody.py` (labels renumbered): `explode 182 vs 182 identical=True`, `hurtServer 403 vs 403 identical=True`, `lambda$scheduleUnload$0 139 vs 139 identical=True`. So this javac output stands in for the engine build.
3. The same javac compiles FB2's sources; `FB2Port transplant` puts only the changed method (`hurtServer`, `explode`, `lambda$scheduleUnload$0`) into the engine port class; everything else is the engine's bytes. Those `*-port-javac.class` files are what the harness ran.

## 4. Raw proof output (`F\logs`, `F\work\h\<tag>\`)

### 4.1 Before (tag `base`, b93-32 inputs, `F\logs\run-base.log`) — reproduces FB1
```
LivingEntity client/server: [FB1 culprit] ... fabric-entity-events-v1.mixins.json:LivingEntityMixin ... afterDamage ... (0/1) succeeded
   [result] transformed=true failures=0 restored=[hurtServer(...)Z]
ChunkMap client/server: culprits fabric-lifecycle ChunkMapMixin, debugify mc224729.ChunkMapMixin
   [result] ... restored=[saveChunkIfNeeded(...J)Z, scheduleUnload(...)V, lambda$scheduleUnload$1(...), lambda$scheduleUnload$0 ...]
ServerLevel client/server: culprit lithium ...no_air_counting.ServerLevelMixin  restored=[explode(...)V]
NoiseBasedChunkGenerator client/server: culprit zfastnoise ...cancelSetAdd ... Scanned 0 target(s)  restored=[buildTerrain(...), lambda$buildTerrain$0(...)]
```

### 4.2 After (tag `fb2`, all FB2 classes, `F\logs\run-fb2.log`, `F\logs\count-fb2.txt`)
```
== fb2 LivingEntity client configs 26   [result] transformed=true failures=0 restored=null
== fb2 LivingEntity server configs 11   [result] transformed=true failures=0 restored=null
== fb2 ChunkMap client configs 14       [result] transformed=true failures=0 restored=null
== fb2 ChunkMap server configs 14       [result] transformed=true failures=0 restored=null
== fb2 ServerLevel client configs 13    [result] transformed=true failures=0 restored=null
== fb2 ServerLevel server configs 13    [result] transformed=true failures=0 restored=null
== fb2 NoiseBasedChunkGenerator client configs 6  [result] transformed=true failures=0 restored=null
== fb2 NoiseBasedChunkGenerator server configs 6  [result] transformed=true failures=0 restored=null
```
No `[FB1 culprit]` line in any run. Handler counts (`count.py`: merged `...$<mod>$<handler>` method exists and is called from a method of the class), identical to `base` (`F\logs\count-base.txt`):
```
LivingEntity client 99/100, server 61/61   (MISS both before and after: particle_core turnOffPotionParticles @WrapWithCondition, client)
ServerLevel  client 32/32,  server 32/32
ChunkMap     client 37/38,  server 37/38   (MISS before and after: vmp preventExtraSendChunks, 1.20-era Krypton selectors)
NoiseBasedChunkGenerator client 5/5, server 5/5
port code webServerDamageHook in hurtServer: present   (base: ABSENT)
port code webExplosionHook in explode: present         (base: ABSENT)
port code activeUnloadHaveTime / unloadSavesThisTick / featureTouchedChunks / Web263ServerLoad.savesUnload in lambda$scheduleUnload$0: present (base: ABSENT)
port code anewarray / 8-arg generateCarvers in lambda$buildTerrain$0: present (base: ABSENT)
```
Key woven lines (`F\evidence\woven-key-lines.txt`, full bodies in `F\evidence\woven-*.txt`, server side):
```
LivingEntity.hurtServer  72: INVOKEINTERFACE LivingEntity$WebServerDamageHook.onDamage
                        459: INVOKEVIRTUAL handler$zzc000$fabric-entity-events-v1$afterDamage    468: LOCALVARIABLE originalDamage F L11 L49 4
ServerLevel.explode      74: INVOKEINTERFACE ServerLevel$WebExplosionHook.onExplosion  76: RETURN (hook cancel, no callback)
                        126: RETURN (architectury cancel)   221: handler$zzm000$lithium$runDelayedExplosionWithoutCountingBlocks  222: RETURN
ChunkMap.lambda$scheduleUnload$0  66: LevelChunk.setLoaded  76: handler$zza000$fabric-lifecycle-events-v1$onChunkUnload  77: ChunkMap.save  88/91: unloadSavesThisTick
ChunkMap.saveChunkIfNeeded(ChunkHolder,J,BooleanSupplier)Z  169: wasAccessibleSinceLastSave  172: modifyExpressionValue$zzj000$debugify$alwaysAccessibleChunkSave
NoiseBasedChunkGenerator  lambda 67: cancelLocking; web263BuildTerrain 394: cancelLocking, 402: cancelSetAdd
```

### 4.3 ServerLevel variants
| run (tag) | ServerLevel port | Lithium | result |
|---|---|---|---|
| `fb2` before the port-side fix (ASM run, `F\work\h\fb2` first pass) | engine port | TAIL | culprit Lithium, `restored=[explode]` |
| `lithium-ord1` | engine port | `RETURN ordinal=1` | culprit Lithium, `restored=[explode]` |
| `sl-fullframes` | engine port with its 2 CHOP frames re-encoded as FULL (code unchanged) | TAIL | `restored=null` |
| `fb2` | FB2 javac port | TAIL | `restored=null` |
| `javac-return` | FB2 javac port | original RETURN | `restored=null`, one callback at the final RETURN only (`F\evidence\woven-ServerLevel-explode-unported-lithium.txt`) |
| `base` | engine port | original RETURN | culprit Lithium (b93-32 state) |

### 4.4 Deliberately broken ports (caught)
```
== lithium-broken ServerLevel client/server   (@At("TAIL") replaced by RETURN ordinal=0 = the hook's early return)
   [FB1 culprit] ... no_air_counting.ServerLevelMixin ... Critical injection failure ... runDelayedExplosionWithoutCountingBlocks
   [result] ... restored=[explode(...)V]
== living-broken LivingEntity client/server   (local named "originalDmg" instead of "originalDamage")
   [FB1 culprit] ... fabric-entity-events-v1.mixins.json:LivingEntityMixin ... afterDamage
   [result] ... restored=[hurtServer(...)Z]
```

## 5. Check builds (b93-32 line + `F\ports`)

`F\tools\build.ps1 -kind lithium|plain` = B32's build script with its exact recipe dirs, running `F\tools\build22-fb2.py` (SRC3's `build22.py` with `F\ports` added in front of `B93_FIRST_PORTS`). Logs `F\logs\build-lithium.log`, `F\logs\build-plain.log`.

| | lithium | plain |
|---|---|---|
| file | `F\build\webcraft-v31-preview-b93-32-fb2-lithium.html` | `F\build\webcraft-v31-preview-b93-32-fb2.html` |
| bytes | 134,747,799 | 134,747,799 |
| sha256 | `7E61427F80318BB1C339671086E3ADD9D8489B3CF182CB8152501C1D27BAB8C5` | `45C070A3DB901455C1610D449F748C3674DD326DAD0DF13799D8B503725C13D8` |
| ok / FAIL / skip | **310 / 0 / 1** (only `S1-023-remap-scan-indexof`, the known skip) | **310 / 0 / 1** (same) |
| ports | 648 (b93-32: 646; +2 new originals Lithium, debugify; zfastnoise replaces 70-W3's entry for the same original) | 648 |
| node --check | `syntax check: ok 11 scripts` (reapply.py runs `--check` with KiroCrew.exe as Node on every changed script) | same |
| time | 67 s | 70 s |

These are check builds, not previews: nothing was copied to the Desktop.

## 6. Fold-in steps

Page build (next b93-x, works now):
1. Add `H\FB2-server-fallback-ports\ports` to the **front** of `B93_FIRST_PORTS` (as `F\tools\build22-fb2.py` does). It must load before `B90-beta90\p1\ports`, or reapply keeps 70-W3's older zfastnoise entry for the same original.
2. Expect 648 ports (+2) on top of whatever else the build adds, and the three FB2 names once each in the translator's port table.

Engine source build (when one is allowed):
3. Replace `SRC\patches\port263\net\minecraft\world\entity\LivingEntity.json`, `...\server\level\ServerLevel.json`, `...\server\level\ChunkMap.json` with `F\patches\port263\...` (each rebuilds `F\patches\java\<Class>.java` from `build\raw`, checked). Diffs: `F\patches\java\*.diff`.
4. After that build, rerun the proof against the built classes: copy the new `port/...` classes over `F\work\out\*-port-javac.class` (or point `run2.py`'s `ENG` at them) and run `python F\tools\run2.py fb2 LivingEntity ServerLevel ChunkMap NoiseBasedChunkGenerator` and `count.py`. Expect `restored=null` 8x and the counts in 4.2. For ServerLevel also check the StackMapTable of `explode` has no `chop` after `explosion` (javap; the build's javac must be the same family as the one used here, which reproduced the current port bodies exactly).

## 7. Console lines for a later browser test (from FB1 section 4)

Client page and server worker (singleplayer/LAN host):
- **0** lines `Mixins into net/minecraft/world/entity/LivingEntity fit Mojang's bodies`, `... net/minecraft/server/level/ServerLevel ...`, `... net/minecraft/server/level/ChunkMap ...`, `... net/minecraft/world/level/levelgen/NoiseBasedChunkGenerator ...` (the first three only after the engine build with FB2's patches; NoiseBasedChunkGenerator with the page build alone).
- **0** `Critical injection failure` lines for `afterDamage`, `runDelayedExplosionWithoutCountingBlocks`, `onChunkUnload`, `alwaysAccessibleChunkSave`, `zenxarch$cancelSetAdd`; no `left out` line for these mixins.
- `[mods] Applied source compatibility port: Lithium: ...runDelayedExplosionWithoutCountingBlocks @At("RETURN") -> @At("TAIL") ... (FB2)`, `... debugify: ...alwaysAccessibleChunkSave ... (FB2)`, `... zfastnoise: perf.noise ... web263BuildTerrain ... (FB2, replaces 70-W3 entry)`, once each.
- Functional: a JS mod's server-damage listener fires and can change/cancel damage (LivingEntity); a JS explosion listener fires and returning true cancels the explosion (ServerLevel); chunks unload and reload with their block entities intact while flying (ChunkMap); terrain generates normally on worker and inline paths (NoiseBasedChunkGenerator).

## 8. Open line (not in this item), not checked, risks

- **Open line, recommended as its own item:** the CHOP-frame locals bug (1.2) is in the Mixin runtime, not in ServerLevel. Any `@Local`/`LocalCapture` whose injection point sits just after a CHOP frame in any class (port or Mojang) sees only the parameters. Re-reading class metadata with expanded frames fixed it in `LocTest` (`Option.CLASSREADER_EXPAND_FRAMES`), but setting that option in the harness after `WebMixin.start` (and as `-Dmixin.env.classReaderExpandFrames=true`) did **not** change the harness result, so where Webcraft's ClassInfo gets its frames still needs tracing. A runtime fix would remove the need for source shapes like 1.2's loop.
- No browser run. The harness runs Webcraft's WebMixin on the JVM; the translator weave and the gen worker's use of woven `web263BuildTerrain` are unproven until a browser test.
- The port-side classes in the proof come from javac 25 on this PC plus method transplant, not from Webcraft's engine build; 3. shows javac reproduces the current bodies exactly, but the engine build is the final word (step 4).
- ChunkMap: the up-front budget check can let a slow save finish instead of deferring (1.3); unload hitching not measured.
- The harness removes config plugins (Lithium/ModernFix option plugins); the browser lines named the same culprits anyway (FB1).

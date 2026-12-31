# FB1: every "fit Mojang's bodies, not the port's" fallback in the b93-29 logs, judged

Written 2026-12-28, about 11:35 AM PST. `F` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FB1-mojang-fallbacks`.
Offline only (JJ online): no browser of any kind, no CDP, no InitTest. Nothing was written outside `F`. **No ports or recipes were written**; the plans below are for a follow-up item.

## 0. Result

The T29 logs (`t29L.console.log`, `t29P.console.log` and the three `t29N*.chrome_debug.log` runs) contain the same **17 fallback classes** on every run, client page and server worker alike (`F\tools\list.py`). After leaving out INJ1's two (`ServerSelectionList$OnlineServerEntry`, `ServerPlayerGameMode`) and INJ2's two (`Brain`, `SimpleBitStorage`), **13 classes remain**. Every one was reproduced offline, and the restored method set matches the browser's line exactly in all 13 (`F\work\diff\summary.json`, `same: true`).

| category | count | classes |
|---|---|---|
| (a) nothing lost | **4** | MinecraftServer, StateDefinition, FolderRepositorySource, Entity (Entity has a negligible allocation, see below) |
| (b-func) browser behaviour lost | **4** | LivingEntity, ServerLevel, EntityRenderDispatcher, SectionCompiler |
| (b-perf) only speed/memory lost | **5** | ClientLevel, ParticleGroup, ModelManager, ChunkMap, NoiseBasedChunkGenerator |

Priority for ports: the four (b-func) first, then ModelManager (the whole model bake moves before the TitleScreen in modded packs) and ParticleGroup (about 10-25 MB of extra heap).

## 1. How it was checked

- `F\tools\prep_all.py` builds `F\work\modcp-all.zip`. It holds all 140 input jars except Sodium, Iris, Sodium Extra and SSPB, plus Webcraft's own Fabric API 0.169.0+26.3 (nested jars flattened). It applies 645 b93 port entries, using the same port directories as INJ1's `prep.py`. It also writes `F\work\index.json`, which lists every mixin into the 13 classes with its handlers' `method` selectors. `F\tools\candidates.py` gives the per-class handler list (`F\work\candidates.txt`).
- The harness is `F\tools\src\Harness.java`, a copy of INJ1's with three changes:
  - `changed()` reads `port/classes.json[n][0]` from `engine-classes.zip`, as the page does (INJ1 diffed bodies). The list is saved as `F\work\changed.txt`.
  - It can read a per-run config overlay.
  - It writes the in, out and base classes.
- `F\tools\src\net\minecraft\client\web\mixin\WebMixin.java` is Webcraft's own `WebMixin.java` with print lines added. Nothing else changed. It prints `[FB1 culprit]` (the mixin that forced the fallback, plus Mixin's error) and `[FB1 step]` (which methods now have Mojang's body).
- The mixin runtime is INJ1's `mixin-classes-mf.jar`: b93 `mixin-classes.zip` with Sponge Mixin 0.8.7 and MixinExtras 0.5.5.
- `F\tools\run.py` runs each class on the side or sides where the browser printed it. It loads every config that targets the class, with config plugins removed (they need a live Fabric Loader). Each config is trimmed to its mixins into that class, as INJ2 did. Without that trim, unrelated 26.2-only mixins (e.g. Lithium `RedStoneWireBlockMixin`) failed in prepare and dropped whole configs in the harness. Logs: `F\work\h\<Class>-client.txt` / `-server.txt`, overview `F\work\run-all2.log`. All 22 runs ended with `failures=0`.
- `F\tools\diff.py` and `F\tools\src\Dump.java` write `F\work\diff\<Class>.txt` for each class. Each file has a Mojang-to-port unified diff for every restored method (labels renumbered), then the full port body, then the woven body. The engine classes come from `webcraft-b93src\build\mod-engine\engine-classes.zip` (`X.class` is Mojang's, `port/X.class` is the port).
- One finding file per class is in `F\work\findings\<Class>.md`, written from those bytes by 4 offline sub-agents (FolderRepositorySource by me). Each has these sections: fallback, why it failed on the port body, what the port does that Mojang's does not, ruling and port plan, evidence.

## 2. Per class

The culprit is the first mixin that failed on the port body, as named by the harness's `[FB1 culprit]` line. The "port does" column lists what Mojang's restored body lacks.

| # | class: restored methods | culprit (mod, config:mixin, handler) and Mixin error | port does that Mojang's does not | ruling |
|---|---|---|---|---|
| 1 | `LivingEntity.hurtServer` (client + worker) | fabric-entity-events-v1 `LivingEntityMixin.afterDamage`, `@Inject TAIL` with `@Local(name="originalDamage")`: 0/1 | Browser hook `webServerDamageHook.onDamage` (JS-mod server damage event: see, change or cancel damage; set in `WebWorkerServerHostV2.java:143`). The port has no `originalDamage` local because its decompiled source lost it (`damage, damage` passed to the two advancement triggers). | **b-func**: the JS damage event is gone whenever Fabric API is loaded |
| 2 | `ServerLevel.explode` (client + worker) | lithium `world.explosions.block_raycast.skip_air.no_air_counting.ServerLevelMixin.runDelayedExplosionWithoutCountingBlocks`, `@Inject RETURN` with `@Local(name="explosion")`: 0/1. The port's hook adds an early RETURN where `explosion` is not in scope. | Browser hook `webExplosionHook.onExplosion` (JS-mod explosion event; returning true cancels the explosion) | **b-func**: the JS explosion event and its cancel are gone with Lithium |
| 3 | `EntityRenderDispatcher.onResourceManagerReload` (client) | fabric-rendering-v1 `EntityRenderDispatcherMixin.createArmorRenderers`, `@Inject` with `@Local Context`: the port's body delegates to `web263LoadRenderers` | `web263LoadRenderers`: browser hook `webDynamicEntityRenderersHook` (renderers for boats and rafts that mods register at runtime), the stored `web263LastContext`, and lazy renderer loading | **b-func**: dynamic mod boats get no renderer; also a small startup cost |
| 4 | `SectionCompiler.compile` + `lambda$compile$0/1/2` (client) | fabric-renderer-api-v1 `block.render.SectionCompilerMixin.beforeLoopCompile`, `@Inject`: the port's `compile` wraps `web263Compile` | `web263Compile` is Mojang's loop plus three additions: shader-pack block IDs (`ShaderBlockIds`), animated-sprite tracking (`results.addAnimatedSprite`) and a SIMD sort for see-through blocks. Normal sections go to the `Web263MeshOffload` worker; `compile` meshes the sections it refuses (e.g. modded models). | **b-func**: in those sections, animated textures freeze and shader packs lose block IDs |
| 5 | `ClientLevel.doAnimateTick` (client) | polydium `client.perf.MixinAnimateTickFluid.polydium$fluidFromState`, `@WrapOperation ClientLevel.getFluidState(BlockPos)`: the port already calls `state.getFluidState()` | Section and biome shortcuts for air and single-biome sections; same particle calls in the same order | **b-perf**: per-tick CPU (about 1,334 samples per tick), not measured |
| 6 | `ParticleGroup.<init>` (client) | particle_core `ParticleGroupCountMixin.particle_core_modifyParticleMaxCount`, `@ModifyConstant 16384`: the port uses 1024, or 256 in low-memory mode | A smaller starting queue (1024 or 256); the cap in `add()` stays the port's either way | **b-perf (memory)**: with polytone x50, each group preallocates about 819k slots, about 10-25 MB of heap in total |
| 7 | `ModelManager.reload` + `lambda$reload$0..5` (client) | fabric-model-loading-api-v1 `ModelManagerMixin.hookModelCollect`, `@ModifyArg`: 0/1. The port's reload delegates to `web263Reload`. | Block and item model loading deferred past the TitleScreen. The live proof is t25L: Mojang's reload stitches the 2048x1024 blocks atlas at 53.8 s, while the vanilla page defers 11 atlases. Fabric's hooks run fine in the fallback. | **b-perf (startup)**: the whole bake runs before the TitleScreen in every pack with Fabric API |
| 8 | `ChunkMap.scheduleUnload` + lambdas, `saveChunkIfNeeded` (client + worker) | (1) fabric-lifecycle-events-v1 `ChunkMapMixin.onChunkUnload`, `@Inject` with a ChunkAccess local; (2) debugify `basic.mc224729.ChunkMapMixin.alwaysAccessibleChunkSave`, `@ModifyExpressionValue`: 0/1 | The unload lambda caps unload saves at 10 per tick, defers them by time budget, gates eager saves and prunes `featureTouchedChunks`. `saveChunkIfNeeded` behaves the same as Mojang's when there is no time budget. | **b-perf**: no save is skipped; unload saves are unthrottled and `featureTouchedChunks` grows |
| 9 | `NoiseBasedChunkGenerator.buildTerrain` + `lambda$buildTerrain$0` (client + worker) | zfastnoise `perf.noise.NoiseChunkGeneratorMixin.zenxarch$cancelSetAdd`, `@Redirect Set.add`: the port uses an array, not a HashSet | Carver-biome cache and an array-based section list. This only matters on the inline (server-thread) path; the gen worker runs `web263BuildTerrain`, which is not restored. | **b-perf**: inline-path terrain is slower; terrain itself is the same |
| 10 | `MinecraftServer.runServer` (client + worker) | modernfix `core.MinecraftServerMixin.trackTickTime`, `@Inject`: 0/1 | The port's tick loop. The browser never runs the restored loop: the translator sets `web263SkipRunServer`, `startServerLoop` calls `initServer` directly, the worker's `WebServerPump` ticks through the port's `runServerFrame(false)` (not restored), and `serverLoopHooks` re-runs the mods' runServer start and stop hooks. | **a**: only modernfix's watchdog tick time stays at -1; that watchdog then sleeps and never raises a false alarm |
| 11 | `StateDefinition.createMulti/SinglePropertyStates` + lambda (client + worker) | (1) modernfix `perf.state_definition_construct.StateDefinitionMixin.useArrayMap`, `@ModifyVariable`: 0/1; (2) ferritecore `fastmap.StateDefinitionMixin.skipSetNeighbors`, `@Redirect`: 0/1 | A cheaper neighbour table (memory and speed only) | **a**: ferritecore's FastMap and modernfix's FakeStateMap do the same job on Mojang's body. Keeping the port body would leave FastMap uninitialised (NPE), so the fallback is the correct result. |
| 12 | `FolderRepositorySource.discoverPacks` (client + worker) | Full configs: packed_packs `folders.FolderRepositorySourceMixin.discoverNestedPacks`, `@WrapOperation`. Trimmed configs: respackopts `FolderRepositorySourceMixin.createFilteredStream`, `@Redirect Files.newDirectoryStream`: 0/1. Both target calls exist only in Mojang's body. | The port (twin `patches\twins\...\FolderRepositorySource.json`) lists the VFS directory itself (`VirtualFileSystemProvider.getInstance().getFile(..).listFiles()`), takes only `*.zip`, does no validation and adds no folder packs | **a**: Mojang's body is a superset (folder packs, validator, logging). It runs on Webcraft's own VFS-backed `TFiles.newDirectoryStream` (`target_teavm_263\...\TFiles.java:371`, built on `TVfs.children`), so no browser path is lost. It is the 26.3 behaviour the pack mods expect. |
| 13 | `Entity.collide` (client + worker) | lithium `entity.collisions.movement.EntityMixin.collectEntities`, `@ModifyVariable` targeting `collectCollidersIgnoringWorldBorder`: the port calls `collectCollidersInto(..., ArrayList)` | An early exit for zero moves and a reused scratch list | **a**: Lithium's `postponeGetEntities` already skips the entity query and its `@Overwrite collideBoundingBox` replaces the main path. What remains is one ArrayList per step-up attempt. |

## 3. Port plans for the (b) cases (for a follow-up item; none written here)

These are injector-annotation ports in INJ1's style (reapply.py `{original, ported}` entries), unless the row says "port-side". Every plan keeps the mod's injector applied. None switches one off.

1. **LivingEntity (b-func), port-side.** In `patches\port263\net\minecraft\world\entity\LivingEntity.json`:
   - Re-add Mojang's `float originalDamage = damage;` after the `damage < 0` clamp.
   - Pass it to the two `CriteriaTriggers` calls, which currently get `damage, damage`.

   `afterDamage`'s `@Local(name="originalDamage")` then resolves on the port body. This also fixes the advancement values. A mod-side alternative (`@Share` captured earlier) is in `F\work\findings\LivingEntity.md`.
2. **ServerLevel (b-func).** Lithium `runDelayedExplosionWithoutCountingBlocks`: change `@At("RETURN")` to `@At("TAIL")`. It then hits only the final RETURN, where `explosion` (slot 19) is live, and Mojang's body is unchanged. The other two Lithium handlers and architectury's `explodePre` already fit the port body.
3. **EntityRenderDispatcher (b-func).**
   - fabric-rendering `createArmorRenderers`: change `method="onResourceManagerReload"` to `"web263LoadRenderers"`. Keep TAIL and `@Local(name="context")` (slot 2).
   - modernfix `setRendererField` has to move to the same method (PUTFIELD `renderers`). Its handler casts the map to `EntityRendererMap`, but the port stores a `HashMap`.
   - The sub-agent suggested switching off modernfix `dynamic_entity_renderers`. **That is rejected under JJ's no-switch-off rule.** Take its other option instead: change the port to keep the map that `createEntityRenderers` returns when it is modernfix's `EntityRendererMap`, so the hook writes into that map. The same applies to `web263GetOrRefreshRenderer`.
4. **SectionCompiler (b-func).**
   - Retarget fabric-renderer `beforeLoopCompile` and `tesselateBlockProxy`, plus the other `compile` handlers (modernfix `fastBetweenClosed`, and polydium or obe if present), to `method="web263Compile"`.
   - `beforeLoopCompile` needs a handler shape for `web263Compile`'s leading `Results` parameter. Check any handler that reads arguments by index.
   - Also open (`F\work\findings\SectionCompiler.md`): whether `Web263MeshOffload`'s verification compares against the meshes `compile` builds.
5. **ModelManager (b-perf).**
   - Move fabric-model-loading's six reload-body hooks to `web263Reload(SharedState, Executor, CompletableFuture, PreparationBarrier, Executor)`, keeping `at` and ordinals. The hooks are `hookModels`, `hookBlockStateModels`, `hookItemModels`, `hookModelCollect`, `hookModelBaking` and `resetEventDispatcherFuture`.
   - Keep `onHeadReload` on `reload` HEAD.
   - `resetEventDispatcherFuture` (RETURN) must move too; otherwise an NPE follows (explained in the finding).
6. **ParticleGroup (b-perf).** particle_core: change `@Constant(intValue=16384)` to `@Constant(intValue=1024)`. That hits the port's normal-mode `SIPUSH 1024` and leaves the low-memory 256 alone. Side note: polytone's `@ModifyConstant(method="add", require=0)` limit raises hit nothing on the port's `add()`, so they do not apply in the browser. That is a separate dormant case, outside this item and HOOK1's area.
7. **ClientLevel (b-perf).** Polydium `fluidFromState`: retarget `@At` to `BlockState.getFluidState()` with a matching `(BlockState, Operation<FluidState>)` handler. The sub-agent's `require=0` alternative would leave the injector applying nowhere. **Under the no-switch-off rule, use the retarget.**
8. **ChunkMap (b-perf).**
   - fabric-lifecycle `onChunkUnload`: retarget to `LevelChunk.setLoaded(Z)V` with `shift=AFTER` in the port lambda. The catch: the event then fires after the save, not just before it. Which `CHUNK_UNLOAD` listeners in the pack write chunk data decides whether that is acceptable.
   - debugify `alwaysAccessibleChunkSave`: change its selector to the port's 4-argument `saveChunkIfNeeded(ChunkHolder, J, BooleanSupplier)Z`.
9. **NoiseBasedChunkGenerator (b-perf).**
   - zfastnoise `cancelLocking` stays as it is.
   - `cancelSetAdd` has no `Set.add` to hit on the port. The suggested `@Redirect LevelChunkSection.release()V` with an empty handler is a new handler body, not an annotation-only port. It keeps zfastnoise's net effect (sections never acquired are never released), but it needs review against the real-ports rule. First check whether `release()` without `acquire()` is harmless; if it is, the simpler port retargets only and leaves release alone.

The (a) rows need no port. Entity's optional scratch-list retarget is in `F\work\findings\Entity.md`, and modernfix `trackTickTime` could optionally move to `runServerFrame(Z)V` (see `F\work\findings\MinecraftServer.md`).

## 4. Console lines a tester can use (when tests may run)

The 13 lines to watch are `Mixins into <class> fit Mojang's bodies, not the port's, for ...` for the classes above. A row's port is proven when its line disappears, no `left out` line appears for the mixin, and the browser feature works:
- **LivingEntity**: a JS mod's server-damage listener fires.
- **ServerLevel**: a JS explosion listener fires and can cancel the explosion.
- **EntityRenderDispatcher**: a mod boat registered at runtime renders.
- **SectionCompiler**: animated textures move in sections the worker refuses.
- **ModelManager**: the vanilla page's `Deferred 11 atlases` and `Loading block and item models (deferred from startup)` lines appear in a modded run.

## 5. Not checked, risks

- No browser run (JJ online). The harness runs Webcraft's own WebMixin on the JVM, not inside the translator. Config plugins were removed (Lithium, ModernFix and PolyPlus option plugins); the browser lines show the same culprits anyway.
- The harness names the **first** culprit per class (two for ChunkMap and StateDefinition). After a port lands, a later handler may become the next culprit. Rerun `F\tools\run.py <Class>` with the ported mod zip to check.
- None of the port plans was run through the harness. The perf sizes (ClientLevel, ChunkMap, NoiseBasedChunkGenerator, ModelManager) were not measured. ModelManager has log timing from t25L only.
- FolderRepositorySource was judged from bytecode and `TFiles.java`, not by running a pack scan offline.
- Not covered on purpose: INJ1's and INJ2's four classes, and HOOK1's dormant hooks (polytone's `add()` constants are mentioned only as a pointer).

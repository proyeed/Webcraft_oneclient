# ModelManager (net/minecraft/client/resources/model/ModelManager)

## 1. Fallback
- Restored (browser = harness): `reload(SharedState,Executor,PreparationBarrier,Executor)CompletableFuture` and Mojang's
  `lambda$reload$0..5`.
- Culprit: fabric-model-loading-api-v1, `fabric-model-loading-api-v1.mixins.json:ModelManagerMixin`, handler
  `hookModelCollect(Function)Function`, `@ModifyArg(method="reload", at=@At(value="INVOKE",
  target="Ljava/util/concurrent/CompletableFuture;thenApplyAsync(Ljava/util/function/Function;Ljava/util/concurrent/Executor;)Ljava/util/concurrent/CompletableFuture;", ordinal=0), index=0)`.
  Error: `Argument modifier method hookModelCollect ... failed injection check, (0/1) succeeded. Scanned 0 target(s).`
- Handlers now woven into the restored Mojang reload (all fabric, same mixin): `onHeadReload` (@Inject HEAD:
  `eventDispatcherFuture = ModelLoadingPluginManager.preparePlugins(state, executor).thenApplyAsync(...)`),
  `resetEventDispatcherFuture` (@ModifyReturnValue RETURN: sets `eventDispatcherFuture=null` when the reload future completes),
  `hookModels` / `hookBlockStateModels` / `hookItemModels` (@ModifyExpressionValue on `loadBlockModels`,
  `BlockStateModelLoader.loadBlockStates`, `ClientItemInfoLoader.scheduleLoad`), `hookModelCollect` (thenApplyAsync #0),
  `hookModelBaking` (@ModifyArg thenComposeAsync #0). No other mod injects into reload (modernfix, polytone, obe, polydium target
  loadBlockModels / discoverModelDependencies / apply / `lambda$loadModels$1$port`, which stay port).

## 2. Why it failed on the port body
The port moved Mojang's whole reload body into a new method `web263Reload(SharedState, Executor, CompletableFuture<EntityModelSet>,
PreparationBarrier, Executor)` (lambdas renamed `lambda$web263Reload$0..5`), and `reload` became a scheduling wrapper. The
port `reload` contains no `thenApplyAsync`, `thenComposeAsync`, `loadBlockModels`, `loadBlockStates` or `scheduleLoad` call (diff
PORT reload: only `supplyAsync`, `thenCompose`, `thenRunAsync`, `whenComplete`, `web263Reload`, `web263Load`), so every fabric
body handler scans 0 targets. Bytecode diff Mojang `reload` -> port `web263Reload` (scratch mmdiff.py): identical instruction
order; only differences are (1) the `supplyAsync(EntityModelSet::vanilla)` is a parameter (slot 3) instead of built inside, (2)
local slots shifted by one, (3) lambda names `lambda$web263Reload$N`.

## 3. What the port body does that Mojang's does not
Port `reload` (patch `patches\port263\net\minecraft\client\resources\model\ModelManager.json` @5316..5500, source
`port263\java\...\ModelManager.java`):
- Lazy models (browser default ON: `WebMain` sets `web263.lazyModels` from `?lazymodels`, default 1). If `WEB263_LAZY &&
  !web263Requested`: `completedFuture(null).thenCompose(barrier::wait).thenRunAsync(lambda$reload$0$port)`; the barrier is passed at
  once, `entityModelSet = EntityModelSet.EMPTY`, and the bake is stored in `web263Deferred` (calls `web263Reload` with
  `supplyAsync(this::web263EnsureEntityModels)`, barrier `CompletableFuture::completedFuture`, executor `Runnable::run`).
  `Minecraft.tick` calls `web263Start()` on LevelLoadingScreen/ConnectScreen (`Minecraft.java:1284-1285`), right after
  `web263OnWorldLoadStart` = `AtlasManager.web263EnsureAllLoaded`.
- Otherwise `web263Load(ready, () -> web263Reload(...))` with a re-entrancy guard (`web263Starting`) and a `web263Pending` future
  that the model getters join (`web263Waiting()/web263Await()` inserted at the top of 5 getters and `getMissingBlockStateModel`).
- Already-loaded case (`blockStateModelSet != null && web263Pending == null`): calls `web263Reload` directly = Mojang behaviour.
- Coupled port code that is NOT restored: `AtlasManager.shouldDeferInitialReload()` also keys on `web263.lazyModels` and defers
  every atlas except GUI past the TitleScreen; `PendingStitchResults.get(id)` force-loads a deferred atlas synchronously
  (`owner.ensureDeferredUploadedById`). EntityRenderDispatcher / BlockEntityRenderDispatcher / CloudRenderer laziness also keys on it.
- With the Mojang reload: `web263Pending` stays null for good, so getters' `web263Waiting()` is false after the first apply; before the
  first apply a getter would throw `IllegalStateException("Model data requested before the first resource reload")` (Mojang would
  return null). `web263Start/CancelOrAwait/WatchReload/ReloadFailed` become no-ops (they all test `web263Pending`/`web263Deferred`).

## 4. Ruling
(b-perf) startup deferral lost, no functional break found. The Mojang reload runs the full block/item model load and bake inside the
initial loading overlay, and its `pendingStitches.get(AtlasIds.BLOCKS/ITEMS)` force-stitches and uploads the two largest atlases
during startup. Live proof from a modded run, `handover\T25-b93-25-test\logs\t25L.console.log`: 19.1 s warning "Mixins into
.../ModelManager fit Mojang's bodies ... for reload", 53.8 s `Created: 2048x1024x1 ...blocks.png-atlas`, 54.6 s `Created:
1024x512x0 ...items.png-atlas`, 64.9 s `Deferred 9 atlases past TitleScreen`. The vanilla run `PP3-mojang-retry\logs\d1.console.log`
creates blocks/items as 1x1 stubs and says `Deferred 11 atlases`. No log anywhere has the port's "Deferred block and item models
loaded" line, so modded packs with Fabric API never get lazy models. Size: the whole bake moves before the TitleScreen. A paired
run with and without the port fix would put a number on it (t25L shows 39.5 s "Reloading ResourceManager" -> 64.9 s, which includes the bake).
Fabric's hooks run correctly in the fallback, so Fabric model plugins still work.

Port plan (fabric `ModelManagerMixin`, annotation-only like INJ1, no handler descriptor change):
- `hookModels`, `hookBlockStateModels`, `hookItemModels`, `hookModelCollect`, `hookModelBaking`, `resetEventDispatcherFuture`: change
  `method = "reload"` to `method = "web263Reload(Lnet/minecraft/server/packs/resources/PreparableReloadListener$SharedState;Ljava/util/concurrent/Executor;Ljava/util/concurrent/CompletableFuture;Lnet/minecraft/server/packs/resources/PreparableReloadListener$PreparationBarrier;Ljava/util/concurrent/Executor;)Ljava/util/concurrent/CompletableFuture;"`.
  Keep `at` and `ordinal=0`/`index=0`. They hit the same instructions as in Mojang reload because web263Reload has the same order:
  the first `thenApplyAsync`, the first `thenComposeAsync`, the `loadBlockModels`, `loadBlockStates` and `scheduleLoad` INVOKEs.
- `onHeadReload` stays on `reload` HEAD. Its handler reads params 1-2 (SharedState, taskExecutor), which match port `reload`. Retargeting
  it to web263Reload would need a new handler descriptor because slot 3 is the entity-model future there.
- RETURN must move to web263Reload. Left on port `reload`, the lazy path returns the barrier future, which completes at the TitleScreen.
  `resetEventDispatcherFuture` would then null `eventDispatcherFuture` before the deferred `web263Reload` runs, and
  `hookModels`' `getfield eventDispatcherFuture` -> `thenCombine(null)` would NPE.
- Check after porting: the harness log shows no FB1 step for ModelManager, and a browser run logs "Loading block and item models
  (deferred from startup)" and `Deferred 11 atlases`.

## 5. Evidence
- `work\h\ModelManager-client.txt` (culprit, restored set, woven handlers), `work\diff\ModelManager.txt` (PORT reload L0-L6; WOVEN
  reload with the 7 `$fabric-model-loading-api-v1$` handlers).
- `javap -v -p` of `net/fabricmc/fabric/mixin/client/model/loading/ModelManagerMixin.class` (modcp-noplugin.zip): annotations
  (`ordinal=0`, `index=0`, `method=["reload"]`), handler bodies (`eventDispatcherFuture` set/read/reset).
- `javap -c -p work\cls\ModelManager-port.class`: `lambda$reload$0$port`, `web263Start`, `web263Load`, `web263Await`, `web263Waiting`.
  Mojang reload vs port web263Reload diff from `C:\Users\JJ\.kiro\crew\scratch\3807f911\mmdiff.py`.
- `webcraft-b93src\target_teavm_263\src\main\java\net\minecraft\client\resources\model\sprite\AtlasManager.java` lines 77-88, 365-449
  (`shouldDeferInitialReload`, `PendingStitchResults.get`); `...\client\web\WebMain.java` (`lazymodels` default 1);
  `port263\java\net\minecraft\client\Minecraft.java:1278-1290`.

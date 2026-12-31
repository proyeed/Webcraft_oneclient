# FB4: fabric-model-loading's ModelManager reload hooks ported onto Webcraft's `web263Reload` (item it_965a4a63)

Written 2026-12-28, 11:27 AM-11:50 AM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FB4-modelmanager-port`, `H` = `...\webcraft-goal\handover`, `F` = `H\FB1-mojang-fallbacks`.
Offline only (JJ is online): no browser of any kind, no CDP, no InitTest, no engine source build. Nothing was written outside `D`. Other folders were only read. No mixin or option was switched off. No `require=0` was used, and no handler body was changed: the mod's own bytecode runs, and only 6 `method` selectors were edited.

## 1. Result

- **Port** `D\ports\FB4-ports.json`: one port entry, in reapply.py format, for Webcraft's Fabric API `fabric-model-loading-api-v1-8.1.4` `ModelManagerMixin`.
  - `hookModels`, `hookBlockStateModels`, `hookItemModels`, `hookModelCollect`, `hookModelBaking` and `resetEventDispatcherFuture` now target `web263Reload(SharedState, Executor, CompletableFuture, PreparationBarrier, Executor)`.
  - `at`, `ordinal=0` and `index=0` are unchanged.
  - `onHeadReload` stays on `reload` HEAD. Its handler takes reload's 4 arguments, and `web263Reload` has 5.
- **Translator recipe** `D\recipes\625-FB4-dormant-web263reload.json`: one entry. It moves HOOK1's dormant rule for this mixin from `ModelManager.reload` to `ModelManager.web263Reload` (see section 4). Without it, a pack whose Fabric API has no model plugin registered would hit an NPE in `hookModels`.
- **Harness:** with the port, the ModelManager fallback is gone (`restored=null`, `failures=0`). All 7 reload handlers apply: 1 in `reload` and 6 in `web263Reload`. They are the same handlers, in the same order and at the same call sites as Webcraft's Mojang-fallback `reload` (what t25L and t29L ran, and what a PC runs). The woven `reload` still holds Webcraft's lazy-model deferral code.
- **Broken ports caught 3/3:**
  - a wrong descriptor is caught by the harness;
  - a reset left on `reload`, and `hookModelCollect` with `ordinal=1`, are caught by the order and call-site check.
- **Check builds of both b93-32 pages:** 311 ok / 0 FAIL / 1 skip each (b93-32: 310/0/1). The only skip is the known `S1-023-remap-scan-indexof`. The builder reports `syntax check: ok 11 scripts`. `node --check` exits 0 on the translator and bridge of both pages.
- **Mod behaviour (item 2):** I found nothing in the pack that sees different models or plugin data because of the deferral. The hooks see the same data. Only the time at which the bake runs changes (section 5).
- **Estimated saving:** about **5-11 s** of main-thread work leaves the start-up path to the lobby. The same work runs later, at the first model request or the server join. This is an **estimate** (section 6).

## 2. Files and sha256

| file | bytes | sha256 |
|---|---|---|
| `D\ports\FB4-ports.json` | 44,225 | `D0902CCC9D9466A7F17A40F02F66CEA447153C581B11606A0F2AEC6DE509EAAA` |
| `D\recipes\625-FB4-dormant-web263reload.json` | 1,355 | `E1E568D20E501AAF75847E2606220EFE7F08EC4EBF211F152D8DD8471D3CB3F9` |
| `D\classes\fabric-ModelManagerMixin-original.class` (= Webcraft's `site\engine\fabric-api.jar` nested `fabric-model-loading-api-v1-8.1.4+54bb04825d.jar`, checked by `D\tools\origcheck.py`) | 16,204 | `328C8C24E09FCF01194897ABBEFD5785578D6EC5EB0693B52643B39F9C26968B` |
| `D\classes\fabric-ModelManagerMixin-good.class` (the port's `ported`) | 16,535 | `B8BDFF07B0ADF8410691C5F888FE6A01D2ACFCE9E0204E32FA9CCD9B63391BC3` |
| `D\build\webcraft-v31-preview-b93-32-fb4-lithium.html` (check build, not for the Desktop) | 134,751,491 | `21A0AF0C6BE1968F990338BB39C2985146C5CDA443B706BAEB7007290E5B1911` |
| `D\build\webcraft-v31-preview-b93-32-fb4.html` (check build) | 134,751,491 | `E5B4F289B67AB8BC3AEB34FAF1C99B89E6E3ECB12C4EFF443CA11E23F2918EB2` |

The recipe number is 625 because S32 already uses 620 (`H\S32-resource-pass1\recipes\620-S32-hook-listener-gen.json`). JJ's own fabric-api 0.161.0+26.2 has an older ModelManagerMixin (sha256 `fb92e774...`). It needs no port, because Webcraft replaces that jar with its own 0.169.0+26.3 (HOOK1 section 2).

Tools in `D\tools`:
- `PortFB4.java`: an ASM writer that edits annotations only. It also makes the `broken-*` variants.
- `mkentries.py`: writes the port entry and the recipe.
- `run_fb4.py` and `src\Harness.java`: FB1's harness, with one change. `-Dfb4.over=<zip>` puts the ported class ahead of `F\work\modcp-noplugin.zip`, so the 600 MB zip was not copied.
- `src\Seq.java` + `seq.cmd` and `check.py`: the handler order and call-site check.
- `src\Dormant.java`: an offline copy of the translator's `solelyFabricMixin` check.
- `mixdiff.py`, `trdiff.py`, `apiscan.py`, `getmodel_scan.py`, `polytone_scan.py`, `obe_scan.py`: supporting scans.
- `build.ps1` + `build22-fb4.py`: B32's exact b93-32 line, plus `D\recipes` and `D\ports`.

## 3. Raw proof output

**Annotation diff** (`D\evidence\mixin-annotation-diff.txt`, javap with constant-pool indexes normalised): the only differences between original and port are the 6 `method=` arrays. Every other moved line is LineNumberTable or LocalVariableTable reordered by ASM. Code bytes are identical.
```
- method=["reload"]
+ method=["web263Reload(...SharedState;...Executor;...CompletableFuture;...PreparationBarrier;...Executor;)...CompletableFuture;"]          (resetEventDispatcherFuture)
- method=["reload"]
+ method=["web263Reload(...)...CompletableFuture;","reload"]          (x5: hookModels, hookBlockStateModels, hookItemModels, hookModelCollect, hookModelBaking)
```
The 5 INVOKE hooks keep `reload` as a 2nd selector, as INJ1 did. The port's `reload` contains none of their target calls, so that selector adds nothing on the port. It would keep them applied if another mod ever forced Mojang's `reload` body back. The RETURN hook has `web263Reload` only (reason in section 4).

**Harness** (`D\logs\run_fb4.log`; full logs `D\work\h\ModelManager-client-<variant>.txt`; FB1's 7 configs and trimmed overlay):
```
== base exit 0
   [FB1 culprit] ...ModelManager <- fabric-model-loading-api-v1.mixins.json:ModelManagerMixin :: ...MixinTransformerError
       [FB1 cause] ...Critical injection failure: Argument modifier method hookModelCollect(...) ... failed injection check, (0/1) succeeded. Scanned 0 target(s).
   [FB1 step] official=true with/without -> true now Mojang's: [reload(...)]
   [result] transformed=true failures=0 restored=[reload(...), lambda$reload$0..5 ...]
== good exit 0
   [result] transformed=true failures=0 restored=null
== broken-desc exit 0
   [log 0] Mixin apply for mod fabric-model-loading-api-v1 failed ... @ModifyReturnValue annotation on resetEventDispatcherFuture could not find any targets matching 'web263Reload(...)V'
   [FAILED] target=net.minecraft.client.resources.model.ModelManager mixin=...ModelManagerMixin ...
   [result] transformed=true failures=1 restored=[]
== broken-reset exit 0
   [result] transformed=true failures=0 restored=null
== broken-ordinal exit 0
   [result] transformed=true failures=0 restored=null
```

**Order and call sites** (`D\logs\seq.log`, `D\logs\check.log`):
```
fallback reload (Mojang body, b93-32 browser behaviour): 7 calls
good            reload 1 + web263Reload 6 = 7 calls; same handlers, order and call sites as fallback: PASS
broken-reset    reload 4 + web263Reload 5 = 9 calls; ... FAIL   (reset wraps the port reload's 3 returns, incl. the lazy barrier future)
broken-ordinal  reload 1 + web263Reload 6 = 7 calls; ... FAIL   (hookModelCollect wraps lambda$BODY$2 = buildModelGroups instead of lambda$BODY$1 = discoverModelDependencies)
```
The good sequence (fallback reload and FB4 match line for line):
```
handler$ID$...onHeadReload            <- @Inject at insn #7 (args loaded: slot0,slot1,slot2,slot3,slot4,aconst_null)   [port: in reload]
modifyExpressionValue$ID$...hookModels           <- wraps result of ModelManager.loadBlockModels
modifyExpressionValue$ID$...hookBlockStateModels <- wraps result of BlockStateModelLoader.loadBlockStates
modifyExpressionValue$ID$...hookItemModels       <- wraps result of ClientItemInfoLoader.scheduleLoad
modify$ID$...hookModelCollect   <- @ModifyArg on lambda$BODY$1(...)ResolvedModels, result feeds CompletableFuture.thenApplyAsync
modify$ID$...hookModelBaking    <- @ModifyArg on lambda$BODY$4(...)CompletionStage, result feeds CompletableFuture.thenComposeAsync
modifyReturnValue$ID$...resetEventDispatcherFuture <- wraps returned value, then areturn                          [port: in web263Reload]
```
**Same arguments.** The whole-body diff between the woven fallback `reload` and the woven FB4 `web263Reload` is in `D\evidence\body-diff-fallback-reload-vs-web263Reload.txt`. It has 42 lines, and they cover only three things:
- the `onHeadReload` call, which sits in the port's `reload` (same `aload 0-4`, `aconst_null`);
- Mojang's in-body `supplyAsync(EntityModelSet::vanilla, taskExecutor)`, which is parameter 3 in the port;
- local slots shifted by one.

Every handler gets the same expression (same call, same lambda, same executor).

**Count of all handlers in the woven class** (javap, `D\evidence\javap-woven-{good,base}-ModelManager.txt`):
- fabric-model-loading: 11 in both (the 7 reload handlers, plus `cancelVanillaDeserialize`, `actuallyDeserializeModel`, `resolveExtraModels` and `onReturnUpload`);
- other mods: 5 in both (polytone `loadCustomItemModels`, modernfix `skipAOTUnbakedModelLoad` and `mfix$discoverModelDependencies`, polydium `logMissingTexturesInBackground`, obe `onTextureReloadComplete`).

**Deferral code is still in the woven `reload`** (`D\evidence\javap-woven-good-reload.txt`):
- offset 7 calls `onHeadReload`;
- offsets 10-42 are the already-loaded path: `blockStateModelSet`/`web263Pending`, then `web263Reload` directly;
- offsets 87-143 are the lazy path: `WEB263_LAZY`, `web263Requested`, `completedFuture(null).thenCompose(barrier::wait).thenRunAsync(lambda storing web263Deferred)`, `whenComplete`;
- offsets 144-163 are the eager path: `web263Load(ready, supplier)`.

`web263Reload` is called only from `reload` offset 39, `lambda$reload$1$port` (the deferred supplier) and `lambda$reload$3$port` (the `web263Load` supplier). `eventDispatcherFuture` is read only by `hookModels`, `hookBlockStateModels`, `hookItemModels` and `withModelDispatcher`, all of which run inside `web263Reload` (`D\evidence\web263Reload-callers-and-field-uses.txt`).

**Check builds** (`D\logs\build-lithium.log`, `D\logs\build-plain.log`, `D\logs\pagediff-*.txt`, `D\logs\trdiff.txt`, `D\logs\nodecheck.txt`):
```
lithium: ok=311 FAIL=0 skip=1 (skip S1-023-remap-scan-indexof)  ports 647 (b93-32: 646)  ok FB4-625-dormant-rule-web263Reload jvm:js_translator.js exact x1  syntax check: ok 11 scripts
plain:   ok=311 FAIL=0 skip=1 (same)                              ports 647                ok FB4-625-dormant-rule-web263Reload exact x1                      syntax check: ok 11 scripts
pagediff vs b93-32: only p-jvm differs; only js_translator differs; js_bridge byte-equal; js_all 0 differ
trdiff: b93-32 translator + 625 vs FB4 translator = one pure insertion of 44,206 chars (the FB4 port entry); FB4 port name x1; web263Reload rule x1; old reload rule x0 (both pages)
node --check: fb4L/fb4P jvm_js_translator.js exit 0, jvm_js_bridge.js exit 0   (control: a broken file exits 1)
```

## 4. Why the deferred path calls every hook as Mojang's reload does (no skip, no NPE)

The port's `reload` (`webcraft-b93src\port263\java\...\ModelManager.java:127-169`) has three paths. Each one runs `onHeadReload` at HEAD, which sets `eventDispatcherFuture = preparePlugins(state, taskExecutor).thenApplyAsync(new ModelLoadingEventDispatcher)`. After that, each path calls `web263Reload` with the same `currentReload` and `taskExecutor`, exactly once:
1. **Already loaded** (F3+T, pack change after the first bake): `reload` calls `web263Reload` directly. This is Mojang's order, and the reset wraps the returned future, as on a PC.
2. **Eager** (`lazymodels=0`, or a model request already made): `web263Load(ready, () -> web263Reload(...))` runs synchronously inside `reload`. `ready` completes in `loading.whenComplete`. `loading` is the future that `resetEventDispatcherFuture` returned, so `ready` completes only after the reset lambda has run, the same order a PC has.
3. **Lazy** (browser default): `reload` returns the barrier chain. After the barrier, it stores `web263Deferred = () -> web263Reload(..., barrier=completedFuture, reloadExecutor=Runnable::run)`. `web263Start()` runs it later, on LevelLoadingScreen or ConnectScreen, or on the first model getter (`web263Await`). By then `eventDispatcherFuture` is still the value this reload's `onHeadReload` set. Every handler reads it synchronously inside `web263Reload`, and the reset nulls it only when this `web263Reload` future completes. A newer reload first overwrites the field in its own `onHeadReload` and clears `web263Deferred` (port line 142), so an old deferred bake never runs on a newer dispatcher.

**NPE avoided.** If `resetEventDispatcherFuture` stayed on the port's `reload` (variant `broken-reset`), it would wrap the lazy path's barrier future. That future completes at the title screen, so the reset would null the field before the deferred bake. `hookModels` would then call `thenCombine(null)` and throw an NPE. That is why the RETURN hook sits on `web263Reload` only.

**Dormant rule (recipe 625).** HOOK1 (row 26) shows that b93-32 parks a method listed in `DORMANT_RULES` when its woven body has only fabric-model-loading handlers. It wakes the method on `ModelLoadingPluginManager.registerPlugin`. The offline copy of that check (`D\tools\src\Dormant.java`) gives:
```
base (fallback):  reload: fabric-model-loading handler calls=7 solelyFabric=true
good (FB4):       reload: fabric-model-loading handler calls=1 solelyFabric=true
                  web263Reload: fabric-model-loading handler calls=6 solelyFabric=true
```
With the b93-32 table as it stands, `reload` (now only `onHeadReload`) would be parked while `web263Reload` is not listed and stays woven. A pack with no model plugin would then run `hookModels` with a null `eventDispatcherFuture` and throw an NPE. Recipe 625 swaps that key from `reload` to `web263Reload`:
- `reload` is always woven, so `onHeadReload` always runs. On an empty plugin list it only prepares an empty dispatcher, which is the PC behaviour.
- `web263Reload` is parked and woken with the `model_loading` group, the same group as before.

The field is then always set before any `web263Reload` runs, whichever order the wake and the deferred bake come in. HOOK1's review D already proves the six handlers are identity on an empty dispatcher, so parked and woven give the same models. If the reset never runs while parked, the field keeps a completed, empty future, which only the six handlers read. HOOK1's dormant count is unchanged (31 predicted, 30 logged): one key was swapped for one key.

## 5. Does the deferral change what a model-loading mod sees? (item 2)

Static scans of all 140 pack jars plus Webcraft's Fabric API (`D\logs\apiscan.txt`, `getmodel_scan.txt`, `polytone_scan.txt`) found four mods using the plugin API: continuity (with a preparable plugin and an AfterBake modifier), lambdabettergrass (preparable plugin), polytone and overflowanimations. All four register in client init, which is before the first reload, as on a PC.
- **Plugin `initialize` and the preparable data loaders** run at `reload` HEAD, as on a PC, using the startup reload's resource manager.
- **Model modifiers, block-state resolvers and extra models** (onLoad, before/after bake) run inside `web263Reload`. They get the same maps from the same `SharedState`, only later.
- **`FabricModelManager.getModel(ExtraModelKey)`** reads `extraModels` without waiting. It returns null until the deferred `apply`, where on a PC it returns the model right after start-up. Its callers in the pack:
  - overflowanimations `MixinBlockStateModelSet_FastGrassSide` is a hook on a `BlockStateModelSet` getter. A `BlockStateModelSet` exists only after `apply`, and `onReturnUpload` sets `extraModels` at the same `apply`'s RETURN.
  - polytone `getSpecialModel` is called only from `CustomParticleInstance.<init>`, an in-world particle, and the result is null-checked at offset 183.

  So no caller reads it before the bake.
- **Other mods' ModelManager hooks**, which also move with the bake:
  - obe `onTextureReloadComplete` on `apply` only clears obe's cache and reloads its blacklist;
  - polytone `loadCustomItemModels`, modernfix's two hooks and polydium's warning logger are part of the load itself.

  They run in the same order relative to the load as on a PC.
- **Ruling:** no mod sees different data. The one real timing change is that the model bake runs at the first model request or the join, not before the lobby. The port's model getters wait for it (`web263Await`), so any mod that asks for models gets them.
- **Open question for the browser test:** PolyPlus's 3D lobby builds a `ClientLevel` with chunks. If its section meshing calls a model getter, the bake starts as soon as the lobby renders, and the lobby could stall for that time. If so, the saving shows up as the lobby appearing earlier, followed by a stall in the lobby. This could not be checked offline.

## 6. Start-up saving (ESTIMATE, not measured)

Sources:
- t25L (`H\T25-b93-25-test\logs\t25L.console.log`): 19.1 s fallback warning, 39.5 s `Reloading ResourceManager`, 53.8 s `Created: 2048x1024x1 ...blocks.png-atlas`, 54.6 s items atlas, 64.9 s reload end (`Sound engine started`, then FB1's `Deferred 9 atlases past TitleScreen`).
- t29L: 59.4 s blocks atlas, 60.2 s items atlas, 70.6 s.
- t29P: 55.7 s, 56.5 s, 66.9 s.
- Vanilla page `H\PP3-mojang-retry\logs\d1.console.log`: blocks and items atlases created as 1x1 stubs at 2.5 s, `Deferred 11 atlases past TitleScreen`, then `Deferred 11 atlases uploaded in 1095 ms` after the title screen.
- Phase times of pass 1 of the same kind of start (b93-27-lithium, DevTools profiler attached) from `H\S32-resource-pass1\logs\pass1.timeline.txt`: `BlockStateModelLoader` 6,202 ms, `ModelManager` 1,007 ms, `SpriteLoader` 4,279 ms.

Work that leaves the pre-lobby reload with FB4:
- `BlockStateModelLoader.loadBlockStates` + `ModelManager.loadBlockModels` (about 7.2 s profiled);
- the blocks and items atlas stitch (most of the 4.3 s `SpriteLoader`, since the other 9 atlases are already deferred in t25L), which the lazy atlas path moves past the TitleScreen;
- the bake itself (`loadModels`/`ModelBakery`), which is outside S32's window and unmeasured.

S17 found that DevTools inflates these numbers by about a third. **Estimate: about 5-11 s off the time to the lobby's first frame on the Lithium page, plus the unmeasured bake.**

This is not a saving in total work. The same load and bake run at the first model request or the server join, as on the vanilla page today. A browser test should time both points (section 7). If PolyPlus's lobby scene pulls the bake right away (section 5), the gain is that the lobby shows earlier, not that it becomes usable earlier.

## 7. What a browser test must check (Console)

- `Mixins into net/minecraft/client/resources/model/ModelManager fit Mojang's bodies, not the port's, for reload(...)` appears **0** times. In t25L it was at 19.1 s, and in t29L at line 873.
- `[mods] Applied source compatibility port: Fabric API fabric-model-loading-api-v1 (Webcraft 0.169.0+26.3): ModelManagerMixin hookModels/hookBlockStateModels/hookItemModels/hookModelCollect/hookModelBaking/resetEventDispatcherFuture retargeted to Webcraft's ModelManager.web263Reload ... (FB4)` appears once.
- `Deferred 11 atlases past TitleScreen` appears, and no `Created: 2048x1024x1 minecraft:textures/atlas/blocks.png-atlas` line comes before the lobby.
- `Loading block and item models (deferred from startup)`, then `Deferred block and item models loaded in N ms`. Note **when** the first line comes (lobby open vs ConnectScreen) and record N. That is the moved cost.
- No `NullPointerException` mentioning `thenCombine`/`ModelManager`, no `Model data requested before the first resource reload`, and no `Recursive model request while starting a resource reload`.
- Functional checks:
  - continuity connected textures (glass) and lambdabettergrass on grass sides render in-world after the join;
  - overflowanimations fast-grass sides render;
  - F3+T reloads models without errors (the already-loaded path, run twice).
- Time to the lobby, cold, against b93-32 under the same PC load (pair the runs, as the lessons say).

## 8. Fold-in steps for the next build

1. Copy `D\ports\FB4-ports.json` into a port directory listed in `B93_EXTRA_PORTS`, or add `H\FB4-modelmanager-port\ports` to that list in the build's `build22*.py`, as `D\tools\build22-fb4.py` does.
2. Add `H\FB4-modelmanager-port\recipes` (recipe `625-FB4-dormant-web263reload.json`) to `SRC3_EXTRA_DIRS` after `B32\r600b`, as `D\tools\build.ps1` does. The port and the recipe must ship together. The port without 625 risks the NPE described in section 4.
3. Expect +1 ok recipe line (`FB4-625-dormant-rule-web263Reload ... exact x1`) and ports +1. FB4 commutes with INJ1's two port entries and with the other FB tasks' classes: it touches only ModelManagerMixin and one `DORMANT_RULES` key.
4. HOOK1's row 26 now reads: `onHeadReload` on `reload` (always woven), the six other handlers on `web263Reload` (parked or woken with `model_loading`).

## 9. Not checked, risks

- No browser run (JJ online). The harness runs Webcraft's WebMixin on the JVM, not the translator. The dormant check is a Java copy of the translator's regexes and skips `_callSites` (marked as a shortcut in `Dormant.java`).
- The saving is an estimate from older logs and a profile taken with DevTools attached. The bake's own time is unmeasured.
- Open: whether PolyPlus's lobby scene triggers the bake (section 5).
- Residual race, only possible with deferral: a second reload starting while a deferred bake is in flight, with the first bake's async reset landing between the second reload's `onHeadReload` and its `web263Reload` body. Both run synchronously in one call, so the window is near zero on Webcraft's cooperative threads.
- FB1's harness strips config plugins (Lithium, ModernFix and PolyPlus option plugins). The 7 ModelManager configs match FB1's run.

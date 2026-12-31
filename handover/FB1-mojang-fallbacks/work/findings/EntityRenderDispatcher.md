# EntityRenderDispatcher (net/minecraft/client/renderer/entity/EntityRenderDispatcher)

## 1. Fallback
- Restored: `onResourceManagerReload(Lnet/minecraft/server/packs/resources/ResourceManager;)V` (sets match).
- Culprit: mod `fabric-rendering-v1`, `fabric-rendering-v1.mixins.json:EntityRenderDispatcherMixin`, handler `createArmorRenderers`,
  `@Inject(method="onResourceManagerReload", at=@At("TAIL"))` with `@Local(name="context") EntityRendererProvider.Context`. The body is
  `ArmorRendererRegistryImpl.createArmorRenderers(context)`.
- Error: `Callback method createArmorRenderers(...ResourceManager;...CallbackInfo;...EntityRendererProvider$Context;)V ... (0/1) succeeded. Scanned 0 target(s).`
- Other handlers now in the restored body (WOVEN): modernfix `perf.dynamic_entity_renderers.EntityRenderDispatcherMixin.setRendererField`
  (`@Redirect(method="onResourceManagerReload", at=@At(value="FIELD", opcode=PUTFIELD, target="...renderers:Ljava/util/Map;"))`, defaultRequire 1)
  and polydium `MixinEntityRendererCache.polydium$clearTypeCaches` (Inject TAIL).

## 2. Why it failed on the port body
The port's `onResourceManagerReload` has no `context` local; it only sets `web263DeferredManager` or calls `web263LoadRenderers(rm)` (PORT body, 25 lines,
LVT has only `this` and `resourceManager`). The `@Local(name="context")` finds nothing. modernfix's PUTFIELD `renderers` redirect would also find 0 targets
in this method, because the PUTFIELD moved into `web263LoadRenderers` at bytecode 89.

## 3. What the port body does that Mojang's does not
- Lazy loading: `if (WEB263_LAZY && renderers.isEmpty() && web263DeferredManager == null) { web263DeferredManager = rm; return; }`.
  `WEB263_LAZY = "true".equals(System.getProperty("web263.lazyModels"))`. The browser turns it on by default:
  `WebMain.java:89 System.setProperty("web263.lazyModels", Boolean.toString(WebWorkerTransport.queryInt("lazymodels", 1) != 0))`.
  The port's `getRenderer(...)` variants call `web263EnsureLoaded()` while `web263DeferredManager != null`.
- `web263LoadRenderers` (port-added, not restored, now dead):
  builds the Context, stores it in `web263LastContext`, copies `createEntityRenderers` into a `HashMap`, and calls the **browser hook**
  `webDynamicEntityRenderersHook.accept(context, loaded)` (bytecode 71-82) before `PUTFIELD renderers`.
  The hook is `WebModDynamicRegistry::registerDynamicEntityRenderers` (target_teavm_263 `WebModDynamicRegistry.java:1624`), which adds a
  `WebModBoatRenderer` for every boat or raft type in `DYNAMIC_BOAT_SPECS`, meaning boats registered by translated mods at runtime.
- Dependency: the port's `web263GetOrRefreshRenderer` (used by `getRenderer`) re-runs the hook only when `web263LastContext != null`. Under the fallback that
  field is never set, so the late-refresh path is dead too.
- keepPortEpilogue did not re-append `web263LoadRenderers(rm)`, because the port method has two RETURNs. WOVEN confirms there is no such call.

## 4. Ruling: (b-func), plus a small (b-perf)
- Lost (functional): `webDynamicEntityRenderersHook`. Dynamic mod boats and rafts get no renderer. `getRenderer` returns null from the port path. modernfix's
  `checkNullnessFromEntity` then asks its `EntityRendererMap`, which only knows `EntityRenderers.PROVIDERS`. The likely result is an invisible boat,
  or modernfix's `ErroredEntityRenderer`, or a null renderer crash in `extractEntity`. This only affects packs whose translated mods register boats
  through `WebModDynamicRegistry`.
- Lost (perf): lazy entity-renderer loading at the first reload. Avatar renderers (`createAvatarRenderers` x2) and Fabric armor renderers are now built
  during startup. modernfix's lazy `EntityRendererMap` already keeps per-type renderers lazy, so the extra startup cost is small.
- Port plan:
  1. fabric-rendering-v1 `EntityRenderDispatcherMixin.createArmorRenderers`: change `method="onResourceManagerReload"` to `method="web263LoadRenderers"`.
     Keep `at=@At("TAIL")` and `@Local(name="context")`. The handler signature `(ResourceManager, CallbackInfo, Context)` matches
     `web263LoadRenderers(ResourceManager)V`. TAIL hits the port's `RETURN` at bytecode 108, and `context` is slot 2 (LVT 54..109).
     Armor renderers are then built whenever renderers really load, whether eager or deferred.
  2. modernfix `setRendererField` must also move (otherwise it is the next culprit): `method="web263LoadRenderers"`, the same FIELD PUTFIELD `renderers`
     (bytecode 89, ordinal 0). **Conflict:** the handler does `checkcast EntityRendererMap` on the incoming map, but the port passes `new HashMap(createEntityRenderers(...))`,
     which would throw a ClassCastException. So either (a) disable modernfix `mixin.perf.dynamic_entity_renderers` for the web, since the port has its own lazy path, or
     (b) change the port so it keeps the map `createEntityRenderers` returns when it is an `EntityRendererMap` and lets the hook write into it. My recommendation is (a).
     `web263GetOrRefreshRenderer` also stores a `HashMap`, which breaks modernfix's field-type assumption.
  With 1+2 the port body is kept, and the hook, `web263LastContext` and lazy loading all come back.

## 5. Evidence
- `work\diff\EntityRenderDispatcher.txt` (PORT body; WOVEN shows `redirect$zzd000$modernfix$setRendererField`, `handler$zza000$fabric-rendering-v1$createArmorRenderers`, `handler$zzf000$polydium$clearTypeCaches`).
- `work\h\EntityRenderDispatcher-client.txt` `[FB1 culprit]`/`[FB1 cause]`.
- `javap -c -p -l work\cls\EntityRenderDispatcher-port.class`: `web263LoadRenderers` 0-108 + LVT, `web263GetOrRefreshRenderer` 18-58, `static {}` (`web263.lazyModels`).
- `javap -v` of `net/fabricmc/fabric/mixin/client/rendering/EntityRenderDispatcherMixin` and
  `org/embeddedt/modernfix/common/mixin/perf/dynamic_entity_renderers/EntityRenderDispatcherMixin` (setRendererField: `checkcast EntityRendererMap`), plus `EntityRenderersMixin.createDynamicRendererLoader`.
- `webcraft-b93src\target_teavm_263\src\main\java\net\minecraft\client\web\mods\WebModDynamicRegistry.java` (registerDynamicEntityRenderers), `...\web\WebMain.java:89`.

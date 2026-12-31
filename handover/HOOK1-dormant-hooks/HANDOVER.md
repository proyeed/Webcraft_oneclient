# HOOK1: the "dormant hooks" in b93-29 / b93-32 (item it_2cf613c5)

Written 2026-12-28, 10:37 AM-11:10 AM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\HOOK1-dormant-hooks`, `H` = `...\webcraft-goal\handover`.
Offline only: no browser of any kind, no CDP, no InitTest, no build. Nothing ported, nothing written outside `D`. The four Critical injectors owned by other items are not covered here: Fabric protocol-api ModifyArg, Architectury onBreak, Lithium BrainMixin x2, and memory_changes BrainMixin with SimpleBitStorageMixin.

## 1. What "dormant" means. Short answer: nothing is pruned.

Source: b93-32 translator `H\B32-b93-32-build\src\b32L\jvm_js_translator.js`, minified `Ra`/`Pa`/`Ka`/`$a` near the `nodormant=1` regex. The same code in readable form is beta.88 `H\B88-beta88\src-b88\target_teavm_263\wasm-gc\minecraft-web-jvm-translator.js` lines 81166-81345 and 84195-84258, copied to `D\out\dormant-source-b88.js.txt`. The b93-32 wake list is `D\out\wake-triggers-b32L.js.txt`.

- The log line `dormant hooks N` prints `_engine.mixins.dormant.length`.
- A method is pushed there by `parkDormant` only when all three of these hold:
  - (1) it is one of the 72 game methods in `DORMANT_RULES`, each tied to one Fabric API module and a wake group (or a `web$site$` piece of one of 24 classes in `DORMANT_SITE_RULES`);
  - (2) its group is not awake yet;
  - (3) `solelyFabricMixin` finds that every mixin call in the woven body is a handler of that Fabric module, with no other mod's handler and no call into a non-game, non-Fabric owner.
- A parked method is fully woven: every injector applied and the target exists. The engine keeps Mojang's body installed (`x_replace(id,0)`) and stores the woven body.
- `engineFabricDormant` watches the Fabric registration calls for each group. The first call to one of them runs `wakeDormant(group)`, which installs the woven body for good (`x_replace(id,1)`, pushed to `mixins.woken`).
- The count is never decremented. So `dormant hooks 30` means "30 methods were parked during start-up", and some of them may have woken later in the run. `woken` is not logged.
- `?nodormant=1` turns the mechanism off.

So these are not pruned injectors and not "no target" cases. The question for the goal is narrower: while a group is asleep, does Mojang's body behave exactly like the woven body? And does every way a mod can turn the Fabric feature on go through a wake trigger? Section 3 answers that per method.

## 2. How the list was recovered offline

`D\tools\scan.py` (Python, run with `python3 scan.py`; output in `D\out\predicted.json`, `D\out\dormant-injectors.json`) re-runs the park decision statically:
- It reads `Ra`/`Pa` out of the b93-32 translator (`D\out\rules-b32L.js.txt`). The plain page's copy is byte-equal.
- The mod set is what T29 seeded: the 140 jars in `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` plus nested jars, newest version per id. The pack's fabric-api 0.161.0+26.2 is replaced by Webcraft's fabric-api 0.169.0+26.3 (`webcraft-b93src\build\mod-engine\fabric-api.jar`, same 1,830,910 bytes; t29L line 1635 `fabric-api 0.169.0+26.3`). The stand-ins jar is added.
- It applies the page's own 646 source ports (`webcraftSourcePorts`, bytes-equal original to ported, `D\out\source-ports-b32L.json`; 403 matched).
- It reads every mixin config, using a lenient JSON parser because many configs have comments.
- It applies the mods' own option logic:
  - Lithium's default properties, including `mixin.ai.pathing=false`.
  - ModernFix options as written by PolyPlus `ModConfigDefaults` (javap: `mixin.perf.dynamic_resources` false) and overridden by C2ME (t29L lines 189-192).
  - Iris, Sodium, Sodium Extra and SSPB are left out, because they do not run.
- A rule method counts as parked when every injector selecting it (exact name and descriptor) comes from the rule's Fabric module.

Result: **server 12 (log: 12, exact)** and **client 31 (log: 30)**.
- One client row in section 3 is a false positive I could not single out offline. ModelManager.reload is a candidate, because t29L line 873 has Webcraft's "Mixins into ModelManager fit Mojang's bodies, not the port's". Another candidate is a server-class row on the client page.
- Every candidate was reviewed anyway, so the proof below covers whichever 30 they are.
- For the exact list, the next browser test can read `EaglerJvmTranslator.getSharedRuntime()._engine.mixins.dormant` (and `.woken`), as `scripts\mod_engine\live_check.mjs` line 850 already does.

## 3. The table

Categories:
- **(d)** Not pruned. The target exists in 26.3, the mod's Fabric hook is woven and parked, it behaves the same as Mojang's body while asleep, and it wakes on the registration that turns the feature on. This is a fourth category; (a)/(b)/(c) do not fit a hook whose target exists.
- **(c)** Port plan needed: asleep differs from Fabric on a PC.
- **(a)** No target in 26.3: none.
- **(b)** Allowed out: none. Iris and Sodium never reach the park step.

Evidence files: `D\out\review-A-registry_alias.md`, `review-B-fluids-path-tick-tooltip-screen.md`, `review-C-rendering.md`, `review-D-model_loading.md`. Each cites javap offsets of Fabric API 0.169.0+26.3 (`D\out\javap\*.txt`, `D\out\fapi\`).

| # | side | mod (Fabric module) | mixin class | handler(s) | target method (26.3) | why dormant | wakes on | cat |
|---|---|---|---|---|---|---|---|---|
| 1-6 | client + server | fabric-registry-sync-v0 | registry.sync.MappedRegistryMixin | aliasIdentifierParameter / aliasResourceKeyParameter | MappedRegistry.get, getValue, containsKey (Identifier and ResourceKey forms, 6 methods) | only Fabric touches them; the alias map is empty, so `getOrDefault(id,id)` returns `id` (A, offsets 0-14 / 0-28) | MappedRegistry.addAlias, the only writer of `aliases` (A) | d |
| 7 | client | fabric-screen-api-v1 | screen.AbstractRecipeBookScreenMixin | extractRenderState | AbstractRecipeBookScreen.extractRenderState(GuiGraphicsExtractor,IIF) | the per-screen AfterForeground event has no listeners | ArrayBackedEvent.register, `ScreenEvents$AfterForeground` (B) | d |
| 8 | client | fabric-rendering-v1 + fabric-renderer-api-v1 | rendering.LevelExtractorMixin; renderer.block.render.LevelExtractorMixin | afterBlockOutlineExtraction; hasMaterialFlagProxy | LevelExtractor.extractBlockOutline | rendering part: empty event, so a no-op. renderer-api part: **not** a no-op. It picks the translucent-outline flag per selected variant or part, where vanilla ORs all variants (C) | LevelExtractionEvents register or a renderer_api trigger; **Indigo's own registration is excluded** | **c** |
| 9 | client | fabric-rendering-v1 | rendering.LevelRendererMixin | prepareChunkRenders | LevelRenderer.prepareChunkRenders(Matrix4fc,Z) | writes a Fabric-only field read only by level-render listeners | LevelRenderEvents register | d |
| 10 | client | fabric-rendering-v1 | rendering.LevelRendererMixin | prepareChunkRenders | LevelRenderer.prepareChunkRendersIndirect(Matrix4fc,Z) | same | same | d |
| 11 | client | fabric-rendering-v1 | rendering.LevelRendererMixin | frameHasAlwaysOnTopSubmits | LevelRenderer.frameHasAlwaysOnTopGizmos() | `fabric$hasAlwaysOnTopSubmits` stays false while asleep | SubmitRenderPhases.lambda$static$13 (ALWAYS_ON_TOP). **Gap:** vanilla `SubmitNodeCollection.submitGizmoPrimitives(...,true)`, the public field and a new `SubmitRenderPhase` fill the same phase without waking (C gap 1) | **c** |
| 12 | client | fabric-rendering-v1 | rendering.LevelRendererMixin | beforeRenderBlockOutline | LevelRenderer.submitBlockOutline | the BEFORE_BLOCK_OUTLINE event is ALL_TRUE when empty, so nothing is cancelled | LevelRenderEvents register | d |
| 13 | client | fabric-rendering-v1 | rendering.GuiRendererMixin | uploadPrimitivesIndividually | GuiRenderer.addElementToMesh | only matters for connected-topology pipelines | RenderPipeline$Builder.withPrimitiveTopology(connected). Vanilla `RenderPipelines.<clinit>` makes 5 such pipelines, so if the watch is in place first the group wakes at every start (C gap 2) | d (watch-order check, section 4) |
| 14 | client | fabric-rendering-v1 | rendering.HumanoidArmorLayerMixin | renderArmor | HumanoidArmorLayer.renderArmorPiece | no ArmorRenderer for the item, so it returns without cancelling | ArmorRendererRegistryImpl.register x2 | d |
| 15 | client | fabric-rendering-v1 | rendering.ModelBlockRendererMixin | injectFactoryTintCacheLoading | ModelBlockRenderer.computeTintColor | no tint factory registered, so nothing is collected | BlockColorRegistry.register x2, ColorResolverRegistryImpl.register. Minor gap: the public `BlockColorRegistryImpl.register` is not watched (C gap 3) | d |
| 16 | client | fabric-renderer-api-v1 | renderer.block.render.LevelRendererMixin | beforeCreateRandom, cancelCollectParts, submitBreakingBlockModelProxy | LevelRenderer.submitBlockDestroyAnimation | **not a no-op on a PC**: Fabric + Indigo draws the crumbling overlay from a Mesh through Indigo; asleep uses vanilla parts. Probably the same pixels for vanilla models, not proven (C) | renderer_api triggers; Indigo excluded | **c** |
| 17 | client | fabric-renderer-api-v1 | renderer.block.render.MovingBlockFeatureRendererMixin | beforeInitBlockRenderer, tesselateBlockProxy | MovingBlockFeatureRenderer.buildGroup | **not a no-op on a PC**: Fabric + Indigo tessellates piston-moved blocks with Indigo's AltModelBlockRenderer and AO (HYBRID plus three lighting fixes on by default); asleep uses vanilla tesselateBlock, so the lighting differs slightly (C) | renderer_api triggers; Indigo excluded | **c** |
| 18 | client | fabric-renderer-api-v1 | renderer.block.model.SimpleModelWrapperMixin | storeModelBakery | SimpleModelWrapper.bake | only binds a ScopedValue that is read only for a MeshQuadCollection | MeshQuadCollection.<init>(Mesh) | d |
| 19 | client | fabric-content-registries-v0 | content.registry.client.fluid.LocalPlayerMixin | handleCustomSwimming | LocalPlayer.shouldStopSwimSprinting() | the touched-custom-fluids set is empty; Fabric registers no fluid behaviour itself | EntityFluidInteractionRegistryImpl.register (B) | d |
| 20 | client + server | fabric-content-registries-v0 | content.registry.fluid.LivingEntityMixin | tryOtherFluidsForFluidJumping, jumpInCustomFluid, swapFluidForShallowCheck, swapFluidTag | LivingEntity.aiStep() | same empty set; each returns its original (B) | same | d |
| 21 | client + server | fabric-content-registries-v0 | content.registry.fluid.LivingEntityMixin | travelInCustomFluid | LivingEntity.travelInFluid(Vec3) | same; the condition is true, so the vanilla call runs | same | d |
| 22 | client + server | fabric-content-registries-v0 | content.registry.PathfindingContextMixin | onGetNodeType | PathfindingContext.getPathTypeFromState(III) | `LandPathTypeRegistry.PATH_TYPES` is empty, so the result is null and vanilla runs | LandPathTypeRegistry.register x2 / registerDynamic | d |
| 23 | client + server | fabric-content-registries-v0 | content.registry.WalkNodeEvaluatorMixin | getCommonNodeType | WalkNodeEvaluator.getPathTypeFromState(BlockGetter,BlockPos) | same. It is Fabric-only because Lithium's `mixin.ai.pathing` defaults to false (Lithium's own default properties), as on a PC | same | d |
| 24 | client + server | fabric-lifecycle-events-v1 | event.lifecycle.MinecraftServerMixin | onStartTick, onEndTick | MinecraftServer.tickServer(BooleanSupplier) | empty START/END_SERVER_TICK invokers. ModernFix's `*` ModifyArg has no matching call here | ArrayBackedEvent.register, `ServerTickEvents$*` | d |
| 25 | client + server | fabric-item-api-v1 | item.ItemStackMixin | preAppendComponentTooltip, preShouldDisplay, preAttributeModifiers, postTooltipsAdvanced, postTooltipsNonAdvanced | ItemStack.addDetailsToTooltip(...) | `hasModdedEntries` is false, so every handler returns at its guard (B) | ItemComponentTooltipProviderRegistryImpl.onModified | d |
| 26 | client | fabric-model-loading-api-v1 | client.model.loading.ModelManagerMixin | onHeadReload, resetEventDispatcherFuture, hookModels, hookBlockStateModels, hookItemModels, hookModelCollect, hookModelBaking | ModelManager.reload(...) | the plugin lists are empty; the dispatcher over an empty context returns the same maps (D) | ModelLoadingPluginManager.registerPlugin x2 | d |
| 27 | client | fabric-model-loading-api-v1 | ModelManagerMixin | cancelVanillaDeserialize + actuallyDeserializeModel | ModelManager.lambda$loadBlockModels$2(Map$Entry) | same as vanilla for every model JSON except one whose `fabric:type` is not optional and is not registered: a PC fails that model, asleep Webcraft loads it as a plain cuboid (more lenient, and it cannot hide a mod feature) (D) | UnbakedModelDeserializerRegistry.register; CuboidModel mod-mixin wake | d (data note) |
| 28 | client | fabric-model-loading-api-v1 | ModelManagerMixin | resolveExtraModels | ModelManager.discoverModelDependencies(...) | the extra-model map is empty. Fabric-only because PolyPlus sets ModernFix `dynamic_resources=false` | registerPlugin | d |
| 29 | client | fabric-model-loading-api-v1 | client.model.loading.ModelBakeryMixin | hookBlockModelBake, withExtraModels | ModelBakery.bakeModels(...) | empty extra models; `getModel` returns null both ways (D) | registerPlugin | d |
| 30 | client | fabric-model-loading-api-v1 | ModelBakeryMixin | wrapBlockModelBake | ModelBakery.lambda$bakeModels$0(...) | empty before- and after-bake events return the same root and model | registerPlugin | d |
| 31 | client | fabric-model-loading-api-v1 | ModelBakeryMixin | wrapItemModelBake | ModelBakery.lambda$bakeModels$1(...) | empty item bake events | registerPlugin | d |

Client rows: 1-31 (31 predicted against 30 logged, see section 2). Server rows: 1-6 and 20-25, 12 in all, which equals the log.

## 4. Count per category

| category | client (31 predicted / 30 logged) | server (12) |
|---|---|---|
| (a) target missing in 26.3 | 0 | 0 |
| (b) allowed out (Iris, Sodium, Sodium Extra, SSPB, Realms) | 0 | 0 |
| (c) port plan needed | 4 (rows 8, 11, 16, 17) | 0 |
| (d) not pruned: parked Fabric hook, equivalent while asleep, wakes on registration | 27 (row 13 also needs a watch-order check) | 12 |

**Port plans for (c)**, all in the translator's dormant tables or watches (nothing ported in this item):
- Rows 8, 16, 17 (renderer_api). Fabric + Indigo on a PC always runs these hooks, but the trigger skips `RendererManager.registerRenderer(IndigoRenderer)`. Fix it in one of two ways:
  - remove the `__cls !== IndigoRenderer` exclusion so Indigo's own registration wakes renderer_api (simplest, and the same as a PC), or
  - drop these three keys (LevelExtractor.extractBlockOutline, LevelRenderer.submitBlockDestroyAnimation, MovingBlockFeatureRenderer.buildGroup) from `DORMANT_RULES`.

  SimpleModelWrapper.bake (row 18) can stay parked.
- Row 11 (frameHasAlwaysOnTopGizmos). Do one of the following:
  - add a watch on `SubmitNodeCollection.submitGizmoPrimitives(...)` waking `level_render_events` when its boolean argument is true;
  - drop the key, together with `LevelRenderer.submitFeatures`, which feeds it.

  Review C gap 4 also flags a first-woken-frame NPE risk (`renderContext.levelState()` null when the ALWAYS_ON_TOP wake fires mid-frame). Waking at the frame end avoids it.
- Hardening, not a current difference:
  - watch `BlockColorRegistryImpl.register` instead of only the API method (row 15);
  - check in one run log whether `gui_connected_topo` wakes at start-up from vanilla `RenderPipelines.<clinit>` (row 13).

## 5. C2ME `ioSystem.gcFreeChunkSerializer` (t29L line 553)

This is the mod's own logic, the same as on a PC. javap of `com.ishland.c2me.rewrites.chunk_serializer.ModuleEntryPoint` (nested `c2me-fabric-rewrites-chunk-serializer` jar, `D\out\javap-c2me-ModuleEntryPoint.txt`) shows `key("ioSystem.gcFreeChunkSerializer")` ... `.incompatibleMod("architectury","*")` ... `getBoolean(false,false)`. The option is EXPERIMENTAL and off by default even without Architectury, and Architectury is in the pack. None of the 646 page source ports touches that class (checked by name in `source-ports-b32L.json`). This is not a Webcraft out.

## 6. Which groups the pack is likely to wake

`D\out\wakescan.txt` is a static reference scan, not proof of a runtime call:
- registry_alias: behindyouv3, oneconfig config-impl, polycrosshair
- screen_events: architectury, modmenu, polyplus and others
- level_render_events: continuity, wwaypoints and others
- server_tick_events: appleskin, servercore, spark and others
- item_tooltip: architectury, polytone
- block_tint: architectury, polytone
- renderer_api: continuity, lambdabettergrass, polydium, polytone
- model_loading: continuity, modernfix, polytone and others
- No pack mod references the custom_fluids, land_path_type or armor_renderer APIs.

So most parked groups probably wake during start-up in this pack. The (c) rows matter when nothing wakes renderer_api.

Not checked: the exact runtime list (it needs one browser read of `_engine.mixins.dormant` / `.woken`, not allowed while JJ is online); the watch implementation for interface-dispatched `Registry.addAlias` (review A); pixel equality of the crumbling overlay; whether `gui_connected_topo` is woken at start-up. Risk: the client prediction is one higher than the log, so one row in section 3 is probably not parked on the client.

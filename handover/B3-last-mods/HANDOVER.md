# Task B3 hand-over: the last left-out mixins as real ports (Webcraft v29 + B + B2 → 26.3, recipes checked on v30)

Task B3, item it_68243f37, 2026-12-24 19:15 to about 23:30 PST. Base: the v29 translator plus B's 66 and B2's 14 entries.
Paths: `H3` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B3-last-mods`, `WB` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B`, `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`, `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70`.

## Result

- **16 new ports, 8 hook recipes.** Every mixin in B3's scope now applies (no left-out line) except ModernFix measure_time. Two things block a clean result:
  1. **Start-up regression, not located yet.** With B3's second batch of ports, `Minecraft construction failed` (NullPointerException in `LoadingOverlay.registerTextures`, called through OverflowAnimations' `MixinMinecraft_LoadOverlayTextures` wrap). Webcraft then shows the mod-errors screen with its buttons, but writes no mod records.
     - Seen on the d2/d3 subsets (`logs\B3-3b-d2.log`, `B3-3c-d2.log`, `B3-3i-d3.log`, `B3-3j-d3.log`) and on the full 140-jar run (`logs\B3-3h-all.log`).
     - Not seen with B2's build on the same subset (`logs\B3-ctl-c3-d3.log`: title screen, 13 records), or with B3's first batch (`logs\B3-3a-d1.log`).
     - Ruled out: quick-pack's port (`3i`), Polytone RenderPass's port (`3j`) and measure_time (`3h`; it was off there).
     - Left to check: cwb-WindowMixin, asynclogger-LoggerConfigurator, debugify-MC122477, overflowanimations-ItemInHandRenderer-SwingLock, and the 8 JS recipes. Next step: one subset run with each left out.
  2. **measure_time is not done** (see "measure_time").
- **Full 140-jar run, build `OUT\B3-3h.html`** (exactly the 96 entries of `all-entries.json` plus the 8 recipes; measure_time off), log `logs\B3-3h-all.log`: WebModErrorsScreen reached in 52 s, `kiro-gui-check.py`: GUI buttons=0.93 (`logs\shots\B3-3h-errors.png`). Records: 0, because of the construction failure above, so no active/partial count to compare with B2's 120/17/4.
- **Working in the browser, shown on subset d3 (`logs\B3-3i-d3.log`):** F11 → `document.fullscreenElement` true, F11 again → false (26.3 Window + cwb + recipe b3-cwb-sdl-fullscreen).
- **Not working yet:** the Async Logger queue is never switched on (`__webcraftAsyncLog` undefined in the same run). Async Logger's bootstrap (its Fabric pre-launch entry / language adapter) does not seem to run in Webcraft, so the ported `LoggerConfigurator.configure()` is never called. The port and the recipes are in place, but they are not exercised.

## What to fold in (integrator)

1. **Entries:** `H3\all-entries.json` holds 96 entries: B2's 80 unchanged (byte-identical, checked by `H3\tools\final-entries.py`) and 16 new ones. One JSON per port is in `H3\entries\<id>.json`; class files and specs are in `H3\ports` (`<id>-original.class`, `-port.class`, `-spec.txt`), the Java rewrites in `H3\ports\src`.
   - **Order matters for one entry.** `asynclogger-LoggerConfigurator` replaces v29's "Async Logger: no log4j-core context …" entry (same original class bytes). `reapply.py` keeps the first entry it reads for an original, so pass `H3\entries-b3` (or any folder with B3's list) **before** `D\ports` (`--ports H3\entries-b3 --ports D\ports`), or delete v29's entry of that name from `000-v29-ports.json`.
2. **Hooks:** `H3\recipes\030-b3-hooks.json`, 8 recipes in `D\tools\reapply.py` format (anchors taken from v30 = stock beta.70 + D's 010/020 recipes, so apply them after D's). Each recipe has a `note` saying what it does. See "Hooks".
3. Check on v30: `H3\tools\check-v30.ps1` runs `reapply.py` on stock beta.70 with D's two recipe files, B3's recipe file, B3's entries and D's ports. Result: all 8 recipes apply exactly to v30's own scripts (dumped from `OUT\D-v30a.html`), and both changed scripts pass `node --check` (`logs\B3-v30-text-check.log`, tool `tools\check-v30-text.py`). The full repack through `check-v30.ps1` (under the lock) was not run; the lock queue was too long tonight.

## Hooks (recipes, `H3\recipes\030-b3-hooks.json`)

| id | target | what it does |
|---|---|---|
| b3-asynclogger-props | jvm:js_translator.js (System.setProperty) | `asynclogger.webcraft.*` and the log4j2 async keys (ring buffer size, queue-full policy, discard threshold) configure the frame-flushed log queue |
| b3-asynclogger-queue | jvm:js_translator.js (mod logger sink) | when the queue is on, mod `warn`/`error` log calls are queued and return; the queue is written once per frame with `requestAnimationFrame` (the browser's game loop), and on `pagehide`; a full queue is written at once, or dropped at or below the discard level with the Discard policy, as log4j does |
| b3-polytone-shims | jvm:js_translator.js (Webcraft's legacy-method shims, next to `getAttackAnim`) | Polytone's 26.2 calls `RenderPipeline.getFragmentShader()/getVertexShader()` → 26.3 `getShaders().get(ShaderType)`, and `RenderPass.bindTexture(name, view, sampler)` → `FrontendRenderPass.setUniform(name, view, sampler)` |
| b3-cwb-sdl-fullscreen | jvm:js_bridge.js (`org/lwjgl/sdl/SDLVideo` natives) | 26.3 `Window.setMode()` SDL calls reach the browser Fullscreen API: `SDL_SetWindowFullscreen` → `requestFullscreen()`/`exitFullscreen()`, `SDL_GetWindowFlags` reports `SDL_WINDOW_FULLSCREEN` from `document.fullscreenElement`; no display modes (26.3 itself resolves exclusive to borderless); move/resize/border calls succeed with nothing to do, as the page canvas follows the browser viewport |
| b3-zip-tag-engine-alloc | jvm:js_translator.js (`_getAllocFn`) | a `java.util.zip.ZipFile`/`JarFile` created by interpreted code is an engine object whose wrapper class is `web/engine/Other$N`; remember the class it was created as (`__wcAs`) |
| b3-zip-instanceof | jvm:js_translator.js (`isInstanceOf`) | such an object is an instance of `ZipFile` for checkcast/instanceof (ModernFix "Other$N cannot be cast to java/util/zip/ZipFile") |
| b3-zip-init-arg | jvm:js_translator.js (`invokeSpecial`) | remember the File/String the ZipFile was opened on |
| b3-zip-view-methods | jvm:js_translator.js (method resolution, before "The engine has no … for mods") | `ZipFile.entries()`, `stream()`, `size()`, which the engine does not give mods, are read from the archive's own central directory (through Webcraft's `FileInputStream`); each entry is the engine's own `getEntry(name)` when it offers one, else a `ZipEntry` with the directory's name, sizes, CRC, method and time. Shortcut: ZIP64 archives are read only as far as their 32-bit directory names (upgrade if a pack needs more than 65535 entries or 4 GB) |

Test builds apply the same recipes to the v29 scripts with `H3\tools\apply_test.py` (fuzzy renames where v29's minified names differ; syntax check with KiroCrew's Electron as node).

## Table: every mixin in B3's scope

Port ids are file stems in `H3\entries` and `H3\ports`. "applied" = no left-out line for it in the VERBOSE logs listed under "Nearby cases".

| Mod | Mixin | Status | Port id / how |
|---|---|---|---|
| overflowanimations | MixinAvatarRenderer_HeldItemArmLogic | ported, applied | overflowanimations-AvatarRenderer-HeldItemArmLogic (rewrite): only change is 26.3 `submitModelPart(..., UvMapping)` (26.2 `TextureAtlasSprite`) |
| overflowanimations | MixinItemInHandRenderer_HeldItemArmLogic | ported, applied | overflowanimations-ItemInHandRenderer-HeldItemArmLogic (rewrite): `ItemInHandRenderer` → `FirstPersonHandsAndItemsRenderer`; the `texturePath()` call and the `avatarRenderer` local moved into `renderPlayerHand(PoseStack, SubmitNodeCollector, int, HumanoidArm, PlayerRenderState)`; same body |
| overflowanimations | MixinLivingEntity_SwingLock | ported, applied | overflowanimations-LivingEntity-SwingLock (rewrite): 26.3 moved the swing into `LivingEntity$SwingState`; lock when `swing(hand, SwingAnimation, boolean)` returns true (26.2: when `swingingArm` was assigned), duration source = `swing()`'s animation argument (26.2: `getCurrentSwingDuration`'s `getSwingAnimation()`), `swinging` → `isSwinging()`; 26.3 split `ItemStack.getSwingAnimation()` into attack/interact, the hand-only `lockSwing(hand)` locks the attack one |
| overflowanimations | MixinItemInHandRenderer_SwingLock (surfaced once SwingLock applied) | ported, applied | overflowanimations-ItemInHandRenderer-SwingLock (rewrite): wraps 26.3 `SwingDescription.animation()` in `FirstPersonHandsAndItemsRenderer.submitArmWithItem`; same `hand == swing hand` check; the local player is the first-person player |
| betterscreens | PauseScreenMixin | ported, applied, record active | betterscreens-PauseScreenMixin (spec): the field is `WORLD_OPTIONS` in 26.3 (`MULTIPLAYER_OPTIONS` in 26.2) |
| debugify | mc8187 TreeFeatureMixin | ported, applied | debugify-MC8187-TreeFeatureMixin (rewrite): 26.3 `getMaxFreeTreeHeight(level, maxTreeHeight, pos)` has no config argument; `minimumSize` is a TreeFeature field (`@Shadow`); same expression and condition |
| debugify | mc122477 MinecraftMixin | ported, applied | debugify-MC122477-MinecraftMixin (spec): Webcraft polls input each frame in `Minecraft.runFrame()` through `RenderSystem.pollEvents(SDLEventHandler)`; the hook sits there (26.2: `Minecraft.run` → `pollEvents()`) |
| smoothskies | AtmosphericFogEnvironmentMixin | ported, applied, record active | smoothskies-AtmosphericFogEnvironmentMixin (rewrite): 26.3 colours are `Vector3fc` (`srgbLerp(F, Vector3fc, Vector3fc)`, `applyWeatherDarken(Vector3fc, F, F)`); same expression, locals and logic |
| ukulib | MixinTitleScreen | ported, applied, record active | ukulib-MixinTitleScreen (rewrite): Webcraft's TitleScreen.init has its own layout without the friends/language/accessibility icon row (locals copyrightWidth, copyrightX, spacing, topPos; no numberOfButtons/currentButton). The two 26.2 injectors that widened that icon row have no row to widen; the head button (same builder, config checks and head icon render) goes into the free slot left of the Options row (x = width/2 − 124, y = topPos) |
| entity_texture_features | MixinEnderDragonEntityRenderer | ported, applied | etf-MixinEnderDragonEntityRenderer (spec): `submitModel(..., RenderType, III)` (no crumbling overlay in 26.3) |
| entity_texture_features | MixinShoulderParrotFeatureRenderer | ported, applied | etf-MixinShoulderParrotFeatureRenderer (spec): `submitModel(..., Identifier, III)` |
| entity_texture_features | Mixin_GuiEntityRenderer | ported, applied | etf-Mixin_GuiEntityRenderer (spec): 26.3 `prepare` renders with `FeatureRenderDispatcher.prepareFrame(storage)` then `renderAllFeatures(pass, frame)`; the hook sits at `prepareFrame`, the first half of what 26.2 `renderAllFeatures(storage)` did |
| cwb | WindowMixin | ported, applied | cwb-WindowMixin (rewrite) + recipe b3-cwb-sdl-fullscreen: cwb's FullscreenManager drives 26.3's own window modes (OFF = windowed, EXCLUSIVE = 26.3 exclusive fullscreen, BORDERLESS and WINDOWED = 26.3 borderless desktop fullscreen, the browser's only kind); start-up mode, delayed fullscreen, video option and config save as in the mod. 26.3 has no GLFW, so cwb's GLFW window placement types have nothing to place; the browser page is the window |
| polytone | RenderPassMixin | ported, applied | polytone-RenderPassMixin (rewrite) + recipe b3-polytone-shims: onto 26.3 `FrontendRenderPass` (the class that holds the backend for every backend, Webcraft's WebGPU one included); declared uniforms = bound `FrontendRenderPipeline.uniformIndices()`; the RenderPipeline Polytone keys effects by = the one RenderSystem's PipelineCache compiled into the bound pipeline (reverse lookup, cached); same three calls |
| quick-pack | FileResourcesSupplierMixin | ported, applied | quick-pack-FileResourcesSupplierMixin (spec: `openFull` → 26.3 `openResources`; same RETURN ordinals and locals) + zip-view recipes for `ZipFile.entries()` |
| modernfix | perf.resourcepacks.FilePackResourcesMixin (ZipFile cast) | hook | no class change: recipes b3-zip-tag-engine-alloc + b3-zip-instanceof make Webcraft's ZipFile pass ModernFix's cast; not yet exercised: no ZipFile was created by interpreted code in the subsets, and the full run stopped at the construction failure before resource packs loaded |
| modernfix | feature.measure_time (v20 forced-off entry) | **not done** | see "measure_time" below. v20's entry is still in the build (the B3 entry that undoes it, `modernfix-ModernFixEarlyConfig-measure_time`, is in `H3\entries` but not in `all-entries.json`) |
| asynclogger | core.LoggerConfigurator (v29 idle port) | ported | asynclogger-LoggerConfigurator (rewrite) + recipes b3-asynclogger-props/-queue: the mod's own configure() (performance test, debug.log clean-up, filters, System.out/err wrapping, the "Successfully configured" line); the async context is Webcraft's frame-flushed log queue instead of log4j-core's BasicAsyncLoggerContextSelector (Webcraft has no log4j-core and no threads). The mod's filters (levels, logger names, substrings, full-match regexes; global or on the queue) are applied by the queue |

## measure_time

- With ModernFix's own default (measure_time on, i.e. without v20's entry), client start-up hangs on `GenericMessageScreen` in the browser; `Gui.buildInitialScreens` is never reached (subset z1 = quick-pack + modernfix + fabric-api; `H3\logs\B3-3d-z1.log`).
- Controls on the same subset: without the B3 entry (v20's switch-off active) the title screen comes up (`B3-3e-z1.log`); B2's build too (`B3-ctl-c3-z1.log`).
- Bisect so far (test-only builds, never delivered): with `BootstrapMixin` emptied it still hangs (`B3-3f-z1.log`); with `MinecraftMixin` and `MinecraftMixin_Fabric` emptied it still hangs (`B3-3g-z1.log`). Left: `SimpleReloadInstanceMixin` (mixes into Webcraft's port class `SimpleReloadInstance`), `ProfiledReloadInstanceMixin`, `WorldLoaderMixin`, `ConnectScreenMixin`. The first two touch the resource reload, which is where start-up stops.
- So the real port is not finished: the hanging mixin has to be found (next bisect: SimpleReloadInstanceMixin alone) and ported to Webcraft's reload code. Until then the build keeps v20's entry, which is still a switch-off under JJ's rule.

## Found on the way (not in B3's scope, for the conductor)

1. **`leftout.py` under-reports.** It reads the per-mod summary line, which names one left-out mixin per mod. The VERBOSE log (`kiro-D-run.py` with `VERBOSE=1`) prints every "Applying Mixin … left out" line. In `B3-3c-d2.log`, OverflowAnimations still has 13 left-out mixins that no hand-over table lists: drop_swing.MixinLivingEntity, MixinArmedEntityRenderState_SwingLock, MixinLivingEntity_ItemSwing, MixinFogRenderer_Darkness, MixinWaterFogEnvironment_OldWaterColor, flat.MixinItemEntityRenderer, flat.MixinItemStackRenderLayerState, MixinItemInHandLayer_ThirdPersonItemPositions, MixinItemInHandRenderer_FirstPersonItemPositions, MixinMinecraft_EquipUseLogic, MixinScreenEffectRenderer_TextureOverlays, MixinLevelRenderer_OldCloudRendering, MixinLevelRenderer_OldSkyRenderingCheck; and Polytone SubmitNodeStorageMixin. These are new work, not in this item.
2. **Webcraft prunes injectors.** Lines "Pruned N incompatible 26.3 injector(s) from compat mixin …" (208 in B2's full run: Polydium 191, PolyPlus 4, OverflowAnimations 4, Polytone 3, wWaypoints 2, Skyboxify 1, PolyBlur 1, ImmediatelyFast 1, PolyCompose 1) mean the engine drops those injectors silently and the mixin then counts as applied. Under JJ's rule that is a switch-off; those injectors need ports too.

## Nearby cases tested

- First batch (OA x3, ETF x3, betterscreens, debugify Tree, smoothskies, ukulib) on subset d1: all 10 ports applied; betterscreens, ETF, smoothskies and ukulib records active (`logs\B3-3a-d1.log`, GUI 0.93).
- Second batch on d2/d3 (OA SwingLock x2, debugify mc122477, Polytone RenderPass, Async Logger, cwb, quick-pack): all applied, no left-out line (`logs\B3-3c-d2.log`), but with the construction failure above.
- Full 140-jar run `logs\B3-3h-all.log` (GUI 0.93, construction failure).
- Controls on the same subsets with B2's build `OUT\B-c3.html`: `logs\B3-ctl-c3-z1.log`, `logs\B3-ctl-c3-d3.log` (title screen, no failure).
- measure_time bisect: `B3-3d-z1.log` (hang), `B3-3e-z1.log` (off: OK), `B3-3f-z1.log` (Bootstrap emptied: hang), `B3-3g-z1.log` (Minecraft mixins emptied: hang).
- Exclusion runs for the construction failure: `B3-3i-d3.log` (no quick-pack port), `B3-3j-d3.log` (no quick-pack and no Polytone port): both still fail.
- Fullscreen on/off and the Async Logger queue state: evals in `B3-3i-d3.log`.
- v30: `logs\B3-v30-text-check.log`.
- Not tested: a world (the world-loading task owns that); the zip view on a real zip pack; Polytone effects on screen; ukulib's button position by eye (screenshots `logs\shots\B3-3a-*`).

## Left

1. Find the second-batch change behind `Minecraft construction failed`. It is one of cwb, Async Logger, debugify mc122477, OA ItemInHandRenderer-SwingLock or the JS recipes: one subset run (d3) per candidate. Until it is fixed, the integrator should leave out the second-batch entries and recipes, or test with them first.
2. measure_time: bisect SimpleReloadInstanceMixin / ProfiledReloadInstanceMixin / WorldLoaderMixin / ConnectScreenMixin, then port the one that hangs. The B3 entry that undoes v20 is `entries\modernfix-ModernFixEarlyConfig-measure_time.json`.
3. Async Logger: find why its bootstrap does not run in Webcraft (pre-launch entrypoint / language adapter).
4. Zip view: check it on a real zip resource pack once the construction failure is gone (quick-pack and ModernFix both depend on it).
5. The 13 OverflowAnimations mixins and Polytone SubmitNodeStorageMixin that only the VERBOSE log shows, and the injectors Webcraft prunes (see "Found on the way").
6. Debug-only material in `H3\tools\make_debug.py`, `recipes-debug\` and the `DEBUG_JOBS` hook in `jobs.py` is for tests only and is not delivered.

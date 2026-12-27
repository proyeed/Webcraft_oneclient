# Task C hand-over: Polydium audio + perf mixins as real 26.3 ports (no v27/v28 switch-offs)

Item it_007eddc1, 2026-12-24 20:03 to 23:40 PST. Base: `C:\Users\JJ\Desktop\Webcraft\webcraft-v30.html` = D's recipes on stock beta.70, auto-update off.
Paths: `H` = this folder, `WC` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C`, `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`, `D` = `...\handover\D-beta70`, `A` = `...\handover\A-oneclient-ui`.

## Result

- **All 373 Polydium switch-off entries from v27/v28 are gone**, and so are the 2 Polydium clauses of D's `tr-mixin-config-filter` recipe (4 more mixins that were taken out of `mixins.polydium.json`). 28 C port entries (`H\ports\C-entries.json`) replace the ones that do not fit 26.3/Webcraft. The rest of the 371 perf mixins run as Polydium ships them.
- **Why the menus lost their buttons** (the v28 question) had 3 separate causes plus a 4th effect that hid them. All are explained in the next section. Causes 1 and 2 are ported. Cause 3 (`MixinAutoVulkan`) is **not solved**: it needs a decision, see "Question".
- **Full 140-jar run** (`OUT\C-diag5.html`, built with only `MixinAutoVulkan` left out, diagnostic build, see below), log `H\logs\C-diag5-all.log`, records `H\logs\C-diag5-all-records.json`:
  - 142 records: 95 active, 43 partial, 4 error. Polydium is loaded and *partial* (5 left out, listed below). The 4 errors are Sodium, Sodium Extra, Iris and Shadowy Path Blocks, as before.
  - The mod-errors screen shows its buttons: `kiro-gui-check.py` says `GUI buttons=0.86` (`H\logs\C-diag5-all-errors.png`).
  - Resource reload (F3+T on the menu) finishes with no audio, ChannelPool or atlas error, and the menu still draws (`H\logs\C-diag5-after-f3t.png`). This reload goes through `SoundEngine.reload` -> `Library.cleanup/init`, which is where v27's `ChannelPool.cleanup` error came from.
  - **PolyPlus lobby: NOT seen.** After Done the game shows the vanilla title screen with a PolyPlus icon top-right (`H\logs\C-diag5-lobby.png`), not `PolyPlusLobbyScreen`. I did not run a control (A's own build, same harness) in the budget, so I can't say whether a Polydium port causes this. A's hand-over saw the lobby only on its trace build `A-t23`.
- **Trio set** (OptiGUI + PolyCompose + Polydium, `WC\trio.json`). `OUT\C-a1.html` had no GUI, which is how causes 1-3 were found.
  - `OUT\C-diag4.html` (AutoVulkan left out, all other ports in): Polydium is active (9 records, Polydium partial), there is no construction failure, and the mod-errors screen shows its buttons (`GUI buttons=0.86`). Before the TransformWrites port, C-diag1 had no GUI in the same setup.
  - **The F3+T reload fails in this trio run:** `Reload listener ShaderManager / SoundManager / AtlasManager failed: NullPointerException: Cannot invokeInterface java/util/Enumeration.hasMoreElements()Z on null` (`H\logs\C-diag4-trio.log`).
    - Cause: Polydium's `MixinZipPackIndex` wraps `ZipFile.entries()` in `FilePackResources.listResources`, and Webcraft's engine ZipFile has no `entries()` for mods. This is the same zip gap B2 lists for quick-pack and ModernFix.
    - In the 140-jar run ModernFix's pack-resources code takes that path first, so the reload passes there.
    - Not fixed: the zip view needs a hook in Webcraft's ZipFile, shared with B2's open item.

## Why the menus had no buttons

1. **`MixinInitialScreensProfile` makes Webcraft throw a SecurityException.** The mixin wraps `Minecraft.getProfileResult()` inside `Gui.addInitialScreens`. Webcraft refuses to run any transformed `addInitialScreens`, because that method also reads the ban details: `java.lang.SecurityException: net/minecraft/client/Minecraft.multiplayerBan is not for mods`. It is logged right after `Resource reload failed, restoring [...]` in `H\logs\C-a1-trio.log`. The first reload fails and the screen stays on GenericMessageScreen with no GUI. Task A hit the same guard with PolyPlus. In v30 this was Codex's "relocated authlib" entry, which still targeted `addInitialScreens`.
2. **`TransformWrites` writes the 26.2 Transform uniform layout.** `MixinTransformDirectWrite` uses it.
   - 26.2 layout: modelView @0, colorModulator @64, modelOffset @80, textureMatrix @96.
   - 26.3 `DynamicGpuData$Transform.write` (vanilla and Webcraft, Std140Builder): modelView @0, textureMatrix @64, colorModulator @128, modelOffset @144.
   - The colour modulator lands in the texture-matrix slot, so every GUI draw is invisible. Terrain still draws, because it uses `TerrainTransform`. That is exactly the "world background, no buttons" picture.
3. **`MixinAutoVulkan` causes "Minecraft construction failed".** Its hooks in `Minecraft.<init>` receive null values. With the 26.2 `@WrapOperation`: `Cannot invoke getBackendsToTry() on null at Minecraft.mixinextras$bridge$getBackendsToTry$327`. With my `@Redirect` port: the receiver is still null, although a diagnostic print shows `option=DEFAULT DEFAULT=DEFAULT`. Next, `polydium$undoFailedVulkan` gets a `@Local(argsOnly) GameConfig` whose `game` is null (`H\logs\C-diag3-trio.log`). The values that injected handlers see inside Webcraft's translated `Minecraft.<init>` are wrong. That is a translator-side problem, not something the mixin source can change. When construction fails, Webcraft restarts the client without Polydium: log goes from `started with 148 mod(s)` to `construction failed` to `started with 146 mod(s), 2 config file(s)`.
4. **Webcraft's fallback hides all of this.** When (3) happens, Polydium is silently dropped, and the GUI comes back. Builds `C-a2`, `C-a3` and `C-diag2` pass the GUI check for that wrong reason. Always check that `RECORDS` lists Polydium and that `construction failed` is absent, not only the GUI check. With Polydium really running and only causes 1-2 fixed (`C-diag1`, before the TransformWrites port), the trio showed no GUI and no error. After the TransformWrites port (`C-diag5`) the GUI draws.

The `MixinWorldBorderInset` lead from v28's single-culprit search was not involved.

## Question for the conductor (MixinAutoVulkan)

`H\src\...\vulkan\MixinAutoVulkan.java` is in `C-entries.json`: the 26.3 types plus a `@Redirect`. With it, Webcraft drops the whole of Polydium at start (cause 3).
- **Recommendation:** the world-loading/translator task looks at injector argument and local capture inside translated constructors. Codex hit the same thing earlier ("projection buffer accessor avoids replacing GameRenderer constructor"). Until then, the integrator chooses between:
  - (a) C's entries as handed over: Polydium does not run at all;
  - (b) C's entries with `MixinAutoVulkan`'s v28 switch-off kept: everything else runs, which is what `C-diag5` shows. That is one switch-off under JJ's rule, and needs your ruling.

## Ports

Every entry: jar `polydium-1.4.25+26.2.jar`. `original` = the class bytes in that jar, `ported` = the rebuilt class. The C entries go **before** v29's: the first entry with a given original wins, and C's `MixinInitialScreensProfile` must beat Codex's entry for the same bytes.

Two ways the classes are built (`WC\tools\c-build.py`):
- Java rewrites in `H\src`, compiled against Webcraft's own beta.70 engine classes (unpacked from `p-engine-classes` to `WC\engine-classes`), Sponge Mixin 0.17.5, MixinExtras, fabric-loader 0.20.1 and the Polydium jar. Compile-only stubs are in `H\stubs`.
- Bytecode edits of the mod's own class: `H\edits\*.spec`, applied by `H\tools\PortEdit.java`. Edits cover annotation strings, call sites and class renames, and every spec line must change something.

Each file starts with its 26.2 -> 26.3 reasoning. Static check: `fitcheck.py` checks every Polydium mixin against Webcraft's port classes and vanilla 26.3; the first pass is in `H\logs\fitcheck.txt`.

| # | class (polydium-1.4.25+26.2.jar) | how | entry name (26.2 target -> 26.3 target) | replaces |
|---|---|---|---|---|
| 1 | `org/polyfrost/polydium/client/perf/LazyPipelines.class` | bytecode edit `WC\edits\LazyPipelines.spec` | Polydium: LazyPipelines calls the 26.3 RenderSystemPipelineCacheAccessor.polydium$backend()Lrenderpearl/backend/api/GpuDeviceBackend (follows the accessor port) | - (helper class, never switched off) |
| 2 | `org/polyfrost/polydium/client/perf/TransformWrites.class` | Java rewrite `WC\src\org\polyfrost\polydium\client\perf\TransformWrites.java` | Polydium: TransformWrites writes the Transform uniform in the 26.3 DynamicGpuData.Transform layout (modelView, textureMatrix, colorModulator, modelOffset; 26.2 order put the colour modulator in the texture-matrix slot and hid every GUI draw) | - (helper class, never switched off) |
| 3 | `org/polyfrost/polydium/mixin/client/perf/MixinAudioDeviceReuseLibrary.class` | Java rewrite `WC\src\org\polyfrost\polydium\mixin\client\perf\MixinAudioDeviceReuseLibrary.java` | Polydium: MixinAudioDeviceReuseLibrary keeps Webcraft’s WebAudio device across resource reloads (wraps WebAudioFast.closeAudio in Library.cleanup; 26.2 wrapped ALC10.alcDestroyContext/alcCloseDevice) | v27 `Polydium: MixinAudioDeviceReuseLibrary left out (no OpenAL devices to keep open in the browser)` |
| 4 | `org/polyfrost/polydium/mixin/client/perf/MixinBlockEntityRendererCache.class` | bytecode edit `WC\edits\MixinBlockEntityRendererCache.spec` | Polydium: MixinBlockEntityRendererCache caches the per-type renderer at the renderers.get in Webcraft's BlockEntityRenderDispatcher.web263GetOrRefreshRenderer (26.2: getRenderer(BlockEntity)) | v28 `Polydium: MixinBlockEntityRendererCache left out (browser GUI renderer)` |
| 5 | `org/polyfrost/polydium/mixin/client/perf/MixinBlocksParallelCache.class` | bytecode edit `WC\edits\MixinBlocksParallelCache.spec` | Polydium: MixinBlocksParallelCache defers BlockState.initCache in 26.3 Blocks.lambda$static$429 (26.2: inline in Blocks.<clinit>) | v28 `Polydium: MixinBlocksParallelCache left out (browser GUI renderer)`; v29 filter clause |
| 6 | `org/polyfrost/polydium/mixin/client/perf/MixinBufferBuilderElements.class` | Java rewrite `WC\src\org\polyfrost\polydium\mixin\client\perf\MixinBufferBuilderElements.java` | Polydium: MixinBufferBuilderElements caches vertex-format elements at getElement in Webcraft's BufferBuilder$FormatInfo.<init> (26.2: BufferBuilder.<init>) | v28 `Polydium: MixinBufferBuilderElements left out (browser GUI renderer)`; v29 filter clause |
| 7 | `org/polyfrost/polydium/mixin/client/perf/MixinDebugChartMerge.class` | Java rewrite `WC\src\org\polyfrost\polydium\mixin\client\perf\MixinDebugChartMerge.java` | Polydium: MixinDebugChartMerge wraps 26.3 AbstractDebugChart.extractRenderState(GuiGraphicsExtractor, int, int, int) (26.2 had three parameters) | v28 `Polydium: MixinDebugChartMerge left out (browser GUI renderer)` |
| 8 | `org/polyfrost/polydium/mixin/client/perf/MixinEmptyFeaturePhaseFrame.class` | Java rewrite `WC\src\org\polyfrost\polydium\mixin\client\perf\MixinEmptyFeaturePhaseFrame.java` | Polydium: MixinEmptyFeaturePhaseFrame skips empty phases in the 26.3 PreparedFrame.executePhase(phase, context, OitStage, RenderPass) | v28 `Polydium: MixinEmptyFeaturePhaseFrame left out (browser GUI renderer)` |
| 9 | `org/polyfrost/polydium/mixin/client/perf/MixinEnclosedFluid.class` | bytecode edit `WC\edits\MixinEnclosedFluid.spec` | Polydium: MixinEnclosedFluid skips enclosed fluid faces at FluidRenderer.tesselate in Webcraft's SectionCompiler.web263Compile (26.2: compile) | v28 `Polydium: MixinEnclosedFluid left out (browser GUI renderer)` |
| 10 | `org/polyfrost/polydium/mixin/client/perf/MixinEntityCullLerp.class` | Java rewrite `WC\src\org\polyfrost\polydium\mixin\client\perf\MixinEntityCullLerp.java` | Polydium: MixinEntityCullLerp computes 26.3's interpolated culling box through Polydium's per-entity memo in EntityRenderer.getBoundingBoxForCulling(Entity, float) (26.2: lerped getBoundingBox) | v28 `Polydium: MixinEntityCullLerp left out (browser GUI renderer)` |
| 11 | `org/polyfrost/polydium/mixin/client/perf/MixinEntityCullPartialTick.class` | bytecode edit `WC\edits\MixinEntityCullPartialTick.spec` | Polydium: MixinEntityCullPartialTick sets the cull partial tick at 26.3 LevelExtractor.isEntityVisible(Entity, Frustum, DDDFJJ, ViewArea, I, EntityRenderDispatcher, LocalPlayer, Z) in extractVisibleEntities (26.2: isEntityVisible(Entity, Frustum, DDD)) | v28 `Polydium: MixinEntityCullPartialTick left out (browser GUI renderer)` |
| 12 | `org/polyfrost/polydium/mixin/client/perf/MixinEntityRendererCache.class` | bytecode edit `WC\edits\MixinEntityRendererCache.spec` | Polydium: MixinEntityRendererCache caches the per-type renderer at the renderers.get in Webcraft's EntityRenderDispatcher.web263GetOrRefreshRenderer (26.2: in both getRenderer overloads) | v28 `Polydium: MixinEntityRendererCache left out (browser GUI renderer)` |
| 13 | `org/polyfrost/polydium/mixin/client/perf/MixinFpsLimitMinecraft.class` | bytecode edit `WC\edits\MixinFpsLimitMinecraft.spec` | Polydium: MixinFpsLimitMinecraft raises the 260 FPS cutoff in Webcraft's frame body Minecraft.web263RenderFrame (26.2: renderFrame; Webcraft's renderFrame only wraps it) | v28 `Polydium: MixinFpsLimitMinecraft left out (browser GUI renderer)` |
| 14 | `org/polyfrost/polydium/mixin/client/perf/MixinGuiGlyphMatrixReuse.class` | Java rewrite `WC\src\org\polyfrost\polydium\mixin\client\perf\MixinGuiGlyphMatrixReuse.java` | Polydium: MixinGuiGlyphMatrixReuse reuses its scratch matrix at the 26.3 Matrix4f.identity() call in GlyphRenderState.buildVertices (26.2: NEW Matrix4f) | v28 `Polydium: MixinGuiGlyphMatrixReuse left out (browser GUI renderer)` |
| 15 | `org/polyfrost/polydium/mixin/client/perf/MixinHitboxCullPartialTick.class` | bytecode edit `WC\edits\MixinHitboxCullPartialTick.spec` | Polydium: MixinHitboxCullPartialTick sets the cull partial tick at 26.3 LevelExtractor.isEntityVisible(Entity, Frustum, DDDFJ) in EntityHitboxDebugRenderer.emitGizmos (26.2: isEntityVisible(Entity, Frustum, DDD)) | v28 `Polydium: MixinHitboxCullPartialTick left out (browser GUI renderer)` |
| 16 | `org/polyfrost/polydium/mixin/client/perf/MixinInitialScreensProfile.class` | Java rewrite `WC\src\org\polyfrost\polydium\mixin\client\perf\MixinInitialScreensProfile.java` | Polydium: MixinInitialScreensProfile answers profile-if-fetched in Minecraft.getProfileResult, where Webcraft moved that rule (26.2: wrapped the call in Gui.addInitialScreens, which Webcraft refuses to transform) | v28 `Polydium: MixinInitialScreensProfile left out (browser GUI renderer)`; Codex `Polydium: original profile cache optimization using relocated authlib type` |
| 17 | `org/polyfrost/polydium/mixin/client/perf/MixinLinkFsExists.class` | bytecode edit `WC\edits\MixinLinkFsExists.spec` | Polydium: MixinLinkFsExists answers LinkFS exists() checks in 26.3 FixedPathPackResources.lambda$getResource$0 (26.2: VanillaPackResources) | v28 `Polydium: MixinLinkFsExists left out (browser GUI renderer)` |
| 18 | `org/polyfrost/polydium/mixin/client/perf/MixinLivingRendererCullingHead.class` | bytecode edit `WC\edits\MixinLivingRendererCullingHead.spec` | Polydium: MixinLivingRendererCullingHead serves the cached head item in 26.3 LivingEntityRenderer.getBoundingBoxForCulling(LivingEntity, float) (26.2 had no partial-tick argument) | v28 `Polydium: MixinLivingRendererCullingHead left out (browser GUI renderer)` |
| 19 | `org/polyfrost/polydium/mixin/client/perf/MixinOutlineScissorLevelRenderer.class` | bytecode edit `WC\edits\MixinOutlineScissorLevelRenderer.spec` | Polydium: MixinOutlineScissorLevelRenderer brackets the outline blit in 26.3 LevelRenderer.blitEntityOutline (26.2: doEntityOutline) | v28 `Polydium: MixinOutlineScissorLevelRenderer left out (browser GUI renderer)` |
| 20 | `org/polyfrost/polydium/mixin/client/perf/MixinOutlineScissorPostChain.class` | Java rewrite `WC\src\org\polyfrost\polydium\mixin\client\perf\MixinOutlineScissorPostChain.java` | Polydium: MixinOutlineScissorPostChain drops the outline chain's depth target via the 26.3 RenderTargetDescriptor(w, h, color, depth) argument (26.2: useDepth boolean) | v28 `Polydium: MixinOutlineScissorPostChain left out (browser GUI renderer)` |
| 21 | `org/polyfrost/polydium/mixin/client/perf/MixinParticleRotationReuse.class` | Java rewrite `WC\src\org\polyfrost\polydium\mixin\client\perf\MixinParticleRotationReuse.java` | Polydium: MixinParticleRotationReuse reuses its rotation at the 26.3 Quaternionf.identity() call in SingleQuadParticle.extract (26.2: NEW Quaternionf) | v28 `Polydium: MixinParticleRotationReuse left out (browser GUI renderer)` |
| 22 | `org/polyfrost/polydium/mixin/client/perf/MixinQuadParticleLayerCache.class` | Java rewrite `WC\src\org\polyfrost\polydium\mixin\client\perf\MixinQuadParticleLayerCache.java` | Polydium: MixinQuadParticleLayerCache caches layer storages at the 26.3 particles.get in QuadParticleRenderState.add (26.2: computeIfAbsent) | v28 `Polydium: MixinQuadParticleLayerCache left out (browser GUI renderer)` |
| 23 | `org/polyfrost/polydium/mixin/client/perf/MixinRenderTypeEquality.class` | Java rewrite `WC\src\org\polyfrost\polydium\mixin\client\perf\MixinRenderTypeEquality.java` | Polydium: MixinRenderTypeEquality applies its render-type equality at Webcraft's samePrepared scan in RenderTypeFeatureRenderer$Group.getOrAddDraw (26.2: List.indexOf) | v28 `Polydium: MixinRenderTypeEquality left out (browser GUI renderer)` |
| 24 | `org/polyfrost/polydium/mixin/client/perf/MixinShaderSourcePatch.class` | bytecode edit `WC\edits\MixinShaderSourcePatch.spec` | Polydium: MixinShaderSourcePatch patches shader sources at 26.3 Resource.readAllAsString in ShaderManager.loadShader (26.2: IOUtils.toString(Reader)) | v28 `Polydium: MixinShaderSourcePatch left out (browser GUI renderer)` |
| 25 | `org/polyfrost/polydium/mixin/client/perf/RenderSystemPipelineCacheAccessor.class` | bytecode edit `WC\edits\RenderSystemPipelineCacheAccessor.spec` | Polydium: RenderSystemPipelineCacheAccessor reads the backend of 26.3 renderpearl FrontendGpuDevice (26.2: concrete blaze3d GpuDevice, now an interface) | v28 `Polydium: RenderSystemPipelineCacheAccessor left out (browser GUI renderer)` |
| 26 | `org/polyfrost/polydium/mixin/client/perf/vulkan/MixinAutoVulkan.class` | Java rewrite `WC\src\org\polyfrost\polydium\mixin\client\perf\vulkan\MixinAutoVulkan.java` | Polydium: MixinAutoVulkan on 26.3 renderpearl types; its constructor-time getBackendsToTry hook is a @Redirect (Webcraft's MixinExtras bridge there got a null receiver and failed Minecraft construction) | v28 `Polydium: vulkan/MixinAutoVulkan left out (browser GUI renderer)` |
| 27 | `org/polyfrost/polydium/mixin/client/perf/vulkan/MixinGpuSurfaceDiscard.class` | bytecode edit `WC\edits\MixinGpuSurfaceDiscard.spec` | Polydium: MixinGpuSurfaceDiscard targets 26.3 renderpearl FrontendGpuSurface (26.2: the concrete blaze3d GpuSurface, now an interface) with its renderpearl GpuSurfaceBackend field | v28 `Polydium: vulkan/MixinGpuSurfaceDiscard left out (browser GUI renderer)` |
| 28 | `org/polyfrost/polydium/mixin/client/perf/vulkan/MixinMinecraftPresentThread.class` | bytecode edit `WC\edits\MixinMinecraftPresentThread.spec` | Polydium: MixinMinecraftPresentThread hooks Webcraft's frame body Minecraft.web263RenderFrame (26.2: renderFrame) and 26.3 Window.isIconified (26.2: isMinimized) | v28 `Polydium: vulkan/MixinMinecraftPresentThread left out (browser GUI renderer)` |

Audio, in detail:
- `MixinAudioDeviceReuse` (SoundEngine.reload / tick) fits Webcraft unchanged.
- `MixinAudioDeviceReuseLibrary` is ported. Webcraft's `Library.init` opens the browser's WebAudio (`WebAudioFast.initAudio()`), and `cleanup()` destroys channels and then calls `WebAudioFast.closeAudio()`, which replaces 26.2's `alcDestroyContext` + `alcCloseDevice`. The keep-device wrap now sits on `closeAudio`. If the device really must change, the kept device is closed through `cleanup()`.
- The v27 error came from Webcraft falling back to Mojang's `cleanup` body, whose `ChannelPool.cleanup` does not exist in Webcraft's engine.

## Polydium mixins still not running (140-jar run C-diag5), with the exact reason

Left out (5):

| mixin | reason |
|---|---|
| `MixinScissorRenderAreaY` | 26.3 already does the job: `FrontendRenderPass.enableScissor` now checks `y + h > area.y + area.height` (26.2 left out `area.y`). Retargeting Polydium's `area.y + height` onto it would add `y` twice and reject valid scissors. |
| `MixinEntityOutlineGate` | 26.3 already does the job: `LevelRenderer.render` gates the outline pass on `frame.hasAnyOutline()` itself. `doEntityOutline` became `blitEntityOutline`, which no longer reads `shouldShowEntityOutlines`. |
| `MixinItemLayerSharedQuads`, `MixinCuboidItemSharedQuads` | 26.3 already does the job: `LayerRenderState` holds an `ItemQuads` reference (`setQuads(ItemQuads)`); there is no quad list that gets copied any more. |
| `MixinDisplayCullLerp` | 26.3 already interpolates (`Display.getInterpolatedBoundingBox(F)` over `cullingBoundingBox`). Polydium's memo needs that private field, and reaching it from the DisplayRenderer mixin needs a new accessor mixin in the config. Not built. (`MixinEntityCullLerp` is ported the same way, through the memo.) |

Pruned by Webcraft (`Pruned N incompatible 26.3 injector(s)`; under JJ's rule these count as switched off). 17 injectors in 8 mixins:

| mixin | injectors | reason |
|---|---|---|
| `vulkan/MixinAutoVulkan` | 9 | off in the C-diag5 build on purpose; see the Question |
| `MixinLazyPipelines` | 2 | 26.3 has no `GpuDevice.precompilePipeline`: pipelines compile on first use, which is the job this mixin did. Its accessor and `LazyPipelines` are ported to the renderpearl types. |
| `MixinDeferredSky` | 1 (`drawSkyAfterTerrain`) | In 26.3/Webcraft the solid pass is an open WebGPU `RenderPass` inside `lambda$addMainPass$0` (`executeSolid(sections, frame, pass)`). Polydium's `SkyFarPlane.drawDeferred()` draws with its own pass, which cannot open inside another. Needs a new design, not a retarget. |
| `cirrus/MixinCirrusSkyRenderer`, `MixinBobbySkyFog` | 1 + 1 | hook Cirrus' / Bobby's own mixin handlers (MixinSquared). Neither mod is in the pack, and Polydium's plugin turns these off itself. |
| `gpuprofile/MixinGpuProfileFrontendPass` | 1 | only with `-Dpolydium.gpuProfiler=true`; Polydium's plugin otherwise never applies it |
| `sodium/MixinQuadParticleBatchWrite` | 1 | hooks Sodium's handler; Sodium is out by JJ's rule |
| `MixinScissorRenderAreaY` | 1 | same as the left-out row above |

All 12 have rows in `X-audit\AUDIT.json`.

Not reached in these runs, so not checked at runtime:
- the particle_core, lambdynlights and scalablelux compat mixins: they hook those mods' merged handlers, and only the 140-jar run has those mods;
- iris/*, sodium/*, opengl/*, vulkan/* backend mixins (Webcraft runs WebGPU; Iris and Sodium are out);
- `MixinOcclusionDepthCapture`: it needs a depth copy inside an open WebGPU pass.

`fitcheck.txt` lists their 26.3 status.

## Recipe

One recipe changes: `tr-mixin-config-filter` in `D\recipes\010-v29-hooks.json`. Delete the two `if(s==="mixins.polydium.json"...continue}` clauses from its replacement. The exact text is in `H\recipes\filter-clauses-removed.json`, and the full patched copy is `H\recipes\010-v29-hooks-C.json`. `c-build.py` applies it and fails if either clause is missing. There is no other hook edit and no change to A's ports or stand-in jar.

## Commands

- Build: `python WC\tools\c-build.py <tag>` -> `OUT\C-<tag>.html`. Inputs: stock `OUT\D-webcraft-26.3.3-beta.70.html` + D's recipes with the filter change + `--ports` A's 25 entries, then C's entries, then v29 minus the 373 Polydium switch-offs + D's gpu relocations.
- Build + test under the shared lock: `python WC\tools\locked.py python WC\tools\c-cycle.py <tag> <subset.json|--all> [steps]`.
  - Lock handling: 6 GB floor, `C <time> pid=<N>` lock line, dead-pid / 25-minute stale removal, waiting tasks go first (at most 10 minutes), 2-minute gap after each step.
  - The driver is D's `kiro-D-run.py` plus: `EXTRA_JARS` (A's `webcraft-awt-standins.jar` is always added), full text for reload exceptions, and a `chord:F3,T` step.
  - The full run above: `c-cycle.py diag5 --all wait:WebModErrorsScreen:600 sleep:15 records shot:all-errors click:858,641 sleep:45 shot:lobby chord:F3,T sleep:45 shot:after-f3t` with `DIAG_OFF=MixinAutoVulkan`.
- Compile check: `python WC\tools\cc.py`. Export to this folder: `python WC\tools\export.py`.
- Diagnostic builds (tags `diag*` only, never for hand-over): `DIAG_OFF=MixinA,...` keeps those v28 switch-offs and leaves out C's port of the same class; `DIAG_SRC=1` overlays `WC\src-diag` (C-diag3's null-receiver print).

## Tests run (logs in `H\logs`)

| build | set | what it showed |
|---|---|---|
| C-a1 | trio | 12 ports; NOGUI; `SecurityException multiplayerBan` (cause 1) |
| C-a2, C-a3 | trio | GUI 0.86, but Polydium dropped after `construction failed` (cause 3/4); F3+T reload ok |
| C-diag1 | trio, AutoVulkan off | construction ok, Polydium active, NOGUI, no error (cause 2 still in) |
| C-diag2, C-diag3 | trio | Redirect version of AutoVulkan still null; diag print `option=DEFAULT`; `config.game` null |
| C-diag4 | trio, AutoVulkan off | Polydium active, GUI 0.86; F3+T reload fails (MixinZipPackIndex: ZipFile.entries() null) |
| C-diag5 | 140 jars, AutoVulkan off | Polydium active (partial, 5 left out, 17 pruned), GUI 0.86, F3+T reload clean, vanilla title instead of PolyPlus lobby |

## Nearby inputs that reach the same code

- **Page reload / first boot.** Every run is a fresh headless profile boot. Causes 1-3 all show there. A second page reload in the same profile was not run.
- **Resource-pack change.** F3+T (tested: `chord:F3,T`) calls the same `Minecraft.reloadResourcePacks` as Options > Resource Packs > Done, and so exercises the audio port and the atlas, font and model listeners. Clicking through Options > Resource Packs > Done was not run (the Options click in C-a3 missed; the button is at 397,430).
- **Opening a world, pause menu.** Not tested: with 140 jars the world-loading task's crashes still block it. The in-world ports have not been run in a ticking world: renderer caches, culling, particles, EnclosedFluid, Blocks cache, OutlineScissor, ShaderSourcePatch.

## Not done / not checked

1. `MixinAutoVulkan`: see the Question; it needs a translator-side fix or a ruling.
2. PolyPlus lobby not seen in C-diag5; no A-build control run.
3. The 5 left-out and 8 pruned mixins above. Six are "26.3 already does this" cases, and for those a retarget would add nothing or double-apply. I recommend recording them as covered by 26.3. `MixinDisplayCullLerp` and `MixinDeferredSky` need more work.
4. In-world behaviour of every in-world port: no world loaded.
5. `MixinRenderTypeEquality`: the >8 hash index is kept up to date but not consulted, because Webcraft's own lookup is an IdentityHashMap plus its own scan (noted as a shortcut in the source).
6. `MixinZipPackIndex` in the trio set: the zip gap above breaks the F3+T reload (ShaderManager, SoundManager and AtlasManager listeners).
7. Runtime reach of fastutil classes Polydium uses: Webcraft's engine lacks `Object2IntOpenCustomHashMap` (the port uses the linked variant); other Polydium helper classes were not audited for that.

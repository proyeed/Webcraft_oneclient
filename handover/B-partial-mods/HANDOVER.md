# Task B hand-over: left-out mixins of the partly working mods (Webcraft v29 â†’ 26.3)

Task B, item it_4c4128e5, 2026-12-24 14:21â€“16:00 PST. Base: v29 (`webcraft-upstream\js_translator.v29.js`).
Paths: `H` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B-partial-mods`,
`WB` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B`, `OUT` = `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs`.

## Result

- 66 source-port entries, all in `H\entries\all-entries.json` (one file per port in `H\entries\<id>.json`, list with names in `H\entries\index.txt`). Each is `{original, ported, length, name}`, where `original` is the mod jar's class bytes (nested jars searched). The entries were inserted at the front of v29's `webcraftSourcePorts`, so they win over a v29 entry for the same class.
- Full 140-jar run, build `OUT\B-b13.html`, log `H\logs\B-b13-all.log`. It reaches WebModErrorsScreen, and `kiro-gui-check.py` says `GUI buttons=0.93` (screenshot `WB\B-b13-modtest.png`).
- Mod records went from v29's 93 active / 43 partial / 4 error to **115 active / 21 partial / 4 error**. Per-mod diff: `H\logs\compare-v29-b13.txt` (`python H\tools\compare.py <v29 log> <new log>`).
- 22 mods went from partial to fully active: architectury, collective, colorsaturation, confirmdisconnect, entity_model_features, entityculling, gnetum, languagereload, nochatrestrictions, noxesium, overflowparticles, overlaytweaks, polyblur, polycrosshair, respackopts, screencapper, shaketweaks, tooltipscroll, vmp, voicechat, walksylib, wwaypoints. colorsaturation and polycrosshair were not on the in-scope list; they share the GameRenderer fix.
- No hook edits to Webcraft's JS were needed.
- JJ's rule ("the mod has to work in the web") is followed. No mixin is switched off, no value is forced and no call is skipped to hide a log line. The early shortcuts were redone as real ports (see "Redone after JJ's rule"). A mixin that is still out has its reason in the table.

## How the ports are built

- `H\ports\PortMixin.java` is an ASM retarget tool driven by a spec file (ops documented in the file header: `str`, `exact`, `type`, `args`, `rename`, `fdesc`, `insn`, `callarg`, `callpopto`, `atset`, `atvalue`, `wraparg`, `indy`, `delcall`, `booltodepth`, `droptype`, `droplastarrayarg`, `fieldnull`, `drop`). Every spec line must change something, or the build fails.
- `H\tools\jobs.py` lists every job: jar glob, class, spec or compiled class, and entry name. `python H\tools\port.py <tag>` writes `H\ports\<id>-original.class`, `-port.class`, `-spec.txt` and `H\entries\<id>.json`. With a tag, it also writes `WB\patched-js\js_translator.js`, which is the v29 translator plus the entries plus bumped cache keys `v65/v66-beta54-<tag>:`. That file is a test artifact only, not the hand-over. `EXCLUDE=id1,id2` leaves jobs out.
- Classes that needed new code are rewritten in Java under `H\ports\src\...`, each with a header comment saying what changed between 26.2 and 26.3. They are compiled by `H\tools\build-src.ps1` against Webcraft's own 26.3 classes (`WB\engine-classes`, unpacked from `engine-classes.wcp` by `H\tools\unpack-all.cjs`), the mod jars, Sponge Mixin 0.17.5 (Prism libraries), MixinExtras 0.5.4 and fabric-api-base (`H\ports\libs`). The output goes to `H\ports\classes`.
- `respackopts-PackRepositoryMixin` is chained (`chain=True`). It starts from v29's ported bytes, which are the v21 Pack.open port, so it replaces that v29 entry for this class.
- `H\tools\checkrefs.py <port.class>...` checks that every Minecraft member a ported class uses exists in 26.3. It passes for all ports except references to 26.2 `com/mojang/blaze3d/*` render classes, which Webcraft's translator renames to renderpearl, and authlib, which is not in engine-classes.

## Tests

- `H\tools\build-and-test.ps1 -Tag <t> -Subset <json|--all> [-NoPack]` takes the shared lock (`H\tools\lock.py`, O_EXCL, waits for 4.5 GB free, breaks the lock after 25 min). It then repacks to `OUT\B-<t>.html`, runs `WB\kiro-gui-test.py` with `POST_WAIT=5`, writes a UTF-8 log to `H\logs\B-<t>-<subset>.log`, runs `kiro-gui-check.py` and releases the lock. It contains no process-killing code.
- `python H\tools\leftout.py <log> [out]` lists every left-out mixin per mod. It reads the per-mod `[mods] <id>: Mixin â€¦ | Mixin â€¦` lines, not only the summary.
- Subsets are in `H\subsets\`, made by `H\tools\subset.py` (the mod plus its fabric.mod.json dependencies). Main ones: `ported2.json` (28 mods, log `B-b10-ported2.log`), `b11.json`, `b12.json` and `server.json` (`B-b8-server.log`).
- **Finding about tests:** subsets that include sodium-shadowy-path-blocks often reach the mod-errors screen before the mods activate. Their records then say `inactive` and no mixin is checked (v29 control: `B-v29base-oa.log`). Per-mod tests therefore run without sspb, and only the full run keeps sspb so the mod-errors screen buttons can be checked.
- `polytone-PackMixin` now feeds built-in zip packs to Polytone. In the full run, this makes ModernFix's own `perf.resourcepacks` FilePackResourcesMixin log 4 caught `Other$608 cannot be cast to java/util/zip/ZipFile` errors: ModernFix casts Webcraft's zip handle to `java.util.zip.ZipFile`. These are logged and do not stop anything. It is a ModernFix-in-Webcraft issue (see "Left").
- The OverflowAnimations `GameRenderer cannot be cast to â€¦GameRendererAccessor` error (once per run, also in `B-b13-all.log`) is not caused by task B. It appears with all OverflowAnimations ports excluded (control `B-b7-b5.log`). The v29 full log does not show it; why it shows now was not found.

## Table: every v29 left-out mixin of the in-scope mods

"Ported" means the left-out line is gone in `B-b13-all.log` and no new error comes from that mod. The port id is the file stem in `H\ports` and `H\entries`.

| Mod | Mixin (v29 left out) | Status | Port id / reason |
|---|---|---|---|
| architectury | MixinGuiGraphicsExtractor | ported | architectury-MixinGuiGraphicsExtractor (tooltip gained a boolean) |
| architectury | MixinFarmBlock | ported | architectury-MixinFarmBlock (turnToDirt â†’ turnToBaseBlock) |
| architectury | MixinPlayer | ported | architectury-MixinPlayer. Its drop(ItemStack,boolean) injector targets a method 26.3 removed. Every drop now goes through ServerPlayer.drop(ItemStack,boolean,Prediction), which MixinServerPlayer hooks, so the DROP_ITEM event still fires. |
| architectury | MixinServerPlayer | ported | architectury-MixinServerPlayer (drop(...,Prediction)) |
| collective | MinecraftMixin | ported | collective-MinecraftMixin (createUserApiService takes MinecraftServicesDiscoveryService) |
| collective | BlockMixin | ported | collective-BlockMixin (playerDestroy(ServerLevel, ServerPlayer, ...)) |
| collective | AbstractFurnaceBlockEntityMixin | ported (rewritten) | collective-AbstractFurnaceBlockEntityMixin. FuelValues is gone, so the event runs at RETURN on the vanilla burn time. |
| confirmdisconnect | PauseScreenMixin | ported | confirmdisconnect-PauseScreenMixin (wraps Webcraft's `lambda$createPauseMenu$10$port(Button)`) |
| cwb | WindowMixin | cannot run in a browser | Borderless/exclusive fullscreen through GLFW monitors, video modes, window hints and Win32 console (MinecraftWindow.Windows). The browser has no OS window or monitor API. |
| entity_model_features | SpriteCoordinateExpanderAccessor | ported | emf-SpriteCoordinateExpanderAccessor + emf-EMFModelPart (26.3 `mapping` UvMapping) |
| entity_model_features | (surfaced in task B tests) MixinDragonRenderer, Mixin_Enderman_BlockOffset, Mixin_Fox_BlockOffset, MixinPlayerEntityRenderer, MixinSulfurCubeInnerLayer_BlockOffset | ported | emf-DragonRenderer, emf-Enderman-BlockOffset, emf-Fox-BlockOffset, emf-PlayerEntityRenderer, emf-SulfurCube-BlockOffset (mulPose â†’ rotate/rotateDegrees, UvMapping, no crumbling argument) |
| entityculling | EntityRendererMixin | ported | entityculling-EntityRendererMixin (getBoundingBoxForCulling(Entity, float) with the real frame partial tick) |
| gnetum | RenderPipelineAccessor | ported | gnetum-RenderPipelineAccessor + gnetum-GuiRenderStateMixin (List colorTargetStates) |
| gnetum | GameRendererMixin | ported | gnetum-GameRendererMixin (renderItemInHand(CameraRenderState, PlayerRenderState, GpuTextureView)) + gnetum-Framebuffers (26.3 TextureTarget(name,w,h,color,depth=D32_FLOAT); without this the game crashed at construction) |
| languagereload | AdvancementWidgetAccessor | ported | languagereload-AdvancementWidgetAccessor + languagereload-AdvancementTabMixin (rewritten: 26.3 widgets have no tab; rebuilt with AdvancementWidget.createWidget) |
| lithium | BrewingStandBlockEntityMixin | ported | lithium-BrewingStandBlockEntityMixin (serverTick(ServerLevel, ...)) |
| lithium | MobSpawnSettingsMixin | ported | lithium-MobSpawnSettingsMixin (spawnsByCategory, (Map, Map) constructor) |
| lithium | EntitySectionMixin ([mod-loader] line) | ported | lithium-EntitySectionMixin (Continuation type) |
| lithium | LivingEntityMixin (fast_hand_swing) | not done: no 26.3 target | The `swinging`/`swingTime` fields and `updateSwingTime()` are gone. 26.3 keeps the swing in `LivingEntity$SwingState`. The skip it optimized does not exist; a new optimization of SwingState.tick would be new code, not a port. |
| lithium | ServerChunkCacheMixin (minimal_nonvanilla.spawning) | not done: no 26.3 target | 26.3 `ServerChunkCache.tickChunks(ProfilerFiller)` no longer calls `ServerLevel.getAllEntities()`, which is what this redirect replaced. |
| modernfix | ChunkAccessMixin | ported | modernfix-ChunkAccessMixin (structureReferences) |
| modernfix | VanillaRegistriesMixin | ported | modernfix-VanillaRegistriesMixin (createWorldLookup) |
| modernfix | NoiseChunkMixin | not done: no 26.3 target | 26.3 rewrote noise generation (DensityFunctionCompiler, DensityBufferPool); NoiseChunk has no `wrapNew`. |
| nbtac | RealmsMainScreenMixin | cannot run in a browser | Webcraft ships no Realms client (`com.mojang.realmsclient.RealmsMainScreen` is not in the engine); Realms needs Mojang account services. |
| nbtac | DecoratedPotRendererFields | left out on purpose, feature ported | Its field (itemâ†’pot sprite map) does not exist in 26.3. Its only caller, PotDecorationType, is rewritten (nbtac-PotDecorationType) to list items with the 26.3 `PROVIDES_POTTERY_PATTERN` component, so the suggestions still work. |
| nochatrestrictions | MixinMinecraft | ported | nochatrestrictions-MixinMinecraft |
| noxesium | EntityRendererExt | ported | noxesium-EntityRendererExt + noxesium-DebugEntityHitboxMixin (real partial tick) |
| noxesium | MouseButtonClickMixin | ported | noxesium-MouseButtonClickMixin (InputConstants.releaseMouse) |
| overflowanimations | SpritesAccessor | ported | overflowanimations-SpritesAccessor (SoulParticle class no longer exists in 26.3; the other 19 particle classes keep the accessor) |
| overflowanimations | MixinEntity_XpOrbPosition | ported | overflowanimations-XpOrbPosition (moveOrInterpolateTo(PositionPath, float, float); PositionPath.endPosition()) |
| overflowanimations | MixinGameRenderer_ModifyViewBobbing | ported | overflowanimations-ModifyViewBobbing (glint ModifyArg â†’ web263UpdateGlobals, GlobalSettingsUniform.update(...F...)) |
| overflowanimations | MixinFishingHookRenderer_HideFirstPersonBobber | ported | overflowanimations-HideBobber (shouldRender(..., float)) |
| overflowanimations | (surfaced) MixinCapeLayer_Position, MixinEquipmentLayerRenderer_ArmorGlint | ported | overflowanimations-CapeLayer-Position, overflowanimations-ArmorGlint |
| overflowanimations | (surfaced) MixinHumanoidModel, MixinItemInHandRenderer_DamageTintItems | not done | HumanoidModel: the bow-arm `@At(CONSTANT 0.0F, ordinal 1)` in setupAnim needs mapping against 26.3's new body. DamageTint: 26.3 FirstPersonHandsAndItemsRenderer has no `renderItem(..., LivingEntity mob)`; the tint would have to come from the render state. |
| overflowparticles | Mixin_CancelDiggingParticles | ported | overflowparticles-CancelDigging (addBreakingBlockEffects) |
| overlaytweaks | FirstPersonHandsAndItemsRendererMixin | ported | overlaytweaks-HandsRendererMixin (ItemInHandRenderer â†’ FirstPersonHandsAndItemsRenderer, isInvisible field) |
| overlaytweaks | (surfaced) AvatarRendererMixin, ScreenEffectRendererMixin | ported | overlaytweaks-AvatarRendererMixin, overlaytweaks-ScreenEffectRendererMixin |
| polyblur | Mixin_ApplyPhosphorBlur | ported | polyblur-ApplyPhosphorBlur (GameRenderer.render(), renderLevel()) |
| polytone | GameRendererMixin | ported | polytone-GameRendererMixin |
| polytone | ClientLevelMixin | ported | polytone-ClientLevelMixin (addBreakingBlockEffects(pos, dir, boolean)) |
| polytone | EnvironmentSystemMixin ([mod-loader] line) | ported | polytone-EnvironmentSystemMixin (addDefaultLayers â†’ addDynamicLayers, the 26.3 layer step that takes the Level) |
| polytone | PackMixin | ported (rewritten) | polytone-PackMixin (openMetadata returns the pack's PackResources) |
| polytone | RenderPassMixin | cannot run in a browser | It reads the desktop OpenGL backend (`GlRenderPassAccessor`, GL program uniform table). Webcraft renders with WebGPU, and RenderPass is an interface there. |
| quick-pack | FileResourcesSupplierMixin | not done: needs an engine hook | A retarget to openResources is easy (it was in B-b8), but QuickPack.initializeFileTrees then calls `java.util.zip.ZipFile.entries()`, which Webcraft's JVM does not have. Every frame failed (`B-b8-all.log`), so the retarget was removed. A real port needs Webcraft to give mods ZipFile.entries() for its pack archives, which is a hook edit for the beta.70 task. |
| respackopts | CompositePackResourcesAccessor, cachetag.CompositePackResourcesMixin | ported | respackopts-CompositePackResourcesAccessor, respackopts-PackRepositoryMixin (chained on v29's port), respackopts-CompositePackResourcesMixin (primaryPackMetadataResources) |
| respackopts | cachetag.VanillaPackResourcesMixin | ported (rewritten) | respackopts-VanillaPackResourcesMixin. The same tag is built from `fullResources` (FixedPathPackResources) rootPaths/pathsForType, read reflectively; if reflection is unavailable, the wrapped pack's own tag is used. |
| respackopts | LanguageManagerMixin | ported | respackopts-LanguageManagerMixin (injects at Language.inject, where 26.3's ClientLanguage local is in scope) |
| libjf (respackopts) | RecipeManagerMixin | not done | 26.3 RecipeManager has no `prepare(ResourceManager, ProfilerFiller)`; recipe loading moved. Its new location was not traced. |
| screencapper | HighResGameRendererMixin, HideHandMixin | ported | screencapper-HighResGameRendererMixin, screencapper-HideHandMixin (render3dHud/renderItemInHand) |
| servercore | ServerChunkCacheMixin | ported | servercore-ServerChunkCacheMixin (tickChunks(ProfilerFiller), tickSpawningChunk without the long) |
| servercore | StructureCheckMixin | ported (rewritten) | servercore-StructureCheckMixin (tryLoadFromStorage without the long; BiomeSource.createResolver(climateSampler)) |
| servercore | ServerLevelMixin (activation range) | not done | 26.3 tickNonPassenger/tickPassenger no longer write `Entity.tickCount`, so the tickCount redirect needs a decision on where 26.3 counts ticks. A wrong guess would double-count. |
| servercore | ServerGamePacketListenerImplMixin | not done | Its handleMovePlayer/handleMoveVehicle hooks take 7â€“9 `@Local(name=...)` variables; the 26.3 local names were not mapped. |
| shaketweaks | FirstPersonHandsAndItemsRendererMixin | ported | shaketweaks-HandsRendererMixin (hand sway is PoseStack.rotateDegrees in 26.3) |
| tooltipscroll | GuiGraphicsExtractorMixin | ported | tooltipscroll-GuiGraphicsExtractorMixin |
| vmp | MixinBiomeAccess | ported | vmp-MixinBiomeAccess (BiomeResolver). Note: this overwrite replaces Webcraft's own cached BiomeManager.getBiome(BlockPos) with VMP's version. The result is the same, but the performance trade-off was not measured. |
| vmp | MixinEntityTrackerEntry | ported (rewritten) | vmp-MixinEntityTrackerEntry (UpdateInterval.nextInterval/test, the same substitution vanilla 26.3 made) |
| voicechat | GameRendererMixin | ported | voicechat-GameRendererMixin |
| walksylib | MouseHandlerMixin | ported (rewritten) | walksylib-MouseHandlerMixin (onDrop(long, List<String>), names â†’ Paths, invalid names counted as failed) |
| wwaypoints | RenderSetupAccessor | ported | wwaypoints-RenderSetupAccessor. Only the outputTarget getter is removed: the field is gone in 26.3 and no wWaypoints code calls the getter. |
| wwaypoints | SignTextPrivacyMixin | ported (rewritten) | wwaypoints-SignTextPrivacyMixin (getMessages returns List<Component>; getMessage(int, boolean) no longer exists) |
| zfastnoise | ChunkMixin, NoiseChunkGeneratorMixin, OreVeinSamplerMixin | not done: no 26.3 target | OreVeinifier is gone; createNoiseChunk takes NoiseSettings; fillBiomesFromNoise has no Climate.Sampler. 26.3 replaced this generator code (DensityFunctionCompiler, MaterialSystem). |
| zfastsurface | NoiseChunkGeneratorMixin | not done: no 26.3 target | buildSurface now takes (ChunkAccess, NoiseChunk, RandomState, BiomeManager, Set, MaterialRule); SurfaceSystem is replaced by MaterialSystem. |
| zmatcomp | SurfaceBuilderMixin | not done: no 26.3 target | `net.minecraft.world.level.levelgen.SurfaceSystem` does not exist in 26.3. |

Also fixed, outside the list: colorsaturation Mixin_ApplySaturation (colorsaturation-ApplySaturation) and polycrosshair DebugCrosshairMixin (polycrosshair-DebugCrosshairMixin).

## Redone after JJ's rule (no switch-offs, no forced values)

- entityculling/noxesium: the partial tick constant was replaced by the real `Minecraft.getDeltaTracker().getGameTimeDeltaPartialTick(true)`.
- WalksyLib: the dropped-file count was `0` and the list held Strings. It is now rewritten (Paths, real failed count).
- NBTac: the accessor bound to an unrelated field plus a null caller was replaced by a real 26.3 implementation of the suggestions.
- Respackopts vanilla tag: null fields were replaced by the real paths from `fullResources`.
- Quick Pack: the retarget was removed because it broke every frame, and it is marked "not done" above.
- Collective furnace and Polytone PackMixin, first left as "needs rewrite", are now rewritten.

## Left (for the conductor)

1. Not done above: lithium LivingEntityMixin/ServerChunkCacheMixin, modernfix NoiseChunkMixin, zfastnoise Ã—3, zfastsurface, zmatcomp (26.3 has no target); servercore ServerLevelMixin and ServerGamePacketListenerImplMixin; overflowanimations MixinHumanoidModel and DamageTintItems; libjf RecipeManagerMixin; quick-pack, which needs a Webcraft hook giving `ZipFile.entries()`.
2. Mods not on the in-scope list that are still partial in b13: betterscreens (2), debugify (4), entity_texture_features (3), mountopacity (2), skyboxify (1), smoothskies (1), ukulib (1), c2me (many worldgen mixins, the same 26.3 rewrite). These were not worked.
3. ModernFix `perf.resourcepacks.FilePackResourcesMixin` casts Webcraft's zip handle to `java.util.zip.ZipFile`. Polytone's restored pack configs now reach it (4 caught errors per full run). This needs either a ModernFix port or the same Webcraft zip hook as quick-pack.
4. The OverflowAnimations GameRendererAccessor ClassCastException exists without task B's ports. Its cause was not found.
5. Nothing was tested in a world: the checks are mixin application at startup and the title/mod-errors screen. Gameplay effects (hand sway, culling, tooltips, furnace event, structure checks) were not exercised.


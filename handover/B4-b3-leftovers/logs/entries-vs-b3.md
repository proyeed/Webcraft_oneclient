B4 entries: 143. B3 entries kept byte-identical: 94. B3 entries replaced: 2. New: 47. B3 entries missing: 0.

### New entries

- ModernFix: ModernFix's own early config, measure_time back to ModernFix's default (undoes v20's forced-off entry)
- OverflowAnimations: custom swing speed on 26.3 LivingEntity.getModifiedSwingDuration(SwingAnimation)
- OverflowAnimations: old water fog colour on 26.3 WaterFogEnvironment.getBaseColor (Vector3fc)
- OverflowAnimations: swing lock on 26.3 ArmedEntityRenderState.currentSwing (SwingDescription)
- OverflowAnimations: legacy fog darkness on 26.3 FogRenderer.computeFogColor (Vector3fc x/y/z)
- OverflowAnimations: old water overlay opacity on 26.3 LevelExtractor.extractPlayerState (WaterOverlay alpha)
- OverflowAnimations: legacy drop swing on 26.3 LivingEntity.drop(ItemStack, boolean, Prediction)
- OverflowAnimations: SwingUtil on 26.3 LivingEntity$SwingState (isSwinging, getSwingAnimation, getCurrentSwing, attack animation)
- OverflowAnimations: no sky below render distance 4 on 26.3 LevelRenderer.render argument 5 (shouldRenderSky)
- OverflowAnimations: void box and blue void after 26.3 SkyRenderer.render in the sky pass (skyColor is a Vector3fc)
- OverflowAnimations: hurt tint on armour, 26.3 armorTrim(texture, decal) and trimmedArmorGlint()
- OverflowAnimations: planar fog sky pipeline through 26.3 RenderSystem.getCompiledPipeline in renderSkyDisc/renderDarkDisc
- OverflowAnimations: 2D dropped/framed items on 26.3 submitItem(..., ItemQuads, FoilType)
- OverflowAnimations: dropped items face the camera after 26.3 PoseStack.rotate(Axis, float)
- OverflowAnimations: old third-person item positions on 26.3 ItemInHandLayer.submitArmWithItem (rotateDegrees)
- OverflowAnimations: equip/use swing logic on 26.3 startUseItem (swing(hand, SwingAnimation, boolean), LocalPlayer.itemUsed)
- OverflowAnimations: mining progress and fireball fix, plus the drop-key swing that 26.3 moved into MultiPlayerGameMode.dropItem
- Polytone: post shaders and shader uniforms on 26.3 LevelRenderer.render (view rotation matrix from CameraRenderState)
- Polytone: entity modifiers on 26.3 SubmitNodeStorage.submitModel (UvMapping)
- ETF: entity texture variants on the 26.3 RenderTypes entity factories (removed and merged names retargeted)
- OverflowAnimations: first-person item positions, consume/bow/block transforms on 26.3 FirstPersonHandsAndItemsRenderer (plus the arm-state hook from HeldItemArmLogic)
- OverflowAnimations: swing-duration invoker on 26.3 LivingEntity.getModifiedSwingDuration(SwingAnimation)
- OverflowAnimations: EntityUtil on 26.3 (swing hand from getCurrentSwing(), ClientLevel.addBreakingBlockEffects)
- OverflowAnimations: hurt tint on worn skulls, drawn like 26.3 SkullBlockRenderer.submitSkull (submitModel + crumbling overlay)
- OverflowAnimations: item transform overrides read the vanilla pack through 26.3 VanillaPackResources.asResourceManager() (26.2 asProvider())
- ETF: ETFUtils2 on 26.3 (submitModelPart takes a UvMapping, which TextureAtlasSprite is; armor glint pass uses 26.3 trimmedArmorGlint(), the texture-less armor glint)
- ETF: player skin features on 26.3 SubmitNodeCollector.submitModelPart(..., UvMapping)
- Debugify MC-118740: visual attack ticker reset in a LocalPlayer override of 26.3 LivingEntity.swing(hand, SwingAnimation, boolean)
- Debugify MC-165381: stop block breaking on drop, on 26.3 MultiPlayerGameMode.dropItem
- Debugify MC-231097: release the used item on drop, on 26.3 MultiPlayerGameMode.dropItem
- Debugify MC-127970: riptide pose only on the trident hand, on 26.3 FirstPersonHandsAndItemsRenderer (AvatarRenderState.isAutoSpinAttack)
- Debugify MC-298066: bed teleport at the TAIL of 26.3 setPosToBed(double sleepHeight, BlockPos)
- Better Screens: cursor restore through 26.3 InputConstants.releaseMouse (26.2 grabOrReleaseMouse with GLFW_CURSOR_NORMAL)
- ukulib: head button on Webcraft's pause screen (left of Back to Game; Webcraft's grid has no icon row)
- ETF: state-stack check per entity on Webcraft's LevelRenderer.submitEntities/submitBlockEntities (indexed List.get loop)
- Polytone: swamp grass colours on 26.3 Biome.BIOME_INFO_NOISE (Noise.get(x, z), ARGB result)
- ModernFix measure_time: listener names wrapped at 26.3 ProfiledReloadInstance.of, so the constructor and startTasks share one list (no reload hang)
- OverflowAnimations: pipeline copy builder on 26.3 RenderPipeline (getShaders(), List colour targets and vertex bindings)
- OverflowAnimations: legacy clouds on 26.3 (args of LevelRenderer.prepareTranslucents' CloudRenderer.prepare, vanilla render/renderOit skipped, LegacyCloudRenderer drawn after the main pass closes)
- OverflowAnimations renderer: createPass on 26.3 RenderPassDescriptor.Builder (26.2 mutable descriptor calls kept, built at createRenderPass)
- OverflowAnimations renderer: output texture overrides read from the mod side (26.3 RenderSystem has no global output override)
- OverflowAnimations renderer: sampler names from 26.3 BindGroupLayout uniforms (COMBINED_IMAGE_SAMPLER)
- OverflowAnimations legacy clouds: 26.3 has no clouds render target, so the mod draws into the main target (its own 26.2 fallback)
- Polytone block particle emitters: block predicate on 26.3 RuleTest.test(state, pos, random) with the emitting block's pos
- Polytone particle emitters: block predicate on 26.3 RuleTest.test(state, pos, random) with the particle's block pos (BlockPos.containing(x, y, z), as the mod's own block lookup)
- Polytone fog colours: 26.3 FogEnvironment.getBaseColor returns a Vector3fc, turned into the ARGB int the mod works with (ARGB.colorFromVector3f)
- Polytone: 50x particle limit on Webcraft's ParticleGroup (ArrayDeque capacity and add()'s 16384/12288/4096 limits)

### B3 entries replaced by a B4 port of the same class

- Polytone: ClientLevelMixin on 26.3 ClientLevel.addBreakingBlockEffects, sky flash on the addEnvironmentAttributeLayers Vector3f (B4 rewrite) (B3: Polytone: ClientLevelMixin retargeted to 26.3 ClientLevel.addBreakingBlockEffects)
- OverflowAnimations: first-person equip/re-equip tick logic on 26.3 FirstPersonHandsAndItems (B4: hosts the tick half of FirstPersonItemPositions; its renderPlayerHand hook moved there) (B3: OverflowAnimations: first-person arm state on 26.3 FirstPersonHandsAndItemsRenderer.renderPlayerHand)

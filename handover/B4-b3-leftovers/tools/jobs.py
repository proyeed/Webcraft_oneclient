"""Task B port jobs: one entry per 26.2 mixin class retargeted to Webcraft's 26.3 classes.
Spec language: see ports/PortMixin.java."""
CI = 'Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfo;'
CIR = 'Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfoReturnable;'
DT = 'Lnet/minecraft/client/DeltaTracker;'
GR = 'net/minecraft/client/renderer/GameRenderer'
CRS = 'Lnet/minecraft/client/renderer/state/level/CameraRenderState;'
PRS = 'Lnet/minecraft/client/renderer/state/level/PlayerRenderState;'
GTV = 'Lcom/mojang/renderpearl/api/textures/GpuTextureView;'
TT = 'Lnet/minecraft/client/gui/Font;Ljava/util/List;IILnet/minecraft/client/gui/screens/inventory/tooltip/ClientTooltipPositioner;Lnet/minecraft/resources/Identifier;'

def drop_render_args(*handlers):
    """26.2 GameRenderer.render(DeltaTracker,boolean) is 26.3 render() (extraction moved to extract(DeltaTracker,boolean))."""
    return '\n'.join(f'args {h} ({CI})V -,-,0' for h in handlers)

JOBS = [
    # ---- GameRenderer.render(DeltaTracker,Z) -> render() ----
    dict(id='voicechat-GameRendererMixin', jar='voicechat-fabric-*.jar', cls='de/maxhenkel/voicechat/mixin/GameRendererMixin.class',
         name='Simple Voice Chat: GameRendererMixin retargeted to 26.3 GameRenderer.render()',
         spec=drop_render_args('render')),
    dict(id='polytone-GameRendererMixin', jar='polytone-fabric-*.jar', cls='net/mehvahdjukaar/polytone/mixins/GameRendererMixin.class',
         name='Polytone: GameRendererMixin retargeted to 26.3 GameRenderer.render()',
         spec=drop_render_args('polytone$resetGuiLightmap')),
    dict(id='polyblur-ApplyPhosphorBlur', jar='polyblur-*.jar', cls='org/polyfrost/polyblur/mixin/client/Mixin_ApplyPhosphorBlur.class',
         name='PolyBlur: Mixin_ApplyPhosphorBlur retargeted to 26.3 GameRenderer.render()/renderLevel()',
         spec=drop_render_args('polyblur$tickFrameClock', 'polyblur$applyPhosphorBlur', 'polyblur$applyReprojectBlur', 'polyblur$stashResourcePool')
         + f'\nstr renderLevel({DT})V renderLevel()V'),
    dict(id='screencapper-HighResGameRendererMixin', jar='screencapper-*.jar', cls='dev/deftu/screencapper/mixin/highres/HighResGameRendererMixin.class',
         name='Screencapper: HighResGameRendererMixin retargeted to 26.3 GameRenderer.render()',
         spec=f'exact render({DT}Z)V render()V'),
    dict(id='screencapper-HideHandMixin', jar='screencapper-*.jar', cls='dev/deftu/screencapper/mixin/capture/HideHandMixin.class',
         name='Screencapper: HideHandMixin retargeted to 26.3 GameRenderer.render3dHud/renderItemInHand',
         spec=f'''exact renderLevel render3dHud
str renderItemInHand({CRS}FLorg/joml/Matrix4fc;)V renderItemInHand({CRS}{PRS}{GTV})V
args screencapper$hideHand (L{GR};{CRS}{PRS}{GTV})Z 0,1,-,-'''),
    dict(id='colorsaturation-ApplySaturation', jar='colorsaturation-*.jar', cls='org/polyfrost/colorsaturation/mixin/client/Mixin_ApplySaturation.class',
         name='Color Saturation: Mixin_ApplySaturation retargeted to 26.3 GameRenderer.render() (blitEntityOutline)',
         spec='str Lnet/minecraft/client/renderer/LevelRenderer;doEntityOutline()V Lnet/minecraft/client/renderer/LevelRenderer;blitEntityOutline()V\n'
              + drop_render_args('colorsaturation$applySaturation')),
    dict(id='polycrosshair-DebugCrosshairMixin', jar='polycrosshair-*.jar', cls='org/polyfrost/crosshair/mixin/DebugCrosshairMixin.class',
         name='PolyCrosshair: DebugCrosshairMixin retargeted to 26.3 GameRenderer.render3dHud',
         spec='exact renderLevel render3dHud'),
    dict(id='overflowanimations-ModifyViewBobbing', jar='overflowanimations-*.jar', cls='org/polyfrost/overflowanimations/mixins/v1/general/camera/view_bobbing/MixinGameRenderer_ModifyViewBobbing.class',
         name='OverflowAnimations: MixinGameRenderer_ModifyViewBobbing glint ModifyArg retargeted to 26.3 web263UpdateGlobals',
         spec=f'''exact render web263UpdateGlobals
str update(IIDJ{DT}ILnet/minecraft/world/phys/Vec3;Z)V update(IIDJFILnet/minecraft/world/phys/Vec3;Z)V'''),
    # ---- Minecraft.createUserApiService(YggdrasilAuthenticationService,GameConfig) -> (MinecraftServicesDiscoveryService,GameConfig) ----
    dict(id='nochatrestrictions-MixinMinecraft', jar='NoChatRestrictions-*.jar', cls='com/aizistral/nochatrestrictions/mixins/MixinMinecraft.class',
         name='NoChatRestrictions: MixinMinecraft createUserApiService descriptor updated to 26.3',
         spec=f'args onCreateUserApi (Lcom/mojang/authlib/services/MinecraftServicesDiscoveryService;Lnet/minecraft/client/main/GameConfig;{CIR})V 0,1,2'),
    dict(id='collective-MinecraftMixin', jar='collective-*.jar', cls='com/natamus/collective/fabric/mixin/MinecraftMixin.class',
         name='Collective: MinecraftMixin createUserApiService descriptor updated to 26.3',
         spec=f'args Minecraft_createUserApiService (Lcom/mojang/authlib/services/MinecraftServicesDiscoveryService;Lnet/minecraft/client/main/GameConfig;{CIR})V 0,1,2'),
    # ---- GuiGraphicsExtractor.tooltip gained a trailing boolean in 26.3 ----
    dict(id='tooltipscroll-GuiGraphicsExtractorMixin', jar='tooltip-scroll-*.jar', cls='com/provismet/tooltipscroll/mixin/GuiGraphicsExtractorMixin.class',
         name='Tooltip Scroll: GuiGraphicsExtractorMixin tooltip descriptor updated to 26.3 (extra boolean)',
         spec=f'''args applyTracker ({TT}Z{CI})V 0,1,2,3,4,5,7
args editXY ({TT}Z{CI}Lcom/llamalad7/mixinextras/sugar/ref/LocalIntRef;Lcom/llamalad7/mixinextras/sugar/ref/LocalIntRef;)V 0,1,2,3,4,5,7,8,9
args headMatrices ({TT}Z{CI})V 0,1,2,3,4,5,7
args tailMatrices ({TT}Z{CI})V 0,1,2,3,4,5,7'''),
    dict(id='architectury-MixinGuiGraphicsExtractor', jar='architectury-fabric-*.jar', cls='dev/architectury/mixin/fabric/client/MixinGuiGraphicsExtractor.class',
         name='Architectury: MixinGuiGraphicsExtractor tooltip descriptor updated to 26.3 (extra boolean)',
         spec=f'''args postRenderTooltipItem ({TT}Z{CI})V 0,1,2,3,4,5,7
args renderTooltip ({TT}Z{CI})V 0,1,2,3,4,5,7'''),
    # ---- MouseHandler ----
    dict(id='walksylib-MouseHandlerMixin', jar='WalksyLib-*.jar', cls='main/walksy/lib/core/mixin/events/MouseHandlerMixin.class',
         name='WalksyLib: MouseHandlerMixin onDrop descriptor updated to 26.3 (no failed-count argument)',
         spec=f'args onDropFile (JLjava/util/List;{CI})V 0,1,-,2'),
    dict(id='noxesium-MouseButtonClickMixin', jar='noxesium-fabric-*.jar', cls='com/noxcrew/noxesium/core/fabric/mixin/network/MouseButtonClickMixin.class',
         name='Noxesium: MouseButtonClickMixin releaseMouse target updated to 26.3 InputConstants.releaseMouse',
         spec='str grabOrReleaseMouse(Lcom/mojang/blaze3d/platform/Window;IDD)V releaseMouse(Lcom/mojang/blaze3d/platform/Window;DD)V'),
]

ENT = 'Lnet/minecraft/world/entity/Entity;'
AABB = 'Lnet/minecraft/world/phys/AABB;'
FPR = 'net/minecraft/client/renderer/FirstPersonHandsAndItemsRenderer'
JOBS += [
    # ---- 26.2 ItemInHandRenderer is 26.3 FirstPersonHandsAndItemsRenderer ----
    dict(id='overlaytweaks-HandsRendererMixin', jar='overlaytweaks-*.jar', cls='dev/microcontrollers/overlaytweaks/mixin/FirstPersonHandsAndItemsRendererMixin.class',
         name='Overlay Tweaks: hand renderer mixin retargeted to 26.3 FirstPersonHandsAndItemsRenderer',
         spec=f'''type net/minecraft/client/renderer/ItemInHandRenderer {FPR}
str Lnet/minecraft/client/player/AbstractClientPlayer;isInvisible()Z Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;isInvisible:Z
atvalue AvatarRenderState;isInvisible FIELD'''),
    dict(id='shaketweaks-HandsRendererMixin', jar='shaketweaks-*.jar', cls='dev/microcontrollers/shaketweaks/mixin/FirstPersonHandsAndItemsRendererMixin.class',
         name='Shake Tweaks: hand sway mixin retargeted to 26.3 FirstPersonHandsAndItemsRenderer (PoseStack.rotateDegrees)',
         spec=f'''type net/minecraft/client/renderer/ItemInHandRenderer {FPR}
str Lcom/mojang/blaze3d/vertex/PoseStack;mulPose(Lorg/joml/Quaternionfc;)V Lcom/mojang/blaze3d/vertex/PoseStack;rotateDegrees(Lcom/mojang/math/Axis;F)V
args removeHandSway (Lcom/mojang/blaze3d/vertex/PoseStack;Lcom/mojang/math/Axis;F)Z 0,-'''),
    # ---- PauseScreen disconnect button lambda ----
    dict(id='confirmdisconnect-PauseScreenMixin', jar='confirmdisconnect-*.jar', cls='dev/microcontrollers/confirmdisconnect/mixin/PauseScreenMixin.class',
         name='Confirm Disconnect: wraps Webcraft 26.3 disconnect lambda (lambda$createPauseMenu$10$port)',
         spec='''exact lambda$createPauseMenu$12 lambda$createPauseMenu$10$port
args onDisconnect (Lnet/minecraft/client/gui/components/Button;Lcom/llamalad7/mixinextras/injector/wrapoperation/Operation;)V 1
wraparg onDisconnect 1'''),
    # ---- ClientLevel.addBreakingBlockEffect(pos,dir) -> addBreakingBlockEffects(pos,dir,boolean) ----
    dict(id='overflowparticles-CancelDigging', jar='overflowparticles-*.jar', cls='org/polyfrost/overflowparticles/mixin/client/Mixin_CancelDiggingParticles.class',
         name='OverflowParticles: Mixin_CancelDiggingParticles retargeted to 26.3 ClientLevel.addBreakingBlockEffects',
         spec='exact addBreakingBlockEffect addBreakingBlockEffects'),
    dict(id='polytone-ClientLevelMixin', jar='polytone-fabric-*.jar', cls='net/mehvahdjukaar/polytone/mixins/ClientLevelMixin.class',
         compiled='net/mehvahdjukaar/polytone/mixins/ClientLevelMixin.class',
         name='Polytone: ClientLevelMixin on 26.3 ClientLevel.addBreakingBlockEffects, sky flash on the addEnvironmentAttributeLayers Vector3f (B4 rewrite)',
         spec=''),
    # ---- packs ----
    dict(id='quickpack-FileResourcesSupplierMixin', jar='quick-pack-*.jar', cls='me/drex/quickpack/mixin/FileResourcesSupplierMixin.class',
         name='Quick Pack: FileResourcesSupplierMixin retargeted to 26.3 openResources',
         spec='exact openFull openResources'),
    # ---- accessors whose 26.3 field changed ----
    dict(id='wwaypoints-RenderSetupAccessor', jar='wWaypoints*.jar', cls='com/wwaypoints/client/mixin/RenderSetupAccessor.class',
         name='wWaypoints: RenderSetupAccessor without the unused outputTarget getter (field gone in 26.3)',
         spec='drop wwaypoints$getOutputTarget'),
    dict(id='nbtac-DecoratedPotRendererFields', jar='NBTac-*.jar', cls='net/mt1006/nbtac/mixin/fields/DecoratedPotRendererFields.class',
         name='NBTac: DecoratedPotRendererFields bound to an existing 26.3 field (pot sprite map gone; caller gets null)',
         spec='rename getDECORATED_POT_SPRITES getTRANSFORMATIONS'),
    dict(id='nbtac-PotDecorationType', jar='NBTac-*.jar', cls='net/mt1006/nbtac/autocomplete/type/complex/PotDecorationType.class',
         name='NBTac: pot decoration suggestions without the 26.2 pot sprite map',
         spec='callnull net/mt1006/nbtac/mixin/fields/DecoratedPotRendererFields getDECORATED_POT_SPRITES ()Ljava/util/Map;'),
    dict(id='emf-SpriteCoordinateExpanderAccessor', jar='entity_model_features-*.jar', cls='traben/entity_model_features/mixin/mixins/accessor/SpriteCoordinateExpanderAccessor.class',
         name='EMF: SpriteCoordinateExpanderAccessor reads 26.3 mapping (UvMapping)',
         spec='''exact sprite mapping
callarg traben/entity_model_features/mixin/mixins/accessor/SpriteCoordinateExpanderAccessor emf$getSprite ()Lnet/minecraft/client/renderer/texture/TextureAtlasSprite; ()Lnet/minecraft/client/renderer/texture/UvMapping;'''),
    dict(id='emf-EMFModelPart', jar='entity_model_features-*.jar', cls='traben/entity_model_features/models/parts/EMFModelPart.class',
         name='EMF: EMFModelPart uses 26.3 SpriteCoordinateExpander(VertexConsumer, UvMapping)',
         spec='''callarg traben/entity_model_features/mixin/mixins/accessor/SpriteCoordinateExpanderAccessor emf$getSprite ()Lnet/minecraft/client/renderer/texture/TextureAtlasSprite; ()Lnet/minecraft/client/renderer/texture/UvMapping;
callarg net/minecraft/client/renderer/SpriteCoordinateExpander <init> (Lcom/mojang/blaze3d/vertex/VertexConsumer;Lnet/minecraft/client/renderer/texture/TextureAtlasSprite;)V (Lcom/mojang/blaze3d/vertex/VertexConsumer;Lnet/minecraft/client/renderer/texture/UvMapping;)V'''),
    dict(id='entityculling-EntityRendererMixin', jar='entityculling-*.jar', cls='dev/tr7zw/entityculling/mixin/EntityRendererMixin.class',
         name='EntityCulling: EntityRendererMixin uses 26.3 getBoundingBoxForCulling(Entity, float)',
         spec=f'callarg dev/tr7zw/entityculling/mixin/EntityRendererMixin getBoundingBoxForCulling ({ENT}){AABB} ({ENT}F){AABB} partialtick'),
    dict(id='noxesium-EntityRendererExt', jar='noxesium-fabric-*.jar', cls='com/noxcrew/noxesium/core/fabric/mixin/feature/config/EntityRendererExt.class',
         name='Noxesium: EntityRendererExt invoker for 26.3 getBoundingBoxForCulling(Entity, float)',
         spec=f'callarg com/noxcrew/noxesium/core/fabric/mixin/feature/config/EntityRendererExt invokeGetBoundingBoxForCulling ({ENT}){AABB} ({ENT}F){AABB}'),
    dict(id='noxesium-DebugEntityHitboxMixin', jar='noxesium-fabric-*.jar', cls='com/noxcrew/noxesium/core/fabric/mixin/feature/config/DebugEntityHitboxMixin.class',
         name='Noxesium: DebugEntityHitboxMixin passes a partial tick to the 26.3 culling box invoker',
         spec=f'callarg com/noxcrew/noxesium/core/fabric/mixin/feature/config/EntityRendererExt invokeGetBoundingBoxForCulling ({ENT}){AABB} ({ENT}F){AABB} partialtick'),
    dict(id='gnetum-RenderPipelineAccessor', jar='Gnetum-*.jar', cls='me/decce/gnetum/mixins/RenderPipelineAccessor.class',
         name='Gnetum: RenderPipelineAccessor sets the 26.3 List colorTargetStates',
         spec='callarg me/decce/gnetum/mixins/RenderPipelineAccessor setColorTargetStates ([Lcom/mojang/blaze3d/pipeline/ColorTargetState;)V (Ljava/util/List;)V'),
    dict(id='gnetum-GuiRenderStateMixin', jar='Gnetum-*.jar', cls='me/decce/gnetum/mixins/GuiRenderStateMixin.class',
         name='Gnetum: GuiRenderStateMixin passes a List to the 26.3 colorTargetStates accessor',
         spec='callarg me/decce/gnetum/mixins/RenderPipelineAccessor setColorTargetStates ([Lcom/mojang/blaze3d/pipeline/ColorTargetState;)V (Ljava/util/List;)V listof'),
]

OP = 'Lcom/llamalad7/mixinextras/injector/wrapoperation/Operation;'
JOBS += [
    dict(id='gnetum-GameRendererMixin', jar='Gnetum-*.jar', cls='me/decce/gnetum/mixins/GameRendererMixin.class',
         name='Gnetum: hand-caching WrapMethod retargeted to 26.3 renderItemInHand(CameraRenderState, PlayerRenderState, GpuTextureView)',
         spec=f'''args gnetum$wrapRenderItemInHand ({CRS}{PRS}{GTV}{OP})V 0,1,2,3
args lambda$gnetum$wrapRenderItemInHand$0 ({OP}{CRS}{PRS}{GTV})V 0,1,2,3
delcall java/lang/Float valueOf (F)Ljava/lang/Float;
indy lambda$gnetum$wrapRenderItemInHand$0 ({OP}{CRS}{PRS}{GTV})Ljava/lang/Runnable; ({OP}{CRS}{PRS}{GTV})V'''),
]

IS = 'Lnet/minecraft/world/item/ItemStack;'
JOBS += [
    dict(id='architectury-MixinFarmBlock', jar='architectury-fabric-*.jar', cls='dev/architectury/mixin/fabric/MixinFarmBlock.class',
         name='Architectury: MixinFarmBlock retargeted to 26.3 FarmlandBlock.turnToBaseBlock',
         spec='''str FarmlandBlock;turnToDirt( FarmlandBlock;turnToBaseBlock(
exact turnToDirt turnToBaseBlock'''),
    dict(id='architectury-MixinPlayer', jar='architectury-fabric-*.jar', cls='dev/architectury/mixin/fabric/MixinPlayer.class',
         name='Architectury: MixinPlayer without the drop hook (26.3 has no Player.drop(ItemStack,boolean); ServerPlayer covers drops)',
         spec='drop drop'),
    dict(id='architectury-MixinServerPlayer', jar='architectury-fabric-*.jar', cls='dev/architectury/mixin/fabric/MixinServerPlayer.class',
         name='Architectury: MixinServerPlayer drop hook retargeted to 26.3 drop(ItemStack, boolean, Prediction)',
         spec=f'''exact drop({IS}ZZ)Lnet/minecraft/world/entity/item/ItemEntity; drop({IS}ZLnet/minecraft/util/Prediction;)Lnet/minecraft/world/entity/item/ItemEntity;
args dropItem ({IS}ZLnet/minecraft/util/Prediction;{CIR})V 0,1,-,3'''),
    dict(id='collective-BlockMixin', jar='collective-*.jar', cls='com/natamus/collective/fabric/mixin/BlockMixin.class',
         name='Collective: BlockMixin playerDestroy descriptor updated to 26.3 (ServerLevel, ServerPlayer)',
         spec=f'args Block_playerDestroy (Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/server/level/ServerPlayer;Lnet/minecraft/core/BlockPos;Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/world/level/block/entity/BlockEntity;{IS}{CI})V 0,1,2,3,4,5,6'),
    dict(id='overflowanimations-HideBobber', jar='overflowanimations-*.jar', cls='org/polyfrost/overflowanimations/mixins/v1/general/server_features/MixinFishingHookRenderer_HideFirstPersonBobber.class',
         name='OverflowAnimations: hide-bobber hook retargeted to 26.3 FishingHookRenderer.shouldRender(..., float)',
         spec='exact shouldRender(Lnet/minecraft/world/entity/projectile/FishingHook;Lnet/minecraft/client/renderer/culling/Frustum;DDD)Z shouldRender(Lnet/minecraft/world/entity/projectile/FishingHook;Lnet/minecraft/client/renderer/culling/Frustum;DDDF)Z'),
    dict(id='overflowanimations-SpritesAccessor', jar='overflowanimations-*.jar', cls='org/polyfrost/overflowanimations/mixins/v1/entity/particles/smooth/SpritesAccessor.class',
         name='OverflowAnimations: SpritesAccessor without SoulParticle (class gone in 26.3)',
         spec='droptype net/minecraft/client/particle/SoulParticle'),
    dict(id='polytone-EnvironmentSystemMixin', jar='polytone-fabric-*.jar', cls='net/mehvahdjukaar/polytone/mixins/EnvironmentSystemMixin.class',
         name='Polytone: EnvironmentSystemMixin post layers after 26.3 EnvironmentAttributeSystem.addDynamicLayers',
         spec='exact addDefaultLayers addDynamicLayers'),
]

JOBS += [
    dict(id='gnetum-Framebuffers', jar='Gnetum-*.jar', cls='me/decce/gnetum/Framebuffers.class',
         name='Gnetum: Framebuffers use the 26.3 TextureTarget(name, w, h, colorFormat, depthFormat) constructor',
         spec='booltodepth com/mojang/blaze3d/pipeline/TextureTarget (Ljava/lang/String;IIZLcom/mojang/blaze3d/GpuFormat;)V (Ljava/lang/String;IILcom/mojang/blaze3d/GpuFormat;Lcom/mojang/blaze3d/GpuFormat;)V com/mojang/blaze3d/GpuFormat D32_FLOAT'),
]

PR = 'Lnet/minecraft/server/packs/PackResources;'
PMR = 'Lnet/minecraft/server/packs/PackMetadataResources;'
RPO = 'dev/jfronny/respackopts/mixin/'
JOBS += [
    dict(id='respackopts-CompositePackResourcesAccessor', jar='respackopts-*.jar', cls=RPO + 'CompositePackResourcesAccessor.class',
         name='Respackopts: CompositePackResourcesAccessor reads 26.3 OverlayedPackResources.primaryPackMetadataResources',
         spec=f'''rename getPrimaryPackResources getPrimaryPackMetadataResources
callarg {RPO}CompositePackResourcesAccessor getPrimaryPackMetadataResources (){PR} (){PMR}'''),
    dict(id='respackopts-PackRepositoryMixin', jar='respackopts-*.jar', cls=RPO + 'PackRepositoryMixin.class', chain=True,
         name='Respackopts: PackRepositoryMixin (v29 Pack.open port + 26.3 primary pack accessor)',
         spec=f'''insn {RPO}CompositePackResourcesAccessor getPrimaryPackResources (){PR} {RPO}CompositePackResourcesAccessor getPrimaryPackMetadataResources (){PR}
callarg {RPO}CompositePackResourcesAccessor getPrimaryPackMetadataResources (){PR} (){PMR} cast:net/minecraft/server/packs/PackResources'''),
    dict(id='respackopts-CompositePackResourcesMixin', jar='respackopts-*.jar', cls=RPO + 'cachetag/CompositePackResourcesMixin.class',
         name='Respackopts: cache tag mixin shadows 26.3 OverlayedPackResources.primaryPackMetadataResources',
         spec=f'''rename primaryPackResources primaryPackMetadataResources
fdesc primaryPackMetadataResources {PMR}'''),
    dict(id='respackopts-VanillaPackResourcesMixin', jar='respackopts-*.jar', cls=RPO + 'cachetag/VanillaPackResourcesMixin.class',
         name='Respackopts: vanilla cache tag without the 26.2 rootPaths/pathsForType fields (gone in Webcraft 26.3)',
         spec='''fieldnull rootPaths
fieldnull pathsForType'''),
    dict(id='respackopts-LanguageManagerMixin', jar='respackopts-*.jar', cls=RPO + 'LanguageManagerMixin.class',
         name='Respackopts: LanguageManagerMixin appends translations where 26.3 injects the new ClientLanguage',
         spec='atset rpo$appendTranslations INVOKE Lnet/minecraft/locale/Language;inject(Lnet/minecraft/locale/Language;)V'),
    dict(id='wwaypoints-SignTextPrivacyMixin', jar='wWaypoints*.jar', cls='com/wwaypoints/client/mixin/SignTextPrivacyMixin.class',
         compiled='com/wwaypoints/client/mixin/SignTextPrivacyMixin.class',
         name='wWaypoints: SignTextPrivacyMixin rewritten for 26.3 SignText.getMessages(boolean) List',
         spec=''),
]

PP = 'Lnet/minecraft/world/entity/PositionPath;'
JOBS += [
    dict(id='languagereload-AdvancementWidgetAccessor', jar='language-reload-*.jar', cls='jerozgen/languagereload/mixin/AdvancementWidgetAccessor.class',
         name='Language Reload: AdvancementWidgetAccessor without tab (26.3 widgets do not keep their tab)',
         spec='drop languagereload_getTab'),
    dict(id='languagereload-AdvancementTabMixin', jar='language-reload-*.jar', cls='jerozgen/languagereload/mixin/AdvancementTabMixin.class',
         compiled='jerozgen/languagereload/mixin/AdvancementTabMixin.class',
         name='Language Reload: AdvancementTabMixin rebuilds widgets with 26.3 AdvancementWidget.createWidget', spec=''),
    dict(id='overflowanimations-XpOrbPosition', jar='overflowanimations-*.jar', cls='org/polyfrost/overflowanimations/mixins/v1/entity/xp_orb/MixinEntity_XpOrbPosition.class',
         name='OverflowAnimations: XP orb snap retargeted to 26.3 Entity.moveOrInterpolateTo(PositionPath, float, float)',
         spec=f'''exact moveOrInterpolateTo(Ljava/util/Optional;Ljava/util/Optional;Ljava/util/Optional;)V moveOrInterpolateTo({PP}FF)V
args overflowanimations$snapLegacyXpOrb ({PP}FF{CI})V 0,-,-,3
callpopto java/util/Optional orElse (Ljava/lang/Object;)Ljava/lang/Object; net/minecraft/world/entity/PositionPath endPosition ()Lnet/minecraft/world/phys/Vec3; itf'''),
]

LV = 'Lnet/minecraft/world/level/Level;'
SL = 'Lnet/minecraft/server/level/ServerLevel;'
BSB = 'Lnet/minecraft/core/BlockPos;Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/world/level/block/entity/BrewingStandBlockEntity;'
SCC_INIT = 'Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/world/level/storage/LevelStorageSource$LevelStorageAccess;Lcom/mojang/datafixers/DataFixer;Lnet/minecraft/world/level/levelgen/structure/templatesystem/StructureTemplateManager;Ljava/util/concurrent/Executor;Lnet/minecraft/world/level/chunk/ChunkGenerator;IIZLnet/minecraft/world/level/entity/ChunkStatusUpdateListener;'
JOBS += [
    dict(id='lithium-BrewingStandBlockEntityMixin', jar='lithium-fabric-*.jar', cls='net/caffeinemc/mods/lithium/mixin/world/block_entity_ticking/sleeping/brewing_stand/BrewingStandBlockEntityMixin.class',
         name='Lithium: brewing stand sleeping retargeted to 26.3 serverTick(ServerLevel, ...)',
         spec=f'''exact serverTick({LV}{BSB})V serverTick({SL}{BSB})V
args checkSleep ({SL}{BSB}{CI})V 0,1,2,3,4
args wakeUpOnMarkDirty ({SL}{BSB}{CI})V 0,1,2,3,4'''),
    dict(id='lithium-EntitySectionMixin', jar='lithium-fabric-*.jar', cls='net/caffeinemc/mods/lithium/mixin/alloc/entity_iteration/EntitySectionMixin.class',
         name='Lithium: EntitySectionMixin retargeted to 26.3 getEntities(...)Continuation',
         spec='str Lnet/minecraft/util/AbortableIterationConsumer$Continuation; Lnet/minecraft/util/Continuation;'),
    dict(id='lithium-MobSpawnSettingsMixin', jar='lithium-fabric-*.jar', cls='net/caffeinemc/mods/lithium/mixin/collections/mob_spawning/MobSpawnSettingsMixin.class',
         name='Lithium: MobSpawnSettingsMixin retargeted to 26.3 spawnsByCategory and (Map, Map) constructor',
         spec=f'''rename spawners spawnsByCategory
exact <init>(FLjava/util/Map;Ljava/util/Map;)V <init>(Ljava/util/Map;Ljava/util/Map;)V
args reinit (Ljava/util/Map;Ljava/util/Map;{CI})V -,0,1,2'''),
    dict(id='modernfix-ChunkAccessMixin', jar='modernfix-*.jar', cls='org/embeddedt/modernfix/common/mixin/perf/ticking_chunk_alloc/ChunkAccessMixin.class',
         name='ModernFix: ChunkAccessMixin shadows 26.3 ChunkAccess.structureReferences',
         spec='rename structuresRefences structureReferences'),
    dict(id='modernfix-VanillaRegistriesMixin', jar='modernfix-*.jar', cls='org/embeddedt/modernfix/common/mixin/perf/compact_mojang_registries/VanillaRegistriesMixin.class',
         name='ModernFix: VanillaRegistriesMixin memoizes 26.3 VanillaRegistries.createWorldLookup',
         spec='exact createLookup createWorldLookup'),
    dict(id='servercore-ServerChunkCacheMixin', jar='servercore-fabric-*.jar', cls='me/wesley1808/servercore/mixin/optimizations/ticking/chunk/cache/ServerChunkCacheMixin.class',
         name='ServerCore: chunk tick cache retargeted to 26.3 ServerChunkCache.tickChunks(ProfilerFiller)',
         spec=f'''exact tickChunks(Lnet/minecraft/util/profiling/ProfilerFiller;J)V tickChunks(Lnet/minecraft/util/profiling/ProfilerFiller;)V
str tickSpawningChunk(Lnet/minecraft/world/level/chunk/LevelChunk;JLjava/util/List; tickSpawningChunk(Lnet/minecraft/world/level/chunk/LevelChunk;Ljava/util/List;
args servercore$ignoreUnloadedSpawnTicks (Lnet/minecraft/server/level/ServerChunkCache;Lnet/minecraft/world/level/chunk/LevelChunk;Ljava/util/List;Lnet/minecraft/world/level/NaturalSpawner$SpawnState;)Z 0,1,-,2,3
args servercore$onInit ({SCC_INIT}{CI})V 0,1,2,3,4,5,6,7,8,9,-,10'''),
]

# ---- JJ rule: real ports only. Replace earlier shortcut jobs. ----
_DROP = {'nbtac-DecoratedPotRendererFields', 'quickpack-FileResourcesSupplierMixin'}
_COMPILED = {
    'nbtac-PotDecorationType': ('net/mt1006/nbtac/autocomplete/type/complex/PotDecorationType.class',
        'NBTac: pot decoration suggestions from the 26.3 PROVIDES_POTTERY_PATTERN item component'),
    'respackopts-VanillaPackResourcesMixin': ('dev/jfronny/respackopts/mixin/cachetag/VanillaPackResourcesMixin.class',
        'Respackopts: vanilla cache tag from the 26.3 VanillaPackResources.fullResources paths'),
    'walksylib-MouseHandlerMixin': ('main/walksy/lib/core/mixin/events/MouseHandlerMixin.class',
        'WalksyLib: MouseHandlerMixin for 26.3 onDrop(long, List<String>) (paths converted, invalid ones counted as failed)'),
}
JOBS = [j for j in JOBS if j['id'] not in _DROP]
for j in JOBS:
    if j['id'] in _COMPILED:
        j['compiled'], j['name'] = _COMPILED[j['id']]

PS = 'Lcom/mojang/blaze3d/vertex/PoseStack;'
AX = 'Lcom/mojang/math/Axis;'
LBR = 'Lcom/llamalad7/mixinextras/sugar/ref/LocalBooleanRef;'
MP = 'Lnet/minecraft/client/model/geom/ModelPart;'
RT = 'Lnet/minecraft/client/renderer/rendertype/RenderType;'
TAS = 'Lnet/minecraft/client/renderer/texture/TextureAtlasSprite;'
UVM = 'Lnet/minecraft/client/renderer/texture/UvMapping;'
SNC = 'Lnet/minecraft/client/renderer/SubmitNodeCollector;'
JOBS += [
    dict(id='overlaytweaks-AvatarRendererMixin', jar='overlaytweaks-*.jar', cls='dev/microcontrollers/overlaytweaks/mixin/AvatarRendererMixin.class',
         name='Overlay Tweaks: transparent invisible arm retargeted to 26.3 submitModelPart(..., UvMapping)',
         spec=f'''str {SNC}submitModelPart({MP}{PS}{RT}II{TAS})V {SNC}submitModelPart({MP}{PS}{RT}II{UVM})V
args renderTransparentArm ({SNC}{MP}{PS}{RT}II{UVM}{OP})V 0,1,2,3,4,5,6,7
callpopto net/minecraft/client/renderer/SubmitNodeCollector submitModelPart ({MP}{PS}{RT}II{TAS}ILnet/minecraft/client/renderer/feature/ModelFeatureRenderer$CrumblingOverlay;)V net/minecraft/client/renderer/SubmitNodeCollector submitModelPart ({MP}{PS}{RT}II{UVM}I)V itf'''),
    dict(id='overlaytweaks-ScreenEffectRendererMixin', jar='overlaytweaks-*.jar', cls='dev/microcontrollers/overlaytweaks/mixin/ScreenEffectRendererMixin.class',
         name='Overlay Tweaks: suffocation overlay colour retargeted to 26.3 ScreenEffectRenderer.buildQuad',
         spec='atset changeSuffocationOverlayColor INVOKE Lnet/minecraft/client/renderer/ScreenEffectRenderer;buildQuad(Lcom/mojang/blaze3d/vertex/VertexConsumer;Lorg/joml/Matrix4f;FFFFFFFFFI)V'),
    dict(id='emf-Enderman-BlockOffset', jar='entity_model_features-*.jar', cls='traben/entity_model_features/mixin/mixins/rendering/attachments/Mixin_Enderman_BlockOffset.class',
         name='EMF: enderman carried-block offset retargeted to 26.3 PoseStack.rotateDegrees',
         spec=f'str {PS}mulPose(Lorg/joml/Quaternionfc;)V {PS}rotateDegrees({AX}F)V'),
    dict(id='emf-Fox-BlockOffset', jar='entity_model_features-*.jar', cls='traben/entity_model_features/mixin/mixins/rendering/attachments/Mixin_Fox_BlockOffset.class',
         name='EMF: fox held-item offset retargeted to 26.3 PoseStack.rotate/rotateDegrees',
         spec=f'''atset offsetBlock3 INVOKE {PS}rotate({AX}F)V 0
atset offsetBlock4 INVOKE {PS}rotateDegrees({AX}F)V 0
atset offsetBlock5 INVOKE {PS}rotateDegrees({AX}F)V 1
args offsetBlock3 ({PS}{AX}F{LBR})Z 0,1,3
args offsetBlock4 ({PS}{AX}F{LBR})Z 0,1,3
args offsetBlock5 ({PS}{AX}F{LBR})Z 0,1,3'''),
    dict(id='overflowanimations-CapeLayer-Position', jar='overflowanimations-*.jar', cls='org/polyfrost/overflowanimations/mixins/v1/entity/cape/movement/MixinCapeLayer_Position.class',
         name='OverflowAnimations: cape sneak position retargeted to 26.3 submitModel (no crumbling overlay argument)',
         spec='str IIILnet/minecraft/client/renderer/feature/ModelFeatureRenderer$CrumblingOverlay;)V III)V'),
    dict(id='vmp-MixinBiomeAccess', jar='vmp-*.jar', cls='com/ishland/vmp/mixins/general/biome_access/MixinBiomeAccess.class',
         name='VMP: biome access overwrite uses the 26.3 BiomeResolver noise biome source',
         spec='''fdesc noiseBiomeSource Lnet/minecraft/world/level/biome/BiomeResolver;
insn net/minecraft/world/level/biome/BiomeManager$NoiseBiomeSource getNoiseBiome (III)Lnet/minecraft/core/Holder; net/minecraft/world/level/biome/BiomeResolver getNoiseBiome (III)Lnet/minecraft/core/Holder;'''),
    dict(id='vmp-MixinEntityTrackerEntry', jar='vmp-*.jar', cls='com/ishland/vmp/mixins/playerwatching/optimize_nearby_entity_tracking_lookups/MixinEntityTrackerEntry.class',
         compiled='com/ishland/vmp/mixins/playerwatching/optimize_nearby_entity_tracking_lookups/MixinEntityTrackerEntry.class',
         name='VMP: entity tracker entry for the 26.3 UpdateInterval (nextInterval/test)', spec=''),
    dict(id='collective-AbstractFurnaceBlockEntityMixin', jar='collective-*.jar', cls='com/natamus/collective/fabric/mixin/AbstractFurnaceBlockEntityMixin.class',
         compiled='com/natamus/collective/fabric/mixin/AbstractFurnaceBlockEntityMixin.class',
         name='Collective: furnace burn-time event on 26.3 getBurnDuration(ServerLevel, ItemStack)', spec=''),
    dict(id='polytone-PackMixin', jar='polytone-fabric-*.jar', cls='net/mehvahdjukaar/polytone/mixins/PackMixin.class',
         compiled='net/mehvahdjukaar/polytone/mixins/PackMixin.class',
         name='Polytone: per-pack configs from the 26.3 openMetadata pack resources', spec=''),
]

CRUMB = 'Lnet/minecraft/client/renderer/feature/ModelFeatureRenderer$CrumblingOverlay;'
OSNC = 'Lnet/minecraft/client/renderer/OrderedSubmitNodeCollector;'
JOBS += [
    dict(id='emf-PlayerEntityRenderer', jar='entity_model_features-*.jar', cls='traben/entity_model_features/mixin/mixins/rendering/MixinPlayerEntityRenderer.class',
         name='EMF: first-person hand animation hook retargeted to 26.3 submitModelPart(..., UvMapping)',
         spec=f'str {SNC}submitModelPart({MP}{PS}{RT}II{TAS})V {SNC}submitModelPart({MP}{PS}{RT}II{UVM})V'),
    dict(id='emf-SulfurCube-BlockOffset', jar='entity_model_features-*.jar', cls='traben/entity_model_features/mixin/mixins/rendering/attachments/MixinSulfurCubeInnerLayer_BlockOffset.class',
         name='EMF: sulfur cube block offset retargeted to 26.3 PoseStack.rotateDegrees',
         spec=f'str {PS}mulPose(Lorg/joml/Quaternionfc;)V {PS}rotateDegrees({AX}F)V'),
    dict(id='emf-DragonRenderer', jar='entity_model_features-*.jar', cls='traben/entity_model_features/mixin/mixins/rendering/MixinDragonRenderer.class',
         name='EMF: dragon multipart render count retargeted to 26.3 submitModel (no crumbling overlay argument)',
         spec=f'str III{CRUMB})V III)V'),
    dict(id='overflowanimations-ArmorGlint', jar='overflowanimations-*.jar', cls='org/polyfrost/overflowanimations/mixins/v1/entity/glint/MixinEquipmentLayerRenderer_ArmorGlint.class',
         name='OverflowAnimations: armor glint retargeted to 26.3 submitModel(..., UvMapping, int)',
         spec=f'''str III{TAS}I{CRUMB})V III{UVM}I)V
args overflowanimations$submitGlint ({OSNC}Lnet/minecraft/client/model/Model;Ljava/lang/Object;{PS}{RT}III{UVM}I{OP})V 0,1,2,3,4,5,6,7,8,9,-,10
droplastarrayarg overflowanimations$submitGlint 11'''),
]

JOBS += [
    dict(id='servercore-StructureCheckMixin', jar='servercore-fabric-*.jar', cls='me/wesley1808/servercore/mixin/optimizations/sync_loads/StructureCheckMixin.class',
         name='ServerCore: structure biome pre-check retargeted to 26.3 StructureCheck.tryLoadFromStorage(ChunkPos, Structure, boolean)',
         spec='str Lnet/minecraft/world/level/levelgen/structure/Structure;ZJ)Lnet/minecraft/world/level/levelgen/structure/StructureCheckResult; Lnet/minecraft/world/level/levelgen/structure/Structure;Z)Lnet/minecraft/world/level/levelgen/structure/StructureCheckResult;'),
]

_COMPILED2 = {'servercore-StructureCheckMixin': 'me/wesley1808/servercore/mixin/optimizations/sync_loads/StructureCheckMixin.class'}
for j in JOBS:
    if j['id'] in _COMPILED2:
        j['compiled'] = _COMPILED2[j['id']]; j['name'] = 'ServerCore: structure biome pre-check for 26.3 (tryLoadFromStorage without the long; BiomeSource.createResolver)'


# ===================== Task B2 jobs =====================
ENTITY = 'net/minecraft/world/entity/Entity'
JOBS += [
    dict(id='servercore-ServerLevelMixin', jar='servercore-fabric-*.jar', cls='me/wesley1808/servercore/mixin/features/activation_range/ServerLevelMixin.class',
         name='ServerCore: activation-range tick counter on 26.3 Entity.commonTick (tickCount++ moved there from tickNonPassenger/tickPassenger)',
         spec=f'''atset servercore$redirectTickCount INVOKE L{ENTITY};commonTick()V
args servercore$redirectTickCount (L{ENTITY};)V 0,-
prepend servercore$redirectTickCount decfield 1 {ENTITY} tickCount
prepend servercore$redirectTickCount call 1 {ENTITY} commonTick ()V'''),
    dict(id='overflowanimations-HumanoidModel', jar='overflowanimations-*.jar', cls='org/polyfrost/overflowanimations/mixins/v1/entity/MixinHumanoidModel.class',
         name='OverflowAnimations: bow arm movement at the 26.3 swim check (float 0 ordinal 1 in 26.2 is ordinal 0 in 26.3)',
         spec='atordinal overflowanimations$bowArmMovement 0'),
    dict(id='overflowanimations-DamageTintItems', jar='overflowanimations-*.jar', cls='org/polyfrost/overflowanimations/mixins/v1/entity/items/MixinItemInHandRenderer_DamageTintItems.class',
         compiled='org/polyfrost/overflowanimations/mixins/v1/entity/items/MixinItemInHandRenderer_DamageTintItems.class',
         name='OverflowAnimations: held-item damage tint on 26.3 FirstPersonHandsAndItemsRenderer.submitArmWithItem (hasRedOverlay)', spec=''),
]

JOBS += [
    dict(id='servercore-ServerGamePacketListenerImplMixin', jar='servercore-fabric-*.jar', cls='me/wesley1808/servercore/mixin/features/misc/ServerGamePacketListenerImplMixin.class',
         name='ServerCore: unloaded-chunk move check on 26.3 handlePlayerPositionChange (handleMovePlayer delegates to it)',
         spec=f'''str handleMovePlayer handlePlayerPositionChange
args servercore$handleMovePlayer (DDDFFZZ{CI}Lnet/minecraft/server/level/ServerLevel;FFDDDDDD)V -,7,8,9,10,11,12,13,14,15,16'''),
]

JOBS += [
    dict(id='libjf-RecipeManagerMixin', jar='libjf-*.jar', cls='dev/jfronny/libjf/data/manipulation/impl/mixin/RecipeManagerMixin.class',
         compiled='dev/jfronny/libjf/data/manipulation/impl/mixin/RecipeManagerMixin.class',
         name='LibJF: recipe blocking on the 26.3 RecipeMap.create registry loop', spec=''),
]

JOBS += [
    dict(id='lithium-fast_hand_swing-LivingEntityMixin', jar='lithium-fabric-*.jar', cls='net/caffeinemc/mods/lithium/mixin/entity/fast_hand_swing/LivingEntityMixin.class',
         compiled='net/caffeinemc/mods/lithium/mixin/entity/fast_hand_swing/LivingEntityMixin.class',
         name='Lithium: fast_hand_swing idle skip on 26.3 LivingEntity$SwingState.tick()',
         spec='', post='fdesc currentSwing Lnet/minecraft/world/entity/LivingEntity$SwingDescription;'),
    dict(id='lithium-spawning-ServerChunkCacheMixin', jar='lithium-fabric-*.jar', cls='net/caffeinemc/mods/lithium/mixin/minimal_nonvanilla/spawning/ServerChunkCacheMixin.class',
         name='Lithium: chunk-aware spawn entity count on 26.3 NaturalSpawner.createState (getAllEntities moved there from tickChunks)',
         spec='''type net/minecraft/server/level/ServerChunkCache net/minecraft/world/level/NaturalSpawner
exact tickChunks(Lnet/minecraft/util/profiling/ProfilerFiller;J)V createState
makestatic iterateEntitiesChunkAware'''),
]

IC = 'Lcom/mojang/blaze3d/platform/InputConstants;'
WIN = 'Lcom/mojang/blaze3d/platform/Window;'
RP = 'Lcom/mojang/renderpearl/api/commands/RenderPass;'
SKY = 'Lnet/minecraft/client/renderer/SkyRenderer;'
JOBS += [
    dict(id='betterscreens-MouseHandlerMixin', jar='betterscreens-*.jar', cls='dev/microcontrollers/betterscreens/mixin/MouseHandlerMixin.class',
         name='Better Screens: cursor lock/unlock hooks on 26.3 InputConstants.grabMouse/releaseMouse(Window, double, double)',
         spec=f'''hstr onLockCursorAfter {IC}grabOrReleaseMouse({WIN}IDD)V {IC}grabMouse({WIN}DD)V
hstr onLockCursorAfter ,\\s?,\\s?,\\s?) ,\\s?,\\s?)
hstr onUnlockCursor {IC}grabOrReleaseMouse({WIN}IDD)V {IC}releaseMouse({WIN}DD)V
hstr onUnlockCursor ,\\s?,\\s?,\\s?) ,\\s?,\\s?)'''),
    dict(id='debugify-MC116379-FishingHookRendererMixin', jar='debugify-*.jar', cls='dev/isxander/debugify/client/mixins/basic/mc116379/FishingHookRendererMixin.class',
         name='Debugify MC-116379: fishing line hand swing on 26.3 Player.getSwingAnimation',
         spec='str Lnet/minecraft/world/entity/player/Player;getAttackAnim(F)F Lnet/minecraft/world/entity/player/Player;getSwingAnimation(F)F'),
    dict(id='debugify-MC46737-GameRendererMixin', jar='debugify-*.jar', cls='dev/isxander/debugify/client/mixins/basic/mc46737/GameRendererMixin.class',
         name='Debugify MC-46737: spectator post effect check on 26.3 GameRenderer.setSpectatedEntityPostEffect',
         spec='str GameRenderer;setPostEffect(Lnet/minecraft/resources/Identifier;)V GameRenderer;setSpectatedEntityPostEffect(Lnet/minecraft/resources/Identifier;)V'),
    dict(id='debugify-MC217716-GameRendererMixin', jar='debugify-*.jar', cls='dev/isxander/debugify/client/mixins/basic/mc217716/GameRendererMixin.class',
         name='Debugify MC-217716: spectator nausea fix on 26.3 LevelExtractor.extractPlayerState (nausea factor moved there)',
         spec='''type net/minecraft/client/renderer/GameRenderer net/minecraft/client/renderer/extract/LevelExtractor
exact renderLevel extractPlayerState'''),
    dict(id='mountopacity-EquipmentLayerRendererMixin', jar='mountopacity-*.jar', cls='dev/microcontrollers/mountopacity/mixin/EquipmentLayerRendererMixin.class',
         name='Mount Opacity: armor layer opacity on 26.3 submitModel(..., UvMapping, int)',
         spec='str IIILnet/minecraft/client/renderer/texture/TextureAtlasSprite;ILnet/minecraft/client/renderer/feature/ModelFeatureRenderer$CrumblingOverlay;)V IIILnet/minecraft/client/renderer/texture/UvMapping;I)V'),
    dict(id='mountopacity-LivingEntityRendererMixin', jar='mountopacity-*.jar', cls='dev/microcontrollers/mountopacity/mixin/LivingEntityRendererMixin.class',
         name='Mount Opacity: ridden entity opacity on 26.3 submitModel(..., UvMapping, int)',
         spec='str IIILnet/minecraft/client/renderer/texture/TextureAtlasSprite;ILnet/minecraft/client/renderer/feature/ModelFeatureRenderer$CrumblingOverlay;)V IIILnet/minecraft/client/renderer/texture/UvMapping;I)V'),
    dict(id='skyboxify-CelestialEvents', jar='skyboxify-*.jar', cls='btw/lowercase/skyboxify/mixins/MixinSkyRenderer_CelestialEvents.class',
         name='Skyboxify: sun/moon/stars toggles on 26.3 SkyRenderer.render*(RenderPass, ...)',
         spec=f'''str renderSun(FLcom/mojang/blaze3d/vertex/PoseStack;)V renderSun({RP}FLcom/mojang/blaze3d/vertex/PoseStack;)V
str renderMoon(Lnet/minecraft/world/level/MoonPhase;FLcom/mojang/blaze3d/vertex/PoseStack;)V renderMoon({RP}Lnet/minecraft/world/level/MoonPhase;FLcom/mojang/blaze3d/vertex/PoseStack;)V
str renderStars(FLcom/mojang/blaze3d/vertex/PoseStack;)V renderStars({RP}FLcom/mojang/blaze3d/vertex/PoseStack;)V
args skyboxify$toggleSun ({SKY}{RP}FLcom/mojang/blaze3d/vertex/PoseStack;)Z 0,2,3
args skyboxify$toggleMoon ({SKY}{RP}Lnet/minecraft/world/level/MoonPhase;FLcom/mojang/blaze3d/vertex/PoseStack;)Z 0,2,3,4
args skyboxify$toggleStars ({SKY}{RP}FLcom/mojang/blaze3d/vertex/PoseStack;)Z 0,2,3'''),
]

# ---- Task B3 (it_68243f37) ----
CRUMB = 'IIILnet/minecraft/client/renderer/feature/ModelFeatureRenderer$CrumblingOverlay;)V'
OAI = 'org/polyfrost/overflowanimations/mixins/v1/entity/items/'
JOBS += [
    dict(id='debugify-MC8187-TreeFeatureMixin', jar='debugify-*.jar', cls='dev/isxander/debugify/mixins/gameplay/mc8187/TreeFeatureMixin.class',
         compiled='dev/isxander/debugify/mixins/gameplay/mc8187/TreeFeatureMixin.class',
         name='Debugify MC-8187: 2x2 tree offset fix on 26.3 getMaxFreeTreeHeight (minimumSize is a TreeFeature field, no config argument)', spec=''),
    dict(id='smoothskies-AtmosphericFogEnvironmentMixin', jar='smoothskies-*.jar', cls='dev/microcontrollers/smoothskies/mixin/AtmosphericFogEnvironmentMixin.class',
         compiled='dev/microcontrollers/smoothskies/mixin/AtmosphericFogEnvironmentMixin.class',
         name='Smooth Skies: clear-sky fog colour and no weather darken on 26.3 getBaseColor (Vector3fc colours)', spec=''),
    dict(id='ukulib-MixinTitleScreen', jar='ukulib-*.jar', cls='net/uku3lig/ukulib/mixin/MixinTitleScreen.class',
         compiled='net/uku3lig/ukulib/mixin/MixinTitleScreen.class',
         name="ukulib: head button on Webcraft's title screen (left of Options; Webcraft's layout has no icon row)", spec=''),
    dict(id='overflowanimations-AvatarRenderer-HeldItemArmLogic', jar='overflowanimations-*.jar', cls=OAI + 'MixinAvatarRenderer_HeldItemArmLogic.class',
         compiled=OAI + 'MixinAvatarRenderer_HeldItemArmLogic.class',
         name='OverflowAnimations: held-item arm pose and arm damage tint on 26.3 AvatarRenderer.renderHand (submitModelPart takes UvMapping)', spec=''),
    dict(id='overflowanimations-ItemInHandRenderer-HeldItemArmLogic', jar='overflowanimations-*.jar', cls=OAI + 'MixinItemInHandRenderer_HeldItemArmLogic.class',
         compiled=OAI + 'MixinItemInHandRenderer_HeldItemArmLogic.class',
         name='OverflowAnimations: first-person equip/re-equip tick logic on 26.3 FirstPersonHandsAndItems (B4: hosts the tick half of FirstPersonItemPositions; its renderPlayerHand hook moved there)', spec=''),
    dict(id='overflowanimations-LivingEntity-SwingLock', jar='overflowanimations-*.jar', cls=OAI + 'MixinLivingEntity_SwingLock.class',
         compiled=OAI + 'MixinLivingEntity_SwingLock.class',
         name='OverflowAnimations: swing animation lock on 26.3 LivingEntity.swing(hand, SwingAnimation, boolean)', spec=''),
    dict(id='betterscreens-PauseScreenMixin', jar='betterscreens-*.jar', cls='dev/microcontrollers/betterscreens/mixin/PauseScreenMixin.class',
         name='Better Screens: server list button on 26.3 PauseScreen (MULTIPLAYER_OPTIONS is WORLD_OPTIONS in 26.3)',
         spec='str PauseScreen;MULTIPLAYER_OPTIONS: PauseScreen;WORLD_OPTIONS:'),
    dict(id='etf-MixinEnderDragonEntityRenderer', jar='entity_texture_features-*.jar', cls='traben/entity_texture_features/mixin/mixins/entity/renderer/MixinEnderDragonEntityRenderer.class',
         name='ETF: dragon eyes render type on 26.3 submitModel(..., RenderType, III) (no crumbling overlay argument)',
         spec=f'str {CRUMB} III)V'),
    dict(id='etf-MixinShoulderParrotFeatureRenderer', jar='entity_texture_features-*.jar', cls='traben/entity_texture_features/mixin/mixins/entity/renderer/feature/MixinShoulderParrotFeatureRenderer.class',
         name='ETF: shoulder parrot variant on 26.3 submitModel(..., Identifier, III) (no crumbling overlay argument)',
         spec=f'str {CRUMB} III)V'),
    dict(id='etf-Mixin_GuiEntityRenderer', jar='entity_texture_features-*.jar', cls='traben/entity_texture_features/mixin/mixins/submit/Mixin_GuiEntityRenderer.class',
         name='ETF: GUI entity state on 26.3 PictureInPictureRenderer.prepare, at FeatureRenderDispatcher.prepareFrame (first half of 26.2 renderAllFeatures)',
         spec='str renderAllFeatures(Lnet/minecraft/client/renderer/SubmitNodeStorage;)V prepareFrame(Lnet/minecraft/client/renderer/SubmitNodeStorage;)Lnet/minecraft/client/renderer/feature/FeatureRenderDispatcher$PreparedFrame;'),
]
JOBS += [
    dict(id='overflowanimations-ItemInHandRenderer-SwingLock', jar='overflowanimations-*.jar', cls=OAI + 'MixinItemInHandRenderer_SwingLock.class',
         compiled=OAI + 'MixinItemInHandRenderer_SwingLock.class',
         name='OverflowAnimations: first-person swing animation lock on 26.3 FirstPersonHandsAndItemsRenderer.submitArmWithItem (SwingDescription.animation)', spec=''),
    dict(id='debugify-MC122477-MinecraftMixin', jar='debugify-*.jar', cls='dev/isxander/debugify/client/mixins/basic/mc122477/MinecraftMixin.class',
         name="Debugify MC-122477: keyboard poll counter on Webcraft's per-frame event poll (Minecraft.runFrame -> RenderSystem.pollEvents(SDLEventHandler))",
         spec='''exact run runFrame
str Lcom/mojang/blaze3d/systems/RenderSystem;pollEvents()V Lcom/mojang/blaze3d/systems/RenderSystem;pollEvents(Lcom/mojang/blaze3d/platform/SDLEventHandler;)V'''),
]
JOBS += [
    dict(id='asynclogger-LoggerConfigurator', jar='asynclogger-*.jar', cls='me/decce/asynclogger/core/LoggerConfigurator.class',
         compiled='me/decce/asynclogger/core/LoggerConfigurator.class',
         name="Async Logger: async log queue on Webcraft's logger, written once per frame on the game loop (replaces v29's idle port)", spec=''),
]
JOBS += [
    dict(id='polytone-RenderPassMixin', jar='polytone-fabric-*.jar', cls='net/mehvahdjukaar/polytone/mixins/RenderPassMixin.class',
         compiled='net/mehvahdjukaar/polytone/mixins/RenderPassMixin.class',
         name="Polytone: extra uniforms, samplers and shader effects after setPipeline on 26.3 FrontendRenderPass (Webcraft's WebGPU render pass)", spec=''),
]
JOBS += [
    dict(id='modernfix-ModernFixEarlyConfig-measure_time', jar='modernfix-*.jar', cls='org/embeddedt/modernfix/core/config/ModernFixEarlyConfig.class',
         identity=True,
         name="ModernFix: ModernFix's own early config, measure_time back to ModernFix's default (undoes v20's forced-off entry)", spec=''),
]
JOBS += [
    dict(id='cwb-WindowMixin', jar='cwb-*.jar', cls='dev/kirant/cwb/mixin/WindowMixin.class',
         compiled='dev/kirant/cwb/mixin/WindowMixin.class',
         name="Cubes Without Borders: fullscreen modes on 26.3 Window (SDL), which Webcraft maps to the browser Fullscreen API", spec=''),
    dict(id='quick-pack-FileResourcesSupplierMixin', jar='quick-pack-*.jar', cls='me/drex/quickpack/mixin/FileResourcesSupplierMixin.class',
         name='Quick Pack: file trees on 26.3 FileResourcesSupplier.openResources (26.2 openFull)',
         spec='exact openFull openResources'),
]
# ---- B3 diagnostics only (DEBUG_JOBS=1): never delivered
import os as _os
if _os.environ.get('DEBUG_JOBS'):
    for _c in _os.environ['DEBUG_JOBS'].split(','):
        JOBS.append(dict(id='debug-mt-' + _c.rsplit('/', 1)[-1], jar=_os.environ.get('DEBUG_JAR','modernfix-*.jar'), cls=_c + '.class', name='DEBUG ONLY ' + _c, spec=_os.environ.get('DEBUG_SPEC','disable')))

# ---- Task B4 (it_c5280432) ----
OAV = 'org/polyfrost/overflowanimations/mixins/v1/'
def _c(jid, path, name, jar='overflowanimations-*.jar'):
    return dict(id=jid, jar=jar, cls=path + '.class', compiled=path + '.class', name=name, spec='')
JOBS += [
    _c('overflowanimations-LivingEntity-ItemSwing', OAV + 'entity/items/MixinLivingEntity_ItemSwing', 'OverflowAnimations: custom swing speed on 26.3 LivingEntity.getModifiedSwingDuration(SwingAnimation)'),
    _c('overflowanimations-WaterFogEnvironment-OldWaterColor', OAV + 'rendering/fog/MixinWaterFogEnvironment_OldWaterColor', 'OverflowAnimations: old water fog colour on 26.3 WaterFogEnvironment.getBaseColor (Vector3fc)'),
    _c('overflowanimations-ArmedEntityRenderState-SwingLock', OAV + 'entity/items/MixinArmedEntityRenderState_SwingLock', 'OverflowAnimations: swing lock on 26.3 ArmedEntityRenderState.currentSwing (SwingDescription)'),
    _c('overflowanimations-FogRenderer-Darkness', OAV + 'rendering/fog/MixinFogRenderer_Darkness', 'OverflowAnimations: legacy fog darkness on 26.3 FogRenderer.computeFogColor (Vector3fc x/y/z)'),
    _c('overflowanimations-ScreenEffectRenderer-TextureOverlays', OAV + 'rendering/MixinScreenEffectRenderer_TextureOverlays', 'OverflowAnimations: old water overlay opacity on 26.3 LevelExtractor.extractPlayerState (WaterOverlay alpha)'),
    _c('overflowanimations-drop_swing-LivingEntity', OAV + 'entity/items/drop_swing/MixinLivingEntity', 'OverflowAnimations: legacy drop swing on 26.3 LivingEntity.drop(ItemStack, boolean, Prediction)'),
    _c('overflowanimations-SwingUtilKt', 'org/polyfrost/overflowanimations/util/SwingUtilKt', 'OverflowAnimations: SwingUtil on 26.3 LivingEntity$SwingState (isSwinging, getSwingAnimation, getCurrentSwing, attack animation)'),
]

JOBS += [
    _c('overflowanimations-OldSkyRenderingCheck', OAV + 'rendering/sky/MixinLevelRenderer_OldSkyRenderingCheck', 'OverflowAnimations: no sky below render distance 4 on 26.3 LevelRenderer.render argument 5 (shouldRenderSky)'),
    _c('overflowanimations-LevelRenderer-SkyAdditions', OAV + 'rendering/sky/MixinLevelRenderer_SkyAdditions', 'OverflowAnimations: void box and blue void after 26.3 SkyRenderer.render in the sky pass (skyColor is a Vector3fc)'),
    _c('overflowanimations-EquipmentLayerRenderer-DamageTintArmor', OAV + 'entity/armor_hurt/MixinEquipmentLayerRenderer_DamageTintArmor', 'OverflowAnimations: hurt tint on armour, 26.3 armorTrim(texture, decal) and trimmedArmorGlint()'),
    _c('overflowanimations-SkyRenderer-PlanarFogSky', OAV + 'rendering/fog/MixinSkyRenderer_PlanarFogSky', 'OverflowAnimations: planar fog sky pipeline through 26.3 RenderSystem.getCompiledPipeline in renderSkyDisc/renderDarkDisc'),
]
JOBS += [
    _c('overflowanimations-ItemStackRenderLayerState', OAV + 'rendering/items/flat/MixinItemStackRenderLayerState', 'OverflowAnimations: 2D dropped/framed items on 26.3 submitItem(..., ItemQuads, FoilType)'),
    _c('overflowanimations-ItemEntityRenderer', OAV + 'rendering/items/flat/MixinItemEntityRenderer', 'OverflowAnimations: dropped items face the camera after 26.3 PoseStack.rotate(Axis, float)'),
    _c('overflowanimations-ItemInHandLayer-ThirdPersonItemPositions', OAV + 'rendering/items/MixinItemInHandLayer_ThirdPersonItemPositions', 'OverflowAnimations: old third-person item positions on 26.3 ItemInHandLayer.submitArmWithItem (rotateDegrees)'),
]
JOBS += [
    _c('overflowanimations-Minecraft-EquipUseLogic', OAV + 'rendering/items/usage/MixinMinecraft_EquipUseLogic', 'OverflowAnimations: equip/use swing logic on 26.3 startUseItem (swing(hand, SwingAnimation, boolean), LocalPlayer.itemUsed)'),
    _c('overflowanimations-MultiPlayerGameMode', OAV + 'general/network/MixinMultiPlayerGameMode', "OverflowAnimations: mining progress and fireball fix, plus the drop-key swing that 26.3 moved into MultiPlayerGameMode.dropItem"),
]
PTM = 'net/mehvahdjukaar/polytone/mixins/'
JOBS += [
    _c('polytone-LevelRendererMixin', PTM + 'LevelRendererMixin', 'Polytone: post shaders and shader uniforms on 26.3 LevelRenderer.render (view rotation matrix from CameraRenderState)', jar='polytone-fabric-*.jar'),
    _c('polytone-SubmitNodeStorageMixin', PTM + 'SubmitNodeStorageMixin', 'Polytone: entity modifiers on 26.3 SubmitNodeStorage.submitModel (UvMapping)', jar='polytone-fabric-*.jar'),
]
JOBS += [
    _c('entity_texture_features-MixinRenderLayer', 'traben/entity_texture_features/mixin/mixins/MixinRenderLayer', 'ETF: entity texture variants on the 26.3 RenderTypes entity factories (removed and merged names retargeted)', jar='entity_texture_features-*.jar'),
]
JOBS += [
    _c('overflowanimations-ItemInHandRenderer-FirstPersonItemPositions', OAV + 'rendering/items/MixinItemInHandRenderer_FirstPersonItemPositions', 'OverflowAnimations: first-person item positions, consume/bow/block transforms on 26.3 FirstPersonHandsAndItemsRenderer (plus the arm-state hook from HeldItemArmLogic)'),
]
JOBS += [
    _c('overflowanimations-LivingEntityAccessor', 'org/polyfrost/overflowanimations/mixins/accessor/LivingEntityAccessor', 'OverflowAnimations: swing-duration invoker on 26.3 LivingEntity.getModifiedSwingDuration(SwingAnimation)'),
]
JOBS += [
    _c('overflowanimations-EntityUtilKt', 'org/polyfrost/overflowanimations/util/EntityUtilKt', 'OverflowAnimations: EntityUtil on 26.3 (swing hand from getCurrentSwing(), ClientLevel.addBreakingBlockEffects)'),
]
JOBS += [
    _c('overflowanimations-CustomHeadLayer-DamageTintArmor', OAV + 'entity/armor_hurt/MixinCustomHeadLayer_DamageTintArmor', 'OverflowAnimations: hurt tint on worn skulls, drawn like 26.3 SkullBlockRenderer.submitSkull (submitModel + crumbling overlay)'),
]
JOBS += [
    dict(id='overflowanimations-ItemTransformOverrides', jar='overflowanimations-*.jar', cls='org/polyfrost/overflowanimations/util/ItemTransformOverrides.class',
         name='OverflowAnimations: item transform overrides read the vanilla pack through 26.3 VanillaPackResources.asResourceManager() (26.2 asProvider())',
         spec='insn net/minecraft/server/packs/VanillaPackResources asProvider ()Lnet/minecraft/server/packs/resources/ResourceProvider; net/minecraft/server/packs/VanillaPackResources asResourceManager ()Lnet/minecraft/server/packs/resources/ResourceManager;'),
]
_SMP = ('insn net/minecraft/client/renderer/SubmitNodeCollector submitModelPart (Lnet/minecraft/client/model/geom/ModelPart;Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/rendertype/RenderType;IILnet/minecraft/client/renderer/texture/TextureAtlasSprite;)V '
        'net/minecraft/client/renderer/SubmitNodeCollector submitModelPart (Lnet/minecraft/client/model/geom/ModelPart;Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/rendertype/RenderType;IILnet/minecraft/client/renderer/texture/UvMapping;)V')
JOBS += [
    dict(id='entity_texture_features-ETFUtils2', jar='entity_texture_features-*.jar', cls='traben/entity_texture_features/utils/ETFUtils2.class',
         name='ETF: ETFUtils2 on 26.3 (submitModelPart takes a UvMapping, which TextureAtlasSprite is; armor glint pass uses 26.3 trimmedArmorGlint(), the texture-less armor glint)',
         spec=_SMP + '\ninsn net/minecraft/client/renderer/rendertype/RenderTypes armorEntityGlint ()Lnet/minecraft/client/renderer/rendertype/RenderType; net/minecraft/client/renderer/rendertype/RenderTypes trimmedArmorGlint ()Lnet/minecraft/client/renderer/rendertype/RenderType;'),
    dict(id='entity_texture_features-ETFPlayerFeatureRenderer', jar='entity_texture_features-*.jar', cls='traben/entity_texture_features/features/player/ETFPlayerFeatureRenderer.class',
         name='ETF: player skin features on 26.3 SubmitNodeCollector.submitModelPart(..., UvMapping)', spec=_SMP),
]
DBG = 'dev/isxander/debugify/'
JOBS += [
    _c('debugify-mc118740-LocalPlayerMixin', DBG + 'client/mixins/basic/mc118740/LocalPlayerMixin', 'Debugify MC-118740: visual attack ticker reset in a LocalPlayer override of 26.3 LivingEntity.swing(hand, SwingAnimation, boolean)', jar='debugify-*.jar'),
    _c('debugify-mc165381-LocalPlayerMixin', DBG + 'client/mixins/basic/mc165381/LocalPlayerMixin', 'Debugify MC-165381: stop block breaking on drop, on 26.3 MultiPlayerGameMode.dropItem', jar='debugify-*.jar'),
    _c('debugify-mc231097-LocalPlayerMixin', DBG + 'client/mixins/gameplay/mc231097/LocalPlayerMixin', 'Debugify MC-231097: release the used item on drop, on 26.3 MultiPlayerGameMode.dropItem', jar='debugify-*.jar'),
    _c('debugify-mc127970-ItemInHandRendererMixin', DBG + 'client/mixins/basic/mc127970/ItemInHandRendererMixin', 'Debugify MC-127970: riptide pose only on the trident hand, on 26.3 FirstPersonHandsAndItemsRenderer (AvatarRenderState.isAutoSpinAttack)', jar='debugify-*.jar'),
    _c('debugify-mc298066-LivingEntityMixin', DBG + 'mixins/basic/mc298066/LivingEntityMixin', 'Debugify MC-298066: bed teleport at the TAIL of 26.3 setPosToBed(double sleepHeight, BlockPos)', jar='debugify-*.jar'),
]
JOBS += [
    _c('betterscreens-ScreenMouseHook', 'dev/microcontrollers/betterscreens/hook/ScreenMouseHook', 'Better Screens: cursor restore through 26.3 InputConstants.releaseMouse (26.2 grabOrReleaseMouse with GLFW_CURSOR_NORMAL)', jar='betterscreens-*.jar'),
]
JOBS += [
    _c('ukulib-MixinPauseScreen', 'net/uku3lig/ukulib/mixin/MixinPauseScreen', "ukulib: head button on Webcraft's pause screen (left of Back to Game; Webcraft's grid has no icon row)", jar='ukulib-fabric-*.jar'),
]
JOBS += [
    _c('entity_texture_features-MixinLevelRenderer', 'traben/entity_texture_features/mixin/mixins/MixinLevelRenderer', "ETF: state-stack check per entity on Webcraft's LevelRenderer.submitEntities/submitBlockEntities (indexed List.get loop)", jar='entity_texture_features-*.jar'),
]
JOBS += [
    _c('polytone-SwampColorMixin', PTM + 'SwampColorMixin', 'Polytone: swamp grass colours on 26.3 Biome.BIOME_INFO_NOISE (Noise.get(x, z), ARGB result)', jar='polytone-fabric-*.jar'),
]
JOBS += [
    _c('modernfix-ProfiledReloadInstanceMixin', 'org/embeddedt/modernfix/common/mixin/feature/measure_time/ProfiledReloadInstanceMixin', 'ModernFix measure_time: listener names wrapped at 26.3 ProfiledReloadInstance.of, so the constructor and startTasks share one list (no reload hang)', jar='modernfix-*.jar'),
]
JOBS += [
    _c('overflowanimations-RenderPipelineExtenstionKt', 'org/polyfrost/overflowanimations/handler/rendering/pipeline/RenderPipelineExtenstionKt', 'OverflowAnimations: pipeline copy builder on 26.3 RenderPipeline (getShaders(), List colour targets and vertex bindings)'),
]
_OAX = 'org/polyfrost/overflowanimations/handler/rendering/pipeline/RenderPipelineExtenstionKt'
_RPD = 'com/mojang/blaze3d/systems/RenderPassDescriptor'
_GTV = 'Lcom/mojang/blaze3d/textures/GpuTextureView;'
JOBS += [
    _c('overflowanimations-LevelRenderer-OldCloudRendering', OAV + 'rendering/sky/MixinLevelRenderer_OldCloudRendering', "OverflowAnimations: legacy clouds on 26.3 (args of LevelRenderer.prepareTranslucents' CloudRenderer.prepare, vanilla render/renderOit skipped, LegacyCloudRenderer drawn after the main pass closes)"),
    dict(id='overflowanimations-RenderDescriptor', jar='overflowanimations-*.jar', cls='org/polyfrost/overflowanimations/renderer/RenderDescriptor.class',
         name='OverflowAnimations renderer: createPass on 26.3 RenderPassDescriptor.Builder (26.2 mutable descriptor calls kept, built at createRenderPass)',
         spec=f'''scall {_RPD} create (Ljava/util/function/Supplier;)L{_RPD}; {_OAX} passCreate (Ljava/util/function/Supplier;)L{_RPD};
scall {_RPD} withColorAttachment ({_GTV})L{_RPD}; {_OAX} passWithColorAttachment (L{_RPD};{_GTV})L{_RPD};
scall {_RPD} withDepthAttachment ({_GTV})L{_RPD}; {_OAX} passWithDepthAttachment (L{_RPD};{_GTV})L{_RPD};
scall {_RPD} withRenderArea (Lcom/mojang/blaze3d/systems/RenderPass$RenderArea;)L{_RPD}; {_OAX} passWithRenderArea (L{_RPD};Lcom/mojang/blaze3d/systems/RenderPass$RenderArea;)L{_RPD};
scall com/mojang/blaze3d/systems/CommandEncoder createRenderPass (L{_RPD};)Lcom/mojang/blaze3d/systems/RenderPass; {_OAX} createRenderPass (Lcom/mojang/blaze3d/systems/CommandEncoder;L{_RPD};)Lcom/mojang/blaze3d/systems/RenderPass;
require 5'''),
    dict(id='overflowanimations-RenderDescriptor-Builder', jar='overflowanimations-*.jar', cls='org/polyfrost/overflowanimations/renderer/RenderDescriptor$Builder.class',
         name='OverflowAnimations renderer: output texture overrides read from the mod side (26.3 RenderSystem has no global output override)',
         spec=f'''insn com/mojang/blaze3d/systems/RenderSystem outputColorTextureOverride {_GTV} {_OAX} outputColorTextureOverride {_GTV}
insn com/mojang/blaze3d/systems/RenderSystem outputDepthTextureOverride {_GTV} {_OAX} outputDepthTextureOverride {_GTV}
require 4'''),
    dict(id='overflowanimations-AbstractRenderer', jar='overflowanimations-*.jar', cls='org/polyfrost/overflowanimations/renderer/impl/AbstractRenderer.class',
         name='OverflowAnimations renderer: sampler names from 26.3 BindGroupLayout uniforms (COMBINED_IMAGE_SAMPLER)',
         spec=f'''insn com/mojang/blaze3d/pipeline/BindGroupLayout flattenSamplers (Ljava/util/List;)Ljava/util/List; {_OAX} flattenSamplers (Ljava/util/List;)Ljava/util/List;
require 2'''),
    dict(id='overflowanimations-LegacyCloudRenderer', jar='overflowanimations-*.jar', cls='org/polyfrost/overflowanimations/handler/rendering/clouds/LegacyCloudRenderer.class',
         name='OverflowAnimations legacy clouds: 26.3 has no clouds render target, so the mod draws into the main target (its own 26.2 fallback)',
         spec=f'''scall net/minecraft/client/renderer/LevelRenderer cloudsTarget ()Lcom/mojang/blaze3d/pipeline/RenderTarget; {_OAX} cloudsTarget (Lnet/minecraft/client/renderer/LevelRenderer;)Lcom/mojang/blaze3d/pipeline/RenderTarget;
require 1'''),
]
_RT = 'net/minecraft/world/level/levelgen/structure/templatesystem/RuleTest test (Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/util/RandomSource;)Z (Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/core/BlockPos;Lnet/minecraft/util/RandomSource;)Z'
_PX = ','.join('aload:1,getfield:net/minecraft/client/particle/Particle:%s:D' % c for c in 'xyz')
JOBS += [
    dict(id='polytone-BlockParticleEmitter', jar='polytone-fabric-*.jar', cls='net/mehvahdjukaar/polytone/content/particle/BlockParticleEmitter.class',
         name="Polytone block particle emitters: block predicate on 26.3 RuleTest.test(state, pos, random) with the emitting block's pos",
         spec=f'callins {_RT} aload:2,swap\nrequire 1'),
    dict(id='polytone-ParticleParticleEmitter', jar='polytone-fabric-*.jar', cls='net/mehvahdjukaar/polytone/content/particle/ParticleParticleEmitter.class',
         name="Polytone particle emitters: block predicate on 26.3 RuleTest.test(state, pos, random) with the particle's block pos (BlockPos.containing(x, y, z), as the mod's own block lookup)",
         spec=f'callins {_RT} {_PX},invokestatic:net/minecraft/core/BlockPos:containing:(DDD)Lnet/minecraft/core/BlockPos;,swap\nrequire 1'),
    dict(id='polytone-FogRenderer', jar='polytone-fabric-*.jar', cls='net/mehvahdjukaar/polytone/content/color/fog_env/FogRenderer.class',
         name='Polytone fog colours: 26.3 FogEnvironment.getBaseColor returns a Vector3fc, turned into the ARGB int the mod works with (ARGB.colorFromVector3f)',
         spec='callins net/minecraft/client/renderer/fog/environment/FogEnvironment getBaseColor (Lnet/minecraft/client/multiplayer/ClientLevel;Lnet/minecraft/client/Camera;IF)I (Lnet/minecraft/client/multiplayer/ClientLevel;Lnet/minecraft/client/Camera;IF)Lorg/joml/Vector3fc; invokestatic:net/minecraft/util/ARGB:colorFromVector3f:(Lorg/joml/Vector3fc;)I after\nrequire 1'),
]
_RP = 'com/mojang/blaze3d/pipeline/RenderPipeline'
def _shader(kind):
    return (f'replcall {_RP} get{kind.capitalize()}Shader ()Lnet/minecraft/resources/Identifier; '
            f'invokevirtual:{_RP}:getShaders:()Ljava/util/Map;,getstatic:com/mojang/blaze3d/shaders/ShaderType:{kind.upper()}:Lcom/mojang/blaze3d/shaders/ShaderType;,'
            f'invokeinterface:java/util/Map:get:(Ljava/lang/Object;)Ljava/lang/Object;,checkcast:net/minecraft/resources/Identifier')
_PSH = 'net/mehvahdjukaar/polytone/content/shaders/'
JOBS += [
    dict(id='polytone-' + n, jar='polytone-fabric-*.jar', cls=_PSH + n + '.class',
         name=f'Polytone shaders ({n}): pipeline shader ids from 26.3 RenderPipeline.getShaders().get(ShaderType) (26.2 getFragmentShader/getVertexShader)',
         spec='\n'.join(_shader(k) for k in kinds) + '\nrequire 1')
    for n, kinds in (('PostChainActivator', ['fragment']), ('PostChainsManager', ['fragment']), ('ShaderUniformsManager', ['fragment', 'vertex']))
]
_OWN = 'insn net/minecraft/resources/RegistryOps owner (Lnet/minecraft/resources/ResourceKey;)Ljava/util/Optional; net/minecraft/resources/RegistryOps getter (Lnet/minecraft/resources/ResourceKey;)Ljava/util/Optional;\nrequire 1'
_PSN = 'net/minecraft/world/level/levelgen/synth/PerlinSimplexNoise'
_NM = 'net/mehvahdjukaar/polytone/content/noise/NoiseManager'
_NOISE = (f'scall {_PSN} getValue (DDZ)D {_NM} getValue (L{_PSN};DDZ)D\n'
          f'retype {_PSN} java/lang/Object\nrequire 2')
_PEX = 'net/mehvahdjukaar/polytone/common/exp/'
JOBS += [
    _c('polytone-NoiseManager', _NM, "Polytone noises: 26.2 PerlinSimplexNoise's octave sum and getValue(x, y, offsets) rebuilt on 26.3 SimplexNoise (26.3 removed PerlinSimplexNoise)", jar='polytone-fabric-*.jar'),
    dict(id='polytone-RandomProxy', jar='polytone-fabric-*.jar', cls='net/mehvahdjukaar/polytone/common/expressions/proxies/RandomProxy.class',
         name='Polytone expressions: noise(...) through the rebuilt NoiseManager.getValue (26.3 has no PerlinSimplexNoise)', spec=_NOISE),
] + [
    dict(id='polytone-ExpressionUtils' + s, jar='polytone-fabric-*.jar', cls=_PEX + 'ExpressionUtils' + s + '.class',
         name=f'Polytone expressions (ExpressionUtils{s}): noise functions through the rebuilt NoiseManager.getValue (26.3 has no PerlinSimplexNoise)',
         spec=_NOISE if s else f'retype {_PSN} java/lang/Object\nrequire 1')
    for s in ('', '$24', '$25', '$26')
]
_PCD = 'net/mehvahdjukaar/polytone/common/codec/'
JOBS += [
    dict(id='polytone-ForwardAwareRegistryFixedCodec', jar='polytone-fabric-*.jar', cls=_PCD + 'ForwardAwareRegistryFixedCodec.class',
         name="Polytone codecs: registry owner from 26.3 RegistryOps.getter (a 26.3 HolderGetter is the HolderOwner; 26.3's own RegistryFixedCodec.encode does the same)", spec=_OWN),
    dict(id='polytone-LenientHolderSetCodec', jar='polytone-fabric-*.jar', cls=_PCD + 'LenientHolderSetCodec.class',
         name="Polytone codecs: holder-set owner from 26.3 RegistryOps.getter (a 26.3 HolderGetter is the HolderOwner)", spec=_OWN),
    dict(id='polytone-CodecUtils', jar='polytone-fabric-*.jar', cls=_PCD + 'CodecUtils.class',
         name='Polytone codecs: item holder sets from 26.3 core.registries.codec.RegistryCodecs.holderSet (26.2 core.RegistryCodecs.homogeneousList)',
         spec='insn net/minecraft/core/RegistryCodecs homogeneousList (Lnet/minecraft/resources/ResourceKey;)Lcom/mojang/serialization/Codec; net/minecraft/core/registries/codec/RegistryCodecs holderSet (Lnet/minecraft/resources/ResourceKey;)Lcom/mojang/serialization/Codec;\nrequire 1'),
    dict(id='polytone-BiomeCompoundColorGetter', jar='polytone-fabric-*.jar', cls='net/mehvahdjukaar/polytone/content/colormap/BiomeCompoundColorGetter.class',
         name='Polytone colormaps: biome keys through 26.3 core.registries.codec.RegistryFixedCodec.create (moved package, returns Codec)',
         spec='insn net/minecraft/resources/RegistryFixedCodec create (Lnet/minecraft/resources/ResourceKey;)Lnet/minecraft/resources/RegistryFixedCodec; net/minecraft/core/registries/codec/RegistryFixedCodec create (Lnet/minecraft/resources/ResourceKey;)Lcom/mojang/serialization/Codec;\nrequire 1'),
]
JOBS += [
    _c('cwb-MainMixin', 'dev/kirant/cwb/mixin/MainMixin', "Cubes Without Borders: --borderless/--windowed launch flags read from the page URL's query (Webcraft has no Main or command line; recipe b4-cwb-launch-query)", jar='cwb-*.jar'),
]
JOBS += [
    _c('polytone-ParticleGroupMixin', PTM + 'ParticleGroupMixin', "Polytone: 50x particle limit on Webcraft's ParticleGroup (ArrayDeque capacity and add()'s 16384/12288/4096 limits)", jar='polytone-fabric-*.jar'),
]
from jobs_debug import debug_jobs as _dj
JOBS += _dj()
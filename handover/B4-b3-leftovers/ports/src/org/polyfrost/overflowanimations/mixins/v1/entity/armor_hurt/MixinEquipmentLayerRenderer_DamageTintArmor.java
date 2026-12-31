package org.polyfrost.overflowanimations.mixins.v1.entity.armor_hurt;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.renderpearl.api.textures.GpuTexture;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.entity.layers.EquipmentLayerRenderer;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.handler.rendering.pipeline.OverflowAnimationsRenderTypes;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

// Task B4 port to 26.3 (all four handlers; Webcraft pruned two of them, which switched them off).
//  - armour layer: RenderTypes.armorCutoutNoCull(Identifier), as in 26.2.
//  - trim layer: 26.2 Sheets.armorTrimsSheet(decal) with the trim sprite's atlas is 26.3 RenderTypes.armorTrim(Identifier
//    trimTexture, boolean decal) with the trim's own paletted texture; same tint when hurt and not a decal.
//  - glint over trimmed armour: 26.2 RenderTypes.armorEntityGlint() is 26.3 RenderTypes.trimmedArmorGlint() (untrimmed
//    armour gets its glint from armorCutoutNoCullGlint in one pass); same overlay glint when hurt.
//  - overlay UV: OverlayTexture.NO_OVERLAY, as in 26.2.
@Mixin(EquipmentLayerRenderer.class)
public abstract class MixinEquipmentLayerRenderer_DamageTintArmor {
   @Unique
   private static final String RENDER_LAYERS = "renderLayers(Lnet/minecraft/client/resources/model/EquipmentClientInfo$LayerType;Lnet/minecraft/resources/ResourceKey;Lnet/minecraft/client/model/Model;Ljava/lang/Object;Lnet/minecraft/world/item/ItemStack;Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/SubmitNodeCollector;ILnet/minecraft/resources/Identifier;II)V";

   @WrapOperation(method = RENDER_LAYERS, at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/rendertype/RenderTypes;armorCutoutNoCull(Lnet/minecraft/resources/Identifier;)Lnet/minecraft/client/renderer/rendertype/RenderType;"))
   private <S> RenderType overflowanimations$renderLayerArmorTint(Identifier texture, Operation<RenderType> original, @Local(argsOnly = true, ordinal = 0) S state) {
      return this.overflowanimations$isArmorHurt(state) && this.overflowanimations$isVanillaProportions(texture)
         ? RenderTypes.entityCutoutZOffset(texture)
         : original.call(texture);
   }

   @WrapOperation(method = RENDER_LAYERS, at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/rendertype/RenderTypes;armorTrim(Lnet/minecraft/resources/Identifier;Z)Lnet/minecraft/client/renderer/rendertype/RenderType;"))
   private <S> RenderType overflowanimations$renderLayerArmorTrimTint(Identifier trimTexture, boolean decal, Operation<RenderType> original, @Local(argsOnly = true, ordinal = 0) S state) {
      return this.overflowanimations$isArmorHurt(state) && !decal
         ? RenderTypes.entityCutoutZOffset(trimTexture)
         : original.call(trimTexture, decal);
   }

   @WrapOperation(method = RENDER_LAYERS, at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/rendertype/RenderTypes;trimmedArmorGlint()Lnet/minecraft/client/renderer/rendertype/RenderType;"))
   private <S> RenderType overflowanimations$useOverlayArmorGlint(Operation<RenderType> original, @Local(argsOnly = true, ordinal = 0) S state) {
      return this.overflowanimations$isArmorHurt(state)
            && OverflowAnimationsConfig.instance().other.glintAffectsArmorTint
            && !Minecraft.getInstance().options.improvedTransparency().get()
         ? OverflowAnimationsRenderTypes.ARMOR_GLINT
         : original.call();
   }

   @ModifyExpressionValue(method = RENDER_LAYERS, at = @At(value = "FIELD", target = "Lnet/minecraft/client/renderer/texture/OverlayTexture;NO_OVERLAY:I", opcode = 178))
   private <S> int overflowanimations$applyOverlayUV(int original, @Local(argsOnly = true, ordinal = 0) S state) {
      return this.overflowanimations$isArmorHurt(state) ? 196608 : original;
   }

   @Unique
   private <S> boolean overflowanimations$isArmorHurt(S state) {
      return OverflowAnimations.isEnabled()
         && OverflowAnimationsConfig.instance().other.hitColorArmor.isOld()
         && state instanceof LivingEntityRenderState livingEntityRenderState
         && livingEntityRenderState.hasRedOverlay;
   }

   @Unique
   private boolean overflowanimations$isVanillaProportions(Identifier location) {
      GpuTexture texture = Minecraft.getInstance().getTextureManager().getTexture(location).getTexture();
      return texture.getWidth(0) == texture.getHeight(0) * 2;
   }
}

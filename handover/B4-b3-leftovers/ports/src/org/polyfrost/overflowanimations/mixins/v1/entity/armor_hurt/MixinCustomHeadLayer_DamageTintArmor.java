package org.polyfrost.overflowanimations.mixins.v1.entity.armor_hurt;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.blaze3d.vertex.PoseStack;
import com.moulberry.mixinconstraints.annotations.IfModAbsent;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.HeadedModel;
import net.minecraft.client.model.object.skull.SkullModelBase;
import net.minecraft.client.model.object.skull.SkullModelBase.State;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.layers.CustomHeadLayer;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer.CrumblingOverlay;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

// Task B4 port to 26.3: the injection points are unchanged; the replacement skull draw called the 26.2
// SubmitNodeCollector.submitModel(..., int, int, int, CrumblingOverlay), which 26.3 does not have. It now does what
// 26.3 SkullBlockRenderer.submitSkull does (submitModel(..., light, overlay, outline), then the crumbling overlay through
// order(1).submitCrumblingOverlay when there is one), with the hurt overlay in place of NO_OVERLAY, as before.
@IfModAbsent("ichor")
@Mixin(CustomHeadLayer.class)
public abstract class MixinCustomHeadLayer_DamageTintArmor<S extends LivingEntityRenderState, M extends EntityModel<S> & HeadedModel> {
   @WrapOperation(
      method = "submit(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/SubmitNodeCollector;ILnet/minecraft/client/renderer/entity/state/LivingEntityRenderState;FF)V",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/client/renderer/blockentity/SkullBlockRenderer;submitSkull(FLcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/SubmitNodeCollector;ILnet/minecraft/client/model/object/skull/SkullModelBase;Lnet/minecraft/client/renderer/rendertype/RenderType;ILnet/minecraft/client/renderer/feature/ModelFeatureRenderer$CrumblingOverlay;)V"
      )
   )
   private void overflowanimations$damageTintArmor$skullOverride(
      float animationValue, PoseStack poseStack, SubmitNodeCollector submitNodeCollector, int lightCoords, SkullModelBase model,
      RenderType renderType, int outlineColor, CrumblingOverlay breakProgress, Operation<Void> original,
      @Local(argsOnly = true, name = "state") S state
   ) {
      if (OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().other.hitColorArmor.isOld()) {
         State modelState = new State();
         modelState.animationPos = animationValue;
         submitNodeCollector.submitModel(model, modelState, poseStack, renderType, lightCoords, LivingEntityRenderer.getOverlayCoords(state, 0.0F), outlineColor);
         if (breakProgress != null) {
            submitNodeCollector.order(1).submitCrumblingOverlay(model, modelState, poseStack, renderType, lightCoords, OverlayTexture.NO_OVERLAY, -1, breakProgress);
         }
      } else {
         original.call(animationValue, poseStack, submitNodeCollector, lightCoords, model, renderType, outlineColor, breakProgress);
      }
   }

   @ModifyExpressionValue(
      method = "submit(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/SubmitNodeCollector;ILnet/minecraft/client/renderer/entity/state/LivingEntityRenderState;FF)V",
      at = @At(value = "FIELD", target = "Lnet/minecraft/client/renderer/texture/OverlayTexture;NO_OVERLAY:I", opcode = 178)
   )
   private int overflowanimations$damageTintArmor(int original, @Local(argsOnly = true, ordinal = 0) S state) {
      return OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().other.hitColorArmor.isOld()
         ? LivingEntityRenderer.getOverlayCoords(state, 0.0F)
         : original;
   }
}

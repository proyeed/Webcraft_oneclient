package org.polyfrost.overflowanimations.mixins.v1.rendering.items.flat;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.ItemEntityRenderer;
import net.minecraft.client.renderer.entity.state.ItemEntityRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.config.category.ItemsConfigCategory;
import org.polyfrost.overflowanimations.util.TransformUtilKt;
import org.polyfrost.overflowanimations.util.UtilsKt;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.At.Shift;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B4 port to 26.3: the spin rotation after getSpin is PoseStack.rotate(Axis, float) (26.2: mulPose(Quaternionfc)).
// Same injection right after it.
@Mixin(ItemEntityRenderer.class)
public abstract class MixinItemEntityRenderer {
   @WrapOperation(
      method = "submit(Lnet/minecraft/client/renderer/entity/state/ItemEntityRenderState;Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/SubmitNodeCollector;Lnet/minecraft/client/renderer/state/level/CameraRenderState;)V",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/item/ItemEntity;getSpin(FF)F")
   )
   private float overflowanimations$itemDropsFaceCamera(
      float ageInTicks,
      float bobOffset,
      Operation<Float> original,
      @Local(argsOnly = true, name = "state") ItemEntityRenderState state,
      @Local(argsOnly = true, name = "camera") CameraRenderState camera
   ) {
      return OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().items.itemDropsFaceCamera && !state.item.usesBlockLight()
         ? UtilsKt.toRadians(180.0F - ((org.polyfrost.overflowanimations.util.states.CameraUtilityRenderState)camera).overflowanimations$getYRot())
         : (Float)original.call(new Object[]{ageInTicks, bobOffset});
   }

   @Inject(
      method = "submit(Lnet/minecraft/client/renderer/entity/state/ItemEntityRenderState;Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/SubmitNodeCollector;Lnet/minecraft/client/renderer/state/level/CameraRenderState;)V",
      at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/vertex/PoseStack;rotate(Lcom/mojang/math/Axis;F)V", shift = Shift.AFTER)
   )
   private void overflowanimations$fixItemDrops2dRotation(
      ItemEntityRenderState state, PoseStack poseStack, SubmitNodeCollector submitNodeCollector, CameraRenderState camera, CallbackInfo ci
   ) {
      if (OverflowAnimations.isEnabled()
         && OverflowAnimationsConfig.instance().items.itemDropsFaceCamera
         && OverflowAnimationsConfig.instance().items.itemDropsFaceCameraRotationFix
         && !state.item.usesBlockLight()) {
         poseStack.rotate(Axis.XP.rotationDegrees(-((org.polyfrost.overflowanimations.util.states.CameraUtilityRenderState)camera).overflowanimations$getXRot()));
      }

      if (OverflowAnimations.isEnabled()) {
         ItemsConfigCategory items = OverflowAnimationsConfig.instance().items;
         TransformUtilKt.applyLegacyTransform(
            poseStack,
            items.droppedPositionX,
            items.droppedPositionY,
            items.droppedPositionZ,
            items.droppedRotationX,
            items.droppedRotationY,
            items.droppedRotationZ,
            items.droppedScale
         );
      }
   }
}

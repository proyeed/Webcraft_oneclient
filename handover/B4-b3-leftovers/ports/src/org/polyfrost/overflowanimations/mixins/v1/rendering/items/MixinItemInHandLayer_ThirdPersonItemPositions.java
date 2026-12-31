package org.polyfrost.overflowanimations.mixins.v1.rendering.items;

import com.llamalad7.mixinextras.injector.v2.WrapWithCondition;
import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.layers.ItemInHandLayer;
import net.minecraft.client.renderer.entity.state.ArmedEntityRenderState;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import org.joml.Quaternionfc;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.util.EntityUtilKt;
import org.polyfrost.overflowanimations.util.ItemUtilKt;
import org.polyfrost.overflowanimations.util.enums.FishingRodVersionSetting;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArgs;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.invoke.arg.Args;

// Task B4 port to 26.3: the two hand rotations in submitArmWithItem are PoseStack.rotateDegrees(Axis, float)
// (26.2: mulPose(Axis.rotationDegrees(...))). The same condition removes both; translate and the item positions as before.
// mulPose(Quaternionfc) is PoseStack.rotate(Quaternionfc) in 26.3; the render-state ducks are cast explicitly (loom's injected interfaces are compile-time only).
@Mixin(ItemInHandLayer.class)
public abstract class MixinItemInHandLayer_ThirdPersonItemPositions<S extends ArmedEntityRenderState> {
   @ModifyArgs(method = "submitArmWithItem", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/vertex/PoseStack;translate(FFF)V"))
   private void overflowanimations$oldTransformTranslation(
      Args args,
      @Local(argsOnly = true, name = "state") S state,
      @Local(argsOnly = true, name = "item") ItemStackRenderState item,
      @Local(argsOnly = true, name = "arm") HumanoidArm arm
   ) {
      ItemStack stack = ((org.polyfrost.overflowanimations.util.states.UtilityRenderState)state).overflowanimations$getItemHeldByArm(arm);
      if (OverflowAnimations.isEnabled()
         && ItemUtilKt.shouldApplyItemPositionsInThirdPerson(state, stack, item.usesBlockLight())
         && !ItemUtilKt.isItemBlacklistedInThirdPerson(stack)) {
         args.setAll(new Object[]{(Float)args.get(0) * -1.0F, 0.4375F, (Float)args.get(2) / 10.0F * -1.0F});
      }
   }

   @WrapWithCondition(
      method = "submitArmWithItem",
      at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/vertex/PoseStack;rotateDegrees(Lcom/mojang/math/Axis;F)V")
   )
   private boolean overflowanimations$removeTransformMultiply(
      PoseStack instance,
      Axis axis,
      float degrees,
      @Local(argsOnly = true, name = "state") S state,
      @Local(argsOnly = true, name = "item") ItemStackRenderState item,
      @Local(argsOnly = true, name = "arm") HumanoidArm arm
   ) {
      ItemStack stack = ((org.polyfrost.overflowanimations.util.states.UtilityRenderState)state).overflowanimations$getItemHeldByArm(arm);
      return !OverflowAnimations.isEnabled()
         || !ItemUtilKt.shouldApplyItemPositionsInThirdPerson(state, stack, item.usesBlockLight())
         || ItemUtilKt.isItemBlacklistedInThirdPerson(stack);
   }

   @Inject(
      method = "submitArmWithItem",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/client/renderer/item/ItemStackRenderState;submit(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/SubmitNodeCollector;III)V"
      )
   )
   private void overflowanimations$itemPositionsThird(
      S state,
      ItemStackRenderState item,
      ItemStack itemStack,
      HumanoidArm arm,
      PoseStack poseStack,
      SubmitNodeCollector submitNodeCollector,
      int lightCoords,
      CallbackInfo ci
   ) {
      if (OverflowAnimations.isEnabled()) {
         int direction = EntityUtilKt.getArmMultiplier(arm);
         ItemStack stack = ((org.polyfrost.overflowanimations.util.states.UtilityRenderState)state).overflowanimations$getItemHeldByArm(arm);
         if (!stack.isEmpty() && !ItemUtilKt.isItemBlacklistedInThirdPerson(stack)) {
            boolean isStickRod = OverflowAnimations.isEnabled()
               && OverflowAnimationsConfig.instance().items.fishingRodVersion == FishingRodVersionSetting.V1_7
               && stack.is(Items.FISHING_ROD)
               && state instanceof AvatarRenderState
               && ((org.polyfrost.overflowanimations.util.states.UtilityRenderState)state).overflowanimations$isFishing();
            boolean usesBlockLight = item.usesBlockLight();
            if (ItemUtilKt.shouldApplyItemPositionsInThirdPerson(state, stack, usesBlockLight)) {
               if (ItemUtilKt.isBlock3d(stack, usesBlockLight)) {
                  float scale = 0.375F;
                  poseStack.translate(0.0F, 0.1875F, -0.3125F);
                  poseStack.rotate(Axis.XP.rotationDegrees(20.0F));
                  poseStack.rotate(Axis.YP.rotationDegrees(direction * 45.0F));
                  poseStack.scale(-0.375F, -0.375F, 0.375F);
               } else if (stack.is(Items.BOW)) {
                  float scale = 0.625F;
                  poseStack.translate(direction * 0.0F, 0.125F, 0.3125F);
                  poseStack.rotate(Axis.YP.rotationDegrees(direction * -20.0F));
                  poseStack.translate(direction * -0.0625F, 0.0F, 0.0F);
                  poseStack.scale(0.625F, 0.625F, 0.625F);
                  poseStack.rotate(Axis.XP.rotationDegrees(180.0F));
                  poseStack.rotate(Axis.XP.rotationDegrees(100.0F));
                  poseStack.rotate(Axis.YP.rotationDegrees(direction * -145.0F));
                  poseStack.translate(-0.011765625F, 0.0F, 0.002125F);
               } else if (ItemUtilKt.isHandheldItem(stack)) {
                  float scale = 0.625F;
                  if (ItemUtilKt.isFishingRodItem(stack) && !isStickRod) {
                     poseStack.rotate(Axis.ZP.rotationDegrees(direction * 180.0F));
                     poseStack.translate(0.0F, -0.125F, 0.0F);
                  }

                  if (EntityUtilKt.isBlockingArm(arm, state)) {
                     poseStack.translate(direction * 0.05F, 0.0F, -0.1F);
                     poseStack.rotate(Axis.YP.rotationDegrees(direction * -50.0F));
                     poseStack.rotate(Axis.XP.rotationDegrees(-10.0F));
                     poseStack.rotate(Axis.ZP.rotationDegrees(direction * -60.0F));
                  }

                  poseStack.translate(direction * -0.0625F, 0.1875F, 0.0F);
                  poseStack.scale(0.625F, 0.625F, 0.625F);
                  poseStack.rotate(Axis.XP.rotationDegrees(180.0F));
                  poseStack.rotate(Axis.XP.rotationDegrees(100.0F));
                  poseStack.rotate(Axis.YP.rotationDegrees(direction * -145));
                  poseStack.translate(-0.011765625F, 0.0F, 0.002125F);
               } else {
                  float scale = 0.375F;
                  poseStack.translate(direction * 0.25F, 0.1875F, -0.1875F);
                  poseStack.scale(0.375F, 0.375F, 0.375F);
                  poseStack.rotate(Axis.ZP.rotationDegrees(direction * 60.0F));
                  poseStack.rotate(Axis.XP.rotationDegrees(-90.0F));
                  poseStack.rotate(Axis.ZP.rotationDegrees(direction * 20.0F));
               }

               if (!ItemUtilKt.isBlock3d(stack, usesBlockLight)) {
                  poseStack.translate(0.0F, -0.3F, 0.0F);
                  poseStack.scale(1.5F, 1.5F, 1.5F);
                  poseStack.rotate(Axis.YP.rotationDegrees(direction * 50.0F));
                  poseStack.rotate(Axis.ZP.rotationDegrees(direction * 335.0F));
                  poseStack.translate(direction * -0.9375F, -0.0625F, 0.0F);
                  poseStack.rotate(Axis.YP.rotationDegrees(direction * 180.0F));
                  poseStack.translate(direction * -0.5F, 0.5F, 0.03125F);
               }

               if (ItemUtilKt.isBlock3d(stack, usesBlockLight)) {
                  poseStack.scale(2.6666667F, 2.6666667F, 2.6666667F);
                  poseStack.rotate(Axis.YP.rotationDegrees(direction * -45.0F));
                  poseStack.rotate(Axis.XP.rotationDegrees(-75.0F));
                  poseStack.translate(0.0F, -0.15625F, 0.0F);
               } else if (stack.is(Items.BOW)) {
                  poseStack.scale(1.1111112F, 1.1111112F, 1.1111112F);
                  poseStack.rotate(Axis.ZP.rotationDegrees(direction * 40.0F));
                  poseStack.rotate(Axis.YP.rotationDegrees(direction * -260.0F));
                  poseStack.rotate(Axis.XP.rotationDegrees(80.0F));
                  poseStack.translate(direction * 0.0625F, 0.125F, -0.15625F);
               } else if (ItemUtilKt.isHandheldItem(stack)) {
                  boolean isRod = ItemUtilKt.isFishingRodItem(stack) && !isStickRod;
                  poseStack.scale(1.1764705F, 1.1764705F, 1.1764705F);
                  poseStack.rotate(Axis.ZP.rotationDegrees(direction * -55.0F));
                  poseStack.rotate(Axis.YP.rotationDegrees(direction * 90.0F));
                  if (isRod) {
                     poseStack.rotate(Axis.YP.rotationDegrees(direction * -180.0F));
                  }

                  poseStack.translate(0.0F, -0.25F, -0.03125F);
                  if (isRod) {
                     poseStack.translate(0.0F, 0.0F, -0.125F);
                  }
               } else {
                  poseStack.scale(1.8181818F, 1.8181818F, 1.8181818F);
                  poseStack.translate(0.0F, -0.1875F, -0.0625F);
               }
            }
         }
      }
   }
}

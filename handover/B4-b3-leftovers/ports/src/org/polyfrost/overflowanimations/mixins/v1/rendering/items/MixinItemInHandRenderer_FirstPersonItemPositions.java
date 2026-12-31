package org.polyfrost.overflowanimations.mixins.v1.rendering.items;

import com.llamalad7.mixinextras.expression.Definition;
import com.llamalad7.mixinextras.expression.Definitions;
import com.llamalad7.mixinextras.expression.Expression;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.FirstPersonHandsAndItemsRenderer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.player.AvatarRenderer;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.state.level.FirstPersonHandsAndItemsRenderState;
import net.minecraft.client.renderer.state.level.PlayerRenderState;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ShieldItem;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.config.category.ItemsConfigCategory;
import org.polyfrost.overflowanimations.util.EntityUtilKt;
import org.polyfrost.overflowanimations.util.FirstPersonUtilKt;
import org.polyfrost.overflowanimations.util.ItemUtilKt;
import org.polyfrost.overflowanimations.util.enums.FishingRodVersionSetting;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.Slice;
import org.spongepowered.asm.mixin.injection.At.Shift;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B4 port to 26.3. 26.2 ItemInHandRenderer is split in 26.3: drawing moved to FirstPersonHandsAndItemsRenderer
// (this class), the per-tick equip logic moved to net.minecraft.client.player.FirstPersonHandsAndItems. A mixin has one
// target and the source-port entries can only replace classes the jar already has, so the tick half of this mixin now
// lives in MixinItemInHandRenderer_HeldItemArmLogic (also ItemInHandRenderer in 26.2, also in overflowanimations.mixins.json),
// and that class's one renderPlayerHand hook moved here. Same injectors, same bodies, against the 26.3 bytecode (same
// shape as 26.2: same constants, same ordinals). Changes:
// - submitArmWithItem(playerState, state, partialTicks, xRot, hand, attack, itemStack, inverseArmHeight, poseStack,
//   collector, light): no player argument; first person is always the local player (Minecraft.player).
// - AbstractClientPlayer.isUsingItem() is now the AvatarRenderState.isUsingItem field read.
// - renderItem(...) is now ItemStackRenderState.submit(...); the item's render state is already resolved in
//   state.mainHandRenderState/offHandRenderState, so the mod reads it there instead of resolving it again.
// - applyEatTransform is (PoseStack, float, HumanoidArm, float, int) and renderPlayerArm takes the PlayerRenderState.
@Mixin(value = FirstPersonHandsAndItemsRenderer.class, priority = 500)
public abstract class MixinItemInHandRenderer_FirstPersonItemPositions {
   @Shadow
   @Final
   private Minecraft minecraft;
   @Unique
   private static final float overflowanimations$TRANSLATE_OFFSET_MULTIPLIER = 0.05F;
   @Unique
   private ItemStack overflowanimations$renderingItem = ItemStack.EMPTY;

   @Shadow
   protected abstract void applyItemArmAttackTransform(PoseStack var1, HumanoidArm var2, float var3);

   @Unique
   private static AbstractClientPlayer overflowanimations$player() {
      return Minecraft.getInstance().player;
   }

   @Unique
   private static ItemStackRenderState overflowanimations$renderState(FirstPersonHandsAndItemsRenderState state, InteractionHand hand) {
      return hand == InteractionHand.MAIN_HAND ? state.mainHandRenderState : state.offHandRenderState;
   }

   // from MixinItemInHandRenderer_HeldItemArmLogic (B3 port), moved here; see the class comment
   @Inject(
      method = "renderPlayerHand",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/core/ClientAsset$Texture;texturePath()Lnet/minecraft/resources/Identifier;", shift = Shift.AFTER)
   )
   private void overflowanimations$extractArmState(
      PoseStack poseStack, SubmitNodeCollector submitNodeCollector, int lightCoords, HumanoidArm arm, PlayerRenderState playerState, CallbackInfo ci,
      @Local(name = "avatarRenderer") AvatarRenderer<AbstractClientPlayer> avatarRenderer
   ) {
      Minecraft minecraft = Minecraft.getInstance();
      if (OverflowAnimations.isEnabled()
         && (OverflowAnimationsConfig.instance().other.heldItemArmLogic || OverflowAnimationsConfig.instance().other.damageTintHeldItems.hasFirstPerson())
         && minecraft.player != null) {
         avatarRenderer.extractRenderState(minecraft.player, avatarRenderer.createRenderState(), minecraft.getDeltaTracker().getGameTimeDeltaTicks());
      }
   }

   @WrapOperation(method = "swingArm", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/vertex/PoseStack;translate(FFF)V"))
   private void overflowanimations$swingTranslate(PoseStack instance, float x, float y, float z, Operation<Void> original) {
      if (OverflowAnimations.isEnabled()) {
         ItemsConfigCategory items = OverflowAnimationsConfig.instance().items;
         if (items.disableSwingTranslate) {
            return;
         }

         float scaleX = 1.0F + items.swingPositionX;
         float scaleY = 1.0F - items.swingPositionY;
         float scaleZ = 1.0F + items.swingPositionZ;
         if (items.smartSwingScaling && !items.scaleAnimationsWithItem) {
            scaleX *= items.itemScaleX;
            scaleY *= items.itemScaleY;
            scaleZ *= items.itemScaleZ;
         }

         original.call(instance, x * scaleX, y * scaleY, z * scaleZ);
      } else {
         original.call(instance, x, y, z);
      }
   }

   @ModifyExpressionValue(method = "submitHandsWithItems", at = @At(value = "CONSTANT", args = "floatValue=0.1F"))
   private float overflowanimations$disableHandSway(float original) {
      return OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().items.disableHandSway ? 0.0F : original;
   }

   @Inject(method = "submitArmWithItem", at = @At("HEAD"))
   private void overflowanimations$captureRenderingItem(CallbackInfo ci, @Local(argsOnly = true) ItemStack itemStack) {
      this.overflowanimations$renderingItem = itemStack;
   }

   @Inject(method = "applyItemArmTransform", at = @At("HEAD"))
   private void overflowanimations$lunarItemPositions(PoseStack poseStack, HumanoidArm arm, float inverseArmHeight, CallbackInfo ci) {
      if (OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().items.lunarItemPositions) {
         FirstPersonUtilKt.applyLunarItemPosition(poseStack, this.overflowanimations$renderingItem, EntityUtilKt.getArmMultiplier(arm));
      }
   }

   @WrapOperation(
      method = "submitArmWithItem",
      at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/vertex/PoseStack;translate(FFF)V", ordinal = 0),
      slice = @Slice(from = @At(value = "CONSTANT", args = "floatValue=-0.2785682F"))
   )
   private void overflowanimations$lunarBowPosition(
      PoseStack instance, float x, float y, float z, Operation<Void> original, @Local(ordinal = 0) HumanoidArm arm
   ) {
      if (OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().items.lunarItemPositions) {
         FirstPersonUtilKt.applyLunarBowPosition(instance, EntityUtilKt.getArmMultiplier(arm));
      }

      original.call(instance, x, y, z);
   }

   @Inject(method = "applyEatTransform", at = @At("HEAD"))
   private void overflowanimations$consumePosition(CallbackInfo ci, @Local(argsOnly = true) PoseStack poseStack, @Local(argsOnly = true) HumanoidArm arm) {
      if (OverflowAnimations.isEnabled()) {
         ItemsConfigCategory items = OverflowAnimationsConfig.instance().items;
         poseStack.translate(EntityUtilKt.getArmMultiplier(arm) * items.consumePositionX, items.consumePositionY, items.consumePositionZ);
      }
   }

   @WrapOperation(method = "applyEatTransform", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/vertex/PoseStack;translate(FFF)V", ordinal = 0))
   private void overflowanimations$consumeIntensity(PoseStack instance, float x, float y, float z, Operation<Void> original) {
      if (OverflowAnimations.isEnabled()) {
         ItemsConfigCategory items = OverflowAnimationsConfig.instance().items;
         float scale = items.scaleConsumeWithItem && !items.scaleAnimationsWithItem ? items.itemScaleY : 1.0F;
         original.call(instance, x, y * (1.0F + items.consumeIntensity) * scale, z);
      } else {
         original.call(instance, x, y, z);
      }
   }

   @ModifyArg(method = "applyEatTransform", at = @At(value = "INVOKE", target = "Ljava/lang/Math;pow(DD)D"), index = 1)
   private double overflowanimations$consumeSpeed(double exponent) {
      return OverflowAnimations.isEnabled() ? exponent * (1.0F + OverflowAnimationsConfig.instance().items.consumeSpeed) : exponent;
   }

   @WrapOperation(method = "applyEatTransform", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/vertex/PoseStack;translate(FFF)V", ordinal = 1))
   private void overflowanimations$consumeRotation(
      PoseStack instance, float x, float y, float z, Operation<Void> original, @Local(argsOnly = true) HumanoidArm arm
   ) {
      if (OverflowAnimations.isEnabled()) {
         ItemsConfigCategory items = OverflowAnimationsConfig.instance().items;
         if (items.scaleConsumeWithItem && !items.scaleAnimationsWithItem) {
            original.call(instance, x * items.itemScaleX, y * items.itemScaleY, z * items.itemScaleZ);
         } else {
            original.call(instance, x, y, z);
         }

         FirstPersonUtilKt.applyMirroredRotation(
            instance, EntityUtilKt.getArmMultiplier(arm), items.consumeRotationX, items.consumeRotationY, items.consumeRotationZ
         );
      } else {
         original.call(instance, x, y, z);
      }
   }

   @ModifyExpressionValue(method = "applyEatTransform", at = @At(value = "CONSTANT", args = "floatValue=0.6F"))
   private float overflowanimations$consumeCenteringX(float original) {
      if (!OverflowAnimations.isEnabled()) {
         return original;
      }

      ItemsConfigCategory items = OverflowAnimationsConfig.instance().items;
      float centering = items.lunarItemPositions ? 0.66F : original;
      return items.disableConsumeCentering ? centering + 0.68F : centering;
   }

   @ModifyExpressionValue(method = "applyEatTransform", at = @At(value = "CONSTANT", args = "floatValue=10.0F"))
   private float overflowanimations$lunarConsumePitch(float original) {
      return OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().items.lunarItemPositions ? 5.0F : original;
   }

   @ModifyExpressionValue(method = "applyEatTransform", at = @At(value = "CONSTANT", args = "floatValue=30.0F"))
   private float overflowanimations$lunarConsumeRoll(float original) {
      return OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().items.lunarItemPositions ? 28.0F : original;
   }

   @Inject(
      method = "submitArmWithItem",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/client/renderer/FirstPersonHandsAndItemsRenderer;applyItemArmTransform(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/world/entity/HumanoidArm;F)V",
         ordinal = 0,
         shift = Shift.AFTER
      ),
      slice = @Slice(
         from = @At(
            value = "INVOKE",
            target = "Lnet/minecraft/client/renderer/FirstPersonHandsAndItemsRenderer;applyEatTransform(Lcom/mojang/blaze3d/vertex/PoseStack;FLnet/minecraft/world/entity/HumanoidArm;FI)V"
         )
      )
   )
   private void overflowanimations$consumeScale(CallbackInfo ci, @Local(argsOnly = true) PoseStack poseStack) {
      if (OverflowAnimations.isEnabled()) {
         float scale = 1.0F + OverflowAnimationsConfig.instance().items.consumeScale;
         poseStack.scale(scale, scale, scale);
      }
   }

   @WrapMethod(method = "applyItemArmAttackTransform")
   private void overflowanimations$modifySwingPivot(PoseStack poseStack, HumanoidArm arm, float attackValue, Operation<Void> original) {
      ItemsConfigCategory items = OverflowAnimationsConfig.instance().items;
      boolean shouldApply = OverflowAnimations.isEnabled() && items.disableSwingPivot && !items.scaleAnimationsWithItem;
      if (shouldApply) {
         poseStack.translate(items.itemOffsetX * 0.05F, items.itemOffsetY * 0.05F, items.itemOffsetZ * 0.05F);
      }

      original.call(poseStack, arm, attackValue);
      if (shouldApply) {
         poseStack.translate(items.itemOffsetX * -0.05F, items.itemOffsetY * -0.05F, items.itemOffsetZ * -0.05F);
      }
   }

   // 26.2 wrapped AbstractClientPlayer.isUsingItem(); 26.3 reads AvatarRenderState.isUsingItem (both reads, as before)
   @ModifyExpressionValue(
      method = "submitArmWithItem",
      at = @At(value = "FIELD", target = "Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;isUsingItem:Z", opcode = 180 /* GETFIELD */)
   )
   private boolean overflowanimations$fixDoubleBlockingVisual$itemUsageVisualInGUI(boolean value) {
      if (OverflowAnimations.isEnabled()) {
         if (OverflowAnimationsConfig.instance().fixes.fixItemUsageVisualInGUI && this.minecraft.gui.screen() != null) {
            return false;
         }

         if (OverflowAnimationsConfig.instance().fixes.fixDoubleUsageVisual) {
            return value && this.minecraft.options.keyUse.isDown();
         }
      }

      return value;
   }

   @WrapOperation(method = "submitArmWithItem", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/vertex/PoseStack;scale(FFF)V", ordinal = 1))
   private void overflowanimations$postBowTransform(
      PoseStack instance, float xScale, float yScale, float zScale, Operation<Void> original,
      @Local(argsOnly = true, name = "hand") InteractionHand hand,
      @Local(argsOnly = true, name = "itemStack") ItemStack itemStack
   ) {
      int direction = EntityUtilKt.getHandMultiplier(overflowanimations$player(), hand);
      boolean legacy = OverflowAnimations.isEnabled()
         && ItemUtilKt.usesLegacyFirstPersonPositions(itemStack)
         && !OverflowAnimationsConfig.instance().items.lunarItemPositions;
      if (legacy) {
         instance.rotate(Axis.ZP.rotationDegrees(direction * -335));
         instance.rotate(Axis.YP.rotationDegrees(direction * -50.0F));
      }

      original.call(instance, xScale, yScale, zScale);
      if (legacy) {
         instance.rotate(Axis.YP.rotationDegrees(direction * 50.0F));
         instance.rotate(Axis.ZP.rotationDegrees(direction * 335));
      }
   }

   @ModifyExpressionValue(method = "submitArmWithItem", at = @At("MIXINEXTRAS:EXPRESSION"))
   @Definitions(
      {
            @Definition(id = "item", local = @Local(type = ItemStack.class, argsOnly = true)),
            @Definition(id = "getItem", method = "Lnet/minecraft/world/item/ItemStack;getItem()Lnet/minecraft/world/item/Item;"),
            @Definition(id = "ShieldItem", type = ShieldItem.class)
      }
   )
   @Expression("item.getItem() instanceof ShieldItem")
   private boolean overflowanimations$oldFirstPersonSwordBlock(
      boolean original,
      @Local(argsOnly = true, name = "hand") InteractionHand hand,
      @Local(argsOnly = true, name = "itemStack") ItemStack itemStack,
      @Local(argsOnly = true, name = "poseStack") PoseStack poseStack,
      @Local(argsOnly = true, name = "inverseArmHeight") float inverseArmHeight
   ) {
      ItemsConfigCategory items = OverflowAnimationsConfig.instance().items;
      if (OverflowAnimations.isEnabled()
         && (ItemUtilKt.usesLegacyFirstPersonPositions(itemStack) || items.lunarBlockHitPosition)
         && !(itemStack.getItem() instanceof ShieldItem)) {
         int direction = EntityUtilKt.getHandMultiplier(overflowanimations$player(), hand);
         if (items.lunarBlockHitPosition) {
            poseStack.translate(0.0F, (0.2F - inverseArmHeight) * -0.6F, 0.0F);
         }

         ItemUtilKt.applyLegacyFirstPersonTransforms(poseStack, direction, () -> {
            poseStack.translate(direction * (-0.5F + items.blockingPositionX), 0.2F + items.blockingPositionY, items.blockingPositionZ);
            FirstPersonUtilKt.applyMirroredRotation(poseStack, direction, items.blockingRotationX, items.blockingRotationY, items.blockingRotationZ);
            poseStack.rotate(Axis.YP.rotationDegrees(direction * 30.0F));
            poseStack.rotate(Axis.XP.rotationDegrees(-80.0F));
            poseStack.rotate(Axis.YP.rotationDegrees(direction * 60.0F));
            if (items.lunarBlockHitPosition) {
               FirstPersonUtilKt.applyLunarBlockHitPosition(poseStack, direction);
            }

            float scale = 1.0F + items.blockingScale;
            poseStack.scale(scale, scale, scale);
         });
         return true;
      } else {
         return original;
      }
   }

   @Inject(
      method = "submitArmWithItem",
      at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/vertex/PoseStack;pushPose()V", ordinal = 0, shift = Shift.AFTER)
   )
   private void overflowanimations$scaleAnimationsWithItem(
      PlayerRenderState playerState, FirstPersonHandsAndItemsRenderState state, float partialTicks, float xRot, InteractionHand hand, float attack,
      ItemStack itemStack, float inverseArmHeight, PoseStack poseStack, SubmitNodeCollector submitNodeCollector, int lightCoords, CallbackInfo ci
   ) {
      if (OverflowAnimations.isEnabled()
         && OverflowAnimationsConfig.instance().items.scaleAnimationsWithItem
         && !itemStack.isEmpty()
         && !itemStack.has(DataComponents.MAP_ID)) {
         int direction = EntityUtilKt.getHandMultiplier(overflowanimations$player(), hand);
         ItemStackRenderState itemStackRenderState = overflowanimations$renderState(state, hand);
         PoseStack rest = overflowanimations$restingPose(itemStack, itemStackRenderState, direction, false);
         PoseStack customized = overflowanimations$restingPose(itemStack, itemStackRenderState, direction, true);
         poseStack.mulPose(customized.last().pose().mul(rest.last().pose().invert()));
      }
   }

   @Inject(
      method = "submitArmWithItem",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/client/renderer/FirstPersonHandsAndItemsRenderer;renderPlayerArm(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/SubmitNodeCollector;IFFLnet/minecraft/world/entity/HumanoidArm;Lnet/minecraft/client/renderer/state/level/PlayerRenderState;)V"
      )
   )
   private void overflowanimations$scaleHand(
      PlayerRenderState playerState, FirstPersonHandsAndItemsRenderState state, float partialTicks, float xRot, InteractionHand hand, float attack,
      ItemStack itemStack, float inverseArmHeight, PoseStack poseStack, SubmitNodeCollector submitNodeCollector, int lightCoords, CallbackInfo ci
   ) {
      ItemsConfigCategory items = OverflowAnimationsConfig.instance().items;
      if (OverflowAnimations.isEnabled() && items.scaleHandWithItem) {
         FirstPersonUtilKt.applyHandCustomization(poseStack, EntityUtilKt.getHandMultiplier(overflowanimations$player(), hand), items);
      }
   }

   @Unique
   private static PoseStack overflowanimations$restingPose(
      ItemStack itemStack, ItemStackRenderState itemStackRenderState, int direction, boolean offsetAndScale
   ) {
      PoseStack poseStack = new PoseStack();
      if (OverflowAnimationsConfig.instance().items.lunarItemPositions) {
         FirstPersonUtilKt.applyLunarItemPosition(poseStack, itemStack, direction);
      }

      poseStack.translate(direction * 0.56F, -0.52F, -0.72F);
      overflowanimations$applyItemPositions(poseStack, itemStack, itemStackRenderState, direction, offsetAndScale);
      return poseStack;
   }

   // 26.2 hooked both renderItem calls; 26.3 draws both with ItemStackRenderState.submit
   @Inject(
      method = "submitArmWithItem",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/client/renderer/item/ItemStackRenderState;submit(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/SubmitNodeCollector;III)V"
      )
   )
   private void overflowanimations$itemPositions(
      PlayerRenderState playerState, FirstPersonHandsAndItemsRenderState state, float partialTicks, float xRot, InteractionHand hand, float attack,
      ItemStack itemStack, float inverseArmHeight, PoseStack poseStack, SubmitNodeCollector submitNodeCollector, int lightCoords, CallbackInfo ci
   ) {
      if (OverflowAnimations.isEnabled()) {
         int direction = EntityUtilKt.getHandMultiplier(overflowanimations$player(), hand);
         overflowanimations$applyItemPositions(
            poseStack, itemStack, overflowanimations$renderState(state, hand), direction, !OverflowAnimationsConfig.instance().items.scaleAnimationsWithItem
         );
      }
   }

   @Unique
   private static void overflowanimations$applyItemPositions(
      PoseStack poseStack, ItemStack itemStack, ItemStackRenderState itemStackRenderState, int direction, boolean offsetAndScale
   ) {
      ItemsConfigCategory items = OverflowAnimationsConfig.instance().items;
      if (items.fishingRodVersion == FishingRodVersionSetting.V1_7 && ItemUtilKt.isFishingRodItem(itemStack)) {
         poseStack.rotate(Axis.YP.rotationDegrees(direction * 180.0F));
      }

      boolean isNotBlock3d = !ItemUtilKt.isBlock3d(itemStack, itemStackRenderState.usesBlockLight());
      if (ItemUtilKt.usesLegacyFirstPersonPositions(itemStack)
         && !items.lunarItemPositions
         && (!items.lunarBlockHitPosition || !ItemUtilKt.isSwordItem(itemStack))
         && isNotBlock3d
         && !ItemUtilKt.isItemBlacklisted(itemStack)) {
         poseStack.scale(0.6F, 0.6F, 0.6F);
         poseStack.rotate(Axis.YP.rotationDegrees(direction * 275.0F));
         poseStack.rotate(Axis.ZP.rotationDegrees(direction * 25.0F));
         poseStack.translate(direction * (-0.2F * Math.sin(0.43633232F) + 0.4375), -0.2F * Math.cos(0.43633232F) + 0.4375, 0.03125);
         poseStack.scale(1.4705882F, 1.4705882F, 1.4705882F);
         poseStack.rotate(Axis.ZP.rotationDegrees(direction * -25.0F));
         poseStack.rotate(Axis.YP.rotationDegrees(direction * 90.0F));
         poseStack.translate(direction * -1.13 * 0.0625, -0.2, -0.070625);
      }

      boolean skull = items.skullPosition && ItemUtilKt.isSkullBlock(itemStack);
      if (skull) {
         if (items.applyCustomizationToBlockItems && offsetAndScale) {
            poseStack.translate(items.itemOffsetX * 0.05F, items.itemOffsetY * 0.05F, items.itemOffsetZ * 0.05F);
         }

         poseStack.rotate(Axis.YP.rotationDegrees(45.0F));
         poseStack.scale(0.4F, 0.4F, 0.4F);
         poseStack.rotate(Axis.YP.rotationDegrees(-180.0F));
         if (!items.applyCustomizationToBlockItems) {
            poseStack.translate(0.0F, 0.25F, 0.0F);
         }

         poseStack.scale(1.125F, 1.125F, 1.125F);
      }

      if (isNotBlock3d || items.applyCustomizationToBlockItems) {
         if (offsetAndScale) {
            if (items.fishingRodVersion == FishingRodVersionSetting.V1_7 && ItemUtilKt.isFishingRodItem(itemStack)) {
               poseStack.translate(items.itemOffsetX * -0.05F, items.itemOffsetY * 0.05F, items.itemOffsetZ * 0.05F);
            } else if (!skull) {
               poseStack.translate(items.itemOffsetX * 0.05F, items.itemOffsetY * 0.05F, items.itemOffsetZ * 0.05F);
            }

            poseStack.scale(items.itemScaleX, items.itemScaleY, items.itemScaleZ);
         }

         poseStack.rotate(Axis.XP.rotationDegrees(direction * items.itemRotationX));
         poseStack.rotate(Axis.YP.rotationDegrees(direction * items.itemRotationY));
         poseStack.rotate(Axis.ZP.rotationDegrees(direction * items.itemRotationZ));
      }
   }

   @Inject(
      method = "submitArmWithItem",
      at = {
            @At(
               value = "INVOKE",
               target = "Lnet/minecraft/client/renderer/FirstPersonHandsAndItemsRenderer;applyItemArmTransform(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/world/entity/HumanoidArm;F)V",
               ordinal = 1,
               shift = Shift.AFTER
            ),
            @At(
               value = "INVOKE",
               target = "Lnet/minecraft/client/renderer/FirstPersonHandsAndItemsRenderer;applyItemArmTransform(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/world/entity/HumanoidArm;F)V",
               ordinal = 2,
               shift = Shift.AFTER
            )
      }
   )
   private void overflowanimations$itemUsageSwinging(
      PlayerRenderState playerState, FirstPersonHandsAndItemsRenderState state, float partialTicks, float xRot, InteractionHand hand, float attack,
      ItemStack itemStack, float inverseArmHeight, PoseStack poseStack, SubmitNodeCollector submitNodeCollector, int lightCoords, CallbackInfo ci,
      @Local(name = "arm") HumanoidArm arm
   ) {
      if (OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().items.punchingDuringUsage.isOld()) {
         this.applyItemArmAttackTransform(poseStack, arm, attack);
      }
   }
}

package org.polyfrost.overflowanimations.mixins.v1.entity.items;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.FirstPersonHandsAndItems;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.item.ItemStack;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.util.enums.EquipAnimationVersionSetting;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

// Task B4 port to 26.3. This class now holds the per-tick half of MixinItemInHandRenderer_FirstPersonItemPositions
// (equip animation, re-equip speed, boat visibility, legacy swap scale): 26.3 moved ItemInHandRenderer.tick and its
// fields to net.minecraft.client.player.FirstPersonHandsAndItems. A mixin has one target, and the source-port entries
// can only replace classes the jar already has, so it is hosted by this config-listed class (26.2 target also
// ItemInHandRenderer). This class's own B3 hook (renderPlayerHand, re-extract the arm state) moved, unchanged, to
// MixinItemInHandRenderer_FirstPersonItemPositions, which targets the 26.3 renderer. priority 500 as the moved code had.
// 26.3 changes: shouldInstantlyReplaceVisibleItem(current, expected, LocalPlayer); the class has no Minecraft field
// (Minecraft.getInstance()); 26.2 swapped the copied main-hand stack into the submitArmWithItem call, and 26.3 hands the
// stack to the renderer through extractRenderState (state.mainHandItem = this.mainHandItem), so the swap is done there.
@Mixin(value = FirstPersonHandsAndItems.class, priority = 500)
public abstract class MixinItemInHandRenderer_HeldItemArmLogic {
   @Shadow
   private float mainHandHeight;
   @Shadow
   private ItemStack mainHandItem;
   @Unique
   private int overflowanimations$currentSlot = -1;
   @Unique
   private ItemStack overflowanimations$mainHandItem = ItemStack.EMPTY;

   @WrapOperation(method = "tick", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/player/LocalPlayer;isHandsBusy()Z"))
   private boolean overflowanimations$heldItemVisibilityInBoat(LocalPlayer instance, Operation<Boolean> original) {
      return (!OverflowAnimations.isEnabled() || !OverflowAnimationsConfig.instance().items.heldItemVisibilityInBoat)
         && original.call(instance);
   }

   @ModifyExpressionValue(method = "tick", at = {@At(value = "CONSTANT", args = "floatValue=0.4F"), @At(value = "CONSTANT", args = "floatValue=-0.4F")})
   private float overflowanimations$reequipSpeed(float original) {
      return OverflowAnimations.isEnabled() ? Math.copySign(OverflowAnimationsConfig.instance().items.reequipSpeed, original) : original;
   }

   @WrapOperation(method = "tick", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/player/LocalPlayer;getItemSwapScale(F)F"))
   private float overflowanimations$legacySwingAnimation(LocalPlayer instance, float delta, Operation<Float> original) {
      return OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().items.legacySwingAnimation
         ? 1.0F
         : original.call(instance, delta);
   }

   // 26.2: @ModifyArg(submitHandsWithItems -> submitArmWithItem, ordinal 0, index 5), the main-hand stack drawn
   @ModifyExpressionValue(
      method = "extractRenderState",
      at = @At(value = "FIELD", target = "Lnet/minecraft/client/player/FirstPersonHandsAndItems;mainHandItem:Lnet/minecraft/world/item/ItemStack;", opcode = 180 /* GETFIELD */)
   )
   private ItemStack overflowanimations$useCopyStackFieldForRender(ItemStack original) {
      return OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().items.equipAnimationVersion.useStackForRendering() && !original.isEmpty()
         ? this.overflowanimations$mainHandItem
         : original;
   }

   @ModifyExpressionValue(
      method = "tick",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/client/player/FirstPersonHandsAndItems;shouldInstantlyReplaceVisibleItem(Lnet/minecraft/world/item/ItemStack;Lnet/minecraft/world/item/ItemStack;Lnet/minecraft/client/player/LocalPlayer;)Z",
         ordinal = 0
      )
   )
   private boolean overflowanimations$disableEquipConstraint(boolean original) {
      return (!OverflowAnimations.isEnabled() || !OverflowAnimationsConfig.instance().items.equipAnimationVersion.useStackForRendering()) && original;
   }

   @Inject(method = "shouldInstantlyReplaceVisibleItem", at = @At("HEAD"), cancellable = true)
   private void overflowanimations$skipEquipAnimation(ItemStack currentlyVisibleItem, ItemStack expectedItem, LocalPlayer player, CallbackInfoReturnable<Boolean> cir) {
      if (OverflowAnimations.isEnabled()
         && OverflowAnimationsConfig.instance().items.equipAnimationVersion == EquipAnimationVersionSetting.DISABLED
         && Minecraft.getInstance().player != null) {
         cir.setReturnValue(true);
      }
   }

   @ModifyArg(method = "tick", at = @At(value = "INVOKE", target = "Lnet/minecraft/util/Mth;clamp(FFF)F", ordinal = 2), index = 0)
   private float overflowanimations$handleEquipLogic(float original, @Local(name = "attackAnim") float attackAnim) {
      LocalPlayer player = Minecraft.getInstance().player;
      EquipAnimationVersionSetting setting = OverflowAnimationsConfig.instance().items.equipAnimationVersion;
      if (OverflowAnimations.isEnabled()
         && setting != EquipAnimationVersionSetting.VANILLA
         && setting != EquipAnimationVersionSetting.DISABLED
         && player != null) {
         float scale = (float)Math.pow(attackAnim, 3.0);
         ItemStack stackCopy = player.getInventory().getSelectedItem().copy();
         float mainHandTargetHeight = stackCopy == this.overflowanimations$mainHandItem ? scale : 0.0F;
         if (this.overflowanimations$mainHandItem.isEmpty() && stackCopy.isEmpty()) {
            mainHandTargetHeight = scale;
         }

         if (!stackCopy.isEmpty()
            && !this.overflowanimations$mainHandItem.isEmpty()
            && stackCopy != this.overflowanimations$mainHandItem
            && stackCopy.getItem() == this.overflowanimations$mainHandItem.getItem()
            && stackCopy.getDamageValue() == this.overflowanimations$mainHandItem.getDamageValue()) {
            this.overflowanimations$mainHandItem = stackCopy;
            this.mainHandItem = player.getInventory().getSelectedItem();
            mainHandTargetHeight = scale;
         }

         if (setting == EquipAnimationVersionSetting.V1_7 && this.overflowanimations$currentSlot != player.getInventory().getSelectedSlot()) {
            mainHandTargetHeight = 0.0F;
         }

         return mainHandTargetHeight - this.mainHandHeight;
      } else {
         return original;
      }
   }

   @Inject(method = "tick", at = @At("TAIL"))
   private void overflowanimations$updateFakeItem(CallbackInfo ci) {
      LocalPlayer player = Minecraft.getInstance().player;
      if (OverflowAnimations.isEnabled()
         && OverflowAnimationsConfig.instance().items.equipAnimationVersion != EquipAnimationVersionSetting.VANILLA
         && OverflowAnimationsConfig.instance().items.equipAnimationVersion != EquipAnimationVersionSetting.DISABLED
         && player != null
         && this.mainHandHeight < 0.1F) {
         this.overflowanimations$mainHandItem = this.mainHandItem.copy();
         this.overflowanimations$currentSlot = player.getInventory().getSelectedSlot();
      }
   }
}

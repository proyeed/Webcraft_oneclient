package org.polyfrost.overflowanimations.mixins.v1.entity.items;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.FirstPersonHandsAndItemsRenderer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.component.SwingAnimation;
import org.polyfrost.overflowanimations.util.duck.SwingLockExt;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

// Task B3 port to 26.3: ItemInHandRenderer became FirstPersonHandsAndItemsRenderer. In submitArmWithItem the
// first-person swing animation no longer comes from ItemStack.getSwingAnimation() but from the swing's own
// LivingEntity$SwingDescription.animation() (AvatarRenderState.currentSwing). Same wrap: when the swing belongs to the
// hand being drawn (26.2: hand == player.swingingArm, 26.3: hand == currentSwing.hand()), the mod's lock decides.
// The method has no player argument in 26.3 (it draws from PlayerRenderState); first person is always the local player.
@Mixin(FirstPersonHandsAndItemsRenderer.class)
public abstract class MixinItemInHandRenderer_SwingLock {
   @WrapOperation(
      method = "submitArmWithItem",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/LivingEntity$SwingDescription;animation()Lnet/minecraft/world/item/component/SwingAnimation;")
   )
   private SwingAnimation overflowanimations$lockedSwingAnimation(
      LivingEntity.SwingDescription instance, Operation<SwingAnimation> original, @Local(argsOnly = true) InteractionHand hand
   ) {
      SwingAnimation held = original.call(instance);
      LocalPlayer player = Minecraft.getInstance().player;
      return player != null && hand == instance.hand() ? ((SwingLockExt)player).overflowanimations$swingAnimation(held) : held;
   }
}

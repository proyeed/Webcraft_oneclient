package org.polyfrost.overflowanimations.mixins.v1.entity.items.drop_swing;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.component.SwingAnimation;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.util.SwingUtilKt;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

// Task B4 port to 26.3: drop(ItemStack, boolean, Prediction) (26.2: drop(ItemStack, boolean, boolean)) swings with
// swing(hand, SwingAnimation, boolean) (26.2: swing(hand)). Same choice: legacy drop swing sends the swing without
// playing it locally.
@Mixin(LivingEntity.class)
public abstract class MixinLivingEntity {
   @WrapOperation(
      method = "drop(Lnet/minecraft/world/item/ItemStack;ZLnet/minecraft/util/Prediction;)Lnet/minecraft/world/entity/item/ItemEntity;",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/LivingEntity;swing(Lnet/minecraft/world/InteractionHand;Lnet/minecraft/world/item/component/SwingAnimation;Z)Z")
   )
   private boolean overflowanimations$swingOnDropInventory(LivingEntity instance, InteractionHand hand, SwingAnimation animation, boolean send, Operation<Boolean> original) {
      if (OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().items.dropSwing.isLegacy() && instance instanceof LocalPlayer localPlayer) {
         SwingUtilKt.sendSwingPacket(localPlayer, hand);
         return false;
      }
      return original.call(instance, hand, animation, send);
   }
}

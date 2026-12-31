package org.polyfrost.overflowanimations.mixins.v1.entity.items;

import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.component.SwingAnimation;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.util.duck.SwingLockExt;
import org.polyfrost.overflowanimations.util.enums.SwapSwingAnimationSetting;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

// Task B3 port to 26.3. 26.2 kept the swing in LivingEntity fields (swinging, swingingArm, swingTime) and read the
// held item's SwingAnimation again every tick in getCurrentSwingDuration(). 26.3 moved this into LivingEntity$SwingState:
// swing(InteractionHand, SwingAnimation, boolean) gets the animation from its caller and SwingState.startIfAble() keeps it
// for the whole swing (duration from getModifiedSwingDuration(animation)).
//  - lock: 26.2 locked when swing() assigned swingingArm, i.e. when a swing really started. In 26.3 that is swing()
//    returning true (startIfAble started it). Same lock value: the held item's SwingAnimation for that hand.
//  - duration: the SwingAnimation that 26.2 read in getCurrentSwingDuration() is in 26.3 the animation argument of
//    swing(); the mod's own overflowanimations$swingAnimation() decides between locked and held, as before.
//  - 26.3 split ItemStack.getSwingAnimation() into getAttackAnimation()/getInteractAnimation(). swing() locks the
//    animation its caller chose (the one 26.3 itself keeps); the hand-only SwingLockExt.lockSwing(hand), used by the
//    mod's fake attack swing (SwingUtilKt.fakeHandSwing), locks the attack animation.
//  - 'swinging' (a 26.2 field) is LivingEntity.isSwinging() in 26.3.
@Mixin(LivingEntity.class)
public abstract class MixinLivingEntity_SwingLock implements SwingLockExt {
   @Unique
   private SwingAnimation overflowanimations$lockedSwing;

   @Inject(method = "swing(Lnet/minecraft/world/InteractionHand;Lnet/minecraft/world/item/component/SwingAnimation;Z)Z", at = @At("RETURN"))
   private void overflowanimations$lockSwingAnimation(InteractionHand hand, SwingAnimation animation, boolean sendToSwingingEntity, CallbackInfoReturnable<Boolean> cir) {
      if (cir.getReturnValueZ()) {
         this.overflowanimations$lockedSwing = animation;
      }
   }

   @Override
   public void overflowanimations$lockSwing(InteractionHand hand) {
      this.overflowanimations$lockedSwing = ((LivingEntity)(Object)this).getItemInHand(hand).getAttackAnimation();
   }

   @ModifyVariable(method = "swing(Lnet/minecraft/world/InteractionHand;Lnet/minecraft/world/item/component/SwingAnimation;Z)Z", at = @At("HEAD"), argsOnly = true)
   private SwingAnimation overflowanimations$lockedSwingDuration(SwingAnimation held) {
      return this.overflowanimations$swingAnimation(held);
   }

   @Override
   public SwingAnimation overflowanimations$swingAnimation(SwingAnimation held) {
      LivingEntity self = (LivingEntity)(Object)this;
      boolean locked = self.isSwinging()
         && this.overflowanimations$lockedSwing != null
         && self.level().isClientSide()
         && OverflowAnimations.isEnabled()
         && OverflowAnimationsConfig.instance().items.swapSwingAnimation == SwapSwingAnimationSetting.V26_3;
      return locked ? this.overflowanimations$lockedSwing : held;
   }
}

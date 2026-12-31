package org.polyfrost.overflowanimations.mixins.v1.entity.items;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.client.renderer.entity.state.ArmedEntityRenderState;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.component.SwingAnimation;
import org.polyfrost.overflowanimations.util.duck.SwingLockExt;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

// Task B4 port to 26.3: extractArmedEntityRenderState no longer reads ItemStack.getSwingAnimation(); it copies the
// entity's current swing (LivingEntity$SwingDescription: hand, animation, duration) into the render state, and renderers
// draw from currentSwing.animation(). The mod's lock picks the animation as before; the description is rebuilt with the
// locked animation (same hand and duration) when the lock changes it.
@Mixin(ArmedEntityRenderState.class)
public abstract class MixinArmedEntityRenderState_SwingLock {
   @ModifyExpressionValue(
      method = "extractArmedEntityRenderState",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/LivingEntity;getCurrentSwing()Lnet/minecraft/world/entity/LivingEntity$SwingDescription;")
   )
   private static LivingEntity.SwingDescription overflowanimations$lockedSwingAnimation(
      LivingEntity.SwingDescription swing, @Local(argsOnly = true) LivingEntity entity
   ) {
      if (swing == null) return null;
      SwingAnimation locked = ((SwingLockExt)entity).overflowanimations$swingAnimation(swing.animation());
      return locked == swing.animation() ? swing : new LivingEntity.SwingDescription(swing.hand(), locked, swing.durationTicks());
   }
}

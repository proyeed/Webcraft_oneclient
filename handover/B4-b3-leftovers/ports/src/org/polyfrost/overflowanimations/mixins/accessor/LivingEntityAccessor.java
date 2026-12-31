package org.polyfrost.overflowanimations.mixins.accessor;

import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.component.SwingAnimation;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

// Task B4 port to 26.3: LivingEntity.getCurrentSwingDuration() became getModifiedSwingDuration(SwingAnimation) (the
// swing length now depends on the item's swing animation). Its one caller, SwingUtilKt, is rewritten for 26.3 too and
// reads the running swing's length from LivingEntity$SwingDescription.durationTicks; the invoker keeps the 26.3 method
// reachable for the mod as before.
@Mixin(LivingEntity.class)
public interface LivingEntityAccessor {
   @Invoker("getModifiedSwingDuration")
   int overflowanimations$getSwingDuration(SwingAnimation animation);
}

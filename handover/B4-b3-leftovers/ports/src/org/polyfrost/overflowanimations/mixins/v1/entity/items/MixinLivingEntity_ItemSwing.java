package org.polyfrost.overflowanimations.mixins.v1.entity.items;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.component.SwingAnimation;
import org.polyfrost.overflowanimations.util.SwingUtilKt;
import org.spongepowered.asm.mixin.Mixin;

// Task B4 port to 26.3: 26.2 getCurrentSwingDuration() (held item's animation + haste/fatigue) is 26.3
// getModifiedSwingDuration(SwingAnimation), called by swing() when a swing starts. Same wrap: the mod's custom swing speed.
@Mixin(LivingEntity.class)
public abstract class MixinLivingEntity_ItemSwing {
   @WrapMethod(method = "getModifiedSwingDuration")
   private int overflowanimations$customSwingAnimationSpeed(SwingAnimation animation, Operation<Integer> original) {
      return SwingUtilKt.getItemSwingSpeed((LivingEntity)(Object)this, original.call(animation));
   }
}

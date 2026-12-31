package org.polyfrost.overflowanimations.mixins.v1.rendering.fog;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.client.renderer.fog.FogRenderer;
import org.joml.Vector3fc;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.handler.rendering.LegacyFogDarkness;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

// Task B4 port to 26.3: computeFogColor reads the base colour as a Vector3fc (color.x()/y()/z() into fogRed/Green/Blue)
// instead of ARGB.redFloat/greenFloat/blueFloat(int). Same three wraps, same darkness factor.
@Mixin(FogRenderer.class)
public abstract class MixinFogRenderer_Darkness {
   @WrapOperation(
      method = "computeFogColor",
      at = {
            @At(value = "INVOKE", target = "Lorg/joml/Vector3fc;x()F"),
            @At(value = "INVOKE", target = "Lorg/joml/Vector3fc;y()F"),
            @At(value = "INVOKE", target = "Lorg/joml/Vector3fc;z()F")
      }
   )
   private float overflowanimations$applyFogDarkness(Vector3fc color, Operation<Float> original, @Local(argsOnly = true, name = "partialTicks") float tickDelta) {
      float component = original.call(color);
      if (OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().other.legacyFogDarkness) {
         component *= LegacyFogDarkness.getDarkness(tickDelta);
      }
      return component;
   }
}

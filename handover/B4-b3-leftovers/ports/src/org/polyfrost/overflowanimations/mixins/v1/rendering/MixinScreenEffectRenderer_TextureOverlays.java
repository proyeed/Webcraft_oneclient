package org.polyfrost.overflowanimations.mixins.v1.rendering;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import net.minecraft.client.renderer.extract.LevelExtractor;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

// Task B4 port to 26.3: the water overlay's alpha (0.1, ARGB.colorFromFloat(0.1, brightness x3)) moved from
// ScreenEffectRenderer.submitWater into LevelExtractor.extractPlayerState, which builds PlayerRenderState$WaterOverlay.
// Same constant, same replacement (0.5 = the old overlay opacity).
@Mixin(LevelExtractor.class)
public abstract class MixinScreenEffectRenderer_TextureOverlays {
   @ModifyExpressionValue(method = "extractPlayerState", at = @At(value = "CONSTANT", args = "floatValue=0.1"))
   private float overflowanimations$useOldWaterOverlayOpacity(float original) {
      return OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().other.oldWaterOverlayOpacity ? 0.5F : original;
   }
}

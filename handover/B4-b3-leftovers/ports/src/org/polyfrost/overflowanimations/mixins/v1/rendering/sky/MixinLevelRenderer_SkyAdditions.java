package org.polyfrost.overflowanimations.mixins.v1.rendering.sky;

import com.mojang.renderpearl.api.buffers.GpuBufferSlice;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.state.level.SkyRenderState;
import net.minecraft.util.ARGB;
import net.minecraft.world.level.dimension.DimensionType.Skybox;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.handler.rendering.LegacySkyRenderer;
import org.polyfrost.overflowanimations.util.states.SkyUtilityState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.At.Shift;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B4 port to 26.3. 26.2's sky-pass lambda called the SkyRenderer pieces itself and ended with renderDarkDisc();
// in 26.3 the lambda makes one call, SkyRenderer.render(skyFog, state), which draws the same pieces and also ends with
// renderDarkDisc(RenderPass). So "after renderDarkDisc" is "after SkyRenderer.render" in the lambda.
// SkyRenderState.skyColor is a Vector3fc in 26.3 (26.2: ARGB int); the mod's blue void takes the packed colour.
@Mixin(LevelRenderer.class)
public abstract class MixinLevelRenderer_SkyAdditions {
   @Inject(
      method = "lambda$addSkyPass$0",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/SkyRenderer;render(Lcom/mojang/renderpearl/api/buffers/GpuBufferSlice;Lnet/minecraft/client/renderer/state/level/SkyRenderState;)V", shift = Shift.AFTER)
   )
   private void overflowanimations$voidBox(GpuBufferSlice skyFog, SkyRenderState state, CallbackInfo ci) {
      if (OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().other.playerVoidBox) {
         LegacySkyRenderer.renderVoidBox(((SkyUtilityState)state).overflowanimations$getHorizonHeight());
      }
   }

   @Inject(method = "lambda$addSkyPass$0", at = @At("TAIL"))
   private void overflowanimations$blueVoid(GpuBufferSlice skyFog, SkyRenderState state, CallbackInfo ci) {
      if (OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().other.blueVoidSky && state.skybox == Skybox.OVERWORLD) {
         int color = ARGB.colorFromFloat(1.0F, state.skyColor.x(), state.skyColor.y(), state.skyColor.z());
         LegacySkyRenderer.renderBlueVoid(color, ((SkyUtilityState)state).overflowanimations$getHorizonHeight());
      }
   }

   @Inject(method = "close", at = @At("TAIL"))
   private void overflowanimations$closeSkyRenderUtility(CallbackInfo ci) {
      LegacySkyRenderer.close();
   }
}

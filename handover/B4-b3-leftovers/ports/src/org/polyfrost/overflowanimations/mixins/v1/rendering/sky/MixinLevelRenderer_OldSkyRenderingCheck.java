package org.polyfrost.overflowanimations.mixins.v1.rendering.sky;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.GameRenderer;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

// Task B4 port to 26.3: LevelRenderer.render(allocator, renderOutline, cameraState, terrainFog, fogColor,
// shouldRenderSky, consistentDepthRequired) takes the sky flag as argument 5 (26.2: argument 7 of an 8-argument render).
// Same check: no sky below render distance 4.
@Mixin(GameRenderer.class)
public abstract class MixinLevelRenderer_OldSkyRenderingCheck {
   @Shadow @Final private Minecraft minecraft;

   @ModifyArg(
      method = "renderLevel",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/client/renderer/LevelRenderer;render(Lcom/mojang/blaze3d/resource/GraphicsResourceAllocator;ZLnet/minecraft/client/renderer/state/level/CameraRenderState;Lcom/mojang/renderpearl/api/buffers/GpuBufferSlice;Lorg/joml/Vector4f;ZZ)V"
      ),
      index = 5
   )
   private boolean overflowanimations$oldSkyRenderingCheck(boolean original) {
      return OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().fixes.oldSkyRenderingCheck
         ? original && this.minecraft.options.getEffectiveRenderDistance() >= 4
         : original;
   }
}

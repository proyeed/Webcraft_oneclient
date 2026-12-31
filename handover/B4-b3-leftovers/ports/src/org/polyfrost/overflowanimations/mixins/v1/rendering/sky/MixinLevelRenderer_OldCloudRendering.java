package org.polyfrost.overflowanimations.mixins.v1.rendering.sky;

import com.llamalad7.mixinextras.injector.v2.WrapWithCondition;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.client.CloudStatus;
import net.minecraft.client.renderer.CloudRenderer;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.world.phys.Vec3;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.handler.rendering.clouds.LegacyCloudRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B4 port to 26.3 (Webcraft's LevelRenderer). 26.2 drew clouds in their own frame-graph pass,
// lambda$addCloudsPass$0, calling CloudRenderer.render(color, status, bottomY, range, cameraPos, gameTime, tickDelta);
// the mod swapped that call for LegacyCloudRenderer.render(color, status, bottomY, cameraPos, tickDelta).
// 26.3 has no clouds pass: prepareTranslucents() calls CloudRenderer.prepare(...) with those same 7 arguments, and
// the main pass then draws the prepared clouds with render(status, pass) (classic) or renderOit(...) (OIT).
// So with old clouds on: the prepare call hands its arguments to the mod instead of preparing vanilla clouds, the two
// vanilla draws are skipped, and the mod's LegacyCloudRenderer.render runs right after the main pass closes - the same
// place in the frame as 26.2's clouds pass (after the main pass), with no render pass open, which the mod's own
// DeferredRenderer needs (26.3 throws if a pass is created while another is open). Off: vanilla, unchanged.
@Mixin(LevelRenderer.class)
public abstract class MixinLevelRenderer_OldCloudRendering {
   @Unique private boolean overflowanimations$legacyCloudsPending;
   @Unique private int overflowanimations$cloudColor;
   @Unique private CloudStatus overflowanimations$cloudStatus;
   @Unique private float overflowanimations$cloudHeight;
   @Unique private Vec3 overflowanimations$cameraPosition;
   @Unique private float overflowanimations$tickDelta;

   @Unique
   private static boolean overflowanimations$legacyClouds() {
      return OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().other.oldCloudRendering;
   }

   @Inject(method = "close", at = @At("TAIL"))
   private void overflowanimations$closeLegacyClouds(CallbackInfo ci) {
      LegacyCloudRenderer.INSTANCE.close();
   }

   @WrapOperation(method = "invalidateCompiledGeometry", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/CloudRenderer;markForRebuild()V"))
   private void overflowanimations$markLegacyCloudsForRebuild$1(CloudRenderer instance, Operation<Void> original) {
      if (overflowanimations$legacyClouds()) {
         LegacyCloudRenderer.INSTANCE.markForRebuild();
      } else {
         original.call(instance);
      }
   }

   @WrapOperation(
      method = "prepareTranslucents",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/CloudRenderer;prepare(ILnet/minecraft/client/CloudStatus;FILnet/minecraft/world/phys/Vec3;JF)V")
   )
   private void overflowanimations$renderLegacyClouds(
      CloudRenderer instance, int color, CloudStatus cloudStatus, float bottomY, int range, Vec3 cameraPosition, long gameTime, float tickDelta, Operation<Void> original
   ) {
      if (overflowanimations$legacyClouds()) {
         this.overflowanimations$cloudColor = color;
         this.overflowanimations$cloudStatus = cloudStatus;
         this.overflowanimations$cloudHeight = bottomY;
         this.overflowanimations$cameraPosition = cameraPosition;
         this.overflowanimations$tickDelta = tickDelta;
         this.overflowanimations$legacyCloudsPending = true;
      } else {
         this.overflowanimations$legacyCloudsPending = false;
         original.call(instance, color, cloudStatus, bottomY, range, cameraPosition, gameTime, tickDelta);
      }
   }

   @WrapWithCondition(
      method = "executeClassicTransparency",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/CloudRenderer;render(Lnet/minecraft/client/CloudStatus;Lcom/mojang/renderpearl/api/commands/RenderPass;)V")
   )
   private boolean overflowanimations$skipVanillaClouds(CloudRenderer instance, CloudStatus status, com.mojang.renderpearl.api.commands.RenderPass pass) {
      return !this.overflowanimations$legacyCloudsPending;
   }

   @WrapWithCondition(
      method = "executeOit",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/CloudRenderer;renderOit(Lnet/minecraft/client/CloudStatus;Lnet/minecraft/client/renderer/oit/OitStage;Lcom/mojang/renderpearl/api/textures/GpuTextureView;Lnet/minecraft/client/renderer/oit/OitRenderPassProvider$Parameters;)V")
   )
   private boolean overflowanimations$skipVanillaOitClouds(
      CloudRenderer instance, CloudStatus status, net.minecraft.client.renderer.oit.OitStage stage,
      com.mojang.renderpearl.api.textures.GpuTextureView view, net.minecraft.client.renderer.oit.OitRenderPassProvider.Parameters params
   ) {
      return !this.overflowanimations$legacyCloudsPending;
   }

   @Inject(
      method = "lambda$addMainPass$0",
      at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/api/commands/RenderPass;close()V", shift = At.Shift.AFTER, ordinal = 0)
   )
   private void overflowanimations$drawLegacyClouds(CallbackInfo ci) {
      if (this.overflowanimations$legacyCloudsPending) {
         this.overflowanimations$legacyCloudsPending = false;
         LegacyCloudRenderer.INSTANCE.render(
            this.overflowanimations$cloudColor, this.overflowanimations$cloudStatus, this.overflowanimations$cloudHeight,
            this.overflowanimations$cameraPosition, this.overflowanimations$tickDelta
         );
      }
   }

   @WrapWithCondition(method = "endFrame", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/CloudRenderer;endFrame()V"))
   private boolean overflowanimations$endLegacyCloudsFrame(CloudRenderer instance) {
      return !overflowanimations$legacyClouds();
   }
}

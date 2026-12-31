package org.polyfrost.overflowanimations.mixins.v1.rendering.fog;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.systems.RenderSystem.AutoStorageIndexBuffer;
import com.mojang.renderpearl.api.buffers.GpuBufferSlice;
import com.mojang.renderpearl.api.commands.RenderPass;
import com.mojang.renderpearl.api.pipeline.CompiledRenderPipeline;
import com.mojang.renderpearl.api.pipeline.PrimitiveTopology;
import com.mojang.renderpearl.api.pipeline.RenderPipeline;
import net.minecraft.client.renderer.SkyRenderer;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.handler.rendering.LegacySkyRenderer;
import org.polyfrost.overflowanimations.handler.rendering.pipeline.OverflowAnimationsPipelines;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B4 port to 26.3 (all seven handlers; Webcraft pruned the two pipeline wraps, which switched planar fog off).
// 26.2 renderSkyDisc/renderDarkDisc called RenderPass.setPipeline(RenderPipeline); 26.3 calls
// setPipeline(RenderSystem.getCompiledPipeline(RenderPipelines.SKY)). The pipeline swap moves to the getCompiledPipeline
// argument, so the compiled LEGACY_SKY_PLANAR_FOG pipeline is bound. The vertex-buffer and draw wraps target the 26.3
// renderpearl RenderPass; OverflowAnimations' IndexedGeometry takes the same pass (its 26.2 type name is relocated).
@Mixin(SkyRenderer.class)
public abstract class MixinSkyRenderer_PlanarFogSky {
   @Unique
   private static AutoStorageIndexBuffer overflowanimations$skyIndexBuffer;

   @Inject(method = "<init>", at = @At("TAIL"))
   private void overflowanimations$initSkyRenderer(CallbackInfo ci) {
      LegacySkyRenderer.TOP_GEOMETRY.getVertexBuffer();
      LegacySkyRenderer.BOTTOM_GEOMETRY.getVertexBuffer();
      overflowanimations$skyIndexBuffer = RenderSystem.getSequentialBuffer(PrimitiveTopology.QUADS);
   }

   @Unique
   private static boolean overflowanimations$planar() {
      return OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().other.planarSkyFog;
   }

   @Unique
   private static com.mojang.blaze3d.systems.RenderPass overflowanimations$pass(RenderPass pass) {
      return (com.mojang.blaze3d.systems.RenderPass)(Object)pass;
   }

   @WrapOperation(method = "renderSkyDisc", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/systems/RenderSystem;getCompiledPipeline(Lcom/mojang/renderpearl/api/pipeline/RenderPipeline;)Lcom/mojang/renderpearl/api/pipeline/CompiledRenderPipeline;"))
   private CompiledRenderPipeline overflowanimations$planarFogPipeline$skyDisc(RenderPipeline renderPipeline, Operation<CompiledRenderPipeline> original) {
      return original.call(overflowanimations$planar() ? (RenderPipeline)(Object)OverflowAnimationsPipelines.LEGACY_SKY_PLANAR_FOG : renderPipeline);
   }

   @WrapOperation(method = "renderSkyDisc", at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/api/commands/RenderPass;setVertexBuffer(ILcom/mojang/renderpearl/api/buffers/GpuBufferSlice;)V", ordinal = 0))
   private void overflowanimations$planarFogPipeline$skyDisc$vertexBuffer(RenderPass instance, int slot, GpuBufferSlice vertexBuffer, Operation<Void> original) {
      if (overflowanimations$planar()) {
         LegacySkyRenderer.TOP_GEOMETRY.bind(overflowanimations$pass(instance), overflowanimations$skyIndexBuffer);
      } else {
         original.call(instance, slot, vertexBuffer);
      }
   }

   @WrapOperation(method = "renderDarkDisc", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/systems/RenderSystem;getCompiledPipeline(Lcom/mojang/renderpearl/api/pipeline/RenderPipeline;)Lcom/mojang/renderpearl/api/pipeline/CompiledRenderPipeline;"))
   private CompiledRenderPipeline overflowanimations$planarFogPipeline$darkSkyDisc(RenderPipeline renderPipeline, Operation<CompiledRenderPipeline> original) {
      return original.call(overflowanimations$planar() ? (RenderPipeline)(Object)OverflowAnimationsPipelines.LEGACY_SKY_PLANAR_FOG : renderPipeline);
   }

   @WrapOperation(method = "renderSkyDisc", at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/api/commands/RenderPass;draw(IIII)V", ordinal = 0))
   private void overflowanimations$planarFogPipeline$skyDisc$draw(RenderPass instance, int vertexCount, int instanceCount, int firstVertex, int firstInstance, Operation<Void> original) {
      if (overflowanimations$planar()) {
         LegacySkyRenderer.TOP_GEOMETRY.draw(overflowanimations$pass(instance));
      } else {
         original.call(instance, vertexCount, instanceCount, firstVertex, firstInstance);
      }
   }

   @WrapOperation(method = "renderDarkDisc", at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/api/commands/RenderPass;setVertexBuffer(ILcom/mojang/renderpearl/api/buffers/GpuBufferSlice;)V", ordinal = 0))
   private void overflowanimations$planarFogPipeline$darkSkyDisc$vertexBuffer(RenderPass instance, int slot, GpuBufferSlice vertexBuffer, Operation<Void> original) {
      if (overflowanimations$planar()) {
         LegacySkyRenderer.BOTTOM_GEOMETRY.bind(overflowanimations$pass(instance), overflowanimations$skyIndexBuffer);
      } else {
         original.call(instance, slot, vertexBuffer);
      }
   }

   @WrapOperation(method = "renderDarkDisc", at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/api/commands/RenderPass;draw(IIII)V", ordinal = 0))
   private void overflowanimations$planarFogPipeline$darkSkyDisc$draw(RenderPass instance, int vertexCount, int instanceCount, int firstVertex, int firstInstance, Operation<Void> original) {
      if (overflowanimations$planar()) {
         LegacySkyRenderer.BOTTOM_GEOMETRY.draw(overflowanimations$pass(instance));
      } else {
         original.call(instance, vertexCount, instanceCount, firstVertex, firstInstance);
      }
   }
}

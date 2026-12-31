package net.mehvahdjukaar.polytone.mixins;

import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.blaze3d.framegraph.FrameGraphBuilder;
import com.mojang.blaze3d.resource.GraphicsResourceAllocator;
import com.mojang.renderpearl.api.buffers.GpuBufferSlice;
import net.mehvahdjukaar.polytone.Polytone;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.LevelTargetBundle;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.state.level.LevelRenderState;
import org.joml.Vector4f;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.At.Shift;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B4 port to 26.3 (Webcraft pruned both injectors, which switched Polytone's post shaders and shader uniforms off).
// 26.3 LevelRenderer.render(allocator, renderOutline, cameraState, terrainFog, fogColor, shouldRenderSky,
// consistentDepthRequired) has no DeltaTracker or model-view argument; the model-view matrix 26.2 passed in is the
// camera's view rotation matrix, which 26.3 keeps in CameraRenderState.viewRotationMatrix. Same two calls, same place
// (HEAD, and just before FrameGraphBuilder.execute).
@Mixin(LevelRenderer.class)
public class LevelRendererMixin {
   @Shadow @Final private LevelTargetBundle targets;
   @Shadow @Final private LevelRenderState levelRenderState;

   @Inject(method = "render", at = @At("HEAD"))
   public void poly$preRender(GraphicsResourceAllocator resourceAllocator, boolean renderOutline, CameraRenderState cameraState, GpuBufferSlice terrainFog,
                              Vector4f fogColor, boolean shouldRenderSky, boolean consistentDepthRequired, CallbackInfo ci) {
      Polytone.POST_CHAINS.captureLevelRendererParams(cameraState.projectionMatrix, cameraState.viewRotationMatrix);
      Polytone.SHADER_EFFECTS.updateAll();
   }

   @Inject(method = "render", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/framegraph/FrameGraphBuilder;execute(Lcom/mojang/blaze3d/resource/GraphicsResourceAllocator;Lcom/mojang/blaze3d/framegraph/FrameGraphBuilder$Inspector;)V", shift = Shift.BEFORE))
   public void poly$addPostShaders(GraphicsResourceAllocator resourceAllocator, boolean renderOutline, CameraRenderState cameraState, GpuBufferSlice terrainFog,
                                   Vector4f fogColor, boolean shouldRenderSky, boolean consistentDepthRequired, CallbackInfo ci, @Local FrameGraphBuilder frameGraphBuilder) {
      int i = Minecraft.getInstance().gameRenderer.mainRenderTarget().width;
      int j = Minecraft.getInstance().gameRenderer.mainRenderTarget().height;
      Polytone.POST_CHAINS.addPostPass(i, j, this.targets, frameGraphBuilder, terrainFog, this.levelRenderState.cameraRenderState);
   }
}

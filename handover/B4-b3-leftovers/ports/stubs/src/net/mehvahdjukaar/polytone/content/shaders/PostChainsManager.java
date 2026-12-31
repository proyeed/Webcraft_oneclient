package net.mehvahdjukaar.polytone.content.shaders;

// Compile-time stub only (not shipped): the signatures Polytone's PostChainsManager has after Webcraft relocates
// com/mojang/blaze3d/{systems/RenderPass,pipeline/RenderPipeline} to their 26.3 renderpearl classes at load time.
public class PostChainsManager {
   public void setupExtraUniforms(com.mojang.renderpearl.api.commands.RenderPass pass, java.util.Set<String> declared) {}
   public void bindExtraSamplers(com.mojang.renderpearl.api.commands.RenderPass pass, com.mojang.renderpearl.api.pipeline.RenderPipeline pipeline, java.util.Set<String> declared) {}
   public void captureLevelRendererParams(org.joml.Matrix4fc projection, org.joml.Matrix4fc modelView) {}
   public void addPostPass(int width, int height, net.minecraft.client.renderer.LevelTargetBundle targets, com.mojang.blaze3d.framegraph.FrameGraphBuilder builder, com.mojang.renderpearl.api.buffers.GpuBufferSlice terrainFog, net.minecraft.client.renderer.state.level.CameraRenderState cameraState) {}
}


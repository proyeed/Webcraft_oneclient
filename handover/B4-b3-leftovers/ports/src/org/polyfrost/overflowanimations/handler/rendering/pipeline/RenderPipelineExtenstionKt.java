package org.polyfrost.overflowanimations.handler.rendering.pipeline;

import com.mojang.renderpearl.api.pipeline.BindGroupLayout;
import com.mojang.renderpearl.api.pipeline.ColorTargetState;
import com.mojang.renderpearl.api.pipeline.RenderPipeline;
import com.mojang.renderpearl.api.pipeline.RenderPipeline.Builder;
import com.mojang.renderpearl.api.pipeline.RenderPipeline.Snippet;
import com.mojang.renderpearl.api.pipeline.ShaderType;
import com.mojang.renderpearl.api.vertex.VertexFormat;
import java.util.List;
import java.util.Map.Entry;
import java.util.Optional;
import net.minecraft.resources.Identifier;

// Task B4 port of the Kotlin file facade RenderPipelineExtenstion.kt to 26.3 (Webcraft relocates the mod's
// com/mojang/blaze3d/pipeline types to com/mojang/renderpearl/api/..., so this class names those directly; same
// methods, same descriptors after relocation). 26.3 RenderPipeline has no getVertexShader()/getFragmentShader(): the
// shaders are getShaders().get(ShaderType.VERTEX/FRAGMENT); getColorTargetStates() and getVertexFormatBindings() return
// Lists instead of arrays. builder(pipeline) copies the same properties in the same order.
public final class RenderPipelineExtenstionKt {
   // ---- B4: 26.3 counterparts of 26.2 render-pass and bind-group calls used by OA's renderer framework ----
   // RenderDescriptor, RenderDescriptor$Builder and AbstractRenderer are retargeted onto these by spec (scall/insn).

   // 26.2 RenderPassDescriptor was mutable (create(label), withX(...) on the same object). 26.3's is an immutable
   // record built by RenderPassDescriptor.Builder. The 26.2 call sequence is kept: create() hands back a key
   // descriptor, the withX calls go to that key's builder, and createRenderPass builds the real descriptor.
   private static final java.util.Map<com.mojang.renderpearl.api.commands.RenderPassDescriptor, com.mojang.renderpearl.api.commands.RenderPassDescriptor.Builder> PENDING =
      java.util.Collections.synchronizedMap(new java.util.IdentityHashMap<>());

   // 26.2 RenderSystem.outputColorTextureOverride / outputDepthTextureOverride: a global redirect that 26.2's own
   // GUI item atlas and picture-in-picture renderers set. 26.3 removed it (passes name their targets explicitly) and
   // nothing in 26.3 or Webcraft redirects output that way, so these are never set: the mod takes its own target.
   public static com.mojang.renderpearl.api.textures.GpuTextureView outputColorTextureOverride;
   public static com.mojang.renderpearl.api.textures.GpuTextureView outputDepthTextureOverride;

   public static com.mojang.renderpearl.api.commands.RenderPassDescriptor passCreate(java.util.function.Supplier<String> label) {
      com.mojang.renderpearl.api.commands.RenderPassDescriptor key = new com.mojang.renderpearl.api.commands.RenderPassDescriptor(label, List.of(), null, null);
      PENDING.put(key, com.mojang.renderpearl.api.commands.RenderPassDescriptor.builder(label));
      return key;
   }

   private static com.mojang.renderpearl.api.commands.RenderPassDescriptor.Builder pending(com.mojang.renderpearl.api.commands.RenderPassDescriptor key) {
      com.mojang.renderpearl.api.commands.RenderPassDescriptor.Builder b = PENDING.get(key);
      if (b == null) throw new IllegalStateException("render pass descriptor already built: " + key.label().get());
      return b;
   }

   public static com.mojang.renderpearl.api.commands.RenderPassDescriptor passWithColorAttachment(com.mojang.renderpearl.api.commands.RenderPassDescriptor key, com.mojang.renderpearl.api.textures.GpuTextureView view) {
      pending(key).withColorAttachment(view);
      return key;
   }

   public static com.mojang.renderpearl.api.commands.RenderPassDescriptor passWithDepthAttachment(com.mojang.renderpearl.api.commands.RenderPassDescriptor key, com.mojang.renderpearl.api.textures.GpuTextureView view) {
      pending(key).withDepthAttachment(view);
      return key;
   }

   public static com.mojang.renderpearl.api.commands.RenderPassDescriptor passWithRenderArea(com.mojang.renderpearl.api.commands.RenderPassDescriptor key, com.mojang.renderpearl.api.commands.RenderPass.RenderArea area) {
      pending(key).withRenderArea(area);
      return key;
   }

   public static com.mojang.renderpearl.api.commands.RenderPass createRenderPass(com.mojang.renderpearl.api.commands.CommandEncoder encoder, com.mojang.renderpearl.api.commands.RenderPassDescriptor key) {
      com.mojang.renderpearl.api.commands.RenderPassDescriptor.Builder b = PENDING.remove(key);
      return encoder.createRenderPass(b != null ? b.build() : key);
   }

   // 26.2 LevelRenderer.cloudsTarget(): the Fabulous-mode clouds target, or null. 26.3 has no clouds target
   // (LevelTargetBundle: main, alwaysOnTopDepth, depthBounds*, transmittance, accumulate, oitCloudDepth, ..., no clouds;
   // 26.3's own clouds draw in the main pass), so the answer is null and LegacyCloudRenderer takes its own fallback,
   // GameRenderer.mainRenderTarget().
   public static com.mojang.blaze3d.pipeline.RenderTarget cloudsTarget(net.minecraft.client.renderer.LevelRenderer levelRenderer) {
      return null;
   }

   // 26.2 BindGroupLayout.flattenSamplers(layouts): the sampler names of every layout, in order. 26.3 layouts hold
   // UniformDescriptions; samplers are the COMBINED_IMAGE_SAMPLER ones.
   public static List<String> flattenSamplers(List<BindGroupLayout> layouts) {
      List<String> names = new java.util.ArrayList<>();
      for (BindGroupLayout layout : layouts) {
         for (BindGroupLayout.UniformDescription u : layout.uniforms()) {
            if (u.type() == com.mojang.renderpearl.api.pipeline.UniformType.COMBINED_IMAGE_SAMPLER) names.add(u.name());
         }
      }
      return names;
   }

   public static final Builder withVertexFormat(Builder builder, VertexFormat vertexFormat) {
      return builder.withVertexBinding(0, vertexFormat);
   }

   public static final Builder withBindGroupLayouts(Builder builder, BindGroupLayout... layouts) {
      for (BindGroupLayout layout : layouts) {
         builder.withBindGroupLayout(layout);
      }

      return builder;
   }

   public static final Builder builder(RenderPipeline pipeline) {
      Builder builder = RenderPipeline.builder(new Snippet[0]);
      Identifier vertex = pipeline.getShaders().get(ShaderType.VERTEX);
      Identifier fragment = pipeline.getShaders().get(ShaderType.FRAGMENT);
      if (vertex != null) {
         builder.withVertexShader(vertex);
      }

      if (fragment != null) {
         builder.withFragmentShader(fragment);
      }

      builder.withPolygonMode(pipeline.getPolygonMode());
      builder.withCull(pipeline.isCull());
      builder.withDepthStencilState(Optional.ofNullable(pipeline.getDepthStencilState()));
      List<ColorTargetState> targets = pipeline.getColorTargetStates();
      for (int index = 0; index < targets.size(); index++) {
         ColorTargetState state = targets.get(index);
         if (state != null) {
            builder.withColorTargetState(index, state);
         } else {
            builder.withUnusedColorTargetState(index);
         }
      }

      builder.withPrimitiveTopology(pipeline.getPrimitiveTopology());
      List<VertexFormat> bindings = pipeline.getVertexFormatBindings();
      for (int binding = 0; binding < bindings.size(); binding++) {
         VertexFormat vertexFormat = bindings.get(binding);
         if (vertexFormat != null) {
            builder.withVertexBinding(binding, vertexFormat);
         }
      }

      for (Entry<String, ?> define : pipeline.getShaderDefines().values().entrySet()) {
         builder.withShaderDefine(define.getKey());
      }

      for (BindGroupLayout layout : pipeline.getBindGroupLayouts()) {
         builder.withBindGroupLayout(layout);
      }

      return builder;
   }
}

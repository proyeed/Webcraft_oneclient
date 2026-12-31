package net.mehvahdjukaar.polytone.mixins;

import com.mojang.blaze3d.pipeline.PipelineCache;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.renderpearl.api.commands.RenderPass;
import com.mojang.renderpearl.api.pipeline.CompiledRenderPipeline;
import com.mojang.renderpearl.api.pipeline.RenderPipeline;
import com.mojang.renderpearl.frontend.FrontendRenderPass;
import com.mojang.renderpearl.frontend.FrontendRenderPipeline;
import java.lang.reflect.Field;
import java.util.IdentityHashMap;
import java.util.Map;
import java.util.Set;
import net.mehvahdjukaar.polytone.Polytone;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B3 port to 26.3 / Webcraft's WebGPU render pass.
// 26.2: RenderPass was a class holding a RenderPassBackend; after setPipeline Polytone read the bound GL pipeline's
// program uniforms (GlRenderPassAccessor) and bound its extra uniforms, samplers and shader effects.
// 26.3: RenderPass is an interface; the class that holds the backend and the bound pipeline is FrontendRenderPass, the
// same for every backend (Webcraft's WebGPU one included). The declared uniform names are the bound
// FrontendRenderPipeline's uniformIndices() (what the GL program's getUniforms() was), and the RenderPipeline Polytone
// keys its effects by is the one RenderSystem's PipelineCache compiled into this CompiledRenderPipeline.
// Same three calls as the mod. Polytone's 26.2 calls RenderPipeline.getFragmentShader/getVertexShader and
// RenderPass.bindTexture are mapped to 26.3's getShaders()/setUniform(String, view, sampler) by recipe b3-polytone-shims.
@Mixin(FrontendRenderPass.class)
public class RenderPassMixin {
   @Shadow private FrontendRenderPipeline boundPipeline;

   @Unique private static final Map<CompiledRenderPipeline, RenderPipeline> polytone$sources = new IdentityHashMap<>();
   @Unique private static Field polytone$cacheField;

   @Inject(method = "setPipeline", at = @At("TAIL"))
   private void poly$onSetPipeline(CompiledRenderPipeline compiled, CallbackInfo ci) {
      FrontendRenderPipeline pipeline = this.boundPipeline;
      if (pipeline != null) {
         Set<String> declared = pipeline.uniformIndices().keySet();
         if (!declared.isEmpty()) {
            RenderPass pass = (RenderPass)(Object)this;
            Polytone.POST_CHAINS.setupExtraUniforms(pass, declared);
            RenderPipeline renderPipeline = polytone$source(compiled);
            if (renderPipeline != null) {
               Polytone.POST_CHAINS.bindExtraSamplers(pass, renderPipeline, declared);
               Polytone.SHADER_EFFECTS.tryApply(pass, renderPipeline, declared);
            }
         }
      }
   }

   // The RenderPipeline that RenderSystem's current or fallback PipelineCache compiled into this pipeline.
   @Unique
   private static RenderPipeline polytone$source(CompiledRenderPipeline compiled) {
      RenderPipeline found = polytone$sources.get(compiled);
      if (found != null) return found;
      polytone$sources.keySet().removeIf(CompiledRenderPipeline::isClosed); // pipelines closed by a resource reload
      for (String cacheName : new String[]{"currentPipelineCache", "fallbackPipelineCache"}) {
         try {
            Field holder = RenderSystem.class.getDeclaredField(cacheName);
            holder.setAccessible(true);
            PipelineCache cache = (PipelineCache)holder.get(null);
            if (cache == null) continue;
            if (polytone$cacheField == null) {
               polytone$cacheField = PipelineCache.class.getDeclaredField("cache");
               polytone$cacheField.setAccessible(true);
            }
            @SuppressWarnings("unchecked")
            Map<RenderPipeline, CompiledRenderPipeline> map = (Map<RenderPipeline, CompiledRenderPipeline>)polytone$cacheField.get(cache);
            for (Map.Entry<RenderPipeline, CompiledRenderPipeline> e : map.entrySet()) {
               if (e.getValue() == compiled) {
                  polytone$sources.put(compiled, e.getKey());
                  return e.getKey();
               }
            }
         } catch (ReflectiveOperationException | RuntimeException ignored) {
         }
      }
      return null;
   }
}

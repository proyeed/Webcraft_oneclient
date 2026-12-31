package net.mehvahdjukaar.polytone.mixins;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.renderpearl.api.pipeline.BindGroupLayout;
import com.mojang.renderpearl.api.pipeline.UniformType;
import com.mojang.renderpearl.backend.api.BackendRenderPipeline;
import com.mojang.renderpearl.backend.api.SpvModule;
import com.mojang.renderpearl.frontend.shaders.PipelineBuilder;
import it.unimi.dsi.fastutil.objects.Object2IntOpenHashMap;
import it.unimi.dsi.fastutil.objects.ReferenceArrayList;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.mehvahdjukaar.polytone.content.shaders.PolytoneBuiltInUniformsSet;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

/**
 * Task B5 port of Polytone's GlProgramMixin to 26.3 (renderpearl), which Webcraft runs.
 *
 * 26.2: GlProgram kept a set of built-in uniform-block names (Projection, Lighting, Fog, Globals) that any shader could
 * declare without its RenderPipeline listing them; the program then exposed them as uniforms a RenderPass binds by name.
 * Polytone wrapped that set in PolytoneBuiltInUniformsSet and added "PolyGlobals" (plus the names its expression
 * uniforms register at reload, PolytoneBuiltInUniformsSet.register), so pack shaders can read Polytone's global UBO and
 * PostChainsManager.setupExtraUniforms binds it (pass.setUniform("PolyGlobals", slice)).
 *
 * 26.3: GlProgram has no such set. The frontend PipelineBuilder compiles each shader, reflects its descriptors and
 * throws ShaderCompileException for any descriptor the pipeline's BindGroupLayouts do not declare; the declared list
 * (BindGroupLayout.flattenUniforms) also becomes the pipeline's uniform list and uniformIndices, which is what
 * RenderPass.setUniform(name, ...) looks up. So the same job lives here: a uniform block a shader declares whose name is
 * in Polytone's built-in set is added to that list as a UNIFORM_BUFFER, in generateBackendCreateInfo (from the shader
 * reflection) and in the compile lambda that builds the FrontendRenderPipeline (from the uniform indices the first step
 * filled). Pipelines that do not declare such a block are unchanged. Webcraft's GL/WebGPU backend gets the list through
 * CreateInfo.uniforms() (GlPipelineRecompiler.compileProgram -> GlProgram.setupBindGroupLayouts).
 */
@Mixin(PipelineBuilder.class)
public class GlProgramMixin {
   @Unique
   private static final Set<String> polytone$BUILT_INS = polytone$builtIns();

   @Unique
   private static Set<String> polytone$builtIns() {
      PolytoneBuiltInUniformsSet s = new PolytoneBuiltInUniformsSet(new HashSet<>());
      s.add("PolyGlobals");
      return s;
   }

   @ModifyExpressionValue(
      method = "generateBackendCreateInfo",
      at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/api/pipeline/BindGroupLayout;flattenUniforms(Ljava/util/List;)Ljava/util/List;")
   )
   private List<BindGroupLayout.UniformDescription> polytone$addBuiltInsFromShaders(
      List<BindGroupLayout.UniformDescription> declared,
      @Local(argsOnly = true) ReferenceArrayList<BackendRenderPipeline.CreateInfo.Shader> shaders
   ) throws com.mojang.renderpearl.util.ShaderCompileException {   // generateBackendCreateInfo throws it too
      // reflect() is the same call generateBackendCreateInfo makes on these modules right after (descriptors loop)
      List<BindGroupLayout.UniformDescription> out = null;
      for (BackendRenderPipeline.CreateInfo.Shader shader : shaders) {
         for (SpvModule.Reflection.Descriptor d : shader.module().reflect().descriptors()) {
            String name = d.name();
            if (polytone$BUILT_INS.contains(name) && !polytone$has(out != null ? out : declared, name)) {
               if (out == null) out = new ArrayList<>(declared);
               out.add(new BindGroupLayout.UniformDescription(name, UniformType.UNIFORM_BUFFER));
            }
         }
      }
      return out != null ? out : declared;
   }

   @ModifyExpressionValue(
      method = "lambda$compilePipeline$1",
      at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/api/pipeline/BindGroupLayout;flattenUniforms(Ljava/util/List;)Ljava/util/List;")
   )
   private static List<BindGroupLayout.UniformDescription> polytone$addBuiltInsFromIndices(
      List<BindGroupLayout.UniformDescription> declared,
      @Local(argsOnly = true) Object2IntOpenHashMap<String> uniformIndices
   ) {
      List<BindGroupLayout.UniformDescription> out = null;
      for (String name : uniformIndices.keySet()) {
         if (polytone$BUILT_INS.contains(name) && !polytone$has(out != null ? out : declared, name)) {
            if (out == null) out = new ArrayList<>(declared);
            out.add(new BindGroupLayout.UniformDescription(name, UniformType.UNIFORM_BUFFER));
         }
      }
      return out != null ? out : declared;
   }

   @Unique
   private static boolean polytone$has(List<BindGroupLayout.UniformDescription> list, String name) {
      for (BindGroupLayout.UniformDescription u : list) {
         if (u.name().equals(name)) return true;
      }
      return false;
   }
}

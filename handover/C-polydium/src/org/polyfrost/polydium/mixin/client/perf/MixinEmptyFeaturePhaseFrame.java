package org.polyfrost.polydium.mixin.client.perf;

// Task C port of Polydium 1.4.25 MixinEmptyFeaturePhaseFrame for Webcraft (26.3).
// 26.2 PreparedFrame.executePhase(FeatureRenderPhase, FeatureFrameContext) ran every phase; Polydium wrapped it
// and skipped phases with no groups. In 26.3 the work moved to
// executePhase(FeatureRenderPhase, FeatureFrameContext, OitStage, RenderPass) (the 3-argument overload only
// forwards to it), so the same skip wraps that method.
import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.mojang.renderpearl.api.commands.RenderPass;
import java.util.List;
import java.util.Map;
import net.minecraft.client.renderer.feature.FeatureFrameContext;
import net.minecraft.client.renderer.feature.FeatureRenderDispatcher.PreparedFrame;
import net.minecraft.client.renderer.feature.phase.FeatureRenderPhase;
import net.minecraft.client.renderer.oit.OitStage;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(PreparedFrame.class)
public class MixinEmptyFeaturePhaseFrame {
   @Shadow
   @Final
   private Map<FeatureRenderPhase<?>, List<?>> groupsByPhase;

   @WrapMethod(method = "executePhase(Lnet/minecraft/client/renderer/feature/phase/FeatureRenderPhase;Lnet/minecraft/client/renderer/feature/FeatureFrameContext;Lnet/minecraft/client/renderer/oit/OitStage;Lcom/mojang/renderpearl/api/commands/RenderPass;)V")
   private void polydium$skipPhaseWithoutGroups(FeatureRenderPhase<?> phase, FeatureFrameContext context, OitStage stage, RenderPass pass, Operation<Void> original) {
      if (this.groupsByPhase.containsKey(phase)) {
         original.call(new Object[]{phase, context, stage, pass});
      }
   }
}

package org.polyfrost.polydium.mixin.client.perf;

// Task C port of Polydium 1.4.25 MixinDebugChartMerge for Webcraft (26.3).
// 26.2 AbstractDebugChart.extractRenderState(GuiGraphicsExtractor, int x, int width); 26.3 added a fourth int
// parameter (vanilla 26.3 and Webcraft). The wrapper still brackets the whole chart with DebugChartMerge.begin/end
// and passes every argument through.
import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.debugchart.AbstractDebugChart;
import org.polyfrost.polydium.client.perf.DebugChartMerge;
import org.spongepowered.asm.mixin.Mixin;

@Mixin(AbstractDebugChart.class)
public class MixinDebugChartMerge {
   @WrapMethod(method = "extractRenderState(Lnet/minecraft/client/gui/GuiGraphicsExtractor;III)V")
   private void polydium$mergeRectangles(GuiGraphicsExtractor graphics, int x, int width, int extra, Operation<Void> original) {
      DebugChartMerge.begin();
      try {
         original.call(new Object[]{graphics, x, width, extra});
      } finally {
         DebugChartMerge.end();
      }
   }
}

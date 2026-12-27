package net.minecraft.world.level.levelgen.densityfunction;

// C11 compile-only stub (never shipped): PreparedCache is a private record in 26.3.
import com.mojang.serialization.MapCodec;
import net.minecraft.util.Interval;

public class DensityFunctionCompiler {
   public DensitySampler getSampler(DensityFunction function) { throw new AssertionError(); }

   public record PreparedCache(int id, Interval range, int domainAxes, DensitySampler cachingSampler) implements DensityFunction {
      public DensitySampler compileSampler(DensityFunction.CompileContext context) { throw new AssertionError(); }
      public DensityFunction rewriteChildren(DfRewriteRule rule) { throw new AssertionError(); }
      public MapCodec<PreparedCache> codec() { throw new AssertionError(); }
   }
}

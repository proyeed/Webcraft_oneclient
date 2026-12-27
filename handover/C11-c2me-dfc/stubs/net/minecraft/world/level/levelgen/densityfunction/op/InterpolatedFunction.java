package net.minecraft.world.level.levelgen.densityfunction.op;

// C11 compile-only stub (never shipped): 26.3's InterpolatedFunction$Sampler is a private record; the port constructs
// it from inside the record itself (mixin code merged into the class), which the stub's public modifier only lets javac
// compile.
import net.minecraft.world.level.levelgen.densityfunction.DensityBuffer;
import net.minecraft.world.level.levelgen.densityfunction.DensitySampler;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;

public class InterpolatedFunction {
   public record Sampler(DensitySampler input, int cellSizeXz, int cellSizeY, float cellSizeXzInv, float cellSizeYInv) implements DensitySampler {
      public void sampleVolume(SamplerContext context, DensityBuffer outputBuffer, DensityVolume volume) { throw new AssertionError(); }
      public float sampleValue(SamplerContext context, int blockX, int blockY, int blockZ) { throw new AssertionError(); }
   }
}

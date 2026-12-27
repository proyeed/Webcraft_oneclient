package com.ishland.c2me.base.mixin.access;

// C11 port (26.2 -> 26.3) of C2ME base access.IChunkNoiseSamplerDensityInterpolator. 26.2 target:
// NoiseChunk$NoiseInterpolator, invokers for its per-block stepping (updateForX/Y/Z, swapSlices), which C2ME's
// MixinChunkNoiseSampler looped over. 26.3 target: InterpolatedFunction$Sampler, which interpolates a whole volume in
// one call: sampleWithBlockStep (block-step volumes) and sampleWithNonBlockStep (coarser steps, via a block volume).
// The invokers expose those two private loops.
import net.minecraft.world.level.levelgen.densityfunction.DensityBuffer;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

@Mixin(targets = "net/minecraft/world/level/levelgen/densityfunction/op/InterpolatedFunction$Sampler")
public interface IChunkNoiseSamplerDensityInterpolator {
   @Invoker("sampleWithBlockStep")
   void invokeSampleWithBlockStep(SamplerContext context, DensityBuffer outputBuffer, DensityVolume volume);

   @Invoker("sampleWithNonBlockStep")
   void invokeSampleWithNonBlockStep(SamplerContext context, DensityBuffer outputBuffer, DensityVolume volume);
}

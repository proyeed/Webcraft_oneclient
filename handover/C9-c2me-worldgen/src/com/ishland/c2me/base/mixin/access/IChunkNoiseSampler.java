package com.ishland.c2me.base.mixin.access;

// C9 port (26.2 -> 26.3): 26.3 NoiseChunk no longer runs a per-cell interpolation loop. Its 26.2 cell state
// (cellStartBlockX/Y/Z, cellWidth/Height, cellCountXZ/Y, firstCellX/Z, firstNoiseX/Z, noiseSizeXZ, cellNoiseMinY,
// inCellX/Y/Z, interpolating, fillingCell, getInterpolatedState) is replaced by one DensityVolume (minBlockX/Y/Z,
// sizeX/Y/Z, stepBlockX/Y/Z: the chunk's whole sample grid, sampled in one pass), the per-chunk buffer pool and the
// bound sampler set; the beardifier and blender are now SamplerContext user fields (Beardifier.CONTEXT_KEY,
// Blender.CONTEXT_KEY) of the samplers in cachingSamplers. The accessor exposes that 26.3 state, field by field, in
// Webcraft's port class and in Mojang's class alike (samplerContext exists only in the port, so it is not exposed).
import net.minecraft.world.level.levelgen.Aquifer;
import net.minecraft.world.level.levelgen.NoiseChunk;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.densityfunction.DensityBufferPool;
import net.minecraft.world.level.levelgen.densityfunction.DensitySamplerSet;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(NoiseChunk.class)
public interface IChunkNoiseSampler {
   @Accessor("randomState")
   RandomState getRandomState();

   @Accessor("volume")
   DensityVolume getVolume();

   @Accessor("aquifer")
   Aquifer getAquifer();

   @Accessor("bufferPool")
   DensityBufferPool getBufferPool();

   @Accessor("cachingSamplers")
   DensitySamplerSet getCachingSamplers();
}
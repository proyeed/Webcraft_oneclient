package com.ishland.c2me.base.mixin.access;

// C9 port (26.2 -> 26.3): 26.3 NormalNoise is the noise definition; it no longer holds the two sampled octave stacks
// (26.2 first/second) but builds them in create(RandomSource) from its octave list, each octave twice (frequency f and
// f * 1.0181268882175227) with amplitude normalizationFactor * octave.amplitude. 26.2's valueFactor is 26.3's
// normalizationFactor.
import java.util.List;
import net.minecraft.world.level.levelgen.synth.NormalNoise;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(NormalNoise.class)
public interface IDoublePerlinNoiseSampler {
   @Accessor("parameters")
   NormalNoise.Parameters getParameters();

   @Accessor("octaves")
   List<NormalNoise.OctaveInfo> getOctaves();

   @Accessor("normalizationFactor")
   double getAmplitude();
}
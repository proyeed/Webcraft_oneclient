package com.ishland.c2me.base.mixin.access;

// C9 port (26.2 -> 26.3): 26.2's octave sampler (PerlinNoise: noiseLevels, amplitudes, lowestFreqValueFactor,
// lowestFreqInputFactor) is 26.3's NoiseStack. Each NoiseStack.Layer carries one octave's noise, frequency (the
// 26.2 input factor of that octave) and amplitude (the 26.2 value factor times its amplitude), so the layers are the
// whole octave state in 26.3.
import net.minecraft.world.level.levelgen.synth.NoiseStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(NoiseStack.class)
public interface IOctavePerlinNoiseSampler {
   @Accessor("layers")
   NoiseStack.Layer[] getOctaveSamplers();
}
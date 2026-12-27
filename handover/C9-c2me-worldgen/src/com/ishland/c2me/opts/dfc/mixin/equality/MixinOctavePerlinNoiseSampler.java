package com.ishland.c2me.opts.dfc.mixin.equality;

// C9 port (26.2 -> 26.3): 26.2's octave sampler PerlinNoise is 26.3's NoiseStack. Its whole state is the layer array
// (per octave: noise, frequency, amplitude; NoiseStack.Layer is a record, so Arrays.equals compares the octave noises,
// frequencies and amplitudes, as 26.2 compared noiseLevels, amplitudes and the two factors). range is derived.
import java.util.Arrays;
import net.minecraft.world.level.levelgen.synth.NoiseStack;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(NoiseStack.class)
public class MixinOctavePerlinNoiseSampler {
   @Shadow @Final protected NoiseStack.Layer[] layers;

   @Override
   public boolean equals(Object object) {
      if (this == object) {
         return true;
      } else if (object != null && this.getClass() == object.getClass()) {
         MixinOctavePerlinNoiseSampler that = (MixinOctavePerlinNoiseSampler) object;
         return Arrays.equals(this.layers, that.layers);
      } else {
         return false;
      }
   }

   @Override
   public int hashCode() {
      return 31 + Arrays.hashCode(this.layers);
   }
}
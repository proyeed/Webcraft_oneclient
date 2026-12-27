package com.ishland.c2me.opts.dfc.mixin.equality;

// C9 port (26.2 -> 26.3): value equality of NormalNoise over its 26.3 state. 26.2 compared valueFactor and the two
// octave stacks; 26.3 NormalNoise holds parameters, the octave list derived from them and normalizationFactor
// (26.2 valueFactor); the stacks are built from these in create(RandomSource).
import java.util.List;
import java.util.Objects;
import net.minecraft.world.level.levelgen.synth.NormalNoise;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(NormalNoise.class)
public class MixinDoublePerlinNoiseSampler {
   @Shadow @Final private NormalNoise.Parameters parameters;
   @Shadow @Final private List<NormalNoise.OctaveInfo> octaves;
   @Shadow @Final private double normalizationFactor;

   @Override
   public boolean equals(Object object) {
      if (this == object) {
         return true;
      } else if (object != null && this.getClass() == object.getClass()) {
         MixinDoublePerlinNoiseSampler that = (MixinDoublePerlinNoiseSampler) object;
         return Double.compare(this.normalizationFactor, that.normalizationFactor) == 0
            && Objects.equals(this.parameters, that.parameters)
            && Objects.equals(this.octaves, that.octaves);
      } else {
         return false;
      }
   }

   @Override
   public int hashCode() {
      int result = 1;
      result = 31 * result + Double.hashCode(this.normalizationFactor);
      result = 31 * result + Objects.hashCode(this.parameters);
      return 31 * result + Objects.hashCode(this.octaves);
   }
}
package com.ishland.c2me.opts.dfc.mixin.equality;

// C9 port (26.2 -> 26.3): value equality of BlendedNoise over its 26.3 state, the five scales. 26.2 also compared the
// three octave stacks; 26.3 builds them per RandomSource in createFbmSet (BlendedNoise.FbmSet, a record whose
// equality goes through NoiseStack equality, MixinOctavePerlinNoiseSampler), and 26.2's xzMultiplier / yMultiplier
// are derived from xzScale / yScale in 26.3.
import net.minecraft.world.level.levelgen.synth.BlendedNoise;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(BlendedNoise.class)
public class MixinInterpolatedNoiseSampler {
   @Shadow @Final private double xzScale;
   @Shadow @Final private double yScale;
   @Shadow @Final private double xzFactor;
   @Shadow @Final private double yFactor;
   @Shadow @Final private double smearScaleMultiplier;

   @Override
   public boolean equals(Object object) {
      if (this == object) {
         return true;
      } else if (object != null && this.getClass() == object.getClass()) {
         MixinInterpolatedNoiseSampler that = (MixinInterpolatedNoiseSampler) object;
         return Double.compare(this.xzScale, that.xzScale) == 0
            && Double.compare(this.yScale, that.yScale) == 0
            && Double.compare(this.xzFactor, that.xzFactor) == 0
            && Double.compare(this.yFactor, that.yFactor) == 0
            && Double.compare(this.smearScaleMultiplier, that.smearScaleMultiplier) == 0;
      } else {
         return false;
      }
   }

   @Override
   public int hashCode() {
      int result = 1;
      result = 31 * result + Double.hashCode(this.xzScale);
      result = 31 * result + Double.hashCode(this.yScale);
      result = 31 * result + Double.hashCode(this.xzFactor);
      result = 31 * result + Double.hashCode(this.yFactor);
      return 31 * result + Double.hashCode(this.smearScaleMultiplier);
   }
}
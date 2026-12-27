package com.ishland.c2me.opts.dfc.mixin.equality;

// C9 port (26.2 -> 26.3): 26.3 SimplexNoise keeps its state in its superclass GradientNoise (byte[] perms,
// offsetX/Y/Z; 26.2: SimplexNoise.p int[], xo/yo/zo). Mixin cannot @Shadow a superclass field, so the mixin extends
// GradientNoise (SimplexNoise's superclass) and reads the inherited fields directly. Same comparison as 26.2.
import java.util.Arrays;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.synth.GradientNoise;
import net.minecraft.world.level.levelgen.synth.SimplexNoise;
import org.spongepowered.asm.mixin.Mixin;

@Mixin(SimplexNoise.class)
public abstract class MixinSimplexNoiseSampler extends GradientNoise {
   private MixinSimplexNoiseSampler(RandomSource random) {
      super(random);
   }

   @Override
   public boolean equals(Object object) {
      if (this == object) {
         return true;
      } else if (object != null && this.getClass() == object.getClass()) {
         GradientNoise that = (GradientNoise) object;
         MixinSimplexNoiseSampler other = (MixinSimplexNoiseSampler) (Object) that;
         return Double.compare(this.offsetX, other.offsetX) == 0
            && Double.compare(this.offsetY, other.offsetY) == 0
            && Double.compare(this.offsetZ, other.offsetZ) == 0
            && Arrays.equals(this.perms, other.perms);
      } else {
         return false;
      }
   }

   @Override
   public int hashCode() {
      int result = 1;
      result = 31 * result + Arrays.hashCode(this.perms);
      result = 31 * result + Double.hashCode(this.offsetX);
      result = 31 * result + Double.hashCode(this.offsetY);
      return 31 * result + Double.hashCode(this.offsetZ);
   }
}
package com.ishland.c2me.opts.dfc.mixin.equality;

// C11 port (26.2 -> 26.3) of C2ME opts-dfc equality.MixinPerlinNoiseSampler. 26.2 target: ImprovedNoise (byte[] p,
// double xo/yo/zo). 26.3: PerlinNoise extends GradientNoise, which holds the same state (byte[] perms, double
// offsetX/Y/Z); Webcraft's port class. Mixin cannot @Shadow a superclass field, so the mixin extends GradientNoise and
// reads the inherited fields (as C9's SimplexNoise port). Same comparison as 26.2. 26.3 also has a subclass,
// SmearedPerlinNoise, with one more field (fudgeYScale) this mixin cannot see; value equality therefore applies only to
// plain PerlinNoise objects and a subclass keeps identity equality (26.2 had no subclass).
import java.util.Arrays;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.synth.GradientNoise;
import net.minecraft.world.level.levelgen.synth.PerlinNoise;
import org.spongepowered.asm.mixin.Mixin;

@Mixin(PerlinNoise.class)
public abstract class MixinPerlinNoiseSampler extends GradientNoise {
   private MixinPerlinNoiseSampler(RandomSource random) {
      super(random);
   }

   @Override
   public boolean equals(Object object) {
      if (this == object) {
         return true;
      } else if (object != null && (Object) this.getClass() == PerlinNoise.class && object.getClass() == PerlinNoise.class) {
         MixinPerlinNoiseSampler that = (MixinPerlinNoiseSampler) object;
         return Double.compare(this.offsetX, that.offsetX) == 0
            && Double.compare(this.offsetY, that.offsetY) == 0
            && Double.compare(this.offsetZ, that.offsetZ) == 0
            && Arrays.equals(this.perms, that.perms);
      } else {
         return false;
      }
   }

   @Override
   public int hashCode() {
      if ((Object) this.getClass() != PerlinNoise.class) {
         return System.identityHashCode(this);
      }
      int result = 1;
      result = 31 * result + Arrays.hashCode(this.perms);
      result = 31 * result + Double.hashCode(this.offsetX);
      result = 31 * result + Double.hashCode(this.offsetY);
      return 31 * result + Double.hashCode(this.offsetZ);
   }
}
